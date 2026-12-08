"""core/action.py — декларативные действия (данные, не исполнение).

Пакеты возвращают List[Action]. Runtime передаёт список Actuator'у,
который уже кликает/нажимает через pydirectinput.

Здесь только экранные действия: клик по координатам, нажатие клавиши.
Семантика («Dock», «Warp to 0», «Orbit 1 km») — в пакетах через хелперы:
    entry = find_context_menu_entry(gs, "Dock")
    return [ClickAt.at(entry.total_display_region)]
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from .state import DisplayRegion, Location2d


# ============================================================
# Базовый тип
# ============================================================

@dataclass(frozen=True)
class Action:
    """Базовый класс. Наследники — конкретные действия. reason — для логов."""
    reason: str = ""


# ============================================================
# Бездействие
# ============================================================

@dataclass(frozen=True)
class NoOp(Action):
    """Ничего не делать. Полезно для логов: видно, что бот думал."""


# ============================================================
# Клики
# ============================================================

@dataclass(frozen=True)
class ClickAt(Action):
    """Левый клик в точку экрана."""
    x: int = 0
    y: int = 0

    @classmethod
    def at(cls, region: DisplayRegion, reason: str = "") -> "ClickAt":
        return cls(
            x=region.x + region.width // 2,
            y=region.y + region.height // 2,
            reason=reason,
        )

    @classmethod
    def at_point(cls, point: Location2d, reason: str = "") -> "ClickAt":
        return cls(x=point.x, y=point.y, reason=reason)


@dataclass(frozen=True)
class RightClickAt(Action):
    """Правый клик в точку экрана — открыть контекстное меню."""
    x: int = 0
    y: int = 0

    @classmethod
    def at(cls, region: DisplayRegion, reason: str = "") -> "RightClickAt":
        return cls(
            x=region.x + region.width // 2,
            y=region.y + region.height // 2,
            reason=reason,
        )

    @classmethod
    def at_point(cls, point: Location2d, reason: str = "") -> "RightClickAt":
        return cls(x=point.x, y=point.y, reason=reason)


# ============================================================
# Клавиши
# ============================================================

@dataclass(frozen=True)
class KeyPress(Action):
    """Нажатие клавиши. vk — virtual key code Windows (см. VK)."""
    vk: int = 0
    hold_ms: int = 50


@dataclass(frozen=True)
class KeyHold(Action):
    """Удерживать клавишу заданное время. Для Ctrl+клик / Shift+клик —
    использовать вместе с ClickAt через Sequence."""
    vk: int = 0
    duration_ms: int = 100


# ============================================================
# Составное
# ============================================================

@dataclass(frozen=True)
class Sequence(Action):
    """Несколько действий по порядку. Actuator выполняет атомарно,
    с паузами 50–150 мс между шагами (антидетект + время на отрисовку UI)."""
    actions: List[Action] = field(default_factory=list)


# ============================================================
# Virtual key codes (Windows)
# ============================================================

class VK:
    """Windows Virtual-Key Codes. Только то, что нужно сейчас.
    Полный список — https://learn.microsoft.com/en-us/windows/win32/inputdev/virtual-key-codes
    """
    LCONTROL = 0xA2
    RCONTROL = 0xA3
    LSHIFT = 0xA0
    RSHIFT = 0xA1
    LALT = 0xA4
    RALT = 0xA5
    RETURN = 0x0D
    ESCAPE = 0x1B
    SPACE = 0x20

    F1 = 0x70
    F2 = 0x71
    F3 = 0x72
    F4 = 0x73
    F5 = 0x74
    F6 = 0x75
    F7 = 0x76
    F8 = 0x77
    F9 = 0x78
    F10 = 0x79
    F11 = 0x7A
    F12 = 0x7B

    # буквы/цифры — по коду ASCII: ord('A') = 0x41, ord('1') = 0x31


# ============================================================
# Утилиты
# ============================================================

def is_noop(actions: Optional[List[Action]]) -> bool:
    """True, если список пуст или содержит только NoOp."""
    if not actions:
        return True
    return all(isinstance(a, NoOp) for a in actions)