"""core/pack.py — контракт пакета поведения.

Пакет — это объект с методом tick(gs) -> List[Action].
Он НЕ знает про DLL, PID, JSON, pydirectinput. Только GameState → Actions.
"""
from __future__ import annotations

from typing import List, Protocol

from .action import Action
from .state import ParsedUserInterface


class BehaviorPack(Protocol):
    """Любой пакет (autopilot, abyss, ...) реализует этот Protocol."""

    def tick(self, gs: ParsedUserInterface) -> List[Action]:
        """Один тик. Возвращает список действий (может быть [NoOp(...)])."""
        ...