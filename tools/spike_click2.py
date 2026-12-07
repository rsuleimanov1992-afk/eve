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

TARGET = (1444, 298)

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

out = subprocess.check_output(
    ["powershell", "-NoProfile", "-Command",
     "Get-Process exefile | Select-Object -First 1 Id,MainWindowHandle | ConvertTo-Json -Compress"],
    text=True)
info = json.loads(out)
pid = int(info["Id"]); hwnd = int(info["MainWindowHandle"])
print(f"PID={pid} HWND={hwnd}")

ui = snapshot(pid)
print(f"BEFORE: station={bool(ui.station_window)} ship_ui={bool(ui.ship_ui)}")

ctypes.windll.user32.SetForegroundWindow(hwnd)
time.sleep(0.3)
pydirectinput.moveTo(*TARGET); time.sleep(0.1)
pydirectinput.click()
print("clicked")

time.sleep(5)
ui = snapshot(pid)
print(f"AFTER:  station={bool(ui.station_window)} ship_ui={bool(ui.ship_ui)}")