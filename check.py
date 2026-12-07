"""Проверить, что парсер работает на сэмпле.

Использование:
    python check.py <path.json>
"""
import json
import sys
from core.parser import parse_from_json_dict, parse_user_interface_from_ui_tree

path = sys.argv[1] if len(sys.argv) > 1 else r"D:\develop\eve\ui_tree_full.json"

with open(path, "r", encoding="utf-8") as f:
    raw = json.load(f)

ui = parse_user_interface_from_ui_tree(parse_from_json_dict(raw))

print(f"file: {path}")
print("ship_ui:", ui.ship_ui is not None)
if ui.ship_ui:
    hp = ui.ship_ui.hitpoints_percent
    print("  hp:", hp.shield, hp.armor, hp.structure)
    print("  cap:", ui.ship_ui.capacitor.level_from_pmarks_percent)
    print("  modules:", len(ui.ship_ui.module_buttons))
    if ui.ship_ui.indication:
        print("  maneuver:", ui.ship_ui.indication.maneuver_type)

print("station:", ui.station_window is not None)
if ui.station_window:
    print("  undock:", ui.station_window.undock_button is not None)
    print("  abort:", ui.station_window.abort_undock_button is not None)

print("overviews:", len(ui.overview_windows))
for ow in ui.overview_windows:
    print("  entries:", len(ow.entries))

if ui.info_panel_container and ui.info_panel_container.info_panel_location_info:
    li = ui.info_panel_container.info_panel_location_info
    print("system:", li.current_solar_system_name, "sec:", li.security_status_percent)

if ui.info_panel_container and ui.info_panel_container.info_panel_route:
    rpm = ui.info_panel_container.info_panel_route.route_element_marker
    print("route markers:", len(rpm))
else:
    print("route markers: None (info_panel_route is None)")

print("context_menus:", len(ui.context_menus))
for m in ui.context_menus:
    print("  menu at", m.ui_node.total_display_region)
    for e in m.entries:
        print("    entry:", e.text)