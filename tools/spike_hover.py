import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import ctypes
ctypes.windll.shcore.SetProcessDpiAwareness(2)  # per-monitor DPI aware
ctypes.windll.user32.SetProcessDPIAware()

import pydirectinput

TARGET = (1444, 298)
hwnd = 524742

user32 = ctypes.windll.user32

# DPI окна EVE
dpi = ctypes.c_uint(96)
try:
    user32.GetDpiForWindow.argtypes = [ctypes.c_void_p]
    user32.GetDpiForWindow.restype  = ctypes.c_uint
    dpi.value = user32.GetDpiForWindow(hwnd)
    print(f"DPI окна EVE = {dpi.value} (96 = 100%)")
except Exception as e:
    print(f"GetDpiForWindow недоступен: {e}")

print(f"screen: {user32.GetSystemMetrics(0)}x{user32.GetSystemMetrics(1)}")

# фокус EVE
user32.SetForegroundWindow(hwnd)
time.sleep(0.2)

# наведение
pydirectinput.moveTo(*TARGET)
print(f"курсор должен быть в {TARGET} — проверьте глазами, что он на 'Undock'")
time.sleep(5)