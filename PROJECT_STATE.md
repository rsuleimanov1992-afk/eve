# 📌 Состояние проекта (v12)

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
Spike кликов через pydirectinput → ✅ ПРОЙДЕН (v0 автопилота работает end-to-end)
Автопилот v1 (быстрый snapshot + учёт maneuver) → следующий шаг
core/action + actuator + source + runtime → после v1
    → packs/autopilot                            ← РАЗМИНКА (spike v0 уже летает)
    → packs/abyss (Kestrel T0 Dark)              ← ОСНОВНАЯ ЦЕЛЬ
```

**Почему автопилот первым:** отладка слоя действий в дешёвых условиях, проверка `SanderlingSource`/`Runtime`, фундамент для `packs/abyss`.

---

## ✅ Окружение (Windows 10 LTSC x64)
- Node.js 26.13.1, npm 11.20, pnpm 12.23, Corepack, Git 2.56, Python 3.15.2, VS Code 1.148.
- .NET SDK 10.0.404 + рантаймы 6.0.36 / 8.0.34 / 10.0.15 (+WindowsDesktop) в `C:\Program Files\dotnet\`.
- VS и Installer **удалены** — сборка через `dotnet build` (~1 с). Очищено ~1,34 ГБ в `C:\Users\adm`.
- User-env: `DOTNET_ROOT = C:\Program Files\dotnet`, `PYTHONNET_RUNTIME = coreclr`.
- В каждой новой сессии PowerShell: `$env:PYTHONNET_RUNTIME = "coreclr"`.

---

## ✅ Инструменты
- **DSH:** `@deepseek-ai/dsh@0.2.3-alpha.4` (alpha), `dsh web` → `http://127.0.0.1:3080/`.
  - Ошибки `[deepseek-account] response rejected` — косметические.
  - Откат: `npm install -g @deepseek-ai/dsh@0.2.2-rc.5` + `dsh plugin --profile web update`.
  - **DSH умеет ходить в интернет** (web_search/web_fetch, плагины dsh-browser и др.).
- **OpenSpec:** 2.3.0, 7 навыков в `~/.agents/skills`, команды `/openspec-*` работают.
- **API-ключ DeepSeek не куплен** — `platform.deepseek.com`, Model ID `deepseek-flash`, вводить в DSH → Settings → Models → DeepSeek.
- **PyDirectInput 1.0.4** установлен (`pip install pydirectinput`).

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
| `MemoryReaderFromLiveProcess` | `MemoryReader(Int32 pid)` — **обязателен**, без него `ReadUITreeFromAddress` падает |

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
- **Скорость:** init ~20 с, полный дамп (`depth=999`) ~20–26 с, тик `depth=1–3` → 11–13 мс, `depth=20` → 100–300 мс, 12–37 КБ.

**Структура `UIRoot` (EN, Sisi):** `l_hint`, `l_dragging`, `l_menu`, `l_mloading`, `l_modal` (→ `SystemMenu`), `l_utilmenu`, `l_alwaysvisible`, `l_abovemain` (уведомления), `l_videoOverlay`, `l_infoBubble`, `l_main` (→ `ChatWindowStack`, **`LobbyWnd`**), `l_viewstate` (→ `HangarLayer`).

**Важно:** `info_panel_route` создаётся всегда (если InfoPanel есть), даже без маршрута — `route_element_marker` = `[]`.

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
│   ├── inspect_menu.py  структура контекстного меню
│   ├── spike_click.py   координаты окна + Undock (шаг 1)
│   ├── spike_hover.py   наведение мыши на Undock (шаг 2)
│   ├── spike_click2.py  клик Undock + проверка через память (шаг 3)
│   ├── spike_route.py   ПКМ по маркеру + клик по меню (шаг 4)
│   └── spike_autopilot.py  цикл undock → маршрут → dock (шаг 5)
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
| `tools/spike_click.py` … `spike_autopilot.py` | ✅ спайки пройдены (см. ниже) |
| `check.py` | ✅ работает |
| `samples/*.json` (5 штук) | ✅ сняты |
| `README.md`, `PROJECT_STATE.md`, `ABYSS-STAGE-1.md`, `REFACTOR-PLAN.md` | ✅ готовы |
| `samples/with_targets.json`, `with_inventory.json` | ⏳ нужно снять (для Бездны) |

---

## ✅✅ СВЯЗКА РАБОТАЕТ END-TO-END (проверено live)

Парсер (`docked` / `in_space` / `with_route` / `with_context_menu_gate` / `with_context_menu_station`) — см. предыдущую версию, без изменений.

---

## ✅✅ SPIKE КЛИКОВ — ПРОЙДЕН (шаги 1–5, live)

### Координатная модель (зафиксировать)
- Окно EVE: **borderless fullscreen 1600×1000**, `rect=(0,0,1600,1000)` — screen coords = client coords.
- DPI окна EVE = **96** (100%), Windows scaling = 100%.
- `DisplayRegion` из Sanderling **совпадает с экранными пикселями 1:1**, поправок на DPI/UI scale не нужно.
- `total_display_region` — экранная область; `self_display_region` — локальная относительно родителя.
- **`DisplayRegion` живёт в `ui_node.total_display_region`** для `InfoPanelRouteRouteElementMarker`, `ContextMenu`, `ContextMenuEntry`, `StationWindow.undock_button` — это `UITreeNodeWithDisplayRegion`, у него поля `total_display_region`, а не `region`.
- Центр кнопки: `(x + w//2, y + h//2)`.

### Шаг 1–2: координаты и наведение
- `Undock` кнопка: `total_display_region = (1314, 278, 260, 40)` → центр **(1444, 298)**.
- Курсор через `pydirectinput.moveTo(1444, 298)` — точно на кнопке. ✅
- Обязательно: `SetProcessDpiAwareness(2)` + `SetForegroundWindow(hwnd)` перед кликом. `GetDpiForWindow` живёт в **user32.dll** (не в shcore).

### Шаг 3: клик Undock
- `pydirectinput.moveTo(...) → sleep(0.1) → click()` → `station=True ship=False` → `station=False ship=True` через 5 с. ✅

### Шаг 4: ПКМ по маркеру маршрута + клик по меню
- ПКМ по `markers[0].ui_node.total_display_region` → через 0.8 с появляется `context_menu`. ✅
- Меню содержит пункты, координаты `entry.ui_node.total_display_region` работают. ✅
- Клик по пункту → меню закрывается (`context_menus: 0`), `maneuver: Warp`. ✅

**Важный нюанс текста пункта меню:** для станции пришло `'Warp to Within (0 m)'` — **со скобками и пробелом**. В автопилоте матчить по `startswith("Warp to Within")`, не по точному равенству.

### Шаг 5: автопилот v0 (цикл undock → route → dock)
- Прогон live: `[0] docked=True` → undock → `[1] ship=True markers=2` → ПКМ → `Jump Through Stargate` → `[2] maneuver=Warp` → … → `[3] markers=1` → ПКМ → `Jump Through Stargate` → `[4] maneuver=Warp`. Цикл до конца не проверен (прерван вручную).
- **Логика цикла работает**: undock, ПКМ по первому маркеру, выбор пункта, повтор.
- **Известные проблемы v0:**
  1. **Скорость.** Каждый `snapshot()` — `depth=999` (~20 с). Между действиями ~25–40 с вместо 1–2 с.
  2. **Нет учёта `maneuver`.** На итерации с `maneuver=Warp` цикл всё равно пытается ПКМ (меню не появляется, retry). Нужен блок на `maneuver in ("Warp","Jump")`.
  3. **Слепой `sleep(4)`** после клика — заменяется на polling состояния.
  4. **`esc` при отсутствии меню** — пока спайк, в v1 ретрай/диагностика.

**Вывод:** слой `pydirectinput` доказан, автопилот технически возможен. Требуется v1: быстрый `fast_tick` (кэш `root_addr`, `depth=20`) + `full_dump` только перед кликом + учёт состояний. Оценка v1 — 1 день.

---

## ✅ Phase 1+2 парсера — реализовано (без изменений)

- **0:** `parse_from_json_dict`, `parse_from_json_file`.
- **1–3:** `_to_int`, `_to_float`, `_to_bool`, `get_display_text`, `get_color_percent`, `get_rotation`, `get_opacity`.
- **4–6:** `DisplayRegion`, `subtract_region_from_region`, `as_ui_tree_node_with_display_region`, `list_descendants_with_display_region`.
- **7:** `parse_number_truncating…`, `parse_overview_entry_distance_in_meters_from_text`.
- **8:** `parse_ship_ui_from_ui_tree_root`.
- **9:** `parse_info_panel_container_from_ui_root`.
- **10:** `parse_overview_window`, `parse_overview_window_entry`.
- **11–13:** `parse_selected_item_window`, `parse_station_window`, `parse_neocom`, `parse_layer_abovemain`.
- **12.5:** `parse_context_menus_from_ui_tree_root`.
- **14:** `parse_user_interface_from_ui_tree`.

**Структура контекстного меню (live):**
```
LayerCore  name='l_menu'
  └── ContextMenu  name='menuview'
        └── MenuEntryView  name='context_menu_<Text>'
              └── TextBody
```

**Тексты для автопилота (live-подтверждено):**
| Что | Точный текст |
|---|---|
| Stargate | `Jump Through Stargate` |
| Station | `Dock` |
| BM (warp-to) | `Warp to Within (0 m)` ← **скобки! матчить `startswith("Warp to Within")`** |

---

## ✅ Аналитика Бездны — Этап 1 (без изменений)
См. `ABYSS-STAGE-1.md`. Kestrel, T0 Tranquil Dark, ракеты, кайтинг, перегрев, выход через кондуит.

---

## ⏳ Phase 3 — оставшиеся парсеры (для Бездны)
| Приоритет | Парсер | Зачем |
|---|---|---|
| 1 | `parse_targets` | Приоритизация целей |
| 2 | `parse_overview_windows` (расширить) | Типы/дистанции целей |
| 3 | `parse_inventory_windows` | Филаменты, аммо, карго |
| 4 | `parse_module_button_tooltip` | `optimalRange` |
| 5 | `parse_heat_status_tooltip` | Перегрев |
| ❌ | `parse_drones_window` | Не нужен |

**Сэмплов нет** — снимаем свои (`with_targets.json`, `with_inventory.json`) через `capture.py`.

---

## ⚠️ Главный технический риск — СНИЖЕН

~~Слой действий через `pydirectinput` — исследовательская часть.~~ **Доказан на spike (шаги 1–5).** Координаты 1:1, клики попадают, ПКМ→меню→клик работает, цикл автопилота живой.

**Остаточные риски:**
- **Другие разрешения / UI scale.** Проверено только на 1600×1000 / 100%. При смене разрешения — перепроверить spike 1–2 (смещения). Пока не блокер (тестовый аккаунт на одном мониторе).
- **Переподключение при смене PID / `root_addr`** (релог, рестарт клиента) — не спроектировано. В v1 `SanderlingSource` должен уметь переинициализироваться.
- **Stuck detection** — не спроектировано. В v1: таймауты по фазам + `esc`/перезаход.
- **Death handling** — только «→ Critical».
- **Скорость снапшота** — v0 ~20 с на полный дамп, блокирует реактивность. v1: `fast_tick` + кэш.

**Аккаунт — не риск.**

---

## ⏳ Точка продолжения

1. **Автопилот v1** (следующий шаг, 1 день):
   - `fast_tick(pid)` — `read_ui(depth=20)` + кэш `root_addr`, возвращает `{docked, ship, maneuver, markers}`. ~100–300 мс.
   - `full_dump(pid)` — `depth=999`, только перед кликом (координаты маркеров/меню).
   - Явные состояния: `Warp/Jump` → блокируемся до завершения; после клика — ждём старта маневра.
   - Стоп: `docked && markers == 0`.
   - `Warp to Within*` матчить через `startswith`.
   - См. черновик `spike_autopilot.py` (в текущей версии — уже почти v1, доработать).
2. **`core/action.py` + `core/pack.py` + `core/actuator.py` + `core/source.py` + `core/runtime.py`** (после v1, когда примитивы зафиксированы):
   - `Action`: `ClickAt`, `RightClickAt`, `ClickInContextMenu`, `KeyPress`, `KeyHold`, `NoOp`, `Sequence`, `VK`.
   - `Protocol tick(gs) -> List[Action]`.
   - `actuator` — `pydirectinput` + задержки 50–150 мс.
   - `SanderlingSource(pid)` / `MockSource(path)`.
   - `Runtime`: цикл `snapshot → pack.tick → execute`.
3. **`packs/autopilot`** — HFSM: `Docked → Undocking → WarpToNextRouteMarker → Docking`.
4. **(Опционально)** Разбить `parser.py` → `core/parser/` по `REFACTOR-PLAN.md`.
5. Phase 3: `parse_targets`, `parse_overview_windows` (расширить), `parse_inventory_windows`, `parse_module_button_tooltip`.
6. `packs/abyss` (Kestrel T0 Dark).

---

## 🧭 HFSM Бездны (см. ABYSS-STAGE-1.md)
```
Docked → Undocking → WarpToSafeSpot → ActivatingFilament →
InAbyssCombat:
  ├─ PrioritizeTargets (Skybreaker > Devoted Hunter > LANCE > ближайший)
  ├─ MaintainRange (orbit 1 км / Devoted Hunter 500 м / кайтинг 10 км)
  ├─ ManageModules (перегрев при угрозе)
  ├─ EmergencyExit
  ├─ ReloadingAmmo
  └─ Looting
→ ActivatingConduit → WarpToStation → Docking → Docked
```

---

## 📚 Референсы (`D:\develop\`, вне git)
| Папка | Что |
|---|---|
| `viir-bots` | Elm-эталон парсера + автопилот |
| `tehbot` | Логика Бездн |
| `a-bot` | Архитектура на Sanderling |
| `sanderling-upstream` | Offsets, исходники ядра |
| `eve-cv-bot` | Альтернатива через CV (резерв) |

---

## ⚠️ PowerShell-ловушки
- Многострочные блоки выполняются в обратном порядке → по одной.
- here-string `@'...'@` ломает порядок → файлы через `notepad`.
- `Select-Object FullName` обрезает `...` → `ForEach-Object { "$($_.FullName)" }`.
- `$dir` задавать **до** `Get-ChildItem`.
- `-Filter` с массивом не работает → `ForEach-Object` по одному.
- `dotnet build/publish` — указывать `.csproj` явно.
- `.ps1` в UTF-8.
- Копипаст теряет заглавные — набирать руками.
- Скрипты в `tools\` делают `sys.path.insert(0, str(Path(__file__).resolve().parent.parent))` **до** `from core.parser import ...`.
- **`SetForegroundWindow`** обязателен перед кликом, иначе DirectInput EVE игнорирует.
- **`GetDpiForWindow`** — в **user32.dll**, не shcore.
- **`MemoryReaderFromLiveProcess(pid)`** — обязателен для `ReadUITreeFromAddress`.

---

## 🗣️ Быстрый старт
```powershell
cd D:\develop\eve
$env:PYTHONNET_RUNTIME = "coreclr"
dsh web
openspec --version    # 2.3.0
dsh --version         # 0.2.3-alpha.4
Get-Process exefile | Select-Object Id, MainWindowTitle
python check.py samples\with_route.json
python tools\spike_autopilot.py         # v0 (медленный, но работает)
```