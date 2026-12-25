"""Garde-fous de la séance en direct : séances par visiteur et par jour.

Les compteurs vivent en mémoire : chaque instance de la fonction a les siens, et un
redémarrage les remet à zéro. Le plafond vaut donc par instance ; un plafond commun
demanderait une règle du pare-feu de l'hébergeur ou un compteur en base.
"""

from __future__ import annotations

import time
from collections import deque
from collections.abc import Callable

HOUR, DAY = 3600, 86400


class LimitError(RuntimeError):
    """La limite est atteinte ; ``retry_after`` est en secondes."""

    def __init__(self, message: str, retry_after: int) -> None:
        super().__init__(message)
        self.retry_after = retry_after


class SessionLimiter:
    """Deux fenêtres glissantes : une heure par visiteur, un jour pour tous."""

    def __init__(
        self, per_hour: int, per_day: int, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self.per_hour, self.per_day, self._clock = per_hour, per_day, clock
        self._by_visitor: dict[str, deque[float]] = {}
        self._all: deque[float] = deque()

    def hit(self, visitor: str) -> None:
        """Compte une séance, ou lève ``LimitError`` sans la compter."""
        now = self._clock()
        for key in [k for k, q in self._by_visitor.items() if q[-1] <= now - HOUR]:
            del self._by_visitor[key]
        while self._all and self._all[0] <= now - DAY:
            self._all.popleft()
        if len(self._all) >= self.per_day:
            raise LimitError(
                "Les séances en direct prévues pour aujourd'hui sont épuisées.",
                int(self._all[0] + DAY - now) + 1 if self._all else DAY,
            )
        recent = self._by_visitor.get(visitor, deque())
        while recent and recent[0] <= now - HOUR:
            recent.popleft()
        if len(recent) >= self.per_hour:
            wait = int(recent[0] + HOUR - now) + 1 if recent else HOUR
            raise LimitError(
                f"Limite atteinte : {self.per_hour} séances en une heure. "
                f"La prochaine sera possible dans {wait // 60 + 1} min.",
                wait,
            )
        recent.append(now)
        self._by_visitor[visitor] = recent
        self._all.append(now)
