"""FastAPI app — REST + WebSocket for debates (spec §4.3).

Run it:  uv run uvicorn src.api.app:app --reload
"""

from __future__ import annotations

import contextlib
from pathlib import Path

import structlog
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, PlainTextResponse, Response

from src.analytics.export import debate_to_csv, debate_to_json
from src.api.project import build_project_router
from src.api.schemas import DebateStatus, StartDebateRequest, StartDebateResponse
from src.api.service import DebateService
from src.config_loader import load_topics
from src.models.debate import DebateState
from src.persistence import (
    DebateRepository,
    create_engine,
    ensure_event_loop_policy,
    init_models,
    make_session_factory,
    ping,
)

logger = structlog.get_logger(__name__)

_FRONTEND = Path(__file__).resolve().parents[2] / "frontend" / "index.html"
_PROJECT_PAGE = _FRONTEND.with_name("projet.html")
# Un seul modèle (configuration A) ; douze modèles et documents (configuration C).
_RECORDED_SESSIONS = tuple(
    _FRONTEND.with_name(n) for n in ("seance-demo.json", "seance-heterogene.json")
)


async def _resolve_state(service: DebateService, debate_id: str) -> DebateState:
    """Return a debate's state from memory, falling back to the DB, else 404."""
    record = service.get(debate_id)
    if record is not None and record.state is not None:
        return record.state
    stored = await service.load(debate_id)
    if stored is not None:
        return stored.state
    raise HTTPException(status_code=404, detail="debate not found")


@contextlib.asynccontextmanager
async def _lifespan(app: FastAPI):
    """Connect the database if reachable and wire a repository onto the service.
    The app still boots (in-memory only) when Postgres is down."""
    service: DebateService = app.state.service
    engine = create_engine()
    if await ping(engine):
        await init_models(engine)
        service.attach_repository(DebateRepository(make_session_factory(engine)))
        logger.info("persistence_enabled")
    else:
        await engine.dispose()
        engine = None
        logger.warning("persistence_disabled_db_unreachable")
    app.state.db_engine = engine
    try:
        yield
    finally:
        if app.state.db_engine is not None:
            await app.state.db_engine.dispose()


def create_app(service: DebateService) -> FastAPI:
    app = FastAPI(
        title="Hémicycle 12 — Commission Présidentielle", version="0.1.0", lifespan=_lifespan
    )
    app.state.service = service
    app.state.db_engine = None

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/topics")
    async def topics() -> dict[str, str]:
        return load_topics()

    @app.get("/agents")
    async def agents() -> list[dict]:
        return service.list_agents()

    @app.get("/", include_in_schema=False)
    async def dashboard():
        if not _FRONTEND.exists():
            raise HTTPException(status_code=404, detail="dashboard not built")
        return FileResponse(_FRONTEND)

    @app.get("/projet", include_in_schema=False)
    async def project_dashboard():
        """Tableau de bord du projet : pilotes, population, programmes, médias."""
        if not _PROJECT_PAGE.exists():
            raise HTTPException(status_code=404, detail="dashboard not built")
        return FileResponse(_PROJECT_PAGE)

    @app.get("/seance-demo.json", include_in_schema=False)
    @app.get("/seance-heterogene.json", include_in_schema=False)
    async def recorded_session(request: Request):
        """Séances enregistrées (scripts/record_demo.py), rejouées par `/?relecture`."""
        path = next(p for p in _RECORDED_SESSIONS if p.name == request.url.path.lstrip("/"))
        if not path.exists():
            raise HTTPException(status_code=404, detail="no recorded session")
        return FileResponse(path, media_type="application/json")

    app.include_router(build_project_router())

    @app.post("/debates", response_model=StartDebateResponse)
    async def start_debate(req: StartDebateRequest) -> StartDebateResponse:
        try:
            debate_id = await service.start_debate(
                topic_id=req.topic_id,
                configuration=req.configuration,
                agent_ids=req.agent_ids,
                max_rounds=req.max_rounds,
                convergence_threshold=req.convergence_threshold,
            )
        except (KeyError, ValueError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return StartDebateResponse(debate_id=debate_id, status=DebateStatus.RUNNING)

    @app.get("/debates")
    async def list_debates(limit: int = 50, offset: int = 0) -> list[dict]:
        summaries = await service.history(limit=limit, offset=offset)
        return [s.model_dump(mode="json") for s in summaries]

    @app.get("/debates/{debate_id}")
    async def get_debate(debate_id: str) -> dict:
        record = service.get(debate_id)
        if record is not None:
            return {
                "debate_id": debate_id,
                "status": record.status,
                "error": record.error,
                "state": record.state.model_dump(mode="json") if record.state else None,
            }
        stored = await service.load(debate_id)
        if stored is None:
            raise HTTPException(status_code=404, detail="debate not found")
        return {
            "debate_id": debate_id,
            "status": stored.summary.status,
            "error": stored.error,
            "state": stored.state.model_dump(mode="json"),
        }

    @app.get("/debates/{debate_id}/rounds/{round_num}")
    async def get_round(debate_id: str, round_num: int) -> dict:
        state = await _resolve_state(service, debate_id)
        if not (0 <= round_num < state.current_round):
            raise HTTPException(status_code=404, detail="round not found")
        return state.rounds[round_num].model_dump(mode="json")

    @app.get("/debates/{debate_id}/metrics")
    async def get_metrics(debate_id: str) -> dict:
        metrics = service.metrics(debate_id)
        if metrics is None:
            stored = await service.load(debate_id)
            metrics = stored.metrics if stored else None
        if metrics is None:
            raise HTTPException(status_code=404, detail="no metrics yet")
        return metrics.model_dump(mode="json")

    @app.get("/debates/{debate_id}/export.json", include_in_schema=True)
    async def export_json(debate_id: str) -> Response:
        state = await _resolve_state(service, debate_id)
        return Response(
            content=debate_to_json(state),
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="debate_{debate_id}.json"'},
        )

    @app.get("/debates/{debate_id}/export.csv", response_class=PlainTextResponse)
    async def export_csv(debate_id: str, kind: str = "rounds") -> Response:
        state = await _resolve_state(service, debate_id)
        try:
            body = debate_to_csv(state, kind=kind)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return Response(
            content=body,
            media_type="text/csv",
            headers={
                "Content-Disposition": f'attachment; filename="debate_{debate_id}_{kind}.csv"'
            },
        )

    @app.websocket("/ws/debates/{debate_id}")
    async def live(websocket: WebSocket, debate_id: str) -> None:
        await websocket.accept()
        record = service.get(debate_id)
        if record is None:
            await websocket.send_json({"type": "error", "error": "debate not found"})
            await websocket.close()
            return

        # Subscribe first, so that no round is lost while the current state is sent.
        queue = service.subscribe(debate_id)
        state, status, error = record.state, record.status, record.error
        try:
            if state is not None:
                await websocket.send_json({"type": "state", "state": state.model_dump(mode="json")})
            if status is DebateStatus.FAILED:
                await websocket.send_json({"type": "error", "debate_id": debate_id, "error": error})
            elif status is not DebateStatus.RUNNING:
                await websocket.send_json(
                    {"type": "complete", "debate_id": debate_id, "status": status}
                )
            while status is DebateStatus.RUNNING:
                message = await queue.get()
                await websocket.send_json(message)
                if message.get("type") in ("complete", "error"):
                    break
            await websocket.close()
        except WebSocketDisconnect:
            pass
        finally:
            service.unsubscribe(debate_id, queue)

    return app


def _default_service() -> DebateService:
    from src.config_loader import load_agents
    from src.router import LiteLLMRouter

    return DebateService(LiteLLMRouter(), list(load_agents()))


# psycopg3 async needs a SelectorEventLoop on Windows — set the policy before
# uvicorn creates its loop.
ensure_event_loop_policy()

# Module-level app for `uvicorn src.api.app:app`.
app = create_app(_default_service())
