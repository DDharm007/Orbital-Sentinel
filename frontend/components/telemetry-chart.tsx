import type { TelemetryPoint } from "../lib/types";

type Props = { points: TelemetryPoint[]; total?: number; label?: string };

export function TelemetryChart({ points, total, label = "Telemetry" }: Props) {
  if (!points.length) {
    return <div className="chart-empty"><span className="chart-empty-line" />
      <span>Telemetry will appear when a channel is available</span>
    </div>;
  }
  const width = 900;
  const height = 260;
  const pad = { top: 18, right: 12, bottom: 30, left: 48 };
  const values = points.map((point) => point.value);
  const min = Math.min(...values);
  const max = Math.max(...values);
  const range = max - min || 1;
  const x = (index: number) => pad.left + (index / Math.max(points.length - 1, 1)) * (width - pad.left - pad.right);
  const y = (value: number) => pad.top + ((max - value) / range) * (height - pad.top - pad.bottom);
  const line = points.map((point, index) => `${index ? "L" : "M"}${x(index).toFixed(2)},${y(point.value).toFixed(2)}`).join(" ");
  const labels = points.filter((point) => point.anomaly_label === 1);
  const ticks = [0, Math.floor((max + min) / 2), 1].map((fraction) => min + fraction * range);
  return <div className="chart-wrap" role="img" aria-label={`${label}, ${points.length} samples`}>
    <svg viewBox={`0 0 ${width} ${height}`} preserveAspectRatio="none" className="telemetry-chart">
      {ticks.map((tick, index) => {
        const yy = y(tick);
        return <g key={index}><line x1={pad.left} x2={width - pad.right} y1={yy} y2={yy} className="chart-grid" />
          <text x={pad.left - 10} y={yy + 4} textAnchor="end" className="chart-tick">{tick.toFixed(2)}</text></g>;
      })}
      {labels.map((point) => {
        const pointIndex = points.indexOf(point);
        return <line key={point.timestep} x1={x(pointIndex)} x2={x(pointIndex)} y1={pad.top} y2={height - pad.bottom}
          className="anomaly-band" />;
      })}
      <path d={line} className="telemetry-line" />
      <line x1={pad.left} x2={width - pad.right} y1={height - pad.bottom} y2={height - pad.bottom} className="chart-axis" />
      <text x={pad.left} y={height - 7} className="chart-tick">{points[0].timestep.toLocaleString()}</text>
      <text x={width - pad.right} y={height - 7} textAnchor="end" className="chart-tick">{(total ?? points.at(-1)!.timestep + 1).toLocaleString()} samples</text>
    </svg>
    <div className="chart-legend"><span><i className="legend-value" />Observed telemetry</span>
      {labels.length > 0 && <span><i className="legend-anomaly" />Published anomaly labels</span>}
    </div>
  </div>;
}
