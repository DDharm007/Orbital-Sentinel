FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt ./backend-requirements.txt
COPY ml/requirements.txt ./ml-requirements.txt
RUN pip install --no-cache-dir -r backend-requirements.txt -r ml-requirements.txt
COPY backend ./backend
COPY ml ./ml
COPY configs ./configs
CMD ["sh", "-c", "alembic -c backend/alembic.ini upgrade head && uvicorn backend.app.main:app --host 0.0.0.0 --port 8000"]
