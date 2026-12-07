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

MAX_ITER = 100
STEP_WAIT = 4.0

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

def markers(ui):
    route = ui.info_panel_container.info_panel_route if ui.info_panel_container else None
    return route.route_element_marker if route else []

def click_at(pt):
    pydirectinput.moveTo(*pt); time.sleep(0.1)
    pydirectinput.click(); time.sleep(0.15)

def right_click_at(pt):
    pydirectinput.moveTo(*pt); time.sleep(0.1)
    pydirectinput.rightClick(); time.sleep(0.8)

def pick_entry(entries, wants):
    for want in wants:
        for e in entries:
            if e.text == want or e.text.startswith(want):
                return e
    return None

out = subprocess.check_output(
    ["powershell", "-NoProfile", "-Command",
     "Get-Process exefile | Select-Object -First 1 Id,MainWindowHandle | ConvertTo-Json -Compress"],
    text=True)
info = json.loads(out)
pid = int(info["Id"]); hwnd = int(info["MainWindowHandle"])
print(f"PID={pid} HWND={hwnd}")
ctypes.windll.user32.SetForegroundWindow(hwnd)
time.sleep(0.3)

for it in range(MAX_ITER):
    ui = snapshot(pid)
    if ui is None:
        print(f"[{it}] snapshot None"); time.sleep(1); continue

    ship = ui.ship_ui is not None
    docked = ui.station_window is not None
    mk = markers(ui)
    maneuver = ui.ship_ui.indication.maneuver_type if (ui.ship_ui and ui.ship_ui.indication) else None
    print(f"[{it}] docked={docked} ship={ship} markers={len(mk)} maneuver={maneuver}")

    # 1) в доке — undock
    if docked:
        b = ui.station_window.undock_button
        if b:
            print("  -> undock")
            click_at(center(b.total_display_region))
            time.sleep(STEP_WAIT); continue
        else:
            print("  -> в доке, но Undock нет (конец?)"); break

    # 2) в космосе, маршрут не пуст — шаг
    if ship and mk:
        first = mk[0]
        pt = center(first.ui_node.total_display_region)
        print(f"  -> right-click marker {pt}")
        right_click_at(pt)
        ui2 = snapshot(pid)
        menus = ui2.context_menus or [] if ui2 else []
        if not menus:
            print("  -> меню не появилось, ретрай"); time.sleep(1); continue
        entries = menus[0].entries
        texts = [e.text for e in entries]
        print(f"  menu: {texts}")
        e = pick_entry(entries, ["Dock", "Jump Through Stargate", "Warp to Within"])
        if not e:
            print("  -> нужного пункта нет, ESC")
            pydirectinput.press("esc"); time.sleep(0.5); continue
        print(f"  -> click {e.text!r}")
        click_at(center(e.ui_node.total_display_region))
        time.sleep(STEP_WAIT); continue

    # 3) в космосе, маршрута нет — ждём/завершаем
    if ship and not mk:
        print("  -> маршрут пуст, ждём"); time.sleep(2); continue

print("done")