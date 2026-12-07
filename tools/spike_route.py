import sys, time, subprocess, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import ctypes
ctypes.windll.shcore.SetProcessDpiAwareness(2)
ctypes.windll.user32.SetProcessDPIAware()

import clr
clr.AddReference(r"D:\develop\eve\lib\read-memory-64-bit.dll")
import read_memory_64_bit as r

import pydirectinput
from core.parser import parse_from_json_dict, parse_user_interface_from_ui_tree

def snapshot(pid):
    reader = r.MemoryReaderFromLiveProcess(pid)
    cands = r.EveOnline64.EnumeratePossibleAddressesForUIRootObjectsFromProcessId(pid)
    for addr in cands:
        tree = r.EveOnline64.ReadUITreeFromAddress(int(addr), reader, 2)
        js = r.EveOnline64.SerializeMemoryReadingNodeToJson(tree)
        if "l_main" in js or "ShipUI" in js:
            full = r.EveOnline64.ReadUITreeFromAddress(int(addr), reader, 999)
            raw = r.EveOnline64.SerializeMemoryReadingNodeToJson(full)
            return parse_user_interface_from_ui_tree(parse_from_json_dict(json.loads(raw)))
    return None

def center(reg):
    return (reg.x + reg.width // 2, reg.y + reg.height // 2)

out = subprocess.check_output(
    ["powershell", "-NoProfile", "-Command",
     "Get-Process exefile | Select-Object -First 1 Id,MainWindowHandle | ConvertTo-Json -Compress"],
    text=True)
info = json.loads(out)
pid = int(info["Id"]); hwnd = int(info["MainWindowHandle"])
print(f"PID={pid} HWND={hwnd}")

ui = snapshot(pid)
route = ui.info_panel_container.info_panel_route if ui.info_panel_container else None
markers = route.route_element_marker if route else []
print(f"route markers: {len(markers)}")
if not markers:
    print("Нет маршрута — создайте маршрут в игре и перезапустите"); sys.exit(1)

first = markers[0]
print(f"marker[0] region={first.ui_node.total_display_region} center={center(first.ui_node.total_display_region)}")

ctypes.windll.user32.SetForegroundWindow(hwnd)
time.sleep(0.3)
pydirectinput.moveTo(*center(first.ui_node.total_display_region)); time.sleep(0.1)
pydirectinput.rightClick()
print("right-clicked")
time.sleep(0.8)

ui = snapshot(pid)
menus = ui.context_menus or []
print(f"context_menus after right-click: {len(menus)}")
if not menus:
    print("Меню не появилось"); sys.exit(1)

m = menus[0]
print(f"menu region={m.ui_node.total_display_region}")
entries = [(e.text, e.ui_node.total_display_region) for e in m.entries]
for t, reg in entries:
    print(f"  entry {t!r} center={center(reg)}")

target_text = None
target_reg = None
for want in ("Jump Through Stargate", "Warp to Within 0 m", "Dock"):
    for t, reg in entries:
        if t == want:
            target_text, target_reg = t, reg; break
    if target_text: break

if not target_text:
    print("Не нашли ожидаемый пункт — не кликаем"); sys.exit(1)

print(f"clicking entry {target_text!r} at {center(target_reg)}")
pydirectinput.moveTo(*center(target_reg)); time.sleep(0.1)
pydirectinput.click()
print("clicked entry")
time.sleep(1.5)

ui = snapshot(pid)
menus = ui.context_menus or []
print(f"context_menus after click: {len(menus)} (ожидаем 0)")
maneuver = None
if ui.ship_ui and ui.ship_ui.indication:
    maneuver = ui.ship_ui.indication.maneuver_type
print(f"maneuver: {maneuver}")