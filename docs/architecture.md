# Architecture

The backend exposes versioned FastAPI routes. Dataset and model services are added behind this API in later development stages. The frontend presents a historical research workspace and must source scientific values from backend responses. The `ready` endpoint currently reports the dataset as not configured; readiness will become dependency-aware when storage and data acquisition are implemented.
