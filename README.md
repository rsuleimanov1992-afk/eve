# EVE Online Bot

Универсальная обвязка (рантайм) для ботов EVE Online: чтение памяти через **Sanderling**, нормализованный контракт `GameState`, сменные пакеты поведения поверх общего ядра. Стек: Sanderling (память) + DeepSeek (LLM-планировщик) + OpenSpec (спеки). Первые пакеты: автопилот → Бездна.

**Текущий статус:** 
- ✅ Связка `DLL → parser → state` — проверена live.
- ✅ Phase 1+2 парсера + `parse_context_menus` — готовы, live.
- ✅ Слой действий `pydirectinput` — доказан спайком (шаги 1–5, live): координаты из `total_display_region` = экранные пиксели 1:1.
- ✅ **Core layer** (`action` + `pack` + `actuator` + `source` + `runtime`) — готов, протестирован mock + live.
- 🔄 **Автопилот v0** (spike) летает, но медленный (depth=999 на каждом тике).
- ⏳ **Следующий шаг** — `packs/autopilot` v1 (формальный пакет на core-слое): `fast_tick` (depth=15/20) + учёт `maneuver` + таймауты.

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
│   ├── parser.py              # dict → ParsedUserInterface
│   ├── action.py              # Action-данные (NoOp, ClickAt, RightClickAt,
│   │                          #   KeyPress, KeyHold, Sequence, VK)
│   ├── pack.py                # Protocol tick(gs) -> List[Action]
│   ├── actuator.py            # MockActuator + PyDirectInputActuator
│   ├── source.py              # SanderlingSource (live, depth=15) + MockSource
│   └── runtime.py             # цикл snapshot → pack.tick → execute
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
├── alternate-ui-static\       # статический просмотрщик дерева
├── lib\                       # read-memory-64-bit.dll + зависимости
├── Sanderling-main\           # исходники Sanderling
├── openspec\                  # планирование
│
├── README.md
├── PROJECT_STATE.md
├── ABYSS-STAGE-1.md
└── REFACTOR-PLAN.md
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
                                                    core/action.py → core/actuator.py
```

- Верхний уровень — **HFSM** (`Docked → InSpace → InAbyss → Critical`), внутри — **Behavior Tree**.
- **LLM никогда не выдаёт Action** — только выбор пакета/цели.
- **`core/state.py`** — контракт (dataclass'ы, 1:1 с Elm `ParsedUserInterface`). Без логики, только stdlib.
- **`core/parser.py`** — единственный мост: `dict` → `ParsedUserInterface`. Не импортирует `lib/`.
- **`core/source.py`** — единственная точка соприкосновения с DLL (`SanderlingSource` / `MockSource`). ✅ готов.
- **`core/action.py`** — декларативные Action (данные). Пакеты возвращают `List[Action]`.
- **`core/pack.py`** — Protocol `tick(gs) -> List[Action]`.
- **`core/actuator.py`** — исполнение (`MockActuator` для тестов, `PyDirectInputActuator` для live). Не знает про `GameState`, только про экран.
- **`core/runtime.py`** — цикл `snapshot → pack.tick → execute` с обработкой ошибок (session change, релог).
- **Один парсер, все поля `Optional`.** Состояние по полям, не по файлам:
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

### Снять сэмпл с маршрутом (для автопилота)

1. В EVE: установить маршрут (2+ точки, последняя — станция), выйти в космос.
2. Снять:
   ```powershell
   python tools\capture.py <PID> samples\with_route.json
   python check.py samples\with_route.json
   ```
   **Ожидаемо:** `route markers: >0`.

3. ПКМ по первой иконке маршрута (Stargate):
   ```powershell
   python tools\capture.py <PID> samples\with_context_menu_gate.json
   python check.py samples\with_context_menu_gate.json
   ```
   **Ожидаемо:** `context_menus: 1`, `entry: Jump Through Stargate`.

4. ПКМ по последней иконке (Station):
   ```powershell
   python tools\capture.py <PID> samples\with_context_menu_station.json
   python check.py samples\with_context_menu_station.json
   ```
   **Ожидаемо:** `context_menus: 1`, `entry: Dock`.

### Проверить core layer (без EVE)

```powershell
python -c "from core.source import MockSource; from core.runtime import Runtime; from core.actuator import MockActuator; print('core OK')"
```

### Спайки слоя действий (pydirectinput)

| Скрипт | Что делает |
|---|---|
| `spike_click.py` | координаты окна EVE + `total_display_region` Undock |
| `spike_hover.py` | наведение на Undock (глазами) |
| `spike_click2.py` | клик Undock + проверка `station → ship` |
| `spike_route.py` | ПКМ по маркеру + клик по пункту меню |
| `spike_autopilot.py` | v0 цикл undock → route → dock (медленный) |

**Требования:** окно EVE в foreground, DPI 100%, разрешение 1600×1000 (или пересчитать координаты).

**Результаты (live):**
- Окно EVE: `rect=(0,0,1600,1000)`, DPI 96. `DisplayRegion` = экранные пиксели 1:1.
- Undock: `(1314, 278, 260, 40)` → центр **(1444, 298)**. Клик работает.
- ПКМ по маркеру → меню → клик по пункту — работает.
- v0 цикл: undock → ПКМ по маркеру → выбор пункта → wait → повтор. До конца маршрута не проверен.

**Известные проблемы v0:** depth=999 на каждой итерации ~20 с (медленно); нет учёта `maneuver=Warp/Jump`; `sleep(4)` слепой. Всё в v1.

### Просмотр дерева UI

```powershell
cd D:\develop\eve\alternate-ui-static
python -m http.server 8000
```
Firefox: `http://localhost:8000/alternate-ui.html` → **From file** → `samples\docked.json`.

Живой режим недоступен: PineVM (`pine.exe`) не работает.

### Пересборка библиотеки Sanderling

```powershell
cd D:\develop\eve\Sanderling-main\implement\read-memory-64-bit
dotnet build .\read-memory-64-bit.csproj -c Release
dotnet publish .\read-memory-64-bit.csproj -c Release -r win-x64 --self-contained false -o D:\develop\eve\lib
```

---

## API библиотеки (`read_memory_64_bit.EveOnline64`)

| Метод | Сигнатура |
|---|---|
| `EnumeratePossibleAddressesForUIRootObjectsFromProcessId` | `IImmutableList<ulong>(Int32 pid)` |
| `ReadUITreeFromAddress` | `UITreeNode(UInt64 addr, IMemoryReader, Int32 depth)` |
| `SerializeMemoryReadingNodeToJson` | `String(Object)` |
| `MemoryReaderFromLiveProcess` | `MemoryReader(Int32 pid)` — **обязателен** |

### Загрузка DLL из Python — **только так**

```python
import sys
sys.path.insert(0, r"D:\develop\eve\lib")
import clr
clr.AddReference(r"D:\develop\eve\lib\read-memory-64-bit.dll")
import read_memory_64_bit as r
```

### Скорость

- Инициализация (поиск `UIRoot`) — **~20 с**, один раз.
- Тик `depth=1–3` — **11–13 мс**, 12–37 КБ.
- Тик `depth=15` — **~100–300 мс** (используется в `SanderlingSource` по умолчанию).
- Полный дамп `depth=999` — **~20–26 с**, ~640 КБ (док) / ~1,2 МБ (космос).

`root_addr` меняется при релоге — `capture.py` и `SanderlingSource` подбирают сами.

---

## Что реализовано в парсере (Phase 1+2 + context_menus)

- **Дерево, примитивы, ShipUI, InfoPanel, Overview, Station, Context menus** — всё работает, подтверждено live.
- **Context menus** ⭐: `LayerCore name='l_menu'` → `ContextMenu name='menuview'` → `MenuEntryView` (text из `TextBody`).

**Тексты пунктов меню (live):**
| Что | Точный текст |
|---|---|
| Stargate | `Jump Through Stargate` |
| Station | `Dock` |
| BM (warp-to) | `Warp to Within (0 m)` ← **скобки! матчить `startswith("Warp to Within")`** |

**Phase 3 (после автопилота):** `parse_targets` → `parse_overview_windows` (расширить) → `parse_inventory_windows` → `parse_module_button_tooltip` → `parse_heat_status_tooltip`.

**Не планируется:** `parse_drones_window` (курс — ракеты).

---

## Core layer — что готово

| Файл | Что | Статус |
|---|---|---|
| `core/action.py` | `NoOp`, `ClickAt`, `RightClickAt`, `KeyPress`, `KeyHold`, `Sequence`, `VK` | ✅ mock OK |
| `core/pack.py` | `BehaviorPack` Protocol | ✅ |
| `core/actuator.py` | `MockActuator` (лог), `PyDirectInputActuator` (live) | ✅ mock + live OK |
| `core/source.py` | `SanderlingSource(pid, depth=15)`, `MockSource` | ✅ mock + live OK |
| `core/runtime.py` | Цикл `snapshot → tick → execute`, обработка ошибок | ✅ mock + live OK |

**Дизайн:**
- Pack возвращает `List[Action]` — **данные, не исполнение**. Actuator знает только экранные действия (`ClickAt(x, y)`), не знает про `GameState`.
- Семантика («Dock», «Warp to 0») — в **пакетах** через хелперы: `find_context_menu_entry(gs, "Dock")` → `ClickAt.at(entry.total_display_region)`.
- Это даёт: тесты без EVE (`MockActuator`), запись `List[Action]` в лог, чистую логику в пакетах.

---

## Слой действий (pydirectinput) — что доказано

- **Координаты:** `DisplayRegion` = экранные пиксели **1:1** при DPI 96 / UI scale 100%.
- **Фокус:** обязателен `SetForegroundWindow(hwnd)` перед кликом.
- **DPI awareness:** `SetProcessDpiAwareness(2)` + `SetProcessDPIAware()`.
- **Задержки:** `moveTo → sleep(0.1) → click()` для Undock; ПКМ → меню нужно `sleep(0.6)`.

**Что НЕ проверено (риски для Бездны):** Ctrl+клик по Overview, Shift+клик (перегрев), клики по модулям, другие разрешения, скорость реакции на 20-мин таймере.

---

## Бездна — Этап 1 (кратко)

- **Kestrel** (~4.4M ISK), T0 Tranquil **Dark**, доход ~12–25M ISK/ч.
- **В Бездне нельзя варпать.** Выживание: приоритизация → кайтинг → выход через кондуит.
- **Логика** — из `tehbot` + EVE Uni + форумы.

**Полный документ:** `ABYSS-STAGE-1.md`.

---

## Известные ограничения

- `module_buttons: 3` — проверить на боевом с 8+.
- `entries_headers` Overview на Sisi — проверить `cells_texts` на боевых целях.
- RU-клиент не поддерживается.
- BM-маршрут (`Warp to Within (0 m)`) — координаты/текст подтверждены, но сам warp-to-BM не гоняли.
- `parse_targets`, `inventory`, `tooltips` — не реализованы (Phase 3).
- `parse_drones_window` — не планируется.
- **Автопилот v0 медленный** (~25–40 с/действие) — лечится в v1 (fast_tick + full_dump только перед кликом).

---

## Git

**GitHub:** https://github.com/rsuleimanov1992-afk/eve

Ветка `main`, синхронизировано с `origin/main`.

---

## Важно

### PowerShell-ловушки

- here-string `@'...'@` ломает порядок → файлы через `notepad`.
- Многострочные команды выполняются в обратном порядке → по одной.
- Копипаст теряет заглавные (`Get-Process` → `et-rocess`) → набирать руками.
- `dotnet build/publish` — указывать `.csproj` явно.
- `.ps1` в **UTF-8**.
- `$dir` задавать до `Get-ChildItem`.
- `Select-Object FullName` обрезает → `ForEach-Object { "$($_.FullName)" }`.
- `python -c "..."` не понимает `\n` внутри → для многострочных проверок писать файлы.

### PYTHONPATH для `tools\*.py`

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
```

Иначе `ModuleNotFoundError: No module named 'core'`.

### Точка продолжения

1. **`packs/autopilot` v1** (следующий шаг) — формальный пакет на core-слое:
   - HFSM: `Docked → Undocking → Idle → Warping/Jumping → Docking`.
   - **Варп-детект:** `maneuver_type == "Warp"` → `warp_seen=True`; `warp_seen` + `maneuver_type != "Warp"` **2 тика подряд** → прибыли. Таймауты: 30 с (не начался) / 60 с (не закончился) → Idle (retry).
   - **Jump:** аналогично + `current_solar_system_name` изменился.
   - **Docking:** клик Dock → ждём `station_window != None`, таймаут 30 с.
   - **Route:** ПКМ по `markers[0]` → клик по `Dock` (последний) / `Jump Through Stargate` / `Warp to Within*` (`startswith`).
   - **Скорость:** `fast_tick` (depth=15) для логики, `full_dump` (depth=999) только перед кликом по маркеру/меню.
   - **Стоп:** `docked && markers == 0`.
   - Образец — `tools/spike_autopilot.py` (доработать до формального v1).
2. **Phase 3** (для Бездны): снять `with_targets.json`, `with_inventory.json` → `parse_targets`, `parse_overview_windows` (расширить), `parse_inventory_windows`, `parse_module_button_tooltip`.
3. **`packs/abyss`** (Kestrel T0 Dark) по `ABYSS-STAGE-1.md`.
4. **(Опционально)** Разбить `parser.py` → `core/parser/` по `REFACTOR-PLAN.md`.

### Референсы (`D:\develop\`, вне git)

| Папка | Что |
|---|---|
| `viir-bots` | Elm-эталон парсера + автопилот |
| `tehbot` | Логика Бездн |
| `a-bot` | Архитектура на Sanderling |
| `sanderling-upstream` | Offsets, исходники ядра |
| `eve-cv-bot` | Альтернатива через CV (резерв) |
