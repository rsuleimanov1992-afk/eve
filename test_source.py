from core.source import MockSource

src = MockSource.from_file(r"samples\with_route.json")
gs = src.snapshot()

print("ship_ui:", gs.ship_ui is not None)
print("route markers:", len(gs.info_panel_container.info_panel_route.route_element_marker) if gs.info_panel_container and gs.info_panel_container.info_panel_route else 0)
print("context_menus:", len(gs.context_menus))
print("system:", gs.info_panel_container.info_panel_location_info.current_solar_system_name if gs.info_panel_container and gs.info_panel_container.info_panel_location_info else None)
print("overview entries:", sum(len(ow.entries) for ow in gs.overview_windows))

# Повторный snapshot — из кэша (быстро)
gs2 = src.snapshot()
print("cached same object:", gs is gs2)