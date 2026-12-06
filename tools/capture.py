"""Снять текущее дерево EVE в JSON.

Использование:
    python tools\\capture.py <pid> <out.json>
"""
import sys
from pathlib import Path

# --- 1. Загрузить Sanderling DLL через pythonnet ---
_LIB = Path(r"D:\develop\eve\lib")
if not _LIB.exists():
    print(f"Нет папки {_LIB}"); sys.exit(1)
sys.path.insert(0, str(_LIB))

import clr
try:
    clr.AddReference(str(_LIB / "read-memory-64-bit.dll"))
except Exception as e:
    print(f"Не удалось загрузить DLL: {e}"); sys.exit(1)

import read_memory_64_bit as r

# --- 2. Аргументы ---
pid = int(sys.argv[1]) if len(sys.argv) > 1 else 5024
out = sys.argv[2] if len(sys.argv) > 2 else "samples/capture.json"

import time
t0 = time.time()

reader = r.MemoryReaderFromLiveProcess(pid)

# --- 3. Найти UIRoot ---
cands = r.EveOnline64.EnumeratePossibleAddressesForUIRootObjectsFromProcessId(pid)
root_addr = None
for addr in cands:
    tree = r.EveOnline64.ReadUITreeFromAddress(int(addr), reader, 2)
    j = r.EveOnline64.SerializeMemoryReadingNodeToJson(tree)
    if "l_main" in j or "ShipUI" in j:
        root_addr = int(addr)
        break

if root_addr is None:
    print(f"Не нашёл root_addr. Кандидатов: {len(cands)}")
    sys.exit(1)

# --- 4. Полный дамп ---
tree = r.EveOnline64.ReadUITreeFromAddress(root_addr, reader, 999)
raw = r.EveOnline64.SerializeMemoryReadingNodeToJson(tree)

with open(out, "w", encoding="utf-8") as f:
    f.write(raw)

print(f"OK -> {out}  ({len(raw)//1024} KB, {time.time()-t0:.1f}s, root={root_addr})")