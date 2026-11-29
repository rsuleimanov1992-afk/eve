import clr, time, json
clr.AddReference(r'D:\develop\eve\lib\read-memory-64-bit.dll')
import read_memory_64_bit as r

PID = 5024
t0 = time.time()
mem = r.MemoryReaderFromLiveProcess(PID)
addrs = list(r.EveOnline64.EnumeratePossibleAddressesForUIRootObjectsFromProcessId(PID))
root_addr = None
for a in addrs:
    node = r.EveOnline64.ReadUITreeFromAddress(a, mem, 0)
    if node is None: continue
    js = r.EveOnline64.SerializeMemoryReadingNodeToJson(node)
    if js and '"UIRoot"' in js:
        root_addr = a; break
print(f"init {time.time()-t0:.1f}s, root={root_addr}")

js = r.EveOnline64.SerializeMemoryReadingNodeToJson(
    r.EveOnline64.ReadUITreeFromAddress(root_addr, mem, 2))
data = json.loads(js)

def names(node, depth=0, maxd=3):
    n = (node.get('dictEntriesOfInterest') or {}).get('_name')
    t = node.get('pythonObjectTypeName')
    yield '  '*depth + f"{t}:{n}"
    if depth < maxd:
        for ch in (node.get('children') or []):
            yield from names(ch, depth+1, maxd)

for line in names(data):
    print(line)