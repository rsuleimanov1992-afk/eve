"""core/runtime.py — цикл: snapshot → pack.tick → execute.

Единственное место, где сходятся source, pack, actuator.
Бот (pack) ничего не знает про источник и актуатор.
"""
from __future__ import annotations

import time
import traceback
from typing import List, Optional

from .action import Action, NoOp
from .actuator import Actuator
from .pack import BehaviorPack
from .source import MemorySource
from .state import ParsedUserInterface


# ============================================================
# Runtime
# ============================================================

class Runtime:
    """Крутит цикл snapshot → tick → execute.

    - Ошибка чтения памяти (session change, релог) → лог + пропуск тика, не падение.
    - Ошибка pack.tick → лог + NoOp, следующий тик.
    - Ошибка actuator.execute → лог, следующий тик.
    - max_consecutive_errors — если подряд N ошибок чтения → RuntimeError (клиент упал).
    """

    def __init__(
        self,
        source: MemorySource,
        pack: BehaviorPack,
        actuator: Actuator,
        tick_ms: int = 200,
        max_consecutive_errors: int = 30,
        verbose: bool = True,
    ):
        self._source = source
        self._pack = pack
        self._actuator = actuator
        self._tick_s = tick_ms / 1000.0
        self._max_errors = max_consecutive_errors
        self._verbose = verbose

        self._last_gs: Optional[ParsedUserInterface] = None
        self._consecutive_errors = 0
        self._total_ticks = 0

    def _log(self, msg: str) -> None:
        if self._verbose:
            print(f"[runtime] {msg}")

    def tick_once(self) -> None:
        """Один тик. Не падает — ошибки логируются."""
        self._total_ticks += 1

        # 1. Snapshot
        try:
            gs = self._source.snapshot()
            self._consecutive_errors = 0
            self._last_gs = gs
        except Exception as e:
            self._consecutive_errors += 1
            self._log(f"snapshot error ({self._consecutive_errors}/{self._max_errors}): {e}")
            if self._consecutive_errors >= self._max_errors:
                raise RuntimeError(
                    f"Источник умер: {self._consecutive_errors} ошибок подряд. Последняя: {e}"
                )
            return

        # 2. Pack tick
        try:
            actions = self._pack.tick(gs)
        except Exception as e:
            self._log(f"pack.tick error: {e}")
            if self._verbose:
                traceback.print_exc()
            return

        if not actions:
            return  # пустой список = ничего не делаем

        # 3. Execute
        try:
            self._actuator.execute(actions)
        except Exception as e:
            self._log(f"actuator error: {e}")
            if self._verbose:
                traceback.print_exc()

        if self._verbose:
            for a in actions:
                self._log(f"  action: {a}")

    def run_forever(self) -> None:
        """Бесконечный цикл. Ctrl+C для остановки."""
        self._log(f"started (tick={self._tick_s*1000:.0f} ms)")
        try:
            while True:
                t0 = time.perf_counter()
                self.tick_once()
                elapsed = time.perf_counter() - t0
                sleep = self._tick_s - elapsed
                if sleep > 0:
                    time.sleep(sleep)
        except KeyboardInterrupt:
            self._log("stopped by user")
        finally:
            self._source.close()

    def run_n(self, n: int) -> None:
        """N тиков — для тестов / dry-run. Не бесконечно."""
        for _ in range(n):
            self.tick_once()

    @property
    def last_gs(self) -> Optional[ParsedUserInterface]:
        return self._last_gs

    @property
    def total_ticks(self) -> int:
        return self._total_ticks