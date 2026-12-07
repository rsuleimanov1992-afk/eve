"""core/parser.py — Python-порт EveOnline.ParseUserInterface (Viir).

Принимает JSON-dict (json.loads от SerializeMemoryReadingNodeToJson),
возвращает ParsedUserInterface из core/state.py.
"""
from __future__ import annotations

import json
import math
from typing import Any, Dict, List, Optional, Tuple, Union

from .state import (
    ColorComponents, ContextMenu, ContextMenuEntry, DisplayRegion, Hitpoints,
    InfoPanelAgentMissions, InfoPanelAgentMissionsEntry,
    InfoPanelContainer, InfoPanelIcons,
    InfoPanelLocationInfo, InfoPanelLocationInfoExpandedContent,
    InfoPanelRoute, InfoPanelRouteRouteElementMarker,
    LayerAbovemain, Location2d,
    Neocom, NeocomClock,
    OverviewWindow, OverviewWindowEntry, OverviewWindowEntryCommonIndications,
    ParsedUserInterface, QuickMessage, ScrollControls,
    SelectedItemWindow,
    ShipUI, ShipUICapacitor, ShipUICapacitorPmark,
    ShipUIHeatGauge, ShipUIHeatGauges, ShipUIIndication,
    ShipUIModuleButton, ShipUIModuleButtonRows,
    StationWindow,
    UITreeNode, UITreeNodeWithDisplayRegion,
)


# ============================================================
# 0. JSON -> UITreeNode
# ============================================================

def _dict_to_ui_tree_node(d: Dict[str, Any]) -> UITreeNode:
    node = UITreeNode(
        python_object_address=d.get("pythonObjectAddress", "") or "",
        python_object_type_name=d.get("pythonObjectTypeName", "") or "",
        dict_entries_of_interest=d.get("dictEntriesOfInterest", {}) or {},
    )
    children = d.get("children")
    if children is not None:
        node.children = [_dict_to_ui_tree_node(c) for c in children if c is not None]
    return node


def parse_from_json_dict(tree_dict: Dict[str, Any]) -> UITreeNodeWithDisplayRegion:
    return parse_ui_tree_with_display_region_from_ui_tree(_dict_to_ui_tree_node(tree_dict))


def parse_from_json_file(path: str) -> UITreeNodeWithDisplayRegion:
    with open(path, "r", encoding="utf-8") as f:
        return parse_from_json_dict(json.load(f))


# ============================================================
# 1. Primitives
# ============================================================

def _to_int(v: Any) -> Optional[int]:
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, float):
        return int(round(v))
    if isinstance(v, str):
        try:
            return int(v)
        except ValueError:
            try:
                return int(round(float(v)))
            except ValueError:
                return None
    if isinstance(v, dict) and "int_low32" in v:
        return _to_int(v["int_low32"])
    return None


def _to_float(v: Any) -> Optional[float]:
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        try:
            return float(v)
        except ValueError:
            return None
    return None


def _to_bool(v: Any) -> Optional[bool]:
    if isinstance(v, bool):
        return v
    if isinstance(v, str):
        return v.strip().lower() == "true"
    return None


def _get_str_prop(node: UITreeNode, key: str) -> Optional[str]:
    v = node.dict_entries_of_interest.get(key)
    if isinstance(v, str) and v:
        return v
    return None


def get_name_from_dict_entries(node: UITreeNode) -> Optional[str]:
    return _get_str_prop(node, "_name")


def get_hint_text_from_dict_entries(node: UITreeNode) -> Optional[str]:
    return _get_str_prop(node, "_hint")


def get_texture_path_from_dict_entries(node: UITreeNode) -> Optional[str]:
    return _get_str_prop(node, "texturePath") or _get_str_prop(node, "_texturePath")


# ============================================================
# 2. Display text
# ============================================================

def _extract_text_from_value(v: Any) -> Optional[str]:
    if v is None:
        return None
    if isinstance(v, str):
        return v or None
    if isinstance(v, dict):
        inner = v.get("dictEntriesOfInterest")
        if isinstance(inner, dict):
            for key in ("_text", "_setText"):
                if key in inner:
                    return _extract_text_from_value(inner[key])
    return None


def get_display_text(node: UITreeNode) -> Optional[str]:
    candidates: List[str] = []
    for key in ("_setText", "_text"):
        if key in node.dict_entries_of_interest:
            t = _extract_text_from_value(node.dict_entries_of_interest[key])
            if t is not None:
                candidates.append(t)
    if not candidates:
        return None
    return max(candidates, key=len)


def get_all_contained_display_texts(node: UITreeNode) -> List[str]:
    return [t for t in
            (get_display_text(n) for n in [node] + list_descendants_in_ui_tree_node(node))
            if t]


def get_all_contained_display_texts_with_region(
    node: UITreeNodeWithDisplayRegion,
) -> List[Tuple[str, UITreeNodeWithDisplayRegion]]:
    result = []
    for n in [node] + list_descendants_with_display_region(node):
        t = get_display_text(n.ui_node)
        if t:
            result.append((t, n))
    return result


# ============================================================
# 3. Colors / rotation / opacity
# ============================================================

def _decode_color(v: Any) -> Optional[ColorComponents]:
    if not isinstance(v, dict):
        return None
    a = _to_int(v.get("aPercent"))
    r = _to_int(v.get("rPercent"))
    g = _to_int(v.get("gPercent"))
    b = _to_int(v.get("bPercent"))
    if None in (a, r, g, b):
        return None
    return ColorComponents(a=a, r=r, g=g, b=b)


def get_color_percent_from_dict_entries(node: UITreeNode) -> Optional[ColorComponents]:
    return _decode_color(node.dict_entries_of_interest.get("_color"))


def get_rotation_float_from_dict_entries(node: UITreeNode) -> Optional[float]:
    return _to_float(node.dict_entries_of_interest.get("_rotation"))


def get_opacity_float_from_dict_entries(node: UITreeNode) -> Optional[float]:
    return _to_float(node.dict_entries_of_interest.get("_opacity"))


# ============================================================
# 4. Region
# ============================================================

def get_display_region_from_dict_entries(node: UITreeNode) -> Optional[DisplayRegion]:
    e = node.dict_entries_of_interest
    x = _to_int(e.get("_displayX"))
    y = _to_int(e.get("_displayY"))
    w = _to_int(e.get("_displayWidth"))
    h = _to_int(e.get("_displayHeight"))
    if None in (x, y, w, h):
        return None
    return DisplayRegion(x=x, y=y, width=w, height=h)


def area_from_display_region(r: DisplayRegion) -> Optional[int]:
    if r.width < 0 or r.height < 0:
        return None
    return r.width * r.height


def center_from_display_region(r: DisplayRegion) -> Location2d:
    return Location2d(x=r.x + r.width // 2, y=r.y + r.height // 2)


# ============================================================
# 5. Tree without regions
# ============================================================

def count_descendants_in_ui_tree_node(node: UITreeNode) -> int:
    if not node.children:
        return 0
    return sum(1 + count_descendants_in_ui_tree_node(c) for c in node.children)


def list_descendants_in_ui_tree_node(node: UITreeNode) -> List[UITreeNode]:
    if not node.children:
        return []
    out: List[UITreeNode] = []
    for c in node.children:
        out.append(c)
        out.extend(list_descendants_in_ui_tree_node(c))
    return out


# ============================================================
# 6. Tree with regions
# ============================================================

_PY_TYPES_OCCLUDING = {
    "SortHeaders", "ContextMenu", "OverviewWindow", "DronesWindow",
    "SelectedItemWnd", "InventoryPrimary", "ChatWindowStack",
}


def node_occludes_following_nodes(node: UITreeNode) -> bool:
    return node.python_object_type_name in _PY_TYPES_OCCLUDING


def _list_unique_regions(items: List[DisplayRegion]) -> List[DisplayRegion]:
    seen = set()
    out = []
    for r in items:
        k = (r.x, r.y, r.width, r.height)
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def subtract_region_from_region(minuend: DisplayRegion, subtrahend: DisplayRegion) -> List[DisplayRegion]:
    mr, mb = minuend.x + minuend.width, minuend.y + minuend.height
    sr, sb = subtrahend.x + subtrahend.width, subtrahend.y + subtrahend.height
    raw = [
        (minuend.x, minuend.y, mr, min(mb, subtrahend.y)),
        (minuend.x, minuend.y, min(mr, subtrahend.x), mb),
        (max(minuend.x, sr), minuend.y, mr, mb),
        (minuend.x, max(minuend.y, sb), mr, mb),
    ]
    rects = []
    for l, t, r, b in raw:
        w, h = r - l, b - t
        if w > 0 and h > 0:
            rects.append(DisplayRegion(x=l, y=t, width=w, height=h))
    return _list_unique_regions(rects)


def subtract_regions_from_region(minuend: DisplayRegion, subtrahend: List[DisplayRegion]) -> List[DisplayRegion]:
    regions = [minuend]
    for sub in subtrahend:
        regions = [r for m in regions for r in subtract_region_from_region(m, sub)]
    return regions


def _largest_visible_region(total: DisplayRegion, occluded: List[DisplayRegion]) -> DisplayRegion:
    parts = subtract_regions_from_region(total, occluded) if occluded else [total]
    if not parts:
        return DisplayRegion(x=-1, y=-1, width=0, height=0)
    parts.sort(key=lambda r: area_from_display_region(r) or -1, reverse=True)
    return parts[0]


def as_ui_tree_node_with_display_region(
    self_region: DisplayRegion,
    total_region: DisplayRegion,
    occluded_regions: List[DisplayRegion],
    node: UITreeNode,
) -> UITreeNodeWithDisplayRegion:
    mapped_children: Optional[List[Any]] = None
    if node.children is not None:
        mapped_children = []
        occluded_so_far: List[DisplayRegion] = []
        for raw_child in node.children:
            child = as_ui_tree_node_with_inherited_offset(
                total_region.x, total_region.y, occluded_so_far + occluded_regions, raw_child,
            )
            mapped_children.append(child)
            if isinstance(child, UITreeNodeWithDisplayRegion):
                occluding = [d.total_display_region
                             for d in list_descendants_with_display_region(child)
                             if node_occludes_following_nodes(d.ui_node)]
                occluded_so_far = occluding + occluded_so_far

    return UITreeNodeWithDisplayRegion(
        ui_node=node,
        self_display_region=self_region,
        total_display_region=total_region,
        total_display_region_visible=_largest_visible_region(total_region, occluded_regions),
        children=mapped_children,
    )


def as_ui_tree_node_with_inherited_offset(
    inherited_x: int, inherited_y: int,
    occluded_regions: List[DisplayRegion],
    raw_node: UITreeNode,
) -> Union[UITreeNodeWithDisplayRegion, UITreeNode]:
    self_region = get_display_region_from_dict_entries(raw_node)
    if self_region is None:
        return raw_node
    total = DisplayRegion(
        x=inherited_x + self_region.x,
        y=inherited_y + self_region.y,
        width=self_region.width,
        height=self_region.height,
    )
    return as_ui_tree_node_with_display_region(self_region, total, occluded_regions, raw_node)


def parse_ui_tree_with_display_region_from_ui_tree(tree: UITreeNode) -> UITreeNodeWithDisplayRegion:
    self_region = get_display_region_from_dict_entries(tree) or DisplayRegion(0, 0, 0, 0)
    return as_ui_tree_node_with_display_region(self_region, self_region, [], tree)


def list_children_with_display_region(node: UITreeNodeWithDisplayRegion) -> List[UITreeNodeWithDisplayRegion]:
    if not node.children:
        return []
    return [c for c in node.children if isinstance(c, UITreeNodeWithDisplayRegion)]


def list_descendants_with_display_region(node: UITreeNodeWithDisplayRegion) -> List[UITreeNodeWithDisplayRegion]:
    out = []
    for c in list_children_with_display_region(node):
        out.append(c)
        out.extend(list_descendants_with_display_region(c))
    return out


# ============================================================
# 7. Numbers / distance
# ============================================================

_SEPARATORS = [",", ".", "’", "'", " ", "\u00a0", "\u202f"]


def parse_number_truncating_after_optional_decimal_separator(text: str) -> Union[int, str]:
    groups = [text.strip()]
    for sep in _SEPARATORS:
        groups = [p for g in groups for p in g.split(sep)]

    last_is_fraction = len(groups) >= 2 and len(groups[-1]) < 3
    integer_parts = groups[:-1] if last_is_fraction else groups
    integer_text = "".join(integer_parts)
    try:
        return int(integer_text)
    except ValueError:
        return f"Failed to parse to integer: {integer_text}"


def parse_distance_unit_in_meters(unit: str) -> Optional[int]:
    u = unit.strip()
    return {"m": 1, "km": 1000}.get(u)


def parse_overview_entry_distance_in_meters_from_text(text: str) -> Union[int, str]:
    parts = text.strip().split(" ")
    if len(parts) < 2:
        return "Expecting at least one whitespace character separating number and unit."
    unit_text = parts[-1]
    number_text = " ".join(parts[:-1]).strip()
    unit = parse_distance_unit_in_meters(unit_text)
    if unit is None:
        return f"Failed to parse distance unit text of '{unit_text}'"
    num = parse_number_truncating_after_optional_decimal_separator(number_text)
    if isinstance(num, str):
        return f"Failed to parse number: {num}"
    return num * unit


# ============================================================
# 8. ShipUI
# ============================================================

def parse_ship_ui_capacitor_from_ui_node(node: UITreeNodeWithDisplayRegion) -> ShipUICapacitor:
    pmarks = [
        ShipUICapacitorPmark(
            ui_node=n,
            color_percent=get_color_percent_from_dict_entries(n.ui_node),
        )
        for n in list_descendants_with_display_region(node)
        if get_name_from_dict_entries(n.ui_node) == "pmark"
    ]
    fills = [p.color_percent.a < 20 if p.color_percent else None for p in pmarks]
    level: Optional[int] = None
    if fills and all(f is not None for f in fills):
        level = sum(1 for f in fills if f) * 100 // len(fills)
    return ShipUICapacitor(ui_node=node, pmarks=pmarks, level_from_pmarks_percent=level)


def parse_ship_ui_module_button(
    slot: UITreeNodeWithDisplayRegion, button: UITreeNodeWithDisplayRegion,
) -> ShipUIModuleButton:
    def _ramp(name: str) -> Optional[float]:
        for n in list_descendants_with_display_region(slot):
            if get_name_from_dict_entries(n.ui_node) == name:
                r = get_rotation_float_from_dict_entries(n.ui_node)
                if r is not None:
                    return r
        return None

    left, right = _ramp("leftRamp"), _ramp("rightRamp")
    milli: Optional[int] = None
    if left is not None and right is not None:
        in_range = (0 <= left <= math.pi * 2.01) and (0 <= right <= math.pi * 2.01)
        if in_range:
            milli = max(0, min(1000, int(round(1000 - (left + right) * 500 / math.pi))))

    def _has_sprite(named: str) -> bool:
        return any(
            n.ui_node.python_object_type_name == "Sprite"
            and get_name_from_dict_entries(n.ui_node) == named
            for n in list_descendants_with_display_region(slot)
        )

    return ShipUIModuleButton(
        ui_node=button,
        slot_ui_node=slot,
        is_active=_to_bool(button.ui_node.dict_entries_of_interest.get("ramp_active")),
        is_hilite_visible=_has_sprite("hilite"),
        is_busy=_has_sprite("busy"),
        ramp_rotation_milli=milli,
    )


def group_ship_ui_modules_into_rows(
    capacitor: ShipUICapacitor, modules: List[ShipUIModuleButton],
) -> ShipUIModuleButtonRows:
    threshold = 20

    def _vc(n: UITreeNodeWithDisplayRegion) -> int:
        return n.total_display_region.y + n.total_display_region.height // 2

    cap_center = _vc(capacitor.ui_node)
    rows = ShipUIModuleButtonRows()
    for m in reversed(modules):
        if _vc(m.ui_node) < cap_center - threshold:
            rows.top.insert(0, m)
        elif _vc(m.ui_node) > cap_center + threshold:
            rows.bottom.insert(0, m)
        else:
            rows.middle.insert(0, m)
    return rows


_MANEUVER_PATTERNS = [
    ("Warp", "Warp"), ("Jump", "Jump"), ("Orbit", "Orbit"), ("Approach", "Approach"),
    ("워프 드라이브 가동", "Warp"), ("점프 중", "Jump"),
]


def parse_ship_ui_indication(node: UITreeNodeWithDisplayRegion) -> ShipUIIndication:
    texts = get_all_contained_display_texts(node.ui_node)
    maneuver = next((m for pat, m in _MANEUVER_PATTERNS if any(pat in t for t in texts)), None)
    return ShipUIIndication(ui_node=node, maneuver_type=maneuver)


_HEAT_ZEROS = [-213, -108, -3]


def parse_ship_ui_heat_gauges_from_ui_node(node: UITreeNodeWithDisplayRegion) -> ShipUIHeatGauges:
    gauges: List[ShipUIHeatGauge] = []
    for n in list_descendants_with_display_region(node):
        if get_name_from_dict_entries(n.ui_node) != "heatGauge":
            continue
        rot = get_rotation_float_from_dict_entries(n.ui_node)
        rot_pct = int(round(rot * 100)) if rot is not None else None
        heat_pct = None
        if rot_pct is not None:
            for zero in _HEAT_ZEROS:
                if zero - 100 <= rot_pct <= zero:
                    heat_pct = -(rot_pct - zero)
                    break
        gauges.append(ShipUIHeatGauge(ui_node=n, rotation_percent=rot_pct, heat_percent=heat_pct))
    return ShipUIHeatGauges(ui_node=node, gauges=gauges)


def parse_ship_ui_from_ui_tree_root(root: UITreeNodeWithDisplayRegion) -> Optional[ShipUI]:
    ship_ui_node = next((n for n in list_descendants_with_display_region(root)
                         if n.ui_node.python_object_type_name == "ShipUI"), None)
    if ship_ui_node is None:
        return None

    cap_node = next((n for n in list_descendants_with_display_region(ship_ui_node)
                     if n.ui_node.python_object_type_name == "CapacitorContainer"), None)
    if cap_node is None:
        return None

    def _by_type(tn: str) -> List[UITreeNodeWithDisplayRegion]:
        return [n for n in list_descendants_with_display_region(ship_ui_node)
                if n.ui_node.python_object_type_name == tn]

    def _last_val_pct(name: str) -> Optional[int]:
        for n in list_descendants_with_display_region(ship_ui_node):
            if get_name_from_dict_entries(n.ui_node) == name:
                v = _to_float(n.ui_node.dict_entries_of_interest.get("_lastValue"))
                if v is not None:
                    return int(round(v * 100))
        return None

    structure, armor, shield = _last_val_pct("structureGauge"), _last_val_pct("armorGauge"), _last_val_pct("shieldGauge")
    if None in (structure, armor, shield):
        return None

    capacitor = parse_ship_ui_capacitor_from_ui_node(cap_node)

    indication_node = next(
        (n for n in list_descendants_with_display_region(ship_ui_node)
         if (get_name_from_dict_entries(n.ui_node) or "").lower() and
            "indicationcontainer" in (get_name_from_dict_entries(n.ui_node) or "").lower()),
        None,
    )
    indication = parse_ship_ui_indication(indication_node) if indication_node else None

    modules: List[ShipUIModuleButton] = []
    for slot in _by_type("ShipSlot"):
        mb = next((n for n in list_descendants_with_display_region(slot)
                   if n.ui_node.python_object_type_name == "ModuleButton"), None)
        if mb is not None:
            modules.append(parse_ship_ui_module_button(slot, mb))

    offensive = [{"ui_node": n, "name": nm}
                 for n in list_descendants_with_display_region(ship_ui_node)
                 if (nm := get_name_from_dict_entries(n.ui_node))]

    hg_node = next((n for n in list_descendants_with_display_region(ship_ui_node)
                    if n.ui_node.python_object_type_name == "HeatGauges"), None)
    heat = parse_ship_ui_heat_gauges_from_ui_node(hg_node) if hg_node else None

    return ShipUI(
        ui_node=ship_ui_node,
        capacitor=capacitor,
        hitpoints_percent=Hitpoints(structure=structure, armor=armor, shield=shield),
        indication=indication,
        module_buttons=modules,
        module_buttons_rows=group_ship_ui_modules_into_rows(capacitor, modules),
        offensive_buff_buttons=offensive,
        squadrons_ui=None,
        stop_button=next(iter(_by_type("StopButton")), None),
        max_speed_button=next(iter(_by_type("MaxSpeedButton")), None),
        heat_gauges=heat,
    )


# ============================================================
# 9. Info panel
# ============================================================

def _substring_between_xml_tags_after_marker(text: str, marker: str) -> Optional[str]:
    if marker not in text:
        return None
    rest = text.split(marker, 1)[1]
    if ">" not in rest:
        return None
    after_gt = rest.split(">", 1)[1]
    return after_gt.split("<", 1)[0] if "<" in after_gt else None


def _parse_security_status_percent(text: str) -> Optional[int]:
    for marker in ("hint='Security status'", 'hint="Security status"><color='):
        sub = _substring_between_xml_tags_after_marker(text, marker)
        if sub:
            try:
                return int(round(float(sub.strip()) * 100))
            except ValueError:
                continue
    return None


def _parse_current_solar_system(text: str) -> Optional[str]:
    for marker in ("alt='Current Solar System'", 'alt="Current Solar System"'):
        sub = _substring_between_xml_tags_after_marker(text, marker)
        if sub is not None:
            return sub
    return None


def parse_info_panel_icons_from_container(container: UITreeNodeWithDisplayRegion) -> Optional[InfoPanelIcons]:
    cands = [n for n in list_descendants_with_display_region(container)
             if get_name_from_dict_entries(n.ui_node) == "iconCont"]
    cands.sort(key=lambda n: n.total_display_region.y)
    if not cands:
        return None
    box = cands[0]

    def _by_suffix(suffix: str):
        for n in list_descendants_with_display_region(box):
            if (get_texture_path_from_dict_entries(n.ui_node) or "").endswith(suffix):
                return n
        return None

    return InfoPanelIcons(
        ui_node=box,
        search=_by_suffix("search.png"),
        location_info=_by_suffix("LocationInfo.png"),
        route=_by_suffix("Route.png"),
        agent_missions=_by_suffix("Missions.png"),
        daily_challenge=_by_suffix("dailyChallenge.png"),
    )


def parse_info_panel_location_info_from_container(container: UITreeNodeWithDisplayRegion) -> Optional[InfoPanelLocationInfo]:
    node = next((n for n in list_descendants_with_display_region(container)
                 if n.ui_node.python_object_type_name == "InfoPanelLocationInfo"), None)
    if node is None:
        return None

    texts = get_all_contained_display_texts(node.ui_node)
    security = next((p for p in (_parse_security_status_percent(t) for t in texts) if p is not None), None)

    system = next((s.strip() for s in (_parse_current_solar_system(t) for t in texts) if s), None)
    if system is None:
        for n in list_descendants_with_display_region(node):
            nm = get_name_from_dict_entries(n.ui_node)
            if nm and "labelsystemname" in nm.lower():
                subs = get_all_contained_display_texts(n.ui_node)
                if subs:
                    system = subs[0]
                    break

    button = next((n for n in list_descendants_with_display_region(node)
                   if n.ui_node.python_object_type_name == "ListSurroundingsBtn"), None)
    if button is None:
        return None

    expanded_node = next(
        (n for n in list_descendants_with_display_region(node)
         if "Container" in n.ui_node.python_object_type_name
         and "mainCont" in (get_name_from_dict_entries(n.ui_node) or "")),
        None,
    )
    expanded = None
    if expanded_node is not None:
        station = None
        for t in get_all_contained_display_texts(expanded_node.ui_node):
            sub = _substring_between_xml_tags_after_marker(t, "alt='Current Station'")
            if sub:
                station = sub.strip()
                break
        expanded = InfoPanelLocationInfoExpandedContent(current_station_name=station)

    return InfoPanelLocationInfo(
        ui_node=node,
        list_surroundings_button=button,
        current_solar_system_name=system,
        security_status_percent=security,
        expanded_content=expanded,
    )


def parse_info_panel_route_from_container(container: UITreeNodeWithDisplayRegion) -> Optional[InfoPanelRoute]:
    node = next((n for n in list_descendants_with_display_region(container)
                 if n.ui_node.python_object_type_name == "InfoPanelRoute"), None)
    if node is None:
        return None
    markers = [InfoPanelRouteRouteElementMarker(ui_node=n)
               for n in list_descendants_with_display_region(node)
               if n.ui_node.python_object_type_name == "AutopilotDestinationIcon"]
    return InfoPanelRoute(ui_node=node, route_element_marker=markers)


def parse_info_panel_agent_missions_from_container(container: UITreeNodeWithDisplayRegion) -> Optional[InfoPanelAgentMissions]:
    node = next((n for n in list_descendants_with_display_region(container)
                 if n.ui_node.python_object_type_name == "InfoPanelAgentMissions"), None)
    if node is None:
        return None
    entries = [InfoPanelAgentMissionsEntry(ui_node=n)
               for n in list_descendants_with_display_region(node)
               if n.ui_node.python_object_type_name == "MissionEntry"]
    return InfoPanelAgentMissions(ui_node=node, entries=entries)


def parse_info_panel_container_from_ui_root(root: UITreeNodeWithDisplayRegion) -> Optional[InfoPanelContainer]:
    cands = [n for n in list_descendants_with_display_region(root)
             if n.ui_node.python_object_type_name == "InfoPanelContainer"]
    if not cands:
        return None
    cands.sort(key=lambda n: count_descendants_in_ui_tree_node(n.ui_node), reverse=True)
    container = cands[0]
    return InfoPanelContainer(
        ui_node=container,
        icons=parse_info_panel_icons_from_container(container),
        info_panel_location_info=parse_info_panel_location_info_from_container(container),
        info_panel_route=parse_info_panel_route_from_container(container),
        info_panel_agent_missions=parse_info_panel_agent_missions_from_container(container),
    )


# ============================================================
# 10. Overview
# ============================================================

_OVERVIEW_TYPES = {"OverView", "OverviewWindow", "OverviewWindowOld"}


def parse_scroll_controls(node: UITreeNodeWithDisplayRegion) -> ScrollControls:
    handle = next((n for n in list_descendants_with_display_region(node)
                   if n.ui_node.python_object_type_name == "ScrollHandle"), None)
    return ScrollControls(ui_node=node, scroll_handle=handle)


def parse_list_view_entry_cells(
    entries_headers: List[Tuple[str, UITreeNodeWithDisplayRegion]],
    entry_node: UITreeNodeWithDisplayRegion,
) -> Dict[str, str]:
    if not entries_headers:
        return {}

    leftmost_x = entries_headers[0][1].total_display_region.x

    def _header_matches(header: DisplayRegion, cell: DisplayRegion) -> bool:
        return header.x < cell.x + 3 and header.x + header.width > cell.x + cell.width - 3

    result: Dict[str, str] = {}
    for text, cell in get_all_contained_display_texts_with_region(entry_node):
        cr = cell.total_display_region
        matched = next((h for h in entries_headers
                        if _header_matches(h[1].total_display_region, cr)), None)
        if matched is not None:
            result[matched[0]] = text
            continue
        if abs(cr.x - leftmost_x) < 4:
            continue
        for i, sub in enumerate(s.strip() for s in text.split("<t>")):
            if i < len(entries_headers):
                result[entries_headers[i][0]] = sub
    return result


def parse_overview_window_entry(
    entries_headers: List[Tuple[str, UITreeNodeWithDisplayRegion]],
    entry_node: UITreeNodeWithDisplayRegion,
) -> OverviewWindowEntry:
    texts_ltr = [t for t, _ in sorted(
        get_all_contained_display_texts_with_region(entry_node),
        key=lambda p: p[1].total_display_region.x,
    )]

    cells = parse_list_view_entry_cells(entries_headers, entry_node)
    object_distance = cells.get("Distance")
    distance_m: Union[int, str] = (
        parse_overview_entry_distance_in_meters_from_text(object_distance)
        if object_distance else "Did not find the 'Distance' cell text."
    )

    icon_node = next((n for n in list_descendants_with_display_region(entry_node)
                      if n.ui_node.python_object_type_name == "SpaceObjectIcon"), None)
    icon_color = None
    names_under_icon: set = set()
    if icon_node is not None:
        icon_color = next(
            (get_color_percent_from_dict_entries(n.ui_node)
             for n in list_descendants_with_display_region(icon_node)
             if get_name_from_dict_entries(n.ui_node) == "iconSprite"),
            None,
        )
        names_under_icon = {nm for nm in
                            (get_name_from_dict_entries(n)
                             for n in list_descendants_in_ui_tree_node(icon_node.ui_node))
                            if nm}

    bg_fills = [c for c in
                (get_color_percent_from_dict_entries(n.ui_node)
                 for n in list_descendants_with_display_region(entry_node)
                 if n.ui_node.python_object_type_name == "Fill"
                 and get_name_from_dict_entries(n.ui_node) == "bgColor")
                if c is not None]

    right_hints: List[str] = []
    for n in list_descendants_with_display_region(entry_node):
        if get_name_from_dict_entries(n.ui_node) == "rightAlignedIconContainer":
            for d in list_descendants_with_display_region(n):
                h = get_hint_text_from_dict_entries(d.ui_node)
                if h:
                    right_hints.append(h)

    def _contains_ci(items: List[str], needle: str) -> bool:
        return any(needle.lower() in t.lower() for t in items)

    indications = OverviewWindowEntryCommonIndications(
        targeting="targeting" in names_under_icon,
        targeted_by_me="targetedByMeIndicator" in names_under_icon,
        is_jamming_me=_contains_ci(right_hints, "is jamming me"),
        is_warp_disrupting_me=_contains_ci(right_hints, "is warp disrupting me"),
    )

    opacity = get_opacity_float_from_dict_entries(entry_node.ui_node)
    opacity_pct = int(round(opacity * 100)) if opacity is not None else None

    return OverviewWindowEntry(
        ui_node=entry_node,
        texts_left_to_right=texts_ltr,
        cells_texts=cells,
        object_distance=object_distance,
        object_distance_in_meters=distance_m,
        object_name=cells.get("Name"),
        object_type=cells.get("Type"),
        object_alliance=cells.get("Alliance"),
        icon_sprite_color_percent=icon_color,
        names_under_space_object_icon=names_under_icon,
        bg_color_fills_percent=bg_fills,
        right_aligned_icons_hints=right_hints,
        common_indications=indications,
        opacity_percent=opacity_pct,
    )


def parse_overview_window(window_node: UITreeNodeWithDisplayRegion) -> OverviewWindow:
    descs = list_descendants_with_display_region(window_node)

    scroll_node = next((n for n in descs
                        if "scroll" in n.ui_node.python_object_type_name.lower()), None)
    sub = list_descendants_with_display_region(scroll_node) if scroll_node else []
    controls_node = next((n for n in sub if "ScrollControls" in n.ui_node.python_object_type_name), None)
    headers_node = next((n for n in sub if "headers" in n.ui_node.python_object_type_name.lower()), None)
    entries_headers = get_all_contained_display_texts_with_region(headers_node) if headers_node else []

    entries = [parse_overview_window_entry(entries_headers, n)
               for n in descs if n.ui_node.python_object_type_name == "OverviewScrollEntry"]

    return OverviewWindow(
        ui_node=window_node,
        entries_headers=entries_headers,
        entries=entries,
        scroll_controls=parse_scroll_controls(controls_node) if controls_node else None,
    )


def parse_overview_windows_from_ui_tree_root(root: UITreeNodeWithDisplayRegion) -> List[OverviewWindow]:
    return [parse_overview_window(n)
            for n in list_descendants_with_display_region(root)
            if n.ui_node.python_object_type_name in _OVERVIEW_TYPES]


# ============================================================
# 11. Selected item
# ============================================================

def parse_selected_item_window_from_ui_tree_root(root: UITreeNodeWithDisplayRegion) -> Optional[SelectedItemWindow]:
    node = next((n for n in list_descendants_with_display_region(root)
                 if n.ui_node.python_object_type_name == "ActiveItem"), None)
    if node is None:
        return None
    orbit = next((n for n in list_descendants_with_display_region(node)
                  if (get_texture_path_from_dict_entries(n.ui_node) or "").lower().endswith("44_32_21.png")),
                 None)
    return SelectedItemWindow(ui_node=node, orbit_button=orbit)


# ============================================================
# 12. Station
# ============================================================

def _find_button_in_descendants_by_predicate(
    node: UITreeNodeWithDisplayRegion, pred,
) -> Optional[UITreeNodeWithDisplayRegion]:
    cands = [n for n in list_descendants_with_display_region(node)
             if "Button" in n.ui_node.python_object_type_name
             and pred(get_all_contained_display_texts(n.ui_node))]
    if not cands:
        return None
    cands.sort(key=lambda n: area_from_display_region(n.total_display_region) or 0)
    return cands[0]


def _station_button_pred(needle: str):
    nl = needle.lower()

    def _p(texts: List[str]) -> bool:
        for t in texts:
            tl = t.lower()
            if tl == nl or f">{nl}<" in tl:
                return True
        return False

    return _p


def parse_station_window_from_ui_tree_root(root: UITreeNodeWithDisplayRegion) -> Optional[StationWindow]:
    node = next((n for n in list_descendants_with_display_region(root)
                 if n.ui_node.python_object_type_name == "LobbyWnd"), None)
    if node is None:
        return None
    return StationWindow(
        ui_node=node,
        undock_button=_find_button_in_descendants_by_predicate(node, _station_button_pred("undock")),
        abort_undock_button=_find_button_in_descendants_by_predicate(node, _station_button_pred("undocking")),
    )


# ============================================================
# 13. Neocom / LayerAbovemain
# ============================================================

def parse_neocom_clock_text(text: str) -> Union[Dict[str, int], str]:
    parts = text.split(":")
    if len(parts) != 2:
        return "Expecting exactly two substrings separated by a colon (:)."
    try:
        h = int(parts[0].strip())
    except ValueError:
        return f"Failed to parse hour: '{parts[0]}'"
    try:
        m = int(parts[1].strip())
    except ValueError:
        return f"Failed to parse minute: '{parts[1]}'"
    return {"hour": h, "minute": m}


def parse_neocom_from_ui_tree_root(root: UITreeNodeWithDisplayRegion) -> Optional[Neocom]:
    node = next((n for n in list_descendants_with_display_region(root)
                 if n.ui_node.python_object_type_name == "NeocomContainer"), None)
    if node is None:
        return None

    clock_pairs: List[Tuple[str, UITreeNodeWithDisplayRegion]] = []
    for n in list_descendants_with_display_region(node):
        if n.ui_node.python_object_type_name == "InGameClock":
            clock_pairs.extend(get_all_contained_display_texts_with_region(n))
    clock = None
    if clock_pairs:
        t, cnode = clock_pairs[0]
        clock = NeocomClock(ui_node=cnode, text=t, parsed_text=parse_neocom_clock_text(t))

    inv = next((n for n in list_descendants_with_display_region(node)
                if n.ui_node.python_object_type_name == "ButtonInventory"), None)
    return Neocom(ui_node=node, inventory_button=inv, clock=clock)


def parse_layer_abovemain_from_ui_tree_root(root: UITreeNodeWithDisplayRegion) -> Optional[LayerAbovemain]:
    node = next((n for n in list_descendants_with_display_region(root)
                 if get_name_from_dict_entries(n.ui_node) == "l_abovemain"), None)
    if node is None:
        return None
    qm_node = next((n for n in list_descendants_with_display_region(node)
                    if n.ui_node.python_object_type_name == "QuickMessage"), None)
    qm = None
    if qm_node is not None:
        texts = get_all_contained_display_texts(qm_node.ui_node)
        qm = QuickMessage(ui_node=qm_node, text=texts[0] if texts else "")
    return LayerAbovemain(ui_node=node, quick_message=qm)


# ============================================================
# 12.5 Context menus (l_menu → ContextMenu → MenuEntryView)
# ============================================================

def parse_context_menus_from_ui_tree_root(root: UITreeNodeWithDisplayRegion) -> List[ContextMenu]:
    """LayerCore name='l_menu' → ContextMenu name='menuview' → MenuEntryView (text из TextBody)."""
    layer_menu = next(
        (n for n in list_children_with_display_region(root)
         if get_name_from_dict_entries(n.ui_node) == "l_menu"),
        None,
    )
    if layer_menu is None:
        return []

    menus: List[ContextMenu] = []
    for menu_node in list_children_with_display_region(layer_menu):
        if menu_node.ui_node.python_object_type_name != "ContextMenu":
            continue
        entries: List[ContextMenuEntry] = []
        for entry_node in list_descendants_with_display_region(menu_node):
            if entry_node.ui_node.python_object_type_name != "MenuEntryView":
                continue
            text = next(
                (t for t in (get_display_text(d.ui_node)
                             for d in [entry_node] + list_descendants_with_display_region(entry_node))
                 if t),
                "",
            )
            entries.append(ContextMenuEntry(ui_node=entry_node, text=text))
        entries.sort(key=lambda e: e.ui_node.total_display_region.y)
        menus.append(ContextMenu(ui_node=menu_node, entries=entries))
    return menus


# ============================================================
# 14. Top-level
# ============================================================

def parse_user_interface_from_ui_tree(ui_tree: UITreeNodeWithDisplayRegion) -> ParsedUserInterface:
    return ParsedUserInterface(
        ui_tree=ui_tree,
        context_menus=parse_context_menus_from_ui_tree_root(ui_tree),
        ship_ui=parse_ship_ui_from_ui_tree_root(ui_tree),
        info_panel_container=parse_info_panel_container_from_ui_root(ui_tree),
        overview_windows=parse_overview_windows_from_ui_tree_root(ui_tree),
        station_window=parse_station_window_from_ui_tree_root(ui_tree),
        selected_item_window=parse_selected_item_window_from_ui_tree_root(ui_tree),
        neocom=parse_neocom_from_ui_tree_root(ui_tree),
        layer_abovemain=parse_layer_abovemain_from_ui_tree_root(ui_tree),
    )