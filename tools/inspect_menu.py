"""Найти контекстное меню в сэмпле и вывести его структуру."""
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.parser import (
    parse_from_json_dict,
    list_descendants_with_display_region,
    get_display_text,
    get_name_from_dict_entries,
)

path = sys.argv[1]
raw = json.load(open(path, encoding="utf-8"))
tree = parse_from_json_dict(raw)
all_nodes = [tree] + list_descendants_with_display_region(tree)

print(f"=== {path} ===")

# Ищем контейнеры меню
print("\n=== Возможные контейнеры меню ===")
for n in all_nodes:
    tn = n.ui_node.python_object_type_name
    nm = get_name_from_dict_entries(n.ui_node) or ""
    if "menu" in tn.lower() or "menu" in nm.lower():
        print(f"  {tn!r:35s} name={nm!r:30s} region={n.total_display_region}")

# Ищем все MenuEntryView и их тексты
print("\n=== MenuEntryView ===")
for n in all_nodes:
    if n.ui_node.python_object_type_name == "MenuEntryView":
        print(f"  region={n.total_display_region}")
        for d in [n] + list_descendants_with_display_region(n):
            txt = get_display_text(d.ui_node)
            if txt:
                print(f"    {d.ui_node.python_object_type_name!r:25s} text={txt!r}")

# Все тексты в дереве с "warp"/"dock"/"within"/"jump"/"approach"/"orbit"
print("\n=== Тексты с warp/dock/within/jump/approach/orbit ===")
keywords = ["warp", "dock", "within", "jump", "approach", "orbit"]
for n in all_nodes:
    txt = get_display_text(n.ui_node)
    if txt and any(k in txt.lower() for k in keywords):
        print(f"  {n.ui_node.python_object_type_name!r:25s} name={get_name_from_dict_entries(n.ui_node)!r} text={txt!r}")