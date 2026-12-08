"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { TelemetryChart } from "../components/telemetry-chart";
import { API_BASE, api, websocketUrl } from "../lib/api";
import type { AnomalyEvent, Channel, DatasetSummary, Evaluation, Experiment, Health, ModelSummary, Readiness, ReplayPoint, Simulation, Telemetry, TrainingJob } from "../lib/types";

type Screen = "overview" | "telemetry" | "anomalies" | "models" | "research" | "simulation" | "settings";
const navigation: { id: Screen; label: string; icon: string; group: string }[] = [
  { id: "overview", label: "Mission overview", icon: "orbit", group: "Mission" },
  { id: "telemetry", label: "Telemetry explorer", icon: "chart", group: "Mission" },
  { id: "anomalies", label: "Anomaly intelligence", icon: "alert", group: "Analysis" },
  { id: "models", label: "Model laboratory", icon: "model", group: "Analysis" },
  { id: "research", label: "Research & evaluation", icon: "report", group: "Analysis" },
  { id: "simulation", label: "Historical replay", icon: "play", group: "Operations" },
  { id: "settings", label: "Settings", icon: "settings", group: "System" },
];

const screenCopy: Record<Screen, { eyebrow: string; title: string; description: string }> = {
  overview: { eyebrow: "Mission", title: "Telemetry operations", description: "Review benchmark telemetry, recorded events, and verified model results" },
  telemetry: { eyebrow: "Mission / Data", title: "Telemetry explorer", description: "Inspect observed channel values and published anomaly intervals" },
  anomalies: { eyebrow: "Analysis", title: "Anomaly intelligence", description: "Run a checkpoint against a historical channel and inspect grouped detections" },
  models: { eyebrow: "Analysis", title: "Model laboratory", description: "Review available checkpoints and launch a recorded training job" },
  research: { eyebrow: "Analysis", title: "Research & evaluation", description: "Compare held-out results with their split and label assumptions" },
  simulation: { eyebrow: "Operations", title: "Historical replay", description: "Stream stored benchmark samples through the replay controls" },
  settings: { eyebrow: "System", title: "System settings", description: "Check API readiness, dataset provenance, and local display settings" },
};

function Icon({ name }: { name: string }) {
  const common = { width: 18, height: 18, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: 1.55, strokeLinecap: "round" as const, strokeLinejoin: "round" as const, "aria-hidden": true as const };
  const paths: Record<string, React.ReactNode> = {
    orbit: <><circle cx="12" cy="12" r="7.5"/><ellipse cx="12" cy="12" rx="10" ry="4.2" transform="rotate(-30 12 12)"/><circle cx="18.5" cy="7" r="1" fill="currentColor" stroke="none"/></>,
    chart: <><path d="M4 19.5h16M5 16l4-5 3 2 6-7"/><path d="M16 6h2v2"/></>,
    alert: <><path d="M12 3.8 21 20H3L12 3.8Z"/><path d="M12 9v4.5M12 17h.01"/></>,
    model: <><path d="m12 3 8 4.5v9L12 21l-8-4.5v-9L12 3Z"/><path d="m4.5 7.8 7.5 4.3 7.5-4.3M12 12v8.5"/></>,
    report: <><path d="M5 4h14v16H5zM8 8h8M8 12h3M8 16h8"/></>,
    play: <><circle cx="12" cy="12" r="9"/><path d="m10 8 6 4-6 4V8Z"/></>,
    settings: <><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .35 1.88l.06.06-1.8 3.12-.09-.02a1.7 1.7 0 0 0-1.68.66l-.05.08h-3.6l-.05-.08a1.7 1.7 0 0 0-1.68-.66l-.09.02-1.8-3.12.06-.06A1.7 1.7 0 0 0 9.4 15l-.09-.04v-3.6l.09-.04a1.7 1.7 0 0 0-.35-1.88l-.06-.06 1.8-3.12.09.02a1.7 1.7 0 0 0 1.68-.66l.05-.08h3.6l.05.08a1.7 1.7 0 0 0 1.68.66l.09-.02 1.8 3.12-.06.06A1.7 1.7 0 0 0 19.4 11l.09.04v3.6l-.09.04Z" transform="translate(-2 -1) scale(1.16)"/></>,
    refresh: <><path d="M20 7v5h-5M4 17v-5h5"/><path d="M6.1 9a6.5 6.5 0 0 1 11.2-2L20 12M4 12l2.7 5a6.5 6.5 0 0 0 11.2-2"/></>,
    download: <><path d="M12 3v12M7 10l5 5 5-5M4 20h16"/></>,
  };
  return <svg {...common}>{paths[name] || paths.report}</svg>;
}

function NumberValue({ value, digits = 0 }: { value?: number | null; digits?: number }) {
  return <>{value == null || !Number.isFinite(value) ? "—" : value.toLocaleString(undefined, { maximumFractionDigits: digits, minimumFractionDigits: digits })}</>;
}

function SectionTitle({ title, detail, action }: { title: string; detail?: string; action?: React.ReactNode }) {
  return <div className="section-title"><div><h2>{title}</h2>{detail && <p>{detail}</p>}</div>{action}</div>;
}

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <section className={`panel ${className}`}>{children}</section>;
}

function EmptyState({ title, detail }: { title: string; detail: string }) {
  return <div className="empty-state"><span className="empty-rule"/><strong>{title}</strong><p>{detail}</p></div>;
}

function SelectControl({ label, value, onChange, options, disabled = false }: { label: string; value: string; onChange: (value: string) => void; options: { value: string; label: string }[]; disabled?: boolean }) {
  return <label className="field"><span>{label}</span><select value={value} disabled={disabled} onChange={(event) => onChange(event.target.value)}>
    {options.map((item) => <option value={item.value} key={item.value}>{item.label}</option>)}
  </select></label>;
}

export default function Home() {
  const [screen, setScreen] = useState<Screen>("overview");
  const [health, setHealth] = useState<Health | null>(null);
  const [readiness, setReadiness] = useState<Readiness | null>(null);
  const [dataset, setDataset] = useState<DatasetSummary | null>(null);
  const [channels, setChannels] = useState<Channel[]>([]);
  const [experiments, setExperiments] = useState<Experiment[]>([]);
  const [selectedChannel, setSelectedChannel] = useState("P-1");
  const [selectedModel, setSelectedModel] = useState("");
  const [split, setSplit] = useState("test");
  const [telemetry, setTelemetry] = useState<Telemetry | null>(null);
  const [models, setModels] = useState<ModelSummary[]>([]);
  const [events, setEvents] = useState<AnomalyEvent[]>([]);
  const [evaluation, setEvaluation] = useState<Evaluation | null>(null);
  const [trainingJob, setTrainingJob] = useState<TrainingJob | null>(null);
  const [simulation, setSimulation] = useState<Simulation | null>(null);
  const [replayPoints, setReplayPoints] = useState<ReplayPoint[]>([]);
  const [offset, setOffset] = useState(0);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [message, setMessage] = useState("");
  const [apiAvailable, setApiAvailable] = useState(false);
  const [replayConnected, setReplayConnected] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [density, setDensity] = useState<"comfortable" | "compact">("comfortable");
  const socketRef = useRef<WebSocket | null>(null);

  const loadSystem = useCallback(async () => {
    setRefreshing(true);
    const [healthResult, readyResult, datasetResult, channelResult, experimentResult] = await Promise.allSettled([
      api<Health>("/health"), api<Readiness>("/ready"), api<DatasetSummary[]>("/datasets"),
      api<Channel[]>("/channels"), api<Experiment[]>("/experiments?limit=20"),
    ]);
    setApiAvailable(healthResult.status === "fulfilled");
    if (healthResult.status === "fulfilled") setHealth(healthResult.value);
    if (readyResult.status === "fulfilled") setReadiness(readyResult.value);
    if (datasetResult.status === "fulfilled") setDataset(datasetResult.value[0] || null);
    if (channelResult.status === "fulfilled") {
      setChannels(channelResult.value);
      if (!channelResult.value.some((item) => item.channel_id === selectedChannel && item.test_available)) {
        const first = channelResult.value.find((item) => item.test_available && item.label_status === "valid");
        if (first) setSelectedChannel(first.channel_id);
      }
    }
    if (experimentResult.status === "fulfilled") setExperiments(experimentResult.value);
    setLoading(false);
    setRefreshing(false);
  }, [selectedChannel]);

  useEffect(() => { void loadSystem(); }, [loadSystem]);

  useEffect(() => {
    const storedDensity = window.localStorage.getItem("orbital-sentinel-density");
    const storedModel = window.localStorage.getItem("orbital-sentinel-default-model");
    if (storedDensity === "comfortable" || storedDensity === "compact") setDensity(storedDensity);
    if (storedModel) setSelectedModel(storedModel);
  }, []);

  useEffect(() => { window.localStorage.setItem("orbital-sentinel-density", density); }, [density]);
  useEffect(() => { if (selectedModel) window.localStorage.setItem("orbital-sentinel-default-model", selectedModel); }, [selectedModel]);

  const selectedChannelInfo = useMemo(() => channels.find((item) => item.channel_id === selectedChannel), [channels, selectedChannel]);
  const availableModels = useMemo(() => models.filter((item) => item.available), [models]);

  const loadSelection = useCallback(async () => {
    if (!selectedChannelInfo) return;
    const modelQuery = selectedModel && models.some((item) => item.name === selectedModel && item.available)
      ? `&model_name=${encodeURIComponent(selectedModel)}` : "";
    const [telemetryResult, modelResult, eventResult, evaluationResult] = await Promise.allSettled([
      api<Telemetry>(`/telemetry/${encodeURIComponent(selectedChannel)}?split=${split}&offset=${offset}&limit=2000${modelQuery}`),
      api<ModelSummary[]>(`/models/${encodeURIComponent(selectedChannel)}`),
      api<AnomalyEvent[]>(`/anomalies?channel_id=${encodeURIComponent(selectedChannel)}&limit=100`),
      api<Evaluation>(`/evaluations/${encodeURIComponent(selectedChannel)}`),
    ]);
    if (telemetryResult.status === "fulfilled") setTelemetry(telemetryResult.value);
    else setTelemetry(null);
    if (modelResult.status === "fulfilled") {
      setModels(modelResult.value);
      if (!selectedModel && modelResult.value.some((item) => item.available)) {
        const preferred = modelResult.value.find((item) => item.available && item.name === "lstm_forecaster") || modelResult.value.find((item) => item.available);
        if (preferred) setSelectedModel(preferred.name);
      }
    } else setModels([]);
    if (eventResult.status === "fulfilled") setEvents(eventResult.value);
    else setEvents([]);
    if (evaluationResult.status === "fulfilled") setEvaluation(evaluationResult.value);
    else setEvaluation(null);
  }, [selectedChannelInfo, selectedChannel, selectedModel, models, split, offset]);

  useEffect(() => { void loadSelection(); }, [loadSelection]);

  useEffect(() => {
    if (!trainingJob || !["queued", "running"].includes(trainingJob.status)) return;
    const timer = window.setInterval(async () => {
      try {
        const updated = await api<TrainingJob>(`/training/${trainingJob.job_id}`);
        setTrainingJob(updated);
        if (["completed", "failed"].includes(updated.status)) {
          setMessage(updated.status === "completed" ? "Training completed" : `Training failed${updated.error ? `: ${updated.error}` : ""}`);
          void loadSelection();
          void loadSystem();
        }
      } catch { /* keep the last known job state */ }
    }, 2500);
    return () => window.clearInterval(timer);
  }, [trainingJob, loadSelection, loadSystem]);

  useEffect(() => () => { socketRef.current?.close(); }, []);

  const selectableChannels = channels.filter((item) => (split === "test" ? item.test_available : item.train_available) && item.label_status === "valid");
  const navGroups = [...new Set(navigation.map((item) => item.group))];
  const copy = screenCopy[screen];
  const modelCount = availableModels.length;
  const staticEvaluations = Object.entries(evaluation?.models || {});
  const bestEvaluation = staticEvaluations.map(([, result]) => result.test_points.f1).filter(Number.isFinite).sort((a, b) => b - a)[0];

  async function scanForAnomalies() {
    if (!selectedModel) return;
    setMessage("");
    try {
      const found = await api<AnomalyEvent[]>("/anomalies/scan", { method: "POST", body: JSON.stringify({ channel_id: selectedChannel, model_name: selectedModel, split, max_gap: 0 }) });
      setEvents(found);
      setMessage(`Scan complete · ${found.length.toLocaleString()} event${found.length === 1 ? "" : "s"} recorded`);
    } catch (error) { setMessage(error instanceof Error ? error.message : "Anomaly scan failed"); }
  }

  async function startReplay() {
    try {
      let active = simulation;
      if (!active || active.status === "stopped" || active.status === "completed") {
        active = await api<Simulation>("/simulations", { method: "POST", body: JSON.stringify({ channel_id: selectedChannel, model_name: selectedModel || null, split: "test", speed }) });
        setSimulation(active);
        setReplayPoints([]);
      }
      const running = await api<Simulation>(`/simulations/${active.session_id}/start`, { method: "POST" });
      setSimulation(running);
      socketRef.current?.close();
      const socket = new WebSocket(websocketUrl(`/simulations/${running.session_id}/stream`));
      socketRef.current = socket;
      socket.onopen = () => setReplayConnected(true);
      socket.onclose = () => setReplayConnected(false);
      socket.onerror = () => setMessage("Replay stream could not connect");
      socket.onmessage = (event) => {
        const point = JSON.parse(event.data) as ReplayPoint | { status?: string };
        if ("timestep" in point) setReplayPoints((previous) => [...previous.slice(-399), point]);
        else if (point.status === "completed") setMessage("Historical replay complete");
      };
    } catch (error) { setMessage(error instanceof Error ? error.message : "Could not start historical replay"); }
  }

  async function controlReplay(action: "pause" | "resume" | "stop") {
    if (!simulation) return;
    try {
      const updated = await api<Simulation>(`/simulations/${simulation.session_id}/${action}`, { method: "POST" });
      setSimulation(updated);
      if (action === "stop") socketRef.current?.close();
    } catch (error) { setMessage(error instanceof Error ? error.message : "Replay control failed"); }
  }

  async function changeSpeed(value: number) {
    setSpeed(value);
    if (!simulation) return;
    try {
      const updated = await api<Simulation>(`/simulations/${simulation.session_id}/speed`, { method: "POST", body: JSON.stringify({ speed: value }) });
      setSimulation(updated);
    } catch (error) { setMessage(error instanceof Error ? error.message : "Could not change replay speed"); }
  }

  async function launchTraining() {
    try {
      const job = await api<TrainingJob>("/training", { method: "POST", body: JSON.stringify({ channel_id: selectedChannel, epochs: 15, sequence_length: 32 }) });
      setTrainingJob(job);
      setMessage(`Training job ${job.job_id.slice(0, 8)} queued`);
    } catch (error) { setMessage(error instanceof Error ? error.message : "Could not queue training"); }
  }

  function screenContent() {
    if (screen === "overview") return <>
      <div className="stat-grid">
        <Stat label="Channels with arrays" value={dataset?.downloaded_channels} unit={dataset ? `of ${dataset.unique_channels.toLocaleString()}` : "dataset unavailable"} />
        <Stat label="Recorded events" value={events.length} unit={events.length ? `for ${selectedChannel}` : "current channel"} />
        <Stat label="Available checkpoints" value={modelCount} unit="of 4 model families" />
        <Stat label="Best held-out F1" value={bestEvaluation} format="decimal" unit={evaluation ? selectedChannel : "evaluation not recorded"} />
      </div>
      <div className="overview-grid">
        <Card className="plot-panel"><SectionTitle title="Observed telemetry" detail={`${selectedChannel} · ${split} split · first feature`} action={<button className="text-button" onClick={() => setScreen("telemetry")}>Open explorer <span aria-hidden="true">→</span></button>} />
          <TelemetryChart points={telemetry?.points || []} total={telemetry?.total} />
          <div className="plot-foot"><span>{telemetry?.source || "Historical benchmark telemetry"}</span><span>{telemetry ? `${telemetry.points.length.toLocaleString()} samples loaded` : "Awaiting API data"}</span></div>
        </Card>
        <Card className="context-panel"><SectionTitle title="Mission context" detail="Selected benchmark channel" />
          <div className="mission-mark"><svg viewBox="0 0 180 120" role="img" aria-label="Abstract telemetry orbital path"><path d="M19 79c18-41 72-61 129-42 20 7 29 24 17 38-17 19-72 23-114 13-22-5-36-19-32-31Z"/><path d="M34 92c17-34 69-48 111-31"/><circle cx="121" cy="51" r="5"/><circle cx="45" cy="79" r="2"/><path d="M90 34v49M66 58h49"/></svg></div>
          <div className="context-row"><span>Spacecraft</span><strong>{selectedChannelInfo?.spacecraft || "—"}</strong></div>
          <div className="context-row"><span>Channel</span><strong className="mono">{selectedChannel}</strong></div>
          <div className="context-row"><span>Label state</span><strong>{selectedChannelInfo?.label_status || "Not configured"}</strong></div>
          <div className="context-row"><span>Test length</span><strong><NumberValue value={selectedChannelInfo?.test_values} /> samples</strong></div>
          <p className="scope-note">Historical benchmark data only. No live spacecraft connection.</p>
        </Card>
      </div>
      <div className="overview-grid lower-grid">
        <Card><SectionTitle title="Recent anomaly events" detail="Persisted detections for the selected channel" action={<button className="text-button" onClick={() => setScreen("anomalies")}>View all <span aria-hidden="true">→</span></button>} />
          {events.length ? <EventTable events={events.slice(0, 5)} /> : <EmptyState title="No events recorded" detail="Run a checkpoint scan to create anomaly events in the database" />}
        </Card>
        <Card><SectionTitle title="Research record" detail="Held-out result metadata" />
          {evaluation ? <div className="result-brief"><div className="result-number"><NumberValue value={bestEvaluation} digits={3} /></div><div><strong>Best point F1 for {selectedChannel}</strong><p>{evaluation.protocol.test_values.toLocaleString()} held-out samples · thresholds from validation</p></div></div> : <EmptyState title="No evaluation report" detail="Run the evaluation script and configure the artifact directory to show verified results" />}
          <button className="secondary-button full-button" onClick={() => setScreen("research")}>Open research results</button>
        </Card>
      </div>
    </>;

    if (screen === "telemetry") return <>
      <Card className="filter-panel"><div className="filter-controls">
        <SelectControl label="Channel" value={selectedChannel} onChange={(value) => { setSelectedChannel(value); setOffset(0); }} options={selectableChannels.map((item) => ({ value: item.channel_id, label: `${item.channel_id} · ${item.spacecraft}` }))} disabled={!selectableChannels.length} />
        <SelectControl label="Split" value={split} onChange={(value) => { setSplit(value); setOffset(0); }} options={[{ value: "test", label: "Held-out test" }, { value: "train", label: "Training sequence" }]} />
        <SelectControl label="Checkpoint overlay" value={selectedModel} onChange={setSelectedModel} options={[{ value: "", label: "No model overlay" }, ...models.filter((item) => item.available).map((item) => ({ value: item.name, label: item.name.replaceAll("_", " ") }))]} />
      </div></Card>
      <Card className="plot-panel explorer-plot"><SectionTitle title={`${selectedChannel} telemetry`} detail={`${telemetry?.spacecraft || selectedChannelInfo?.spacecraft || "—"} · ${split} · ${telemetry?.total.toLocaleString() || "—"} samples`} />
        <TelemetryChart points={telemetry?.points || []} total={telemetry?.total} />
        <div className="plot-foot"><span>Observed values from the first telemetry feature</span><span>Labels appear only on the held-out test split</span></div>
        <div className="pagination"><span>Showing {telemetry ? `${(telemetry.offset + 1).toLocaleString()}–${Math.min(telemetry.offset + telemetry.points.length, telemetry.total).toLocaleString()} of ${telemetry.total.toLocaleString()}` : "no samples"}</span><div><button className="secondary-button" disabled={!telemetry || offset === 0} onClick={() => setOffset(Math.max(0, offset - 2000))}>Previous</button><button className="secondary-button" disabled={!telemetry || offset + telemetry.points.length >= telemetry.total} onClick={() => setOffset(offset + 2000)}>Next</button></div></div>
      </Card>
      <div className="two-column">
        <Card><SectionTitle title="Channel metadata" /><InfoRow label="Label status" value={selectedChannelInfo?.label_status || "Unavailable"}/><InfoRow label="Published anomaly intervals" value={split === "test" ? selectedChannelInfo?.anomaly_sequences?.toString() ?? "Not available" : "Labels are not applied to training values"}/><InfoRow label="Data source" value={dataset?.source || "Not configured"}/></Card>
        <Card><SectionTitle title="Score overlay" detail="Model scores are returned when a checkpoint is selected" />
          {telemetry?.points.some((point) => point.anomaly_score != null) ? <ScoreSummary telemetry={telemetry} /> : <EmptyState title="No score series loaded" detail="Select an available checkpoint above to inspect model scores" />}
        </Card>
      </div>
    </>;

    if (screen === "anomalies") return <>
      <Card className="action-panel"><div><span className="eyebrow">Detection run</span><h2>Scan {selectedChannel}</h2><p>Scores the selected {split} sequence with the loaded checkpoint and saves grouped events</p></div>
        <div className="action-controls"><SelectControl label="Model" value={selectedModel} onChange={setSelectedModel} options={models.map((item) => ({ value: item.name, label: `${item.name.replaceAll("_", " ")}${item.available ? "" : " · unavailable"}` }))} /><button className="primary-button" disabled={!selectedModel || !models.some((item) => item.name === selectedModel && item.available)} onClick={() => void scanForAnomalies()}>Run scan</button></div>
      </Card>
      {message && <div className="inline-message" role="status">{message}</div>}
      <Card><SectionTitle title="Anomaly event log" detail={`${events.length.toLocaleString()} persisted events · ${selectedChannel}`} />
        {events.length ? <EventTable events={events} expanded /> : <EmptyState title="No saved anomaly events" detail="Run a scan to generate events from model scores. Published labels are shown separately from detections." />}
      </Card>
      <Card className="method-note"><span className="eyebrow">Interpretation</span><p>Event ranges group predicted timesteps. Severity and explanations summarize model scores; they do not diagnose spacecraft components. Published labels remain separate benchmark annotations.</p></Card>
    </>;

    if (screen === "models") return <>
      <div className="model-grid">{models.map((model) => {
        const result = evaluation?.models[model.name];
        return <Card key={model.name} className={`model-panel ${selectedModel === model.name ? "model-selected" : ""}`}>
          <div className="model-header"><span className="model-glyph"><Icon name="model" /></span><span className={`state-tag ${model.available ? "state-good" : "state-muted"}`}>{model.available ? "Checkpoint available" : "No checkpoint"}</span></div>
          <h2>{model.name.replaceAll("_", " ")}</h2><p className="model-description">{model.name === "isolation_forest" ? "Rolling statistical features · classical baseline" : model.name.includes("autoencoder") ? "Sequence reconstruction · LSTM" : `${model.name.startsWith("gru") ? "GRU" : "LSTM"} next-step forecasting · residual score`}</p>
          <div className="model-readouts"><div><span>Threshold</span><strong className="mono"><NumberValue value={model.threshold} digits={4}/></strong></div><div><span>Held-out F1</span><strong className="mono"><NumberValue value={result?.test_points.f1} digits={3}/></strong></div><div><span>Test recall</span><strong className="mono"><NumberValue value={result?.test_points.recall} digits={3}/></strong></div></div>
          {model.validation_loss?.length ? <LossChart train={model.train_loss || []} validation={model.validation_loss} /> : <p className="loss-empty">Training loss history not included in this checkpoint record</p>}
          <button className="secondary-button full-button" disabled={!model.available} onClick={() => { setSelectedModel(model.name); setScreen("telemetry"); }}>Inspect checkpoint</button>
        </Card>;
      })}</div>
      {!models.length && <Card><EmptyState title="Model registry unavailable" detail="Connect the API and configure the model artifact directory" /></Card>}
      <div className="two-column">
        <Card><SectionTitle title="Training run" detail="Queues the four-model comparison for a valid channel" />
          <InfoRow label="Channel" value={selectedChannel}/><InfoRow label="Epoch limit" value="15"/><InfoRow label="Sequence length" value="32"/>
          <button className="primary-button" disabled={!dataset?.configured || !selectedChannelInfo || selectedChannelInfo.label_status !== "valid" || Boolean(trainingJob && ["queued", "running"].includes(trainingJob.status))} onClick={() => void launchTraining()}>{trainingJob && ["queued", "running"].includes(trainingJob.status) ? "Training in progress" : "Start training"}</button>
          {trainingJob && <div className="job-row"><span className={`status-dot status-${trainingJob.status}`} />{trainingJob.job_id.slice(0, 8)} · {trainingJob.status}{trainingJob.error ? ` · ${trainingJob.error}` : ""}</div>}
        </Card>
        <Card><SectionTitle title="Recent experiments" detail="Stored in the research database" />{experiments.length ? <div className="experiment-list">{experiments.slice(0, 5).map((experiment) => <div className="experiment-row" key={experiment.id}><div><strong>{experiment.name}</strong><span>{experiment.channel_id} · {experiment.status}</span></div><time>{experiment.created_at ? new Date(experiment.created_at).toLocaleDateString() : "—"}</time></div>)}</div> : <EmptyState title="No experiments recorded" detail="Completed training jobs will appear here"/>}</Card>
      </div>
    </>;

    if (screen === "research") return <>
      <Card className="research-callout"><div><span className="eyebrow">Held-out study</span><h2>{evaluation ? `${evaluation.channel_id} · ${evaluation.spacecraft}` : `No report for ${selectedChannel}`}</h2><p>{evaluation ? `Dataset revision ${evaluation.dataset_revision || "not recorded"} · ${evaluation.protocol.test_values.toLocaleString()} test samples` : "Evaluation data appears after a verified benchmark run is written to the artifact directory"}</p></div><span className="state-tag state-muted">{evaluation ? "Results loaded from API" : "Unavailable"}</span></Card>
      {evaluation ? <>
        <Card><SectionTitle title="Model comparison" detail="Static thresholds calibrated from validation scores" />
          <div className="table-scroll"><table><thead><tr><th>Model</th><th>Precision</th><th>Recall</th><th>F1</th><th>False positive rate</th><th>ROC-AUC</th><th>Average precision</th><th>False alarm events</th></tr></thead><tbody>
            {Object.entries(evaluation.models).map(([name, result]) => <tr key={name}><th>{name.replaceAll("_", " ")}</th><td><NumberValue value={result.test_points.precision} digits={3}/></td><td><NumberValue value={result.test_points.recall} digits={3}/></td><td className="mono"><NumberValue value={result.test_points.f1} digits={3}/></td><td><NumberValue value={result.test_points.false_positive_rate} digits={4}/></td><td><NumberValue value={result.test_points.roc_auc} digits={3}/></td><td><NumberValue value={result.test_points.pr_auc_average_precision} digits={3}/></td><td><NumberValue value={result.test_events.false_alarm_events}/></td></tr>)}
          </tbody></table></div>
        </Card>
        <div className="two-column">
          <Card><SectionTitle title="Confusion counts" detail="Point-level · static validation threshold" />{Object.entries(evaluation.models).map(([name, result]) => <div className="confusion-row" key={name}><strong>{name.replaceAll("_", " ")}</strong><span>TN <NumberValue value={result.test_points.confusion_matrix.tn}/></span><span>FP <NumberValue value={result.test_points.confusion_matrix.fp}/></span><span>FN <NumberValue value={result.test_points.confusion_matrix.fn}/></span><span>TP <NumberValue value={result.test_points.confusion_matrix.tp}/></span></div>)}</Card>
          <Card><SectionTitle title="Inference runtime" detail="Single run on report host" />{Object.entries(evaluation.models).map(([name, result]) => <div className="runtime-row" key={name}><span>{name.replaceAll("_", " ")}</span><strong className="mono"><NumberValue value={result.runtime.test_inference_seconds} digits={3}/> s</strong><small><NumberValue value={result.runtime.test_points_per_second} digits={0}/> points/s</small></div>)}</Card>
        </div>
        <Card className="method-note"><span className="eyebrow">Label and threshold protocol</span><p>{evaluation.protocol.label_semantics}</p><p>{evaluation.protocol.threshold_selection}</p></Card>
      </> : <Card><EmptyState title="No verified evaluation report" detail="Run python scripts/evaluate_models.py for this channel and mount the generated artifacts directory into the API container"/></Card>}
    </>;

    if (screen === "simulation") return <>
      <Card className="replay-banner"><div className="replay-symbol"><Icon name="play"/></div><div><span className="eyebrow">Historical benchmark replay</span><h2>{simulation?.status || "Ready"}</h2><p>This replays stored Telemanom samples. It is not connected to a NASA spacecraft.</p></div><span className={`connection-state ${replayConnected ? "connected" : ""}`}><i/> {replayConnected ? "Stream connected" : "Stream idle"}</span></Card>
      <Card className="plot-panel"><SectionTitle title={`${selectedChannel} replay stream`} detail={`${replayPoints.length.toLocaleString()} recent samples · timestep ${replayPoints.at(-1)?.timestep.toLocaleString() || "—"}`} />
        <TelemetryChart points={replayPoints.map((point) => ({ timestep: point.timestep, value: point.value, anomaly_label: point.anomaly_label, anomaly_score: point.anomaly_score, prediction: point.prediction }))} total={telemetry?.total} label="Historical telemetry replay" />
        <div className="plot-foot"><span>{replayPoints.at(-1)?.anomaly_score != null ? `Latest score ${replayPoints.at(-1)!.anomaly_score!.toFixed(4)}` : "Model scores are shown when a checkpoint is selected"}</span><span>{replayPoints.at(-1)?.prediction === 1 ? "Model flagged current sample" : "No current model flag"}</span></div>
      </Card>
      <Card className="replay-controls"><div className="control-buttons"><button className="primary-button" onClick={() => void startReplay()} disabled={!selectedChannelInfo?.test_available}>Start / resume</button><button className="secondary-button" onClick={() => void controlReplay("pause")} disabled={!simulation || simulation.status !== "running"}>Pause</button><button className="secondary-button" onClick={() => void controlReplay("stop")} disabled={!simulation || ["stopped", "completed"].includes(simulation.status)}>Stop</button></div>
        <label className="speed-control"><span>Playback speed</span><select value={speed} onChange={(event) => void changeSpeed(Number(event.target.value))}>{[0.5, 1, 2, 5, 10].map((value) => <option key={value} value={value}>{value}×</option>)}</select></label><div className="replay-position"><span>Position</span><strong className="mono"><NumberValue value={simulation?.cursor}/>{telemetry ? ` / ${telemetry.total.toLocaleString()}` : ""}</strong></div>
      </Card>
      {message && <div className="inline-message" role="status">{message}</div>}
    </>;

    return <>
      <div className="two-column settings-grid">
        <Card><SectionTitle title="API connection" detail="Browser requests use the configured API base" />
          <InfoRow label="API base" value={API_BASE}/><InfoRow label="Health" value={health?.status || "Unavailable"}/><InfoRow label="Readiness" value={readiness?.status || "Unavailable"}/>
          {Object.entries(readiness?.checks || {}).map(([label, value]) => <InfoRow key={label} label={label} value={value}/>)}
          <button className="secondary-button" onClick={() => void loadSystem()} disabled={refreshing}><Icon name="refresh"/> Refresh connection</button>
        </Card>
        <Card><SectionTitle title="Dataset configuration" detail="Provenance and local availability" />
          <InfoRow label="Dataset" value={dataset?.dataset_id || "Not configured"}/><InfoRow label="Source" value={dataset?.source || "—"}/><InfoRow label="Revision" value={dataset?.revision || "—"}/><InfoRow label="Label rows" value={dataset?.label_rows?.toLocaleString() || "0"}/><InfoRow label="Downloaded channels" value={dataset ? `${dataset.downloaded_channels} / ${dataset.unique_channels}` : "—"}/><InfoRow label="Ambiguous labels" value={dataset?.ambiguous_channels.join(", ") || "None reported"}/>
        </Card>
      </div>
      <Card><SectionTitle title="Display preferences" detail="Saved in this browser" />
        <div className="settings-controls"><SelectControl label="Default model" value={selectedModel} onChange={setSelectedModel} options={[{ value: "", label: "No default model" }, ...models.map((item) => ({ value: item.name, label: `${item.name.replaceAll("_", " ")}${item.available ? "" : " · unavailable"}` }))]}/><SelectControl label="Panel density" value={density} onChange={(value) => setDensity(value as "comfortable" | "compact")} options={[{ value: "comfortable", label: "Comfortable" }, { value: "compact", label: "Compact" }]}/></div>
        <InfoRow label="Color scheme" value="Graphite · amber instrument accent"/><InfoRow label="Telemetry sample window" value="2,000 points per request"/><InfoRow label="Number format" value="Locale-aware · tabular figures"/></Card>
      <Card className="method-note"><span className="eyebrow">Application scope</span><p>Orbital Sentinel is a research interface for anonymized historical benchmark data. It does not diagnose actual spacecraft faults or connect to mission operations systems.</p></Card>
    </>;
  }

  return <main className="app-shell" data-density={density}>
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark"><Icon name="orbit"/></div><div><strong>Orbital Sentinel</strong><span>Telemetry research console</span></div></div>
      <div className="sidebar-context"><span className="status-dot"/><div><span>Dataset</span><strong>{dataset?.dataset_id || "Not connected"}</strong></div></div>
      <nav aria-label="Primary navigation">{navGroups.map((group) => <div className="nav-group" key={group}><span className="nav-heading">{group}</span>
        {navigation.filter((item) => item.group === group).map((item) => <button className={`nav-link ${screen === item.id ? "active" : ""}`} key={item.id} onClick={() => setScreen(item.id)} aria-current={screen === item.id ? "page" : undefined}><span className="nav-icon"><Icon name={item.icon}/></span><span>{item.label}</span>{item.id === "anomalies" && events.length > 0 && <small>{events.length}</small>}</button>)}
      </div>)}</nav>
      <div className="sidebar-bottom">
        <div className="sidebar-status"><span className={`status-dot ${apiAvailable ? "status-ready" : "status-offline"}`}/><span>{apiAvailable ? (readiness?.status === "ready" ? "API ready" : "API connected") : loading ? "Connecting" : "API unavailable"}</span><button title="Refresh data" aria-label="Refresh data" onClick={() => { void loadSystem(); void loadSelection(); }} disabled={refreshing}><Icon name="refresh"/></button></div>
        <div className="historical-note">Historical benchmark data<br/>Not a live spacecraft feed</div>
      </div>
    </aside>
    <section className="workspace">
      <header className="topbar"><div className="breadcrumbs"><span>Orbital Sentinel</span><i>/</i><strong>{copy.eyebrow}</strong></div><div className="topbar-right"><span className="connection-state"><i className={apiAvailable ? "dot-ok" : ""}/>{apiAvailable ? readiness?.status || "API connected" : loading ? "Connecting" : "API offline"}</span><span className="topbar-separator"/><span className="mono topbar-channel">{selectedChannel} <span>·</span> {selectedChannelInfo?.spacecraft || "—"}</span></div></header>
      <div className="content">
        <div className="page-heading"><div><span className="eyebrow">{copy.eyebrow} / {selectedChannel}</span><h1>{copy.title}</h1><p>{copy.description}</p></div>
          <div className="heading-actions"><SelectControl label="Channel" value={selectedChannel} onChange={(value) => { setSelectedChannel(value); setOffset(0); }} options={(channels.filter((item) => item.test_available && item.label_status === "valid").length ? channels.filter((item) => item.test_available && item.label_status === "valid") : [{ channel_id: selectedChannel, spacecraft: "SMAP", label_status: "valid", train_available: false, test_available: false } as Channel]).map((item) => ({ value: item.channel_id, label: item.channel_id }))} disabled={!channels.length}/><button className="icon-button" onClick={() => { void loadSystem(); void loadSelection(); }} title="Refresh view" aria-label="Refresh view" disabled={refreshing}><Icon name="refresh"/></button></div>
        </div>
        {!apiAvailable && !loading && <div className="offline-banner"><span className="status-dot status-offline"/><div><strong>Backend unavailable</strong><span>Start the FastAPI service to load datasets, model outputs, and saved events</span></div><button className="text-button" onClick={() => void loadSystem()}>Retry</button></div>}
        {message && screen !== "simulation" && screen !== "anomalies" && <div className="inline-message" role="status">{message}</div>}
        {screenContent()}
        <footer className="page-footer"><span>Orbital Sentinel · Research application</span><span>NASA SMAP / MSL benchmark · Historical data</span></footer>
      </div>
    </section>
  </main>;
}

function Stat({ label, value, unit, format }: { label: string; value?: number | null; unit: string; format?: "decimal" }) {
  return <Card className="stat-panel"><span className="stat-label">{label}</span><strong className="stat-value mono"><NumberValue value={value} digits={format === "decimal" ? 3 : 0}/></strong><span className="stat-unit">{unit}</span></Card>;
}

function EventTable({ events, expanded = false }: { events: AnomalyEvent[]; expanded?: boolean }) {
  return <div className="table-scroll"><table className="event-table"><thead><tr><th>Event</th><th>Channel</th><th>Model</th><th>Range</th><th>Peak score</th><th>Severity</th>{expanded && <th>Explanation</th>}</tr></thead><tbody>{events.map((event) => <tr key={event.id ?? `${event.run_id}-${event.start_index}`}><td className="mono">{event.id ? `#${event.id}` : event.run_id.slice(0, 8)}</td><td>{event.channel_id}</td><td>{event.model_name.replaceAll("_", " ")}</td><td className="mono">{event.start_index.toLocaleString()}–{event.end_index.toLocaleString()}</td><td className="mono"><NumberValue value={event.peak_score} digits={3}/></td><td><span className={`severity severity-${event.severity.toLowerCase()}`}>{event.severity}</span></td>{expanded && <td className="event-explanation">{event.explanation}</td>}</tr>)}</tbody></table></div>;
}

function InfoRow({ label, value }: { label: string; value: React.ReactNode }) {
  return <div className="info-row"><span>{label}</span><strong>{value}</strong></div>;
}

function ScoreSummary({ telemetry }: { telemetry: Telemetry }) {
  const scores = telemetry.points.map((point) => point.anomaly_score).filter((value): value is number => value != null && Number.isFinite(value));
  const flagged = telemetry.points.filter((point) => point.prediction === 1).length;
  return <><InfoRow label="Scored samples" value={scores.length.toLocaleString()}/><InfoRow label="Flagged in window" value={flagged.toLocaleString()}/><InfoRow label="Maximum score" value={<NumberValue value={scores.length ? Math.max(...scores) : null} digits={4}/>}/><InfoRow label="Model" value={telemetry.points.find((point) => point.anomaly_score != null) ? "Loaded checkpoint" : "No score"}/></>;
}

function LossChart({ train, validation }: { train: number[]; validation: number[] }) {
  const allValues = [...train, ...validation].filter(Number.isFinite);
  if (!allValues.length) return <p className="loss-empty">No finite loss history is recorded</p>;
  const maximum = Math.max(...allValues) || 1;
  const width = 600;
  const height = 96;
  const inset = 8;
  const path = (values: number[]) => values.map((value, index) => {
    const x = inset + index / Math.max(values.length - 1, 1) * (width - inset * 2);
    const y = height - inset - value / maximum * (height - inset * 2);
    return `${index ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(" ");
  return <div className="loss-wrap"><div className="loss-heading"><span>Training history</span><span>Best epoch {validation.length ? validation.indexOf(Math.min(...validation)) + 1 : "—"}</span></div>
    <svg viewBox={`0 0 ${width} ${height}`} preserveAspectRatio="none" className="loss-chart" role="img" aria-label="Recorded training and validation loss by epoch">
      <line x1={inset} x2={width - inset} y1={height - inset} y2={height - inset} className="chart-axis"/>
      {train.length > 1 && <path d={path(train)} className="loss-train"/>}{validation.length > 1 && <path d={path(validation)} className="loss-validation"/>}
    </svg>
    <div className="loss-legend"><span><i className="loss-train-key"/>Training</span><span><i className="loss-validation-key"/>Validation</span></div>
  </div>;
}
