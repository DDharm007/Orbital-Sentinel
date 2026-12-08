from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset


@dataclass(frozen=True)
class TrainingConfig:
    sequence_length: int = 32
    hidden_size: int = 32
    num_layers: int = 1
    dropout: float = 0.0
    learning_rate: float = 1e-3
    batch_size: int = 64
    max_epochs: int = 50
    patience: int = 7
    gradient_clip: float = 1.0
    seed: int = 42
    device: str = "cpu"


class ForecastRNN(nn.Module):
    def __init__(self, cell: str, hidden_size: int, num_layers: int, dropout: float):
        super().__init__()
        recurrent = nn.LSTM if cell == "lstm" else nn.GRU
        self.recurrent = recurrent(1, hidden_size, num_layers=num_layers, batch_first=True,
                                   dropout=dropout if num_layers > 1 else 0.0)
        self.output = nn.Linear(hidden_size, 1)

    def forward(self, x):
        sequence, _ = self.recurrent(x)
        return self.output(sequence[:, -1, :])


class LSTMAutoencoderNet(nn.Module):
    def __init__(self, hidden_size: int, latent_size: int, num_layers: int, dropout: float):
        super().__init__()
        self.encoder = nn.LSTM(1, hidden_size, num_layers=num_layers, batch_first=True,
                               dropout=dropout if num_layers > 1 else 0.0)
        self.to_latent = nn.Linear(hidden_size, latent_size)
        self.from_latent = nn.Linear(latent_size, hidden_size)
        self.decoder = nn.LSTM(hidden_size, hidden_size, num_layers=num_layers, batch_first=True,
                               dropout=dropout if num_layers > 1 else 0.0)
        self.output = nn.Linear(hidden_size, 1)

    def forward(self, x):
        encoded, _ = self.encoder(x)
        latent = self.to_latent(encoded[:, -1, :])
        repeated = self.from_latent(latent).unsqueeze(1).expand(-1, x.shape[1], -1)
        decoded, _ = self.decoder(repeated)
        return self.output(decoded)


@dataclass
class TrainingResult:
    train_loss: list[float]
    validation_loss: list[float]
    best_epoch: int
    best_validation_loss: float
    stopped_early: bool


def _sequence_windows(values: np.ndarray, length: int) -> np.ndarray:
    series = np.asarray(values, dtype=np.float32).reshape(-1)
    if not np.isfinite(series).all():
        raise ValueError("training telemetry must be finite")
    if len(series) < length:
        raise ValueError(f"need at least {length} telemetry points")
    return np.stack([series[i : i + length] for i in range(len(series) - length + 1)])[:, :, None]


def fit_network(model: nn.Module, train: np.ndarray, validation: np.ndarray, config: TrainingConfig,
                *, objective: str, checkpoint_path: str | None = None) -> TrainingResult:
    if objective not in {"forecast", "reconstruction"}:
        raise ValueError("objective must be forecast or reconstruction")
    torch.manual_seed(config.seed)
    device = torch.device(config.device)
    model.to(device)
    train_windows = _sequence_windows(train, config.sequence_length)
    validation_windows = _sequence_windows(validation, config.sequence_length)
    x_train = torch.from_numpy(train_windows)
    if objective == "forecast":
        y_train = torch.from_numpy(np.asarray(train, dtype=np.float32).reshape(-1)[config.sequence_length :][: len(train_windows)]).reshape(-1, 1)
        # Each window predicts the sample immediately after it, so discard the final window.
        x_train, y_train = x_train[:-1], y_train
        x_val = torch.from_numpy(validation_windows[:-1])
        y_val = torch.from_numpy(np.asarray(validation, dtype=np.float32).reshape(-1)[config.sequence_length :]).reshape(-1, 1)
    else:
        y_train = x_train.clone()
        x_val = torch.from_numpy(validation_windows)
        y_val = x_val.clone()
    loader = DataLoader(TensorDataset(x_train, y_train), batch_size=config.batch_size, shuffle=True,
                        generator=torch.Generator().manual_seed(config.seed))
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=config.learning_rate)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="min", patience=max(1, config.patience // 3), factor=.5)
    train_history: list[float] = []
    validation_history: list[float] = []
    best_loss = float("inf")
    best_epoch = 0
    best_state = None
    stale = 0
    for epoch in range(config.max_epochs):
        model.train()
        batch_losses = []
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            optimizer.zero_grad(set_to_none=True)
            loss = criterion(model(x), y)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), config.gradient_clip)
            optimizer.step()
            batch_losses.append(float(loss.detach().cpu()))
        model.eval()
        with torch.no_grad():
            val_loss = float(criterion(model(x_val.to(device)), y_val.to(device)).cpu())
        epoch_loss = float(np.mean(batch_losses))
        train_history.append(epoch_loss)
        validation_history.append(val_loss)
        scheduler.step(val_loss)
        if val_loss < best_loss:
            best_loss = val_loss
            best_epoch = epoch + 1
            best_state = {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}
            stale = 0
            if checkpoint_path:
                torch.save({"state_dict": best_state, "epoch": best_epoch, "validation_loss": best_loss}, checkpoint_path)
        else:
            stale += 1
            if stale >= config.patience:
                break
    if best_state is None:
        raise RuntimeError("training did not produce a valid checkpoint")
    model.load_state_dict(best_state)
    return TrainingResult(train_history, validation_history, best_epoch, best_loss, len(train_history) < config.max_epochs)


def _predict(model: nn.Module, windows: np.ndarray, device: str) -> np.ndarray:
    model.eval()
    with torch.no_grad():
        output = model(torch.from_numpy(windows).to(device)).detach().cpu().numpy()
    return output


def forecast_residuals(model: nn.Module, values: np.ndarray, config: TrainingConfig) -> np.ndarray:
    series = np.asarray(values, dtype=np.float32).reshape(-1)
    windows = _sequence_windows(series[:-1], config.sequence_length)
    predictions = _predict(model, windows, config.device).reshape(-1)
    result = np.full(len(series), np.nan, dtype=np.float64)
    indices = np.arange(config.sequence_length, len(series))
    result[indices] = np.abs(series[indices] - predictions[: len(indices)])
    return result


def reconstruction_residuals(model: nn.Module, values: np.ndarray, config: TrainingConfig) -> np.ndarray:
    series = np.asarray(values, dtype=np.float32).reshape(-1)
    windows = _sequence_windows(series, config.sequence_length)
    reconstructions = _predict(model, windows, config.device)[:, :, 0]
    sums = np.zeros(len(series), dtype=np.float64)
    counts = np.zeros(len(series), dtype=np.int64)
    for offset in range(config.sequence_length):
        start = offset
        end = start + len(reconstructions)
        sums[start:end] += np.square(series[start:end] - reconstructions[:, offset])
        counts[start:end] += 1
    return np.sqrt(sums / np.maximum(counts, 1))
