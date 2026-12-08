from pydantic import BaseModel, Field


class DatasetSummary(BaseModel):
    dataset_id: str
    source: str
    revision: str | None = None
    configured: bool
    label_rows: int
    unique_channels: int
    downloaded_channels: int
    ambiguous_channels: list[str]


class ChannelSummary(BaseModel):
    channel_id: str
    spacecraft: str
    label_status: str
    train_available: bool
    test_available: bool
    test_values: int | None = None
    anomaly_sequences: int | None = None


class TelemetryPoint(BaseModel):
    timestep: int
    value: float
    anomaly_label: int | None = None
    anomaly_score: float | None = None
    prediction: int | None = None


class TelemetryResponse(BaseModel):
    channel_id: str
    spacecraft: str
    split: str
    offset: int
    total: int
    source: str = "historical benchmark telemetry"
    points: list[TelemetryPoint]


class ModelSummary(BaseModel):
    name: str
    available: bool
    checkpoint: str | None = None
    threshold: float | None = None
    config: dict | None = None
    best_epoch: int | None = None
    best_validation_loss: float | None = None
    train_loss: list[float] | None = None
    validation_loss: list[float] | None = None


class ScanRequest(BaseModel):
    channel_id: str
    model_name: str
    split: str = "test"
    max_gap: int = Field(default=0, ge=0, le=100)


class AnomalyEvent(BaseModel):
    id: int | None = None
    run_id: str
    channel_id: str
    spacecraft: str
    model_name: str
    split: str
    start_index: int
    end_index: int
    peak_score: float
    mean_score: float
    severity: str
    explanation: str


class TrainingRequest(BaseModel):
    channel_id: str
    epochs: int = Field(default=50, ge=1, le=500)
    sequence_length: int = Field(default=32, ge=4, le=512)


class TrainingJobResponse(BaseModel):
    job_id: str
    channel_id: str
    status: str
    error: str | None = None
    created_at: str | None = None


class SimulationRequest(BaseModel):
    channel_id: str
    model_name: str | None = None
    split: str = "test"
    speed: float = Field(default=1.0, gt=0, le=100)


class SimulationControl(BaseModel):
    speed: float | None = Field(default=None, gt=0, le=100)


class SimulationResponse(BaseModel):
    session_id: str
    channel_id: str
    split: str
    status: str
    speed: float
    cursor: int
    historical_replay: bool = True
