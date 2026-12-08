from ml.models.sequence import ForecastRNN, TrainingConfig, TrainingResult, fit_network, forecast_residuals


class LSTMForecaster:
    name = "lstm_forecaster"

    def __init__(self, config: TrainingConfig = TrainingConfig()):
        self.config = config
        self.network = ForecastRNN("lstm", config.hidden_size, config.num_layers, config.dropout)
        self.training_result: TrainingResult | None = None

    def fit(self, train, validation, *, checkpoint_path=None):
        self.training_result = fit_network(self.network, train, validation, self.config, objective="forecast", checkpoint_path=checkpoint_path)
        return self

    def score(self, values):
        return forecast_residuals(self.network, values, self.config)
