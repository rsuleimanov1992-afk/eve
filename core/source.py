"""core/source.py — источник GameState.

Два источника:
  - SanderlingSource — live: DLL Sanderling → JSON → ParsedUserInterface.
  - MockSource — оффлайн: JSON-файл → ParsedUserInterface.

Оба возвращают один тип — ParsedUserInterface. Пакеты не знают, откуда данные.
Это единственная точка соприкосновения с DLL (`read-memory-64-bit.dll`).
"""
from __future__ import annotations

import json
import os
import sys
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, Optional

from .parser import parse_from_json_dict, parse_user_interface_from_ui_tree
from .state import ParsedUserInterface


# ============================================================
# Базовый интерфейс
# ============================================================

class MemorySource(ABC):
    """Абстракция источника GameState."""

    @abstractmethod
    def snapshot(self) -> ParsedUserInterface:
        """Прочитать текущее состояние игры. Может бросить RuntimeError
        (например, при session change или смене PID)."""
        ...

    def close(self) -> None:
        """Освободить ресурсы (по умолчанию — ничего)."""
        pass


# ============================================================
# SanderlingSource — live
# ============================================================

class SanderlingSource(MemorySource):
    """Читает память EVE через read-memory-64-bit.dll.

    Инициализация ~20 с (поиск UIRoot). Каждый snapshot — ~15–40 мс
    в зависимости от depth.
    """

    def __init__(
        self,
        pid: int,
        dll_path: Optional[str] = None,
        depth: int = 15,
    ):
        if os.environ.get("PYTHONNET_RUNTIME") != "coreclr":
            raise RuntimeError(
                "PYTHONNET_RUNTIME должен быть 'coreclr'.\n"
                "В PowerShell: $env:PYTHONNET_RUNTIME = \"coreclr\""
            )

        self._pid = pid
        self._depth = depth
        self._dll_path = Path(dll_path) if dll_path else self._default_dll_path()

        if not self._dll_path.exists():
            raise RuntimeError(f"DLL не найдена: {self._dll_path}")

        self._r = self._load_dll()
        self._reader = self._r.MemoryReaderFromLiveProcess(pid)
        self._root_addr = self._find_root_addr()

    @staticmethod
    def _default_dll_path() -> Path:
        # core/source.py → core/ → eve/ → lib/
        return Path(__file__).resolve().parent.parent / "lib"

    def _load_dll(self):
        lib_dir = str(self._dll_path)
        if lib_dir not in sys.path:
            sys.path.insert(0, lib_dir)
        import clr  # noqa: F401 — включает .NET-интеграцию
        clr.AddReference(str(self._dll_path / "read-memory-64-bit.dll"))
        import read_memory_64_bit as r
        return r

    def _find_root_addr(self) -> int:
        """Перебрать кандидатов UIRoot, вернуть тот, где в дереве есть l_main или ShipUI."""
        try:
            cands = self._r.EveOnline64.EnumeratePossibleAddressesForUIRootObjectsFromProcessId(self._pid)
        except Exception as e:
            raise RuntimeError(
                f"Не удалось получить кандидатов UIRoot (PID {self._pid}). "
                f"EVE запущена? PID верный? Ошибка: {e}"
            ) from e

        for addr in cands:
            try:
                tree = self._r.EveOnline64.ReadUITreeFromAddress(int(addr), self._reader, 2)
                j = self._r.EveOnline64.SerializeMemoryReadingNodeToJson(tree)
                if "l_main" in j or "ShipUI" in j:
                    return int(addr)
            except Exception:
                continue

        raise RuntimeError(
            f"UIRoot не найден для PID {self._pid}. "
            f"Кандидатов: {len(cands)}. Возможно, персонаж не в игре или клиент завис."
        )

    def snapshot(self) -> ParsedUserInterface:
        """Один тик чтения. Бросает RuntimeError при ошибке (session change, релог)."""
        try:
            tree = self._r.EveOnline64.ReadUITreeFromAddress(
                self._root_addr, self._reader, self._depth,
            )
            raw_json = self._r.EveOnline64.SerializeMemoryReadingNodeToJson(tree)
            raw_dict = json.loads(raw_json)
        except Exception as e:
            raise RuntimeError(f"Ошибка чтения памяти (PID {self._pid}): {e}") from e

        return parse_user_interface_from_ui_tree(parse_from_json_dict(raw_dict))

    def close(self) -> None:
        self._reader = None


# ============================================================
# MockSource — оффлайн
# ============================================================

class MockSource(MemorySource):
    """Отдаёт один и тот же GameState из записанного JSON. Для тестов и dry-run."""

    def __init__(self, raw_dict: Dict[str, Any]):
        self._raw = raw_dict
        self._cached: Optional[ParsedUserInterface] = None

    @classmethod
    def from_file(cls, path: str) -> "MockSource":
        with open(path, "r", encoding="utf-8") as f:
            return cls(json.load(f))

    def snapshot(self) -> ParsedUserInterface:
        # Парсим один раз — сэмпл не меняется. Кэш ускоряет тесты.
        if self._cached is None:
            self._cached = parse_user_interface_from_ui_tree(parse_from_json_dict(self._raw))
        return self._cached