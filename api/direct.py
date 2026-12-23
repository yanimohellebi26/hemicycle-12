"""Point d'entrée Vercel de la séance en direct (``src/live``)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.live.app import create_live_app

app = create_live_app()
