# 📌 Состояние проекта (v10)

## 🎯 Цель
Универсальная обвязка для ботов EVE Online. Сменные пакеты поведения поверх общего ядра. **Порядок: сначала автопилот, потом Бездна.** Стек: Sanderling (память) + DeepSeek (LLM) + OpenSpec (спеки).

**Документы:**
- `PROJECT_STATE.md` (этот файл) — состояние кода, прогресс, точка продолжения.
- `ABYSS-STAGE-1.md` — аналитика Бездны Этап 1 (Kestrel, T0 Dark, ракетный путь).
- `REFACTOR-PLAN.md` — план разбиения `parser.py` на `core/parser/`.
- `README.md` — как запустить.

---

## 🎮 Аккаунт
- **Тестовый, бесплатный (альфа).** Бан не критичен — новый создаётся за минуты.
- Потеря корабля (~4M ISK) — не катастрофа.
- **Anti-detection — минимальный приоритет.** Базовые 50–150 мс достаточно.
- Можно **агрессивно экспериментировать**: разные фиты, «грязные» прототипы, hardcoded координаты.
- Персонаж `Nuuri Asine Sunji` (Sisi), система Mettle.

---

## 🗺️ Порядок работ (зафиксировано)

```
Phase 1+2 (парсер базовый) → ✅ готово, проверено live
Phase 3 (targets, inventory, tooltips) → context_menus ✅ готов; остальное — по мере
core/action + actuator + source + runtime → следующий шаг
    → packs/autopilot (undock → warp → dock)   ← РАЗМИНКА
    → packs/abyss (Kestrel T0 Dark)            ← ОСНОВНАЯ ЦЕЛЬ
```

**Почему автопилот первым:**
1. Отладка слоя действий (клики, задержки, stuck) в **дешёвых условиях** — без 20-мин таймера и потери корабля.
2. Проверка `SanderlingSource` и `Runtime` на простой логике.
3. `packs/abyss` потом строится на проверенном фундаменте.

---

## ✅ Окружение (Windows 10 LTSC x64)
- Node.js 26.13.1, npm 11.20, pnpm 12.23, Corepack, Git 2.56, Python 3.15.2, VS Code 1.148.
- .NET SDK 10.0.404 + рантаймы 6.0.36 / 8.0.34 / 10.0.15 (+WindowsDesktop) в `C:\Program Files\dotnet\`.
- VS и Installer **удалены** — сборка через `dotnet build` (~1 с). Очищено ~1,34 ГБ в `C:\Users\adm`.
- User-env: `DOTNET_ROOT = C:\Program Files\dotnet`, `PYTHONNET_RUNTIME = coreclr`.
- В каждой новой сессии PowerShell: `$env:PYTHONNET_RUNTIME = "coreclr"`.

---

## ✅ Инструменты
- **DSH:** `@deepseek-ai/dsh@0.2.3-alpha.2` (alpha), `dsh web` → `http://127.0.0.1:3080/`.
  - Ошибки `[deepseek-account] response rejected` — косметические.
  - Откат: `npm install -g @deepseek-ai/dsh@latest` + `dsh plugin --profile web update`.
  - **DSH умеет ходить в интернет** (web_search/web_fetch, плагины dsh-browser и др.).
- **OpenSpec:** 2.3.0, 7 навыков в `~/.agents/skills`, команды `/openspec-*` работают.
- **API-ключ DeepSeek не куплен** — `platform.deepseek.com`, Model ID `deepseek-flash`, вводить в DSH → Settings → Models → DeepSeek.

---

## ✅ Sanderling + pythonnet
- Исходники: `D:\develop\eve\Sanderling-main\implement\read-memory-64-bit\`.
- `.csproj` (править через **notepad**): `<OutputType>Library</OutputType>`, `<PlatformTarget>x64</PlatformTarget>`, `<TargetFramework>net10.0-windows</TargetFramework>`.
- Сборка:
  ```powershell
  cd D:\develop\eve\Sanderling-main\implement\read-memory-64-bit
  dotnet build .\read-memory-64-bit.csproj -c Release
  dotnet publish .\read-memory-64-bit.csproj -c Release -r win-x64 --self-contained false -o D:\develop\eve\lib
  ```
- `D:\develop\eve\lib`: `read-memory-64-bit.dll`, `Pine.Core.dll`, `System.Drawing.Common.dll`, `Microsoft.Extensions.*`, `McMaster.Extensions.CommandLineUtils.dll`, `Microsoft.Win32.SystemEvents.dll`, `System.Private.Windows.*.dll`, `runtimes/`, `win/`, `.deps.json`.
- pythonnet 3.2.1 (cp315), pip 26.3. `OK <class 'read_memory_64_bit.EveOnline64'>` ✅

**API `EveOnline64`:**
| Метод | Сигнатура |
|---|---|
| `EnumeratePossibleAddressesForUIRootObjectsFromProcessId` | `IImmutableList<ulong>(Int32 pid)` |
| `ReadUITreeFromAddress` | `UITreeNode(UInt64 addr, IMemoryReader, Int32 depth)` |
| `SerializeMemoryReadingNodeToJson` | `String(Object)` |

**Критично:** `read_memory_64_bit` — .NET-сборка, импортируется **только так**:
```python
sys.path.insert(0, r"D:\develop\eve\lib")
import clr
clr.AddReference(r"D:\develop\eve\lib\read-memory-64-bit.dll")
import read_memory_64_bit as r
```

---

## ✅ Чтение памяти EVE (Sisi)
- Клиент на **EN**. RU-клиент даёт `ship_ui: False` + `<localized hint="...">` — не поддерживается.
- **PID меняется** при перезапуске — узнавать: `Get-Process exefile | Select-Object Id, MainWindowTitle`.
- **`root_addr` меняется** при релоге — `capture.py` подбирает сам (16 кандидатов → тот, где есть `l_main` или `ShipUI`).
- **Скорость:** init ~20 с, полный дамп ~20–26 с, тик depth 1–3 → 11–13 мс, 12–37 КБ.

**Структура `UIRoot` (EN, Sisi):** `l_hint`, `l_dragging`, `l_menu`, `l_mloading`, `l_modal` (→ `SystemMenu`), `l_utilmenu`, `l_alwaysvisible`, `l_abovemain` (уведомления), `l_videoOverlay`, `l_infoBubble`, `l_main` (→ `ChatWindowStack`, **`LobbyWnd`**), `l_viewstate` (→ `HangarLayer`).

**Важно:** `info_panel_route` создаётся всегда (если InfoPanel есть), даже без маршрута — `route_element_marker` = `[]` (раньше было `None`, до фикса `parse_info_panel_route`).

---

## ✅ Alternate UI (статический)
- **PineVM (`pine.exe`) не работает** (падает по памяти). Удалён.
- Рабочая схема:
  ```powershell
  cd D:\develop\eve\alternate-ui-static
  python -m http.server 8000
  # Firefox: http://localhost:8000/alternate-ui.html → From file → samples\docked.json
  ```

---

## ✅ Git
- **GitHub:** https://github.com/rsuleimanov1992-afk/eve, `main`, синхронизировано с `origin/main`.
- **В git:** `core/`, `tools/`, `check.py`, `README.md`, `PROJECT_STATE.md`, `ABYSS-STAGE-1.md`, `REFACTOR-PLAN.md`, `.gitignore`, `openspec/`, `alternate-ui-static/alternate-ui.html`.
- **Вне git:** `lib/`, `Sanderling-main/`, `samples/*.json`, `__pycache__/`, `.venv/`, `.vscode/`, `*.log`.

---

## ✅ Архитектура (согласована)
```
DLL Sanderling → core/source.py → core/parser.py → core/state.py (GameState)
                                                        ↓
                                              packs/autopilot ← первый
                                              packs/abyss     ← второй
                                                        ↓
                                                    core/action.py → actuator
```
- Верхний уровень — **HFSM** (`Docked → InSpace → InAbyss → Critical`), внутри — **Behavior Tree**.
- **LLM никогда не выдаёт Action** — только выбор пакета/цели.
- `core/state.py` — контракт (dataclass'ы, 1:1 с Elm `ParsedUserInterface`). Без логики, только stdlib.
- `core/parser.py` — единственный мост: dict → `ParsedUserInterface`. Не импортирует `lib/`.
- `core/source.py` — единственная точка соприкосновения с DLL (`SanderlingSource` / `MockSource`). Пока не создан.
- **Один парсер, все поля `Optional`.** Состояние по полям, не по файлам:
  ```python
  if ui.station_window and ui.station_window.undock_button: "Docked"
  elif ui.ship_ui:                                          "InSpace"
  ```

---

## ✅ Источник контракта — Elm Viir
| Файл | Путь | Размер |
|---|---|---|
| `ParseUserInterface.elm` | `D:\develop\viir-bots\implement\applications\eve-online\eve-online-warp-to-0-autopilot\EveOnline\ParseUserInterface.elm` | 139 КБ (**полный файл прочитан**) |
| `Common.elm` | `...\eve-online-warp-to-0-autopilot\Common.elm` | 5,6 КБ |
| `MemoryReading.elm` | `...\EveOnline\MemoryReading.elm` | — |

`EveOnline.elm` отдельно **не существует** — типы внутри `ParseUserInterface.elm`.

**Форма `UITreeNode`:** `pythonObjectAddress`, `pythonObjectTypeName`, `dictEntriesOfInterest: Dict[str, Value]`, `children: Maybe (List UITreeNodeChild)`.

**Решение:** парсер принимает `dict` (от `json.loads`), не .NET-объект. Рефлексия pythonnet не нужна.

---

## ✅ Файлы проекта
```
D:\develop\eve\
├── core\
│   ├── __init__.py      (пустой)
│   ├── state.py         контракт ParsedUserInterface
│   └── parser.py        dict → ParsedUserInterface
├── tools\
│   ├── capture.py       PID → samples/*.json
│   ├── debug.py         Counter типов + LobbyWnd + InfoPanel
│   └── inspect_menu.py  структура контекстного меню
├── samples\
│   ├── docked.json                  ~636 KB
│   ├── in_space.json                ~1177 KB
│   ├── with_route.json              ~1152 KB
│   ├── with_context_menu_gate.json  ~1169 KB
│   └── with_context_menu_station.json ~1162 KB
├── check.py             samples/*.json → печать полей
├── README.md            как запустить
├── PROJECT_STATE.md     (этот файл)
├── ABYSS-STAGE-1.md     аналитика Бездны Этап 1 (Kestrel)
├── REFACTOR-PLAN.md     план разбиения parser.py
├── alternate-ui-static\alternate-ui.html
├── openspec\
├── lib\                 (DLL)
├── Sanderling-main\     (исходники)
└── .gitignore
```

**Статусы:**
| Файл | Статус |
|---|---|
| `core/__init__.py`, `state.py`, `parser.py` | ✅ готовы (Phase 1+2 + context_menus) |
| `tools/capture.py`, `tools/debug.py`, `tools/inspect_menu.py` | ✅ работают live |
| `check.py` | ✅ работает (печатает context_menus, route markers) |
| `samples/docked.json`, `in_space.json`, `with_route.json`, `with_context_menu_gate.json`, `with_context_menu_station.json` | ✅ сняты |
| `README.md`, `PROJECT_STATE.md`, `ABYSS-STAGE-1.md`, `REFACTOR-PLAN.md` | ✅ готовы |
| `samples/with_targets.json`, `with_inventory.json` | ⏳ нужно снять (для Бездны) |

---

## ✅✅ СВЯЗКА РАБОТАЕТ END-TO-END (проверено live)

### `docked.json` (PID 11540, EN, в доке)
```
ship_ui: False          ← норма, ShipUI в доке не отрисовывается
station: True
  undock: True
  abort: False
overviews: 0
system: Mettle sec: 100
route markers: 0
context_menus: 0
```

### `in_space.json` (PID 11540, EN, в космосе)
```
ship_ui: True
  hp: 100 100 100
  cap: 100
  modules: 3
  maneuver: None
station: False
overviews: 1
  entries: 19
system: Mettle sec: 100
route markers: 0
context_menus: 0
```

### `with_route.json` (PID 9492, EN, в космосе с активным маршрутом)
```
ship_ui: True
  hp: 100 100 100
  cap: 100
  modules: 3
station: False
overviews: 1
  entries: 14
system: Mettle sec: 100
route markers: 18          ← ⭐ parse_info_panel_route работает
context_menus: 0
```

### `with_context_menu_gate.json` (PID 10140, ПКМ по первой иконке маршрута — Stargate)
```
route markers: 18
context_menus: 1
  menu at DisplayRegion(x=121, y=318, width=276, height=218)
    entry: Jump Through Stargate      ← ⭐ ПКМ по gate
    entry: Show Info
    entry: Set Destination
    entry: Add Waypoint
    entry: Save Location...
    entry: Show on Map
    entry: Show in Mapbrowser (Solar System)
    entry: Avoid Gallant (Solar System)
```

### `with_context_menu_station.json` (PID 10140, ПКМ по последней иконке — Station)
```
route markers: 1
context_menus: 1
  menu at DisplayRegion(x=120, y=318, width=241, height=288)
    entry: Approach
    entry: Orbit (1 000 m)
    entry: Dock                        ← ⭐ ПКМ по station
    entry: Look at
    entry: Look At My Ship
    entry: Lock Target
    entry: Show Info
    entry: Save Location...
    entry: Remove Station from Overview
    entry: Remove Waypoint
```

**Вывод:** `DLL → json.loads → parser.py → state.py → check.py` работает. `parse_info_panel_route` и `parse_context_menus` — подтверждены live. **Автопилот уже имеет все данные для warp/dock через route.**

---

## ✅ Phase 1+2 парсера — реализовано (полностью проверено live)

- **0:** `parse_from_json_dict`, `parse_from_json_file`.
- **1–3:** `_to_int` (в т.ч. `int_low32`), `_to_float`, `_to_bool`, `get_display_text` (включая Link), `get_color_percent`, `get_rotation`, `get_opacity`.
- **4–6:** `DisplayRegion`, `subtract_region_from_region`, `as_ui_tree_node_with_display_region` (occlusion), `list_descendants_with_display_region`.
- **7:** `parse_number_truncating…`, `parse_overview_entry_distance_in_meters_from_text`.
- **8:** `parse_ship_ui_from_ui_tree_root` (HP, cap, indication, modules, heat).
- **9:** `parse_info_panel_container_from_ui_root` (location, route, agent missions, icons).
- **10:** `parse_overview_window`, `parse_overview_window_entry`.
- **11–13:** `parse_selected_item_window`, `parse_station_window`, `parse_neocom`, `parse_layer_abovemain`.
- **12.5:** `parse_context_menus_from_ui_tree_root` ⭐ **новое** — `LayerCore name='l_menu'` → `ContextMenu name='menuview'` → `MenuEntryView` (text из `TextBody`).
- **14:** `parse_user_interface_from_ui_tree`.

**Структура контекстного меню (подтверждена live):**
```
LayerCore  name='l_menu'
  └── ContextMenu  name='menuview'
        └── MenuEntryView  name='context_menu_<Text>'
              └── TextBody  ← текст пункта (локализованный)
```

**Тексты для автопилота:**
| Что | Текст меню |
|---|---|
| Промежуточная точка (Stargate) | `Jump Through Stargate` |
| Промежуточная точка (BM) | `Warp to Within 0 m` (не проверено, ожидается) |
| Последняя точка (Station) | `Dock` |

**Логика выбора в автопилоте:** ПКМ по первому маркеру маршрута. Если в меню есть `Dock` — это станция (последняя точка). Иначе `Jump Through Stargate` / `Warp to Within 0 m`.

**Ограничения Phase 1+2:**
- `module_buttons: 3` — зависит от корабля (на боевом будет 8+).
- `entries_headers` Overview на Sisi — не проверялись на боевых целях (только на пустом Overview).
- BM-маршрут (`Warp to Within 0 m`) не проверен — нужен отдельный сэмпл.

---

## ✅ Аналитика Бездны — Этап 1 (кратко)

**Полный документ:** `ABYSS-STAGE-1.md`.

- **Kestrel** (ракетный фрегат), фит ~4.4M ISK, DPS 82 (120 с T2 launchers), танк 33 EHP/s, ~800k SP.
- **T0 Tranquil, филамент Dark.** Доход ~12–25M ISK/ч.
- **Курс — только ракеты** (missiles). Дроны не рассматриваем. `parse_drones_window` **не нужен**.
- Прогрессия: **Kestrel (T0) → Corax/Hookbill (T1) → Caracal → CNI → Cerberus**.
- **В Бездне нельзя варпать.** Выживание через приоритизацию, кайтинг (orbit 1 км / `Devoted Hunter` 500 м / кайтинг 10 км), перегрев при угрозе, **выход через кондуит**.
- Логика из `tehbot` (`obj_PrioritizedTargets`, `FightOrFlight`, `AutoModule`) + EVE Uni + форумы. Реализация — Sanderling + PyAutoGUI.

**Пререквизиты (готовит человек):** филаменты Dark T0, две «зелёные» букмарки (Станция + Safe Spot), боезапас, Kestrel фичен в доке.

---

## ⏳ Phase 3 — оставшиеся парсеры

**Сделано:**
- ✅ `parse_context_menus` (было в Phase 3, сделано раньше для автопилота)

**Осталось (для Бездны):**

| Приоритет | Парсер | Зачем |
|---|---|---|
| 1 | `parse_targets` | Приоритизация целей в баре |
| 2 | `parse_overview_windows` (расширить) | Типы целей (`Skybreaker`, `Devoted Hunter`), дистанции |
| 3 | `parse_inventory_windows` | Филаменты, аммо, карго |
| 4 | `parse_module_button_tooltip` | `optimalRange` |
| 5 | `parse_heat_status_tooltip` | Heat status (перегрев) |
| ❌ | ~~`parse_drones_window`~~ | Не нужен (курс — ракеты) |

**Сэмплов нужных состояний нет** — ни публично, ни в репах Viir. Снимаем свои.

### Как снимать (проверенный `capture.py`)

```powershell
cd D:\develop\eve
$env:PYTHONNET_RUNTIME = "coreclr"
Get-Process exefile | Select-Object Id, MainWindowTitle   # PID
```

| Сэмпл | Действие в EVE | Команда |
|---|---|---|
| `with_targets.json` | залочить 3–4 цели (Ctrl+клик) | `python tools\capture.py <PID> samples\with_targets.json` |
| `with_inventory.json` | открыть Inventory (Alt+T) → карго | `python tools\capture.py <PID> samples\with_inventory.json` |

После каждого — `python tools\debug.py samples\<файл>.json` → Top-25 типов → убедиться, что `TargetInBar` / `InventoryPrimary` реально в дереве.

---

## ⚠️ Про гайд Sanderling (`how-to-collect-samples...`)

Гайд **не про наш сценарий**. Он про снятие **сырых слепков процесса** (ZIP с дампом памяти + скриншоты) для разработчиков Sanderling, чтобы чинили offsets. Нам это не нужно — DLL уже работает, отдаёт валидный JSON. `capture.py` — правильный инструмент. Гайд пригодится **только если CCP сломает offsets** после патча.

---

## ⚠️ Главный технический риск

**Слой действий через `pydirectinput` (не PyAutoGUI) — исследовательская часть.**
- Никто в референсах не делал этого через `pydirectinput` — все через ISXEVE (API) или прямую инъекцию. Мы — первые в этой нише.
- Попадёт ли клик в кнопку при разном разрешении / UI scale?
- Успеет ли EVE отрисовать UI до клика?
- Работает ли Ctrl+клик по Overview стабильно?
- Работает ли Shift+клик (перегрев)?
- **Если слой не заработает — проект стопорится.**

**Митигация:** отлаживать на `packs/autopilot` (дешёвые ошибки), **не на Бездне**. PyAutoGUI — fallback.

**Другие риски:**
- PID/root_addr меняются → переподключение не спроектировано.
- Stuck detection → не спроектировано.
- Death handling → только «→ Critical».

**Аккаунт — не риск.** Тестовый, бесплатный, бан не критичен.

---

## ⏳ Точка продолжения

1. `git add core\ tools\ check.py README.md PROJECT_STATE.md ABYSS-STAGE-1.md REFACTOR-PLAN.md` → commit → push.
2. **Следующий шаг — `core/action.py`** (пока отложен по решению от 2026-12-07). Когда вернёмся:
   - `core/action.py` — декларативные Action (`ClickAt`, `RightClickAt`, `ClickInContextMenu`, `KeyPress`, `KeyHold`, `NoOp`, `Sequence`, `VK`).
   - `core/pack.py` — Protocol `tick(gs) -> List[Action]`.
   - `core/actuator.py` — на `pydirectinput` + задержки 50–150 мс.
   - `core/source.py` — `SanderlingSource(pid)` / `MockSource(path)`.
   - `core/runtime.py` — цикл `snapshot → pack.tick → execute`.
3. **(Опционально)** Разбить `parser.py` → `core/parser/` по `REFACTOR-PLAN.md`.
4. **`packs/autopilot`** — HFSM: `Docked → Undocking → WarpToNextRouteMarker → Docking`. Логика:
   - Docked: клик `station_window.undock_button`.
   - Undocking: ждать, пока `station_window == None` и `ship_ui != None`.
   - InSpace + route: ПКМ по первому `route_element_marker` → `ClickInContextMenu("Dock")` если последний, иначе `"Jump Through Stargate"` / `"Warp to Within 0 m"`.
   - Warping: ждать `ship_ui.indication.maneuver_type == "Warp"`.
   - Docking: ждать `station_window != None`.
5. Phase 3 остальное: `parse_targets`, `parse_overview_windows` (расширить), `parse_inventory_windows`, `parse_module_button_tooltip`.
6. `packs/abyss` (Kestrel T0 Dark).
7. Параллельно — `tests/contract/test_gamestate_invariants.py`.

---

## 🧭 HFSM Бездны (см. ABYSS-STAGE-1.md)
```
Docked → Undocking → WarpToSafeSpot → ActivatingFilament →
InAbyssCombat:
  ├─ PrioritizeTargets (Skybreaker > Devoted Hunter > LANCE > ближайший)
  ├─ MaintainRange (orbit 1 км / Devoted Hunter 500 м / кайтинг 10 км)
  ├─ ManageModules (перегрев при угрозе)
  ├─ EmergencyExit (подход к кондуиту при провале)
  ├─ ReloadingAmmo
  └─ Looting
→ ActivatingConduit → WarpToStation → Docking → Docked
```

---

## 📚 Референсы (`D:\develop\`, вне git)
| Папка | Что |
|---|---|
| `viir-bots` | Elm-эталон парсера + автопилот (главный референс) |
| `tehbot` | Логика Бездн (`Abyssal.iss`, `obj_PrioritizedTargets`, `FightOrFlight`, `AutoModule`, `NPCData.xml`) |
| `a-bot` | Архитектура на Sanderling |
| `sanderling-upstream` | Свежие offsets, исходники ядра |
| `eve-cv-bot` | Альтернатива через CV (резерв) |

**Данные для Бездны:**
- **Имена NPC** — `tehbot/NPCData.xml`, EVE University Wiki.
- **Составы спавнов T0** — EVE University Wiki.
- **Имена объектов** (Cache, Wreck, Conduit) — из наших сэмплов в Бездне.

---

## ⚠️ PowerShell-ловушки
- Многострочные блоки выполняются в обратном порядке → по одной, ждать `PS>`.
- here-string `@'...'@` ломает порядок → файлы через `notepad`.
- `Select-Object FullName` обрезает `...` → `ForEach-Object { "$($_.FullName)" }`.
- `$dir` задавать **до** `Get-ChildItem`/`Select-String`.
- `-Filter` с массивом не работает → `ForEach-Object` по одному.
- `dotnet build/publish` — указывать `.csproj` явно (рядом `.slnx`).
- `.ps1` в UTF-8.
- Копипаст теряет заглавные (`Get-Process` → `et-rocess`) — набирать руками.
- Скрипты в `tools\` должны делать `sys.path.insert(0, str(Path(__file__).resolve().parent.parent))` **до** `from core.parser import ...`.

---

## 🗣️ Быстрый старт
```powershell
cd D:\develop\eve
$env:PYTHONNET_RUNTIME = "coreclr"
dsh web
openspec --version    # 2.3.0
dsh --version         # 0.2.3-alpha.2
Get-Process exefile | Select-Object Id, MainWindowTitle
python check.py samples\with_route.json
python check.py samples\with_context_menu_gate.json
python check.py samples\with_context_menu_station.json
```