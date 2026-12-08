from __future__ import annotations

import asyncio
import math
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from backend.app.core.database import get_db, get_session_factory
from backend.app.models.records import SimulationSessionRecord
from backend.app.schemas.research import SimulationControl, SimulationRequest, SimulationResponse
from backend.app.services.dataset_service import load_registry
from backend.app.services.inference_service import load_bundle
from backend.app.services.simulation_service import simulation_controller

router = APIRouter(prefix="/simulations", tags=["simulation"])


def _response(record: SimulationSessionRecord, state=None):
    return SimulationResponse(session_id=record.id, channel_id=record.channel_id, split=record.split,
        status=state.status if state else record.status, speed=state.speed if state else record.speed,
        cursor=state.cursor if state else record.cursor)


@router.post("", response_model=SimulationResponse, status_code=201)
def create_simulation(request: SimulationRequest, session: Session = Depends(get_db)):
    if request.split not in {"test", "train"}:
        raise HTTPException(status_code=422, detail="split must be train or test")
    try:
        channel = load_registry().load_channel(request.channel_id)
        if request.model_name:
            load_bundle(channel.channel_id, request.model_name)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail="Dataset channel or model checkpoint unavailable") from error
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Channel not found") from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    session_id = str(uuid4())
    record = SimulationSessionRecord(id=session_id, channel_id=channel.channel_id, split=request.split,
                                     status="paused", speed=request.speed, cursor=0, model_name=request.model_name)
    session.add(record)
    session.commit()
    simulation_controller.create(session_id, request.speed, request.model_name)
    return _response(record, simulation_controller.get(session_id))


def _control(session_id: str, *, status: str | None = None, speed: float | None = None, session: Session):
    record = session.get(SimulationSessionRecord, session_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Simulation session not found")
    state = simulation_controller.get(session_id) or simulation_controller.create(session_id, record.speed, record.model_name)
    state = simulation_controller.update(session_id, status=status, speed=speed)
    record.status = state.status
    record.speed = state.speed
    session.commit()
    return _response(record, state)


@router.post("/{session_id}/start", response_model=SimulationResponse)
def start_simulation(session_id: str, session: Session = Depends(get_db)):
    return _control(session_id, status="running", session=session)


@router.post("/{session_id}/pause", response_model=SimulationResponse)
def pause_simulation(session_id: str, session: Session = Depends(get_db)):
    return _control(session_id, status="paused", session=session)


@router.post("/{session_id}/resume", response_model=SimulationResponse)
def resume_simulation(session_id: str, session: Session = Depends(get_db)):
    return _control(session_id, status="running", session=session)


@router.post("/{session_id}/stop", response_model=SimulationResponse)
def stop_simulation(session_id: str, session: Session = Depends(get_db)):
    return _control(session_id, status="stopped", session=session)


@router.post("/{session_id}/speed", response_model=SimulationResponse)
def set_simulation_speed(session_id: str, request: SimulationControl, session: Session = Depends(get_db)):
    if request.speed is None:
        raise HTTPException(status_code=422, detail="speed is required")
    return _control(session_id, speed=float(request.speed), session=session)


@router.get("/{session_id}", response_model=SimulationResponse)
def get_simulation(session_id: str, session: Session = Depends(get_db)):
    record = session.get(SimulationSessionRecord, session_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Simulation session not found")
    state = simulation_controller.get(session_id)
    return _response(record, state)


@router.websocket("/{session_id}/stream")
async def stream_simulation(websocket: WebSocket, session_id: str):
    await websocket.accept()
    factory = get_session_factory()
    with factory() as session:
        record = session.get(SimulationSessionRecord, session_id)
        if record is None:
            await websocket.close(code=4404, reason="Simulation session not found")
            return
        channel_id, split, model_name = record.channel_id, record.split, record.model_name
        try:
            data = load_registry().load_channel(channel_id)
        except Exception:
            await websocket.close(code=4400, reason="Replay channel is unavailable")
            return
        values = data.train[:, 0] if split == "train" else data.test[:, 0]
        labels = None if split == "train" else data.labels
        scores = predictions = None
        runtime = simulation_controller.get(session_id)
        if runtime and runtime.model_name:
            model_name = runtime.model_name
        if model_name:
            bundle = load_bundle(channel_id, model_name)
            scores, predictions = bundle.predict(values)
        cursor = runtime.cursor if runtime else record.cursor
        try:
            while cursor < len(values):
                runtime = simulation_controller.get(session_id)
                if runtime is None or runtime.status == "stopped":
                    break
                if runtime.status == "paused":
                    await asyncio.sleep(.1)
                    continue
                message = {"channel_id": channel_id, "split": split, "historical_replay": True,
                           "timestep": cursor, "value": float(values[cursor]),
                           "anomaly_label": None if labels is None else int(labels[cursor]),
                           "anomaly_score": None if scores is None or not math.isfinite(float(scores[cursor])) else float(scores[cursor]),
                           "prediction": None if predictions is None else int(predictions[cursor])}
                await websocket.send_json(message)
                cursor += 1
                simulation_controller.update(session_id, cursor=cursor)
                if cursor % 100 == 0:
                    record.cursor = cursor
                    session.commit()
                await asyncio.sleep(.2 / runtime.speed)
            record.cursor = cursor
            if cursor >= len(values):
                record.status = "completed"
                simulation_controller.update(session_id, status="completed", cursor=cursor)
                session.commit()
                await websocket.send_json({"status": "completed", "historical_replay": True})
            await websocket.close()
        except WebSocketDisconnect:
            return
