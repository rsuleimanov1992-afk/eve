# 🔮 План рефакторинга: разбиение parser.py

**Статус:** НЕ делать сейчас. Сделать **перед Phase 3** (когда начнём добавлять `parse_targets`). 800 строк работают, рефакторинг — механическая операция на ~1.5 часа.

**Проблема:** `core/parser.py` — ~800 строк (Phase 1+2). После Phase 3 → ~1500, тяжело поддерживать, конфликты при мерже.

---

## Целевая структура — по частоте изменений

```
core/
├── state.py                       # 🟢 контракт (никогда)
└── parser/
    ├── __init__.py                # публичный API (реэкспорт)
    │
    ├── foundation/                # 🟢 ФУНДАМЕНТ — почти не трогаем
    │   ├── __init__.py
    │   ├── primitives.py          # _to_int, _to_float, _to_bool, _decode_color
    │   ├── text.py                # get_display_text, get_all_contained_*, get_name/hint/texture
    │   ├── tree.py                # DisplayRegion, traversal, occlusion, subtract
    │   └── numbers.py             # parse_number, distance
    │
    ├── ship_ui.py                 # 🟡 полу-стабильный
    ├── info_panel.py              # 🟡
    ├── overview.py                # 🟡
    ├── station.py                 # 🟡 (station + selected_item)
    ├── neocom.py                  # 🟡 (neocom + layer_abovemain)
    │
    ├── targets.py                 # 🔴 Phase 3
    ├── context_menus.py           # 🔴 Phase 3
    ├── inventory.py               # 🔴 Phase 3
    ├── module_tooltip.py          # 🔴 Phase 3
    ├── heat_tooltip.py            # 🔴 Phase 3
    │
    └── top_level.py               # 🔴 растёт с каждым парсером
```

---

## Правило импортов (без циклов)

```
foundation/*  →  доменные файлы  →  top_level.py  →  __init__.py
```

- `foundation/*` **не** импортирует из доменных.
- Доменные **не** импортируют друг из друга (кроме `overview` → `numbers`).
- `top_level.py` — единственный, кто собирает всё.
- `__init__.py` — реэкспорт публичного API. `check.py`, `tools/debug.py` **не меняются**.

**Почему так:**
- `foundation/` — «библиотека», меняется только при багах.
- CCP rename (`ShipUI` → `ShipUI_v2`) → 1 строка в 1 файле.
- Phase 3 пишется в новых файлах, не задевая foundation.
- Циклические импорты — невозможны.

---

## Что куда переносить

### `foundation/primitives.py`
```
_to_int, _to_float, _to_bool, _decode_color
```

### `foundation/text.py`
```
_extract_text_from_value, get_display_text
get_all_contained_display_texts, get_all_contained_display_texts_with_region
get_name_from_dict_entries, get_hint_text_from_dict_entries, get_texture_path_from_dict_entries
get_color_percent_from_dict_entries, get_rotation_float_from_dict_entries, get_opacity_float_from_dict_entries
```

### `foundation/tree.py`
```
_dict_to_ui_tree_node
parse_from_json_dict, parse_from_json_file
get_display_region_from_dict_entries
area_from_display_region, center_from_display_region
count_descendants_in_ui_tree_node, list_descendants_in_ui_tree_node
node_occludes_following_nodes
_list_unique_regions, subtract_region_from_region, subtract_regions_from_region
_largest_visible_region
as_ui_tree_node_with_display_region, as_ui_tree_node_with_inherited_offset
parse_ui_tree_with_display_region_from_ui_tree
list_children_with_display_region, list_descendants_with_display_region
```

### `foundation/numbers.py`
```
_SEPARATORS
parse_number_truncating_after_optional_decimal_separator
parse_distance_unit_in_meters
parse_overview_entry_distance_in_meters_from_text
```

### `ship_ui.py`
```
_MANEUVER_PATTERNS, _HEAT_ZEROS
parse_ship_ui_capacitor_from_ui_node
parse_ship_ui_module_button
group_ship_ui_modules_into_rows
parse_ship_ui_indication
parse_ship_ui_heat_gauges_from_ui_node
parse_ship_ui_from_ui_tree_root
```

### `info_panel.py`
```
_substring_between_xml_tags_after_marker
_parse_security_status_percent
_parse_current_solar_system
parse_info_panel_icons_from_container
parse_info_panel_location_info_from_container
parse_info_panel_route_from_container
parse_info_panel_agent_missions_from_container
parse_info_panel_container_from_ui_root
```

### `overview.py`
```
_OVERVIEW_TYPES
parse_scroll_controls
parse_list_view_entry_cells
parse_overview_window_entry
parse_overview_window
parse_overview_windows_from_ui_tree_root
```

### `station.py`
```
_find_button_in_descendants_by_predicate
_station_button_pred
parse_station_window_from_ui_tree_root
parse_selected_item_window_from_ui_tree_root
```

### `neocom.py`
```
parse_neocom_clock_text
parse_neocom_from_ui_tree_root
parse_layer_abovemain_from_ui_tree_root
```

### `top_level.py`
```
parse_user_interface_from_ui_tree
```

### `__init__.py` (публичный API)
Реэкспорт всего, что было публичным в старом `parser.py`, + `__all__`.

---

## Порядок (безопасный, с проверкой после каждого шага)

1. Создать `core/parser/foundation/` (primitives, text, tree, numbers).
   Проверка: `python -c "from core.parser.foundation.primitives import _to_int; print('OK')"`.

2. Доменные файлы (`ship_ui.py`, `info_panel.py`, `overview.py`, `station.py`, `neocom.py`).
   Импорт-проверка после каждого.

3. `top_level.py` — `parse_user_interface_from_ui_tree`.

4. `__init__.py` — реэкспорт с `__all__`.

5. `python check.py samples\docked.json` + `samples\in_space.json` — **1-в-1 с до-рефакторинга**.

6. Удалить `core/parser.py` (`Remove-Item core\parser.py`).

7. `python check.py` — снова зелёный.

8. `git add core\parser\` + `git rm core\parser.py` + commit:
   ```
   refactor: split parser into foundation/ + domain parsers (no logic changes)
   ```

---

## Критерий правильности

- `check.py` зелёный на обоих сэмплах — цифры идентичны.
- Внешний код (`check.py`, `tools/debug.py`) не меняется.
- `foundation/*` не импортирует из доменных.
- Доменные файлы не импортируют друг из друга (кроме `overview` → `numbers`).
- `top_level.py` — единственный, кто импортирует все доменные.

---

## Что **не** делать

- ❌ Не рефакторить логику одновременно. Только разрезать.
- ❌ Не менять сигнатуры функций. Всё публичное — остаётся публичным.
- ❌ Не переносить `state.py` в `parser/`. `state.py` — отдельный контракт.
- ❌ Не делать `parser/__init__.py` пустым. Там реэкспорт.
- ❌ Не забыть `git rm core/parser.py`. Иначе `import core.parser` возьмёт старый файл.

---

## Как избежать циклов

Частая ошибка: `primitives.py` хочет `list_descendants_in_ui_tree_node`, а `tree.py` хочет `get_display_text`.

**Правило:**
- `list_descendants_in_ui_tree_node` и `list_descendants_with_display_region` — **в `tree.py`**.
- `get_display_text` и все `get_*` — **в `primitives.py`**.
- `primitives.py` импортирует из `tree.py` (только `list_descendants_in_ui_tree_node`).
- `tree.py` **не** импортирует из `primitives.py`.

Направление одно: `primitives → tree → ship_ui/overview/...`.

Если всё же цикл — вынести общее в третий файл (`_shared.py` или `helpers.py`).
```