import clr, time
clr.AddReference(r'D:\develop\eve\lib\read-memory-64-bit.dll')
import read_memory_64_bit as r

PID = 5024
t0 = time.time()

mem = r.MemoryReaderFromLiveProcess(PID)
addrs = list(r.EveOnline64.EnumeratePossibleAddressesForUIRootObjectsFromProcessId(PID))
print("candidates:", len(addrs), f"({time.time()-t0:.1f}s)")

best = None
for i, a in enumerate(addrs):
    node = r.EveOnline64.ReadUITreeFromAddress(a, mem, 0)   # лёгкая проверка корня
    if node is None:
        continue
    js = r.EveOnline64.SerializeMemoryReadingNodeToJson(node)
    if js and '"UIRoot"' in js:
        best = (i, a)
        break

if not best:
    print("UIRoot не найден")
    raise SystemExit(1)

i, a = best
print(f"UIRoot [{i}] addr={a} ({time.time()-t0:.1f}s)")

# глубокое чтение того же корня
node = r.EveOnline64.ReadUITreeFromAddress(a, mem, 999)
js = r.EveOnline64.SerializeMemoryReadingNodeToJson(node)
print("json_len:", len(js), f"({time.time()-t0:.1f}s)")

with open(r'D:\develop\eve\ui_tree_full.json', 'w', encoding='utf-8') as f:
    f.write(js)
print("saved -> D:\\develop\\eve\\ui_tree_full.json", f"({time.time()-t0:.1f}s)")