"""core/actuator.py — исполнение Action'ов.

Два актуатора:
  - MockActuator — записывает действия в лог, ничего не делает. Для тестов без EVE.
  - PyDirectInputActuator — реальные клики/клавиши через pydirectinput. Для live.

Action — данные (core/action.py). Actuator не знает про GameState, только про экран.
"""
from __future__ import annotations

import random
import time
from abc import ABC, abstractmethod
from typing import List

from .action import (
    Action, ClickAt, KeyHold, KeyPress, NoOp, RightClickAt, Sequence,
)


# ============================================================
# Базовый
# ============================================================

class Actuator(ABC):
    @abstractmethod
    def execute(self, actions: List[Action]) -> None:
        """Выполнить список действий по порядку."""
        ...


# ============================================================
# Mock (для тестов, без EVE)
# ============================================================

class MockActuator(Actuator):
    """Ничего не делает, только записывает. Для тестов и dry-run."""

    def __init__(self):
        self.log: List[Action] = []

    def execute(self, actions: List[Action]) -> None:
        self.log.extend(actions)

    def clear(self) -> None:
        self.log.clear()

    def last_n(self, n: int) -> List[Action]:
        return self.log[-n:] if n > 0 else []


# ============================================================
# pydirectinput (live)
# ============================================================

class PyDirectInputActuator(Actuator):
    """Реальные клики/клавиши через pydirectinput.

    Задержки между действиями: 50–150 мс (антидетект + время на отрисовку UI).
    """

    def __init__(
        self,
        delay_min_ms: int = 50,
        delay_max_ms: int = 150,
        fail_silently: bool = False,
    ):
        try:
            import pydirectinput
        except ImportError as e:
            raise RuntimeError(
                "pydirectinput не установлен. Выполни: pip install pydirectinput"
            ) from e
        self._pdi = pydirectinput
        # pydirectinput по умолчанию использует PAUSE=0.1 — отключаем, у нас своя задержка
        self._pdi.PAUSE = 0
        self._delay_min = delay_min_ms / 1000.0
        self._delay_max = delay_max_ms / 1000.0
        self._fail_silently = fail_silently

    def _sleep(self) -> None:
        time.sleep(random.uniform(self._delay_min, self._delay_max))

    def _execute_one(self, action: Action) -> None:
        if isinstance(action, NoOp):
            return

        if isinstance(action, ClickAt):
            self._pdi.moveTo(action.x, action.y)
            self._pdi.click(button="left")
            return

        if isinstance(action, RightClickAt):
            self._pdi.moveTo(action.x, action.y)
            self._pdi.click(button="right")
            return

        if isinstance(action, KeyPress):
            self._pdi.keyDown(action.vk)
            time.sleep(action.hold_ms / 1000.0)
            self._pdi.keyUp(action.vk)
            return

        if isinstance(action, KeyHold):
            # KeyHold — атомарный: down, sleep, up. Используется в Sequence
            # перед ClickAt для Ctrl+клик / Shift+клик.
            self._pdi.keyDown(action.vk)
            time.sleep(action.duration_ms / 1000.0)
            self._pdi.keyUp(action.vk)
            return

        if isinstance(action, Sequence):
            for sub in action.actions:
                self._execute_one(sub)
                self._sleep()
            return

        raise ValueError(f"Неизвестный тип Action: {type(action).__name__}")

    def execute(self, actions: List[Action]) -> None:
        for action in actions:
            try:
                self._execute_one(action)
                self._sleep()
            except Exception as e:
                if self._fail_silently:
                    print(f"[actuator] ошибка {type(action).__name__}: {e}")
                    continue
                raise