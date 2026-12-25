"""API de la séance en direct : une route, un choix fermé, aucun texte libre.

``GET /api/direct`` dit si une clé est configurée ; ``POST /api/direct`` avec
``{"sujet": "L3"}`` renvoie les événements de ``src/live/session.py``, un JSON par ligne.
"""

from __future__ import annotations

import json
import os
from collections.abc import AsyncIterator, Callable, Mapping
from typing import Literal

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict

from src.config_loader import load_agents
from src.live.gemini import GeminiRouter
from src.live.limits import LimitError, SessionLimiter
from src.live.session import play

PATH = "/api/direct"
# Une séance coûte environ 0,05 $ (README) : 20 par jour, c'est environ 1 $ par instance.
PER_HOUR, PER_DAY = 3, 20
UNAVAILABLE = "La séance en direct n'est pas disponible pour le moment."


class LiveRequest(BaseModel):
    """Le visiteur choisit un projet de loi, rien d'autre."""

    model_config = ConfigDict(extra="forbid")

    sujet: Literal["L1", "L2", "L3", "L4", "L5"]


def _visitor(request: Request) -> str:
    # L'hébergeur écrit lui-même cet en-tête ; un visiteur ne peut pas le choisir.
    forwarded = request.headers.get("x-vercel-forwarded-for", "").split(",")[0].strip()
    return forwarded or (request.client.host if request.client else "inconnu")


def create_live_app(
    env: Mapping[str, str] | None = None,
    *,
    limiter: SessionLimiter | None = None,
    client_factory: Callable[[], httpx.AsyncClient] = httpx.AsyncClient,
) -> FastAPI:
    settings = os.environ if env is None else env
    limits = limiter or SessionLimiter(
        per_hour=int(settings.get("LIVE_PER_HOUR") or PER_HOUR),
        per_day=int(settings.get("LIVE_PER_DAY") or PER_DAY),
    )
    agents = load_agents()
    app = FastAPI(
        title="Hémicycle 12, séance en direct", docs_url=None, redoc_url=None, openapi_url=None
    )

    def configured() -> bool:
        return all(settings.get(n, "").strip() for n in ("VERTEX_API_KEY", "VERTEX_PROJECT"))

    @app.get(PATH)
    async def status() -> dict:
        return {"disponible": configured()}

    @app.post(PATH)
    async def live(body: LiveRequest, request: Request):
        if not configured():
            return JSONResponse({"message": UNAVAILABLE}, status_code=503)
        try:
            limits.hit(_visitor(request))
        except LimitError as exc:
            return JSONResponse(
                {"message": str(exc)},
                status_code=429,
                headers={"Retry-After": str(exc.retry_after)},
            )

        async def lines() -> AsyncIterator[str]:
            async with client_factory() as client:
                router = GeminiRouter.from_env(settings, client)
                if router is None:
                    return
                async for event in play(router, agents, body.sujet, router.model):
                    yield json.dumps(event, ensure_ascii=False) + "\n"

        return StreamingResponse(
            lines(),
            media_type="application/x-ndjson",
            headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
        )

    return app
