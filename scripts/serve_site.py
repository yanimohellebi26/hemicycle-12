"""Sert le site public en local avec sa séance en direct, comme en ligne.

    uv run python -m scripts.serve_site          # -> http://127.0.0.1:8001

Construit ``dist/hemicycle-12`` puis ajoute ``/api/direct``. La clé vient de ``.env``
(``VERTEX_API_KEY``, ``VERTEX_PROJECT``) ; ``--sans-cle`` montre le repli enregistré.
"""

from __future__ import annotations

import argparse

import uvicorn
from fastapi.staticfiles import StaticFiles
from scripts.build_demo_site import OUT, build
from src.live.app import create_live_app
from src.settings import get_settings


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", type=int, default=8001)
    ap.add_argument("--sans-cle", action="store_true", help="simuler un serveur sans clé")
    args = ap.parse_args()
    settings = get_settings()
    env = {} if args.sans_cle else {
        "VERTEX_API_KEY": settings.vertex_api_key or "",
        "VERTEX_PROJECT": settings.vertex_project or "",
        "VERTEX_LOCATION": settings.vertex_location,
    }
    build()
    app = create_live_app(env)
    app.mount("/", StaticFiles(directory=OUT, html=True))
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
