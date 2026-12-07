import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import ctypes
from ctypes import wintypes
import subprocess, json
from core.parser import parse_from_json_file, parse_user_interface_from_ui_tree

# 1) окно EVE через MainWindowHandle процесса exefile
out = subprocess.check_output(
    ["powershell", "-NoProfile", "-Command",
     "Get-Process exefile | Select-Object -First 1 Id,MainWindowHandle,MainWindowTitle | ConvertTo-Json -Compress"],
    text=True)
info = json.loads(out)
hwnd = int(info["MainWindowHandle"])
print("exefile:", info)

user32 = ctypes.windll.user32
r = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(r))
print(f"HWND={hwnd} rect=({r.left},{r.top},{r.right},{r.bottom}) size={r.right-r.left}x{r.bottom-r.top}")

# 2) кнопка Undock
root = parse_from_json_file("samples/docked.json")
ui = parse_user_interface_from_ui_tree(root)
b = ui.station_window.undock_button if ui.station_window else None
print("undock_button:", b)
if b and b.region:
    reg = b.region
    print(f"button region: x={reg.x} y={reg.y} w={reg.width} h={reg.height} "
          f"center=({reg.x + reg.width//2},{reg.y + reg.height//2})")