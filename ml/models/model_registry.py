from ml.models.gru_detector import GRUDetector
from ml.models.isolation_forest import IsolationForestDetector
from ml.models.lstm_autoencoder import LSTMAutoencoder
from ml.models.lstm_forecaster import LSTMForecaster


def build_model(name: str, config=None, **kwargs):
    constructors = {"isolation_forest": IsolationForestDetector, "lstm_forecaster": LSTMForecaster,
                    "lstm_autoencoder": LSTMAutoencoder, "gru_detector": GRUDetector}
    try:
        constructor = constructors[name]
    except KeyError as error:
        raise ValueError(f"Unknown model {name}; choose one of {', '.join(constructors)}") from error
    if config is not None and name != "isolation_forest":
        return constructor(config, **kwargs)
    return constructor(**kwargs)


def model_names() -> tuple[str, ...]:
    return ("isolation_forest", "lstm_forecaster", "lstm_autoencoder", "gru_detector")
