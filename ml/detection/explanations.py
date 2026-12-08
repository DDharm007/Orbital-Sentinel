def explain_event(*, model_name: str, peak_score: float, threshold: float, start: int, end: int) -> str:
    return (f"{model_name} produced an anomaly score above its validation-calibrated threshold "
            f"for test timesteps {start}–{end} (peak {peak_score:.6g}, threshold {threshold:.6g}).")
