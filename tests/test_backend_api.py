from types import SimpleNamespace

import numpy as np
import pytest
from ml.data.dataset_loader import TelemanomDataset
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from backend.app.api.v1 import anomalies, channels, datasets, models
from backend.app.services import inference_service
from backend.app.main import app
from backend.app.models import Base
from backend.app.schemas.research import ModelSummary, ScanRequest


@pytest.fixture
def db_session():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_routes_return_dataset_and_model_metadata(monkeypatch):
    monkeypatch.setattr(datasets, "dataset_summary", lambda: {"dataset_id": "telemanom", "source": "test",
        "configured": True, "label_rows": 1, "unique_channels": 1, "downloaded_channels": 1,
        "ambiguous_channels": []})
    monkeypatch.setattr(models, "available_models", lambda channel_id: [
        {"name": "isolation_forest", "available": False}, {"name": "lstm_forecaster", "available": False},
        {"name": "lstm_autoencoder", "available": False}, {"name": "gru_detector", "available": False}])

    assert datasets.get_datasets()[0]["configured"] is True
    summaries = models.get_models("A-1")
    assert len(summaries) == 4 and all(not item["available"] for item in summaries)
    assert "/api/v1/anomalies/scan" in app.openapi()["paths"]
    assert any(getattr(route, "path", "") == "/api/v1/simulations/{session_id}/stream" for route in app.routes)


def test_model_route_exposes_saved_training_history(tmp_path, monkeypatch):
    import json

    directory = tmp_path / "models" / "P-1" / "lstm_forecaster"
    directory.mkdir(parents=True)
    (directory / "best.pt").write_bytes(b"checkpoint")
    metadata = {"threshold": 0.75, "config": {"sequence_length": 32}, "best_epoch": 4,
                "best_validation_loss": 0.12, "train_loss": [0.8, 0.4], "validation_loss": [0.6, 0.3]}
    (directory / "metadata.json").write_text(json.dumps(metadata), encoding="utf-8")
    monkeypatch.setattr(inference_service, "artifact_root", lambda: tmp_path)

    result = inference_service.available_models("P-1")
    forecaster = next(item for item in result if item["name"] == "lstm_forecaster")
    assert forecaster["available"] is True
    assert forecaster["validation_loss"] == [0.6, 0.3]
    assert forecaster["best_epoch"] == 4
    assert ModelSummary(**forecaster).validation_loss == [0.6, 0.3]


def test_anomaly_events_are_grouped_and_persisted(db_session, monkeypatch):
    channel = SimpleNamespace(channel_id="A-1", spacecraft="SMAP", train=np.arange(6.)[:, None],
                              test=np.arange(6.)[:, None], labels=np.zeros(6, dtype=np.uint8))

    class Registry:
        def load_channel(self, channel_id):
            return channel

    class Bundle:
        threshold = 1.0

        def predict(self, values):
            scores = np.array([0., 2., 2.5, 0., 3., 0.])
            return scores, (scores > self.threshold).astype(np.uint8)

    monkeypatch.setattr(anomalies, "load_registry", lambda: Registry())
    monkeypatch.setattr(anomalies, "load_bundle", lambda channel_id, model_name: Bundle())
    request = ScanRequest(channel_id="A-1", model_name="lstm_forecaster", split="test", max_gap=1)
    created = anomalies.scan(request, db_session)
    persisted = anomalies.get_anomalies(channel_id="A-1", limit=100, session=db_session)

    assert len(created) == 1
    assert created[0].start_index == 1 and created[0].end_index == 4
    assert created[0].id is not None
    assert persisted[0].run_id == created[0].run_id


def test_channel_filter_rejects_invalid_configuration(monkeypatch):
    monkeypatch.setattr(channels, "list_channels", lambda spacecraft: (_ for _ in ()).throw(ValueError("unknown spacecraft")))
    with pytest.raises(Exception) as error:
        channels.get_channels("OTHER")
    assert getattr(error.value, "status_code", None) == 422


def test_dataset_to_anomaly_api_to_database_pipeline(tmp_path, db_session, monkeypatch):
    import csv

    (tmp_path / "data" / "train").mkdir(parents=True)
    (tmp_path / "data" / "test").mkdir(parents=True)
    np.save(tmp_path / "data" / "train" / "A-1.npy", np.arange(8., dtype=float)[:, None])
    np.save(tmp_path / "data" / "test" / "A-1.npy", np.arange(8., dtype=float)[:, None])
    with (tmp_path / "labeled_anomalies.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["chan_id", "spacecraft", "anomaly_sequences", "class", "num_values"])
        writer.writeheader()
        writer.writerow({"chan_id": "A-1", "spacecraft": "SMAP", "anomaly_sequences": "[[2, 3]]",
                         "class": "['point']", "num_values": 8})
    registry = TelemanomDataset(tmp_path)

    class Bundle:
        threshold = 1.0

        def predict(self, values):
            scores = np.array([0., 0., 2., 2., 0., 0., 0., 0.])
            return scores, (scores > self.threshold).astype(np.uint8)

    monkeypatch.setattr(anomalies, "load_registry", lambda: registry)
    monkeypatch.setattr(anomalies, "load_bundle", lambda channel_id, model_name: Bundle())
    created = anomalies.scan(ScanRequest(channel_id="A-1", model_name="lstm_forecaster", max_gap=0), db_session)
    stored = anomalies.get_anomalies(channel_id="A-1", limit=100, session=db_session)
    assert registry.load_channel("A-1").anomaly_sequences == ((2, 3),)
    assert [(item.start_index, item.end_index) for item in created] == [(2, 3)]
    assert [(item.start_index, item.end_index) for item in stored] == [(2, 3)]
