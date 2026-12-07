# EVE Online Bot

Универсальная обвязка (рантайм) для ботов EVE Online: чтение памяти через **Sanderling**, нормализованный контракт `GameState`, сменные пакеты поведения поверх общего ядра. Стек: Sanderling (память) + DeepSeek (LLM-планировщик) + OpenSpec (спеки). Первые пакеты: автопилот → Бездна.

**Текущий статус:** связка `DLL → JSON → parser → state` проверена end-to-end на живом клиенте. Phase 1+2 парсера + `parse_context_menus` готовы и подтверждены live. **Слой действий `pydirectinput` доказан спайком (шаги 1–5, live): координаты из `total_display_region` совпадают с экранными 1:1, клик Undock, ПКМ по маркеру маршрута, клик по пункту меню — работают. Автопилот v0 (цикл undock → route → dock) летает, но медленный.** Следующий шаг — автопилот v1 (быстрый `fast_tick` + учёт `maneuver`), затем `core/action.py` и переход к Бездне.

**Курс Бездны:** только ракетные корабли (missiles). Дроны не рассматриваем. Подробности — `ABYSS-STAGE-1.md`.

**Документы:**
- `README.md` (этот файл) — как запустить.
- `PROJECT_STATE.md` — состояние кода, прогресс, точка продолжения.
- `ABYSS-STAGE-1.md` — аналитика Бездны Этап 1 (Kestrel, T0 Dark, ракетный путь).
- `REFACTOR-PLAN.md` — план разбиения `parser.py` на `core/parser/`.

---

## Структура

```
D:\develop\eve\
├── core\                      # ядро (не зависит от packs/)
│   ├── __init__.py            # пустой
│   ├── state.py               # контракт ParsedUserInterface (1:1 с Elm Viir)
│   └── parser.py              # dict → ParsedUserInterface
├── tools\
│   ├── capture.py             # PID → samples/*.json (через clr.AddReference)
│   ├── debug.py               # Counter типов, LobbyWnd, InfoPanel
│   ├── inspect_menu.py        # структура контекстного меню
│   ├── spike_click.py         # шаг 1: координаты окна EVE + кнопки Undock
│   ├── spike_hover.py         # шаг 2: наведение мыши на Undock
│   ├── spike_click2.py        # шаг 3: клик Undock + проверка через память
│   ├── spike_route.py         # шаг 4: ПКМ по маркеру + клик по пункту меню
│   └── spike_autopilot.py     # шаг 5: цикл undock → route → dock (v0)
├── samples\                   # сэмплы деревьев (вне git)
│   ├── docked.json
│   ├── in_space.json
│   ├── with_route.json
│   ├── with_context_menu_gate.json
│   └── with_context_menu_station.json
├── check.py                   # samples/*.json → печать полей GameState
│
├── alternate-ui-static\       # статический просмотрщик дерева (alternate-ui.html)
├── lib\                       # read-memory-64-bit.dll + зависимости (pythonnet)
├── Sanderling-main\           # исходники Sanderling
├── openspec\                  # планирование (OpenSpec)
│
├── README.md                  # этот файл
├── PROJECT_STATE.md           # состояние кода
├── ABYSS-STAGE-1.md           # аналитика Бездны Этап 1 (Kestrel)
└── REFACTOR-PLAN.md           # план разбиения parser.py
```

**В git:** `core/`, `tools/`, `check.py`, `README.md`, `PROJECT_STATE.md`, `ABYSS-STAGE-1.md`, `REFACTOR-PLAN.md`, `.gitignore`, `openspec/`, `alternate-ui-static/alternate-ui.html`.

**Вне git:** `lib/`, `Sanderling-main/`, `samples/*.json`, `__pycache__/`, `.venv/`, `.vscode/`, `*.log`.

---

## Архитектура

```
DLL Sanderling → core/source.py → core/parser.py → core/state.py (GameState)
                                                        ↓
                                              packs/autopilot, packs/abyss
                                                        ↓
                                                    core/action.py → actuator
```

- Верхний уровень — **HFSM** (`Docked → InSpace → InAbyss → Critical`), внутри — **Behavior Tree**.
- **LLM никогда не выдаёт Action** — только выбор пакета/цели.
- `core/state.py` — контракт (dataclass'ы, 1:1 с Elm `ParsedUserInterface`). Без логики, только stdlib.
- `core/parser.py` — единственный мост: `dict` → `ParsedUserInterface`. Не импортирует `lib/`.
- `core/source.py` — единственная точка соприкосновения с DLL (`SanderlingSource` / `MockSource`). Пока не создан.
- Один парсер, все поля `Optional`. Состояние определяется по полям, не по файлам:
  ```python
  if ui.station_window and ui.station_window.undock_button: "Docked"
  elif ui.ship_ui:                                          "InSpace"
  ```

---

## Окружение

- **Windows 10 LTSC x64**
- **.NET SDK 10.0.404** + рантаймы 6.0.36, 8.0.34, 10.0.15 (`C:\Program Files\dotnet`)
- **Python 3.15.2** + `pythonnet` 3.2.1 + `pydirectinput` 1.0.4
- **Node.js 26.13.1**, npm 11.20, pnpm 12.23
- **Git 2.56**, VS Code 1.148 (Visual Studio удалена)
- **DSH CLI** `@deepseek-ai/dsh@0.2.3-alpha.4` (`dsh web` → http://127.0.0.1:3080/)
- **OpenSpec CLI** 2.3.0
- **Клиент EVE:** EN (на RU `<localized>` ломает тексты кнопок и систему)

### Переменные окружения (User-env)

| Переменная | Значение |
|---|---|
| `DOTNET_ROOT` | `C:\Program Files\dotnet` |
| `PYTHONNET_RUNTIME` | `coreclr` |

В каждой новой сессии PowerShell:
```powershell
$env:PYTHONNET_RUNTIME = "coreclr"
```

---

## Быстрый старт

```powershell
cd D:\develop\eve
$env:PYTHONNET_RUNTIME = "coreclr"
dsh web
openspec --version    # 2.3.0
dsh --version         # 0.2.3-alpha.4
```

### Снять сэмпл и проверить парсер

1. Запустить EVE (Sisi), узнать PID:
   ```powershell
   Get-Process exefile | Select-Object Id, MainWindowTitle
   ```

2. Снять дерево (в доке):
   ```powershell
   python tools\capture.py <PID> samples\docked.json
   ```

3. Переключиться в EVE, выйти в космос, снять ещё раз:
   ```powershell
   python tools\capture.py <PID> samples\in_space.json
   ```

4. Проверить:
   ```powershell
   python check.py samples\docked.json
   python check.py samples\in_space.json
   ```

**Ожидаемо:**

| | docked.json | in_space.json |
|---|---|---|
| `ship_ui` | False (норма) | **True** |
| `station` | **True** | False |
| `undock` | **True** | — |
| `hp` | — | 100/100/100 |
| `overviews` | 0 | ≥1 |
| `system` | Mettle sec 100 | Mettle sec 100 |
| `context_menus` | 0 | 0 |

Если `ship_ui: False` в космосе или `TypeError` — прогнать `python tools\debug.py samples\in_space.json` и посмотреть реальные `pythonObjectTypeName`.

### Снять сэмпл с маршрутом (для автопилота)

1. В EVE: установить маршрут (2+ точки, последняя — станция), выйти в космос.

2. Снять маршрут:
   ```powershell
   python tools\capture.py <PID> samples\with_route.json
   python check.py samples\with_route.json
   ```
   **Ожидаемо:** `route markers: >0`.

3. ПКМ по **первой** иконке маршрута (Stargate), меню открылось, мышь не двигать:
   ```powershell
   python tools\capture.py <PID> samples\with_context_menu_gate.json
   python check.py samples\with_context_menu_gate.json
   ```
   **Ожидаемо:** `context_menus: 1`, `entry: Jump Through Stargate`.

4. ПКМ по **последней** иконке (Station), меню открылось, мышь не двигать:
   ```powershell
   python tools\capture.py <PID> samples\with_context_menu_station.json
   python check.py samples\with_context_menu_station.json
   ```
   **Ожидаемо:** `context_menus: 1`, `entry: Dock`.

### Спайки слоя действий (pydirectinput) — пройдены

Проверяют, что клики через `pydirectinput` попадают в UI EVE. Все запускаются из корня проекта.

**Общее требование:** окно EVE в foreground, не borderless-hidden, разрешение 1600×1000 (или пересчитать координаты в `spike_*.py`). `DpiAwareness` и `SetForegroundWindow` внутри скриптов уже есть.

| Скрипт | Что делает | Команда |
|---|---|---|
| `spike_click.py` | печатает `rect` окна EVE и `total_display_region` кнопки Undock | `python tools\spike_click.py` |
| `spike_hover.py` | наводит курсор на Undock, проверка глазами | `python tools\spike_hover.py` |
| `spike_click2.py` | кликает Undock, проверяет `station → ship` через память | `python tools\spike_click2.py` |
| `spike_route.py` | ПКМ по первому маркеру + клик по пункту меню (один шаг) | `python tools\spike_route.py` |
| `spike_autopilot.py` | цикл undock → маршрут → dock (v0, медленный) | `python tools\spike_autopilot.py` |

**Результаты (live):**
- Окно EVE: `rect=(0,0,1600,1000)`, DPI 96. `DisplayRegion` = экранные пиксели 1:1.
- Undock: `(1314, 278, 260, 40)` → центр **(1444, 298)**. Клик работает.
- ПКМ по маркеру: меню появляется, координаты пунктов валидны, клик по `Dock`/`Jump Through Stargate` работает.
- Цикл v0: undock → ПКМ по маркеру → выбор пункта → wait → повтор. До конца маршрута не проверен (прерван вручную).

**Известные проблемы v0:** полный снапшот (`depth=999`) на каждой итерации ~20 с → автопилот медленный; нет учёта `maneuver=Warp/Jump` (кликает во время манёвра); слепой `sleep(4)`. Всё это — в v1.

### Просмотр дерева UI

```powershell
cd D:\develop\eve\alternate-ui-static
python -m http.server 8000
```
Firefox: `http://localhost:8000/alternate-ui.html` → **From file** → `samples\docked.json` (или любой сэмпл из `samples\`).

Живой режим (`From live game client process`) недоступен: PineVM (`pine.exe`) не работает (компиляция Elm падает по памяти). Удалён.

### Пересборка библиотеки Sanderling

```powershell
cd D:\develop\eve\Sanderling-main\implement\read-memory-64-bit
dotnet build .\read-memory-64-bit.csproj -c Release
dotnet publish .\read-memory-64-bit.csproj -c Release -r win-x64 --self-contained false -o D:\develop\eve\lib
```

`.csproj` (править только через `notepad`): `<OutputType>Library</OutputType>`, `<PlatformTarget>x64</PlatformTarget>`, `<TargetFramework>net10.0-windows</TargetFramework>`.

---

## API библиотеки (`read_memory_64_bit.EveOnline64`)

| Метод | Сигнатура |
|---|---|
| `EnumeratePossibleAddressesForUIRootObjectsFromProcessId` | `IImmutableList<ulong>(Int32 pid)` |
| `ReadUITreeFromAddress` | `UITreeNode(UInt64 addr, IMemoryReader, Int32 depth)` |
| `SerializeMemoryReadingNodeToJson` | `String(Object)` |
| `MemoryReaderFromLiveProcess` | `MemoryReader(Int32 pid)` — **обязателен**, без него `ReadUITreeFromAddress` падает |

### Загрузка DLL из Python — **только так**

`read_memory_64_bit` — это .NET-сборка, не Python-модуль. Без `clr` её не видно:

```python
import sys
sys.path.insert(0, r"D:\develop\eve\lib")
import clr
clr.AddReference(r"D:\develop\eve\lib\read-memory-64-bit.dll")
import read_memory_64_bit as r
```

Именно так делает `tools\capture.py`. `ModuleNotFoundError: No module named 'read_memory_64_bit'` без `clr.AddReference` — ожидаемо.

### Скорость

- Инициализация (поиск `UIRoot`) — **~20 с**, один раз.
- Тик (`ReadUITreeFromAddress(root, mem, 1..3)`) — **11–13 мс**, 12–37 КБ.
- Тик (`depth=20`) — **100–300 мс**.
- Полный дамп (`depth=999`) — **~20–26 с**, ~640 КБ (док) / ~1,2 МБ (космос).

`root_addr` меняется при релоге — `capture.py` подбирает сам (перебирает 16 кандидатов, берёт тот, где в дереве есть `l_main` или `ShipUI`).

---

## Что реализовано в парсере (Phase 1+2 + context_menus)

- **Дерево:** `parse_from_json_dict`, `parse_ui_tree_with_display_region_from_ui_tree`, `list_descendants_with_display_region`, `subtract_region_from_region` (occlusion).
- **Примитивы:** `_to_int` (в т.ч. `int_low32`), `_to_float`, `_to_bool`, `get_display_text` (включая Link-объект), `get_color_percent`, `get_rotation`, `get_opacity`.
- **ShipUI:** HP (`shieldGauge`/`armorGauge`/`structureGauge` через `_lastValue`), capacitor по `pmark`, `indication.maneuver_type` (Warp/Jump/Orbit/Approach + Korean), модули (`ShipSlot`/`ModuleButton`), heat gauges.
- **InfoPanel:** `current_solar_system_name`, `security_status_percent`, `InfoPanelRoute` (маркеры автопилота — **подтверждено live: 18 маркеров**), agent missions, icons.
- **Overview:** `parse_overview_window`, `parse_overview_window_entry` — `cells_texts`, `object_distance_in_meters`, `common_indications` (targeting/jamming/warp disrupting).
- **Station:** `undock_button`, `abort_undock_button` по тексту кнопки.
- **Context menus** ⭐: `parse_context_menus_from_ui_tree_root` — `LayerCore name='l_menu'` → `ContextMenu name='menuview'` → `MenuEntryView` (text из `TextBody`). **Подтверждено live: gate → `Jump Through Stargate`, station → `Dock`.**
- **Прочее:** `SelectedItemWindow.orbit_button`, `Neocom.clock`, `LayerAbovemain.quick_message`.

**Тексты пунктов меню (live, важно для автопилота):**
| Что | Точный текст |
|---|---|
| Stargate | `Jump Through Stargate` |
| Station | `Dock` |
| BM (warp-to) | `Warp to Within (0 m)` ← **скобки и пробел! матчить `startswith("Warp to Within")`** |

**Phase 3 (следующий шаг после автопилота):** `parse_targets` → `parse_overview_windows` (расширить) → `parse_inventory_windows` → `parse_module_button_tooltip` → `parse_heat_status_tooltip`. Подробности — `ABYSS-STAGE-1.md`.

**Не планируется:** `parse_drones_window` (курс — только ракеты, без дронов).

---

## Слой действий (pydirectinput) — что доказано

- **Координаты:** `DisplayRegion` из Sanderling (`ui_node.total_display_region`) совпадают с экранными пикселями **1:1** при DPI 96 / UI scale 100%. Поправок не нужно.
- **Фокус:** обязателен `SetForegroundWindow(hwnd)` перед кликом. Иначе DirectInput EVE игнорирует.
- **DPI awareness:** `ctypes.windll.shcore.SetProcessDpiAwareness(2)` + `SetProcessDPIAware()` в начале скрипта.
- **Задержки:** `moveTo → sleep(0.1) → click()` работает для Undock. Для ПКМ → меню нужно `sleep(0.6)` перед чтением меню.
- **`GetDpiForWindow`** живёт в **user32.dll** (не в shcore), и на некоторых сборках может отсутствовать — обернуть в try.

**Что НЕ проверено (риски для Бездны):**
- Ctrl+клик по Overview (targeting) — не проверяли.
- Shift+клик (перегрев) — не проверяли.
- Клик по модулям (`ShipUI.module_buttons`) — не проверяли.
- Другие разрешения / UI scale ≠ 1.0 — не проверяли.
- Скорость реакции на 20-мин таймере Бездны — не проверяли.

---

## Бездна — Этап 1 (кратко)

- **Корабль:** Kestrel (ракетный фрегат, ~4.4M ISK, DPS 82, танк 33 EHP/s, ~800k SP).
- **Tier:** T0 Tranquil, филамент **Dark**, доход ~12–25M ISK/ч.
- **Стратегия выживания:** в Бездне нельзя варпать — выживание через приоритизацию целей, кайтинг (orbit 1 км, `Devoted Hunter` 500 м), перегрев при угрозе, **выход через кондуит** при провале.
- **Логика:** портируется из `tehbot` (`obj_PrioritizedTargets`, `FightOrFlight`, `AutoModule`) + EVE Uni + форумы. Реализация — своя (Sanderling + `pydirectinput`, PyAutoGUI как fallback).

**Полный документ:** `ABYSS-STAGE-1.md`.

---

## Известные ограничения

- `module_buttons: 3` — зависит от корабля; проверить на боевом с 8+ модулями.
- `entries_headers` в Overview на Sisi могут отличаться от Elm-эталона — проверить `cells_texts` на боевых целях.
- RU-клиент не поддерживается: тексты кнопок и system-name приходят с `<localized>`-обёрткой.
- BM-маршрут (`Warp to Within 0 m`) — координаты/текст пункта подтверждены live (`Warp to Within (0 m)`), но сам warp-to-BM не гоняли.
- `parse_targets`, `inventory`, `tooltips` — не реализованы (Phase 3).
- `parse_drones_window` — **не планируется** (курс — ракеты).
- **Автопилот v0 медленный** (~25–40 с между действиями) — лечится в v1.

---

## Git

**GitHub:** https://github.com/rsuleimanov1992-afk/eve

Ветка `main`, синхронизировано с `origin/main`.

---

## Важно

### PowerShell-ловушки

- here-string `@'...'@` ломает порядок строк → файлы править только через `notepad`.
- Многострочные команды выполняются в обратном порядке → по одной, дожидаясь `PS>`.
- При копировании длинных команд **теряются первые буквы** (`Get-Process` → `et-rocess`) → вводить внимательно или набирать руками.
- `dotnet build/publish` в папке с `.csproj` + `.slnx` → указывать `.csproj` явно.
- `.ps1` сохранять в **UTF-8**, иначе кириллица ломает парсер.
- `$dir` задавать до `Get-ChildItem`/`Select-String`.
- `Select-Object FullName` обрезает вывод через `...` → `ForEach-Object { "$($_.FullName)" }`.

### PYTHONPATH для `tools\*.py`

Скрипты в `tools\` должны добавлять корень в `sys.path` **до** `from core.parser import ...`:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
```

Иначе `ModuleNotFoundError: No module named 'core'`.

### Точка продолжения

1. `git add core\ tools\ check.py README.md PROJECT_STATE.md ABYSS-STAGE-1.md REFACTOR-PLAN.md` → commit → push (убедиться, что `samples/*.json` и `spike_*.py` (если не нужны) в `.gitignore`).
2. **Автопилот v1** (следующий шаг):
   - `fast_tick(pid)` — `read_ui(depth=20)` + кэш `root_addr`, возвращает `{docked, ship, maneuver, markers}`. ~100–300 мс.
   - `full_dump(pid)` — `depth=999`, только перед кликом (для координат маркеров/меню).
   - Явные состояния: `maneuver in ("Warp","Jump")` → блок до завершения; после клика — ждать старта маневра.
   - Стоп: `docked && markers == 0`.
   - `Warp to Within*` матчить через `startswith`.
3. **`core/action.py`** — декларативные Action (`ClickAt`, `RightClickAt`, `ClickInContextMenu`, `KeyPress`, `NoOp`, `VK`). Затем `core/pack.py` → `core/actuator.py` (`pydirectinput`) → `core/source.py` → `core/runtime.py`.
4. **`packs/autopilot`** — HFSM: `Docked → Undocking → WarpToNextRouteMarker → Docking`.
5. **(Опционально)** Разбить `parser.py` → `core/parser/` по `REFACTOR-PLAN.md`.
6. **Phase 3** остальное: `parse_targets` → `parse_overview_windows` (расширить) → `parse_inventory_windows` → `parse_module_button_tooltip`.
7. `packs/abyss` по `ABYSS-STAGE-1.md` (Kestrel T0 Dark).
8. `tests/contract/test_gamestate_invariants.py`.

### Референсы (`D:\develop\`, вне git)

| Папка | Что |
|---|---|
| `viir-bots` | Elm-эталон парсера + автопилот (главный референс) |
| `tehbot` | Логика Бездн (`Abyssal.iss`, `obj_PrioritizedTargets`, `FightOrFlight`, `AutoModule`) |
| `a-bot` | Архитектура на Sanderling |
| `sanderling-upstream` | Свежие offsets, исходники ядра |
| `eve-cv-bot` | Альтернатива через CV (резерв) |
```