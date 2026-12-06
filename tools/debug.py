"""Debug: что реально в UI-дереве."""
import sys
import json
from collections import Counter
from pathlib import Path

# --- добавить корень проекта в sys.path ---
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.parser import (
    parse_from_json_dict,
    list_descendants_with_display_region,
    get_display_text,
    get_name_from_dict_entries,
)

path = sys.argv[1] if len(sys.argv) > 1 else "samples/docked.json"
raw = json.load(open(path, encoding="utf-8"))
tree = parse_from_json_dict(raw)
all_nodes = [tree] + list_descendants_with_display_region(tree)

print(f"=== File: {path} ===")
print(f"Total nodes: {len(all_nodes)}")

print("\n=== Top 25 pythonObjectTypeName ===")
c = Counter(n.ui_node.python_object_type_name for n in all_nodes)
for name, cnt in c.most_common(25):
    print(f"{cnt:6d}  {name}")

print("\n=== ShipUI / Capacitor / Gauge ===")
found = False
for n in all_nodes:
    tn = n.ui_node.python_object_type_name
    nm = get_name_from_dict_entries(n.ui_node) or ""
    if "ShipUI" in tn or "Capacitor" in tn or "Gauge" in tn or "gauge" in nm.lower():
        found = True
        txt = get_display_text(n.ui_node) or ""
        print(f"  {tn!r:40s} name={nm!r:30s} text={txt[:50]!r}")
if not found:
    print("  (ничего не найдено)")

print("\n=== LobbyWnd: кнопки ===")
for n in all_nodes:
    if n.ui_node.python_object_type_name == "LobbyWnd":
        print(f"  LobbyWnd region={n.total_display_region}")
        for d in list_descendants_with_display_region(n):
            tn = d.ui_node.python_object_type_name
            txt = get_display_text(d.ui_node) or ""
            nm = get_name_from_dict_entries(d.ui_node) or ""
            if "Button" in tn or "undock" in txt.lower() or "undock" in nm.lower():
                print(f"    {tn!r:35s} name={nm!r:25s} text={txt[:80]!r}")
        break

print("\n=== Все тексты с 'undock' ===")
for n in all_nodes:
    txt = get_display_text(n.ui_node)
    if txt and "undock" in txt.lower():
        print(f"  {n.ui_node.python_object_type_name!r} name={get_name_from_dict_entries(n.ui_node)!r} text={txt!r}")

print("\n=== InfoPanelLocationInfo ===")
for n in all_nodes:
    if n.ui_node.python_object_type_name == "InfoPanelLocationInfo":
        for d in [n] + list_descendants_with_display_region(n):
            txt = get_display_text(d.ui_node)
            nm = get_name_from_dict_entries(d.ui_node) or ""
            if txt and ("solar" in txt.lower() or "mettle" in txt.lower() or "labelsystem" in nm.lower()):
                print(f"  {d.ui_node.python_object_type_name!r:30s} name={nm!r:25s} text={txt[:150]!r}")
        break