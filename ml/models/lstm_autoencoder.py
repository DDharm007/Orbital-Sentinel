from ml.models.sequence import LSTMAutoencoderNet, TrainingConfig, TrainingResult, fit_network, reconstruction_residuals


class LSTMAutoencoder:
    name = "lstm_autoencoder"

    def __init__(self, config: TrainingConfig = TrainingConfig(), *, latent_size: int = 16):
        self.config = config
        self.latent_size = latent_size
        self.network = LSTMAutoencoderNet(config.hidden_size, latent_size, config.num_layers, config.dropout)
        self.training_result: TrainingResult | None = None

    def fit(self, train, validation, *, checkpoint_path=None):
        self.training_result = fit_network(self.network, train, validation, self.config, objective="reconstruction", checkpoint_path=checkpoint_path)
        return self

    def score(self, values):
        return reconstruction_residuals(self.network, values, self.config)
