import numpy as np

from ml.models.gru_detector import GRUDetector
from ml.models.isolation_forest import IsolationForestDetector, extract_window_features
from ml.models.lstm_autoencoder import LSTMAutoencoder
from ml.models.lstm_forecaster import LSTMForecaster
from ml.models.sequence import TrainingConfig


def test_isolation_forest_scores_and_persists(tmp_path):
    rng = np.random.default_rng(7)
    train = rng.normal(0, .1, 100)
    validation = rng.normal(0, .1, 40)
    model = IsolationForestDetector(n_estimators=20, random_state=7).fit(train, validation)
    assert extract_window_features(train).shape == (100, 6)
    assert model.score(validation).shape == validation.shape
    assert model.predict(validation).shape == validation.shape
    path = tmp_path / "iforest.joblib"
    model.save(str(path))
    assert np.allclose(model.score(validation), IsolationForestDetector.load(str(path)).score(validation))


def test_sequence_models_return_aligned_scores():
    config = TrainingConfig(sequence_length=8, hidden_size=4, batch_size=8, max_epochs=2, patience=1)
    values = np.sin(np.linspace(0, 8, 64)).astype(np.float32)
    forecast = LSTMForecaster(config)
    forecast.fit(values[:48], values[48:])
    score = forecast.score(values)
    assert score.shape == values.shape
    assert np.isnan(score[: config.sequence_length]).all()
    assert np.isfinite(score[config.sequence_length :]).all()
    autoencoder = LSTMAutoencoder(config)
    autoencoder.fit(values[:48], values[48:])
    reconstruction = autoencoder.score(values)
    assert reconstruction.shape == values.shape
    assert np.isfinite(reconstruction).all()
    gru = GRUDetector(config)
    gru.fit(values[:48], values[48:])
    assert np.isfinite(gru.score(values)[config.sequence_length :]).all()
