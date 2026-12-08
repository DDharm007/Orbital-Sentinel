export type Health = { status: string; service: string };
export type Readiness = { status: string; checks: Record<string, string> };
export type DatasetSummary = {
  dataset_id: string; source: string; revision?: string | null; configured: boolean;
  label_rows: number; unique_channels: number; downloaded_channels: number; ambiguous_channels: string[];
};
export type Channel = {
  channel_id: string; spacecraft: "SMAP" | "MSL"; label_status: string;
  train_available: boolean; test_available: boolean; test_values?: number | null; anomaly_sequences?: number | null;
};
export type ModelSummary = {
  name: string; available: boolean; checkpoint?: string | null; threshold?: number | null;
  config?: Record<string, number | string | boolean> | null; best_epoch?: number | null; best_validation_loss?: number | null;
  train_loss?: number[] | null; validation_loss?: number[] | null;
};
export type TelemetryPoint = {
  timestep: number; value: number; anomaly_label?: number | null; anomaly_score?: number | null; prediction?: number | null;
};
export type Telemetry = {
  channel_id: string; spacecraft: string; split: string; offset: number; total: number; source: string; points: TelemetryPoint[];
};
export type AnomalyEvent = {
  id: number | null; run_id: string; channel_id: string; spacecraft: string; model_name: string; split: string;
  start_index: number; end_index: number; peak_score: number; mean_score: number; severity: string; explanation: string;
};
export type EvaluationModel = {
  threshold: { value: number; method: string };
  test_points: { precision: number; recall: number; f1: number; false_positive_rate: number; roc_auc: number | null;
    pr_auc_average_precision: number | null; confusion_matrix: { tn: number; fp: number; fn: number; tp: number } };
  test_events: { precision: number; recall: number; f1: number; false_alarm_events: number; actual_events: number };
  runtime: { checkpoint_load_seconds: number; test_inference_seconds: number; test_points_per_second: number };
};
export type Evaluation = {
  channel_id: string; spacecraft: string; created_at_utc: string; dataset_revision?: string;
  protocol: { label_semantics: string; threshold_selection: string; test_values: number };
  models: Record<string, EvaluationModel>;
};
export type Experiment = { id: string; name: string; channel_id: string; status: string; metadata: Record<string, unknown>; created_at?: string };
export type TrainingJob = { job_id: string; channel_id: string; status: string; error?: string | null; created_at?: string | null };
export type Simulation = { session_id: string; channel_id: string; split: string; status: string; speed: number; cursor: number; historical_replay: boolean };
export type ReplayPoint = { channel_id: string; split: string; historical_replay: true; timestep: number; value: number; anomaly_label?: number | null; anomaly_score?: number | null; prediction?: number | null };
