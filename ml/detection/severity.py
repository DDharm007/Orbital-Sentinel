def severity_from_ratio(score: float, threshold: float) -> str:
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    ratio = score / threshold
    if ratio >= 3:
        return "high"
    if ratio >= 1.5:
        return "medium"
    return "low"
