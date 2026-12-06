"""core/state.py — Python-порт контракта ParsedUserInterface (Viir).

Источник: D:\\develop\\viir-bots\\...\\EveOnline\\ParseUserInterface.elm
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Optional, Union, List, Dict, Set


# ============================================================
# Primitives
# ============================================================

@dataclass(frozen=True)
class DisplayRegion:
    x: int
    y: int
    width: int
    height: int


@dataclass(frozen=True)
class Location2d:
    x: int
    y: int


@dataclass(frozen=True)
class ColorComponents:
    a: int
    r: int
    g: int
    b: int


@dataclass(frozen=True)
class Hitpoints:
    structure: int
    armor: int
    shield: int


# ============================================================
# Raw Sanderling UITreeNode
# ============================================================

@dataclass
class UITreeNode:
    python_object_address: str = ""
    python_object_type_name: str = ""
    dict_entries_of_interest: Dict[str, Any] = field(default_factory=dict)
    children: Optional[List["UITreeNode"]] = None


# ============================================================
# Tree with display regions
# ============================================================

@dataclass
class UITreeNodeWithDisplayRegion:
    ui_node: UITreeNode
    self_display_region: DisplayRegion
    total_display_region: DisplayRegion
    total_display_region_visible: DisplayRegion
    children: Optional[List["ChildOfNodeWithDisplayRegion"]] = None


ChildOfNodeWithDisplayRegion = Union[UITreeNodeWithDisplayRegion, UITreeNode]


# ============================================================
# Ship UI
# ============================================================

ShipManeuverType = str  # "Warp" | "Jump" | "Orbit" | "Approach"


@dataclass
class ShipUICapacitorPmark:
    ui_node: UITreeNodeWithDisplayRegion
    color_percent: Optional[ColorComponents]


@dataclass
class ShipUICapacitor:
    ui_node: UITreeNodeWithDisplayRegion
    pmarks: List[ShipUICapacitorPmark]
    level_from_pmarks_percent: Optional[int]


@dataclass
class ShipUIModuleButton:
    ui_node: UITreeNodeWithDisplayRegion
    slot_ui_node: UITreeNodeWithDisplayRegion
    is_active: Optional[bool]
    is_hilite_visible: bool
    is_busy: bool
    ramp_rotation_milli: Optional[int]


@dataclass
class ShipUIModuleButtonRows:
    top: List[ShipUIModuleButton] = field(default_factory=list)
    middle: List[ShipUIModuleButton] = field(default_factory=list)
    bottom: List[ShipUIModuleButton] = field(default_factory=list)


@dataclass
class ShipUIIndication:
    ui_node: UITreeNodeWithDisplayRegion
    maneuver_type: Optional[ShipManeuverType]


@dataclass
class ShipUIHeatGauge:
    ui_node: UITreeNodeWithDisplayRegion
    rotation_percent: Optional[int]
    heat_percent: Optional[int]


@dataclass
class ShipUIHeatGauges:
    ui_node: UITreeNodeWithDisplayRegion
    gauges: List[ShipUIHeatGauge]


@dataclass
class SquadronAbilityIcon:
    ui_node: UITreeNodeWithDisplayRegion
    quantity: Optional[int]
    ramp_active: Optional[bool]


@dataclass
class SquadronUI:
    ui_node: UITreeNodeWithDisplayRegion
    abilities: List[SquadronAbilityIcon]
    action_label: Optional[UITreeNodeWithDisplayRegion]


@dataclass
class SquadronsUI:
    ui_node: UITreeNodeWithDisplayRegion
    squadrons: List[SquadronUI]


@dataclass
class ShipUI:
    ui_node: UITreeNodeWithDisplayRegion
    capacitor: ShipUICapacitor
    hitpoints_percent: Hitpoints
    indication: Optional[ShipUIIndication]
    module_buttons: List[ShipUIModuleButton]
    module_buttons_rows: ShipUIModuleButtonRows
    offensive_buff_buttons: List[Dict[str, Any]]
    squadrons_ui: Optional[SquadronsUI]
    stop_button: Optional[UITreeNodeWithDisplayRegion]
    max_speed_button: Optional[UITreeNodeWithDisplayRegion]
    heat_gauges: Optional[ShipUIHeatGauges]


# ============================================================
# Info Panel
# ============================================================

@dataclass
class InfoPanelIcons:
    ui_node: UITreeNodeWithDisplayRegion
    search: Optional[UITreeNodeWithDisplayRegion]
    location_info: Optional[UITreeNodeWithDisplayRegion]
    route: Optional[UITreeNodeWithDisplayRegion]
    agent_missions: Optional[UITreeNodeWithDisplayRegion]
    daily_challenge: Optional[UITreeNodeWithDisplayRegion]


@dataclass
class InfoPanelRouteRouteElementMarker:
    ui_node: UITreeNodeWithDisplayRegion


@dataclass
class InfoPanelRoute:
    ui_node: UITreeNodeWithDisplayRegion
    route_element_marker: List[InfoPanelRouteRouteElementMarker]


@dataclass
class InfoPanelLocationInfoExpandedContent:
    current_station_name: Optional[str]


@dataclass
class InfoPanelLocationInfo:
    ui_node: UITreeNodeWithDisplayRegion
    list_surroundings_button: UITreeNodeWithDisplayRegion
    current_solar_system_name: Optional[str]
    security_status_percent: Optional[int]
    expanded_content: Optional[InfoPanelLocationInfoExpandedContent]


@dataclass
class InfoPanelAgentMissionsEntry:
    ui_node: UITreeNodeWithDisplayRegion


@dataclass
class InfoPanelAgentMissions:
    ui_node: UITreeNodeWithDisplayRegion
    entries: List[InfoPanelAgentMissionsEntry]


@dataclass
class InfoPanelContainer:
    ui_node: UITreeNodeWithDisplayRegion
    icons: Optional[InfoPanelIcons]
    info_panel_location_info: Optional[InfoPanelLocationInfo]
    info_panel_route: Optional[InfoPanelRoute]
    info_panel_agent_missions: Optional[InfoPanelAgentMissions]


# ============================================================
# Overview
# ============================================================

@dataclass(frozen=True)
class OverviewWindowEntryCommonIndications:
    targeting: bool = False
    targeted_by_me: bool = False
    is_jamming_me: bool = False
    is_warp_disrupting_me: bool = False


@dataclass
class ScrollControls:
    ui_node: UITreeNodeWithDisplayRegion
    scroll_handle: Optional[UITreeNodeWithDisplayRegion]


@dataclass
class OverviewWindowEntry:
    ui_node: UITreeNodeWithDisplayRegion
    texts_left_to_right: List[str]
    cells_texts: Dict[str, str]
    object_distance: Optional[str]
    object_distance_in_meters: Union[int, str]
    object_name: Optional[str]
    object_type: Optional[str]
    object_alliance: Optional[str]
    icon_sprite_color_percent: Optional[ColorComponents]
    names_under_space_object_icon: Set[str]
    bg_color_fills_percent: List[ColorComponents]
    right_aligned_icons_hints: List[str]
    common_indications: OverviewWindowEntryCommonIndications
    opacity_percent: Optional[int]


@dataclass
class OverviewWindow:
    ui_node: UITreeNodeWithDisplayRegion
    entries_headers: List[tuple]
    entries: List[OverviewWindowEntry]
    scroll_controls: Optional[ScrollControls]


# ============================================================
# Selected item
# ============================================================

@dataclass
class SelectedItemWindow:
    ui_node: UITreeNodeWithDisplayRegion
    orbit_button: Optional[UITreeNodeWithDisplayRegion]


# ============================================================
# Targets
# ============================================================

@dataclass
class Target:
    ui_node: UITreeNodeWithDisplayRegion
    bar_and_image_cont: Optional[UITreeNodeWithDisplayRegion]
    texts_top_to_bottom: List[str]
    is_active_target: bool
    assigned_container_node: Optional[UITreeNodeWithDisplayRegion]
    assigned_icons: List[UITreeNodeWithDisplayRegion]


# ============================================================
# Station
# ============================================================

@dataclass
class StationWindow:
    ui_node: UITreeNodeWithDisplayRegion
    undock_button: Optional[UITreeNodeWithDisplayRegion]
    abort_undock_button: Optional[UITreeNodeWithDisplayRegion]


# ============================================================
# Drones
# ============================================================

@dataclass
class DronesWindowDroneGroupHeaderQuantity:
    current: int
    maximum: Optional[int]


@dataclass
class DronesWindowDroneGroupHeader:
    ui_node: UITreeNodeWithDisplayRegion
    main_text: Optional[str]
    quantity_from_title: Optional[DronesWindowDroneGroupHeaderQuantity]


@dataclass
class DronesWindowEntryDroneStructure:
    ui_node: UITreeNodeWithDisplayRegion
    main_text: Optional[str]
    hitpoints_percent: Optional[Hitpoints]


@dataclass
class DronesWindowEntryGroupStructure:
    header: DronesWindowDroneGroupHeader
    children: List["DronesWindowEntry"] = field(default_factory=list)


@dataclass
class DronesWindowEntry:
    kind: str
    group: Optional[DronesWindowEntryGroupStructure] = None
    drone: Optional[DronesWindowEntryDroneStructure] = None


@dataclass
class DronesWindow:
    ui_node: UITreeNodeWithDisplayRegion
    drone_groups: List[DronesWindowEntryGroupStructure]
    drone_group_in_bay: Optional[DronesWindowEntryGroupStructure]
    drone_group_in_space: Optional[DronesWindowEntryGroupStructure]


# ============================================================
# Inventory
# ============================================================

@dataclass
class InventoryItemsListViewEntry:
    ui_node: UITreeNodeWithDisplayRegion
    cells_texts: Dict[str, str]


@dataclass
class InventoryItemsListView:
    items: List[InventoryItemsListViewEntry]


@dataclass
class InventoryItemsNotListView:
    items: List[UITreeNodeWithDisplayRegion]


InventoryItemsView = Union[InventoryItemsListView, InventoryItemsNotListView]


@dataclass
class Inventory:
    ui_node: UITreeNodeWithDisplayRegion
    items_view: Optional[InventoryItemsView]
    scroll_controls: Optional[ScrollControls]


@dataclass
class InventoryWindowLeftTreeEntry:
    ui_node: UITreeNodeWithDisplayRegion
    toggle_btn: Optional[UITreeNodeWithDisplayRegion]
    select_region: Optional[UITreeNodeWithDisplayRegion]
    text: str
    children: List["InventoryWindowLeftTreeEntry"] = field(default_factory=list)


@dataclass
class InventoryWindowCapacityGauge:
    used: int
    maximum: Optional[int]
    selected: Optional[int]


@dataclass
class InventoryWindow:
    ui_node: UITreeNodeWithDisplayRegion
    left_tree_entries: List[InventoryWindowLeftTreeEntry]
    sub_caption_label_text: Optional[str]
    selected_container_capacity_gauge: Optional[Union[InventoryWindowCapacityGauge, str]]
    selected_container_inventory: Optional[Inventory]
    button_to_switch_to_list_view: Optional[UITreeNodeWithDisplayRegion]
    button_to_stack_all: Optional[UITreeNodeWithDisplayRegion]


# ============================================================
# Context menus
# ============================================================

@dataclass
class ContextMenuEntry:
    ui_node: UITreeNodeWithDisplayRegion
    text: str


@dataclass
class ContextMenu:
    ui_node: UITreeNodeWithDisplayRegion
    entries: List[ContextMenuEntry]


# ============================================================
# MessageBox / Neocom / LayerAbovemain
# ============================================================

@dataclass
class MessageBox:
    ui_node: UITreeNodeWithDisplayRegion
    button_group: Optional[UITreeNodeWithDisplayRegion]
    buttons: List[Dict[str, Any]]


@dataclass
class NeocomClock:
    ui_node: UITreeNodeWithDisplayRegion
    text: str
    parsed_text: Union[Dict[str, int], str]


@dataclass
class Neocom:
    ui_node: UITreeNodeWithDisplayRegion
    inventory_button: Optional[UITreeNodeWithDisplayRegion]
    clock: Optional[NeocomClock]


@dataclass
class QuickMessage:
    ui_node: UITreeNodeWithDisplayRegion
    text: str


@dataclass
class LayerAbovemain:
    ui_node: UITreeNodeWithDisplayRegion
    quick_message: Optional[QuickMessage]


# ============================================================
# Chat
# ============================================================

@dataclass
class ChatUserEntry:
    ui_node: UITreeNodeWithDisplayRegion
    name: Optional[str]
    standing_icon_hint: Optional[str]


@dataclass
class ChatWindowUserlist:
    ui_node: UITreeNodeWithDisplayRegion
    visible_users: List[ChatUserEntry]
    scroll_controls: Optional[ScrollControls]


@dataclass
class ChatWindow:
    ui_node: UITreeNodeWithDisplayRegion
    name: Optional[str]
    userlist: Optional[ChatWindowUserlist]


@dataclass
class ChatWindowStack:
    ui_node: UITreeNodeWithDisplayRegion
    chat_window: Optional[ChatWindow]


# ============================================================
# Stub types
# ============================================================

@dataclass
class WindowControls:
    ui_node: UITreeNodeWithDisplayRegion
    minimize_button: Optional[UITreeNodeWithDisplayRegion]
    close_button: Optional[UITreeNodeWithDisplayRegion]


@dataclass
class FittingWindow:
    ui_node: UITreeNodeWithDisplayRegion


@dataclass
class MarketOrdersWindow:
    ui_node: UITreeNodeWithDisplayRegion


@dataclass
class SurveyScanWindow:
    ui_node: UITreeNodeWithDisplayRegion
    scan_entries: List[UITreeNodeWithDisplayRegion]


@dataclass
class RepairShopWindow:
    ui_node: UITreeNodeWithDisplayRegion
    items: List[UITreeNodeWithDisplayRegion]
    button_group: Optional[UITreeNodeWithDisplayRegion]
    buttons: List[Dict[str, Any]]


@dataclass
class CharacterSheetWindow:
    ui_node: UITreeNodeWithDisplayRegion
    skill_groups: List[UITreeNodeWithDisplayRegion]


@dataclass
class ProbeScanResult:
    ui_node: UITreeNodeWithDisplayRegion
    texts_left_to_right: List[str]
    cells_texts: Dict[str, str]
    warp_button: Optional[UITreeNodeWithDisplayRegion]


@dataclass
class ProbeScannerWindow:
    ui_node: UITreeNodeWithDisplayRegion
    scan_results: List[ProbeScanResult]


@dataclass
class DirectionalScannerWindow:
    ui_node: UITreeNodeWithDisplayRegion
    scroll_node: Optional[UITreeNodeWithDisplayRegion]
    scan_results: List[UITreeNodeWithDisplayRegion]


@dataclass
class AgentConversationWindow:
    ui_node: UITreeNodeWithDisplayRegion


@dataclass
class BookmarkLocationWindow:
    ui_node: UITreeNodeWithDisplayRegion
    submit_button: Optional[UITreeNodeWithDisplayRegion]
    cancel_button: Optional[UITreeNodeWithDisplayRegion]


@dataclass
class FleetWindow:
    ui_node: UITreeNodeWithDisplayRegion
    fleet_members: List[UITreeNodeWithDisplayRegion]


@dataclass
class WatchListPanel:
    ui_node: UITreeNodeWithDisplayRegion
    entries: List[UITreeNodeWithDisplayRegion]


@dataclass
class StandaloneBookmarkWindow:
    ui_node: UITreeNodeWithDisplayRegion
    entries: List[UITreeNodeWithDisplayRegion]


@dataclass
class KeyActivationWindow:
    ui_node: UITreeNodeWithDisplayRegion
    activate_button: Optional[UITreeNodeWithDisplayRegion]


@dataclass
class CompressionWindow:
    ui_node: UITreeNodeWithDisplayRegion
    compress_button: Optional[UITreeNodeWithDisplayRegion]
    window_controls: Optional[WindowControls]


@dataclass
class LocationsWindowPlaceEntry:
    ui_node: UITreeNodeWithDisplayRegion
    main_text: str


@dataclass
class LocationsWindow:
    ui_node: UITreeNodeWithDisplayRegion
    place_entries: List[LocationsWindowPlaceEntry]


@dataclass
class ModuleButtonTooltip:
    ui_node: UITreeNodeWithDisplayRegion
    shortcut: Optional[Dict[str, Any]]
    optimal_range: Optional[Dict[str, Any]]


@dataclass
class HeatStatusTooltip:
    ui_node: UITreeNodeWithDisplayRegion
    low_percent: Optional[int]
    medium_percent: Optional[int]
    high_percent: Optional[int]


# ============================================================
# TOP-LEVEL
# ============================================================

@dataclass
class ParsedUserInterface:
    ui_tree: UITreeNodeWithDisplayRegion
    context_menus: List[ContextMenu] = field(default_factory=list)
    ship_ui: Optional[ShipUI] = None
    targets: List[Target] = field(default_factory=list)
    info_panel_container: Optional[InfoPanelContainer] = None
    overview_windows: List[OverviewWindow] = field(default_factory=list)
    selected_item_window: Optional[SelectedItemWindow] = None
    drones_window: Optional[DronesWindow] = None
    fitting_window: Optional[FittingWindow] = None
    probe_scanner_window: Optional[ProbeScannerWindow] = None
    directional_scanner_window: Optional[DirectionalScannerWindow] = None
    station_window: Optional[StationWindow] = None
    inventory_windows: List[InventoryWindow] = field(default_factory=list)
    chat_window_stacks: List[ChatWindowStack] = field(default_factory=list)
    agent_conversation_windows: List[AgentConversationWindow] = field(default_factory=list)
    market_orders_window: Optional[MarketOrdersWindow] = None
    survey_scan_window: Optional[SurveyScanWindow] = None
    bookmark_location_window: Optional[BookmarkLocationWindow] = None
    repair_shop_window: Optional[RepairShopWindow] = None
    character_sheet_window: Optional[CharacterSheetWindow] = None
    fleet_window: Optional[FleetWindow] = None
    locations_window: Optional[LocationsWindow] = None
    watch_list_panel: Optional[WatchListPanel] = None
    standalone_bookmark_window: Optional[StandaloneBookmarkWindow] = None
    module_button_tooltip: Optional[ModuleButtonTooltip] = None
    heat_status_tooltip: Optional[HeatStatusTooltip] = None
    neocom: Optional[Neocom] = None
    message_boxes: List[MessageBox] = field(default_factory=list)
    layer_abovemain: Optional[LayerAbovemain] = None
    key_activation_window: Optional[KeyActivationWindow] = None
    compression_window: Optional[CompressionWindow] = None