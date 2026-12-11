"""Run the API server with a Postgres-compatible event loop.

uvicorn's CLI creates a ProactorEventLoop on Windows, but psycopg3's async
driver requires a SelectorEventLoop. We set the selector policy first, then run
uvicorn's server coroutine inside ``asyncio.run`` so it inherits that loop —
bypassing uvicorn's own loop factory. On Linux/macOS this is just a plain run.

    uv run python scripts/serve.py            # -> http://127.0.0.1:8000
    uv run python scripts/serve.py --port 9000

`--modele` makes all twelve commissioners speak through one model (persona and RAG
unchanged, no fallback), as in ``smoke_debate.py``:

    uv run python scripts/serve.py --modele openrouter/qwen/qwen3-235b-a22b-2507 \
        --hebergeur deepinfra

(The bare ``uvicorn src.api.app:app`` command still works, but on Windows it
runs in-memory only — persistence stays disabled because of the Proactor loop.)
"""

from __future__ import annotations

import argparse
import asyncio

import uvicorn
from src.persistence import ensure_event_loop_policy


def single_model_app(model: str, hosts: tuple[str, ...]):
    """The unchanged app, every commissioner served by ``model``."""
    from src.api.app import create_app
    from src.api.service import DebateService
    from src.config_loader import load_agents, with_model
    from src.router import LiteLLMRouter

    agents = [with_model(a, model, hosts) for a in load_agents()]
    return create_app(DebateService(LiteLLMRouter(), agents))


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve the Hémicycle 12 API.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--log-level", default="info")
    parser.add_argument("--modele", help="identifiant LiteLLM joué par les 12 commissaires")
    parser.add_argument(
        "--hebergeur", action="append", default=[],
        help="OpenRouter : hébergeur imposé, sans repli (répétable)",
    )
    args = parser.parse_args()

    ensure_event_loop_policy()
    app = single_model_app(args.modele, tuple(args.hebergeur)) if args.modele else "src.api.app:app"
    config = uvicorn.Config(app, host=args.host, port=args.port, log_level=args.log_level)
    server = uvicorn.Server(config)
    asyncio.run(server.serve())


if __name__ == "__main__":
    main()
