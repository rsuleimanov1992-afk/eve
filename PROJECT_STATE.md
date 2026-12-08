# 📌 Состояние проекта (v13)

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

## 🗺️ Порядок работ (актуально)

```
Phase 1+2 (парсер базовый)            → ✅ готово, live
Phase 3 (context_menus)               → ✅ готово, live
Spike pydirectinput (5 скриптов)      → ✅ пройден, v0 автопилот летает
Core layer (action/pack/actuator/     → ✅ готово, все тесты прошли
    source/runtime)
Автопилот v1 (формальный, на core)    → СЛЕДУЮЩИЙ ШАГ
Phase 3 (targets, inventory, tooltips) → после v1
packs/abyss (Kestrel T0 Dark)         → основная цель
```

**Почему автопилот первым:** отладка слоя действий в дешёвых условиях, проверка `SanderlingSource`/`Runtime`, фундамент для `packs/abyss`.

**Что сделано за последние итерации:**
- **Spike pydirectinput** — 5 скриптов (`tools/spike_*.py`) — доказали: координаты Sanderling 1:1 с экраном, ПКМ→меню→клик работает, v0 автопилот (без формального core) летает.
- **Core layer** — формализован поверх spike-знаний: `Action` (данные) → `BehaviorPack` (Protocol) → `Actuator` (исполнение) → `Source` (GameState) → `Runtime` (цикл). Все 5 файлов созданы и протестированы (mock + live).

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
- **API-ключ DeepSeek не куплен** — `platform.deepseek.com`, Model ID `deepseek-flash`.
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
| `MemoryReaderFromLiveProcess` | `MemoryReader(Int32 pid)` — **обязателен** |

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
- **`root_addr` меняется** при релоге — `capture.py` и `SanderlingSource` подбирают сами (16 кандидатов → тот, где есть `l_main` или `ShipUI`).
- **Глубина:**
  - `depth=15` — достаточно для `ShipUI` + `route` + `context_menus` в live-тике. Используется в `SanderlingSource` по умолчанию.
  - `depth=20` — избыточно для текущего (ShipUI+route+context), но чуть дороже (100–300 мс).
  - `depth=999` — полный дамп (координаты, для `capture.py` и full_dump перед кликом), ~20–26 с.
- **Скорость:** init ~20 с (поиск UIRoot), тик `depth=15` → ~100–300 мс.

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
                                              packs/autopilot, packs/abyss
                                                        ↓
                                                    core/action.py → core/actuator.py
```
- Верхний уровень — **HFSM** (`Docked → InSpace → InAbyss → Critical`), внутри — **Behavior Tree**.
- **LLM никогда не выдаёт Action** — только выбор пакета/цели.
- `core/state.py` — контракт (dataclass'ы, 1:1 с Elm `ParsedUserInterface`).
- `core/parser.py` — единственный мост: dict → `ParsedUserInterface`.
- `core/source.py` — единственная точка соприкосновения с DLL. **Готово.**
- `core/action.py` — данные (`Action`). Пакет возвращает `List[Action]`.
- `core/actuator.py` — исполнение (`MockActuator`, `PyDirectInputActuator`). Не знает про GameState.
- `core/pack.py` — Protocol `tick(gs) -> List[Action]`.
- `core/runtime.py` — цикл с обработкой ошибок.
- **Один парсер, все поля `Optional`.** Состояние по полям:
  ```python
  if ui.station_window and ui.station_window.undock_button: "Docked"
  elif ui.ship_ui:                                          "InSpace"
  ```

---

## ✅ Источник контракта — Elm Viir
| Файл | Путь | Размер |
|---|---|---|
| `ParseUserInterface.elm` | `D:\develop\viir-bots\implement\applications\eve-online\eve-online-warp-to-0-autopilot\EveOnline\ParseUserInterface.elm` | 139 КБ |
| `Common.elm` | `...\eve-online-warp-to-0-autopilot\Common.elm` | 5,6 КБ |
| `MemoryReading.elm` | `...\EveOnline\MemoryReading.elm` | — |

**Форма `UITreeNode`:** `pythonObjectAddress`, `pythonObjectTypeName`, `dictEntriesOfInterest: Dict[str, Value]`, `children: Maybe (List UITreeNodeChild)`.

**Решение:** парсер принимает `dict` (от `json.loads`), не .NET-объект.

---

## ✅ Файлы проекта
```
D:\develop\eve\
├── core\
│   ├── __init__.py      (пустой)
│   ├── state.py         контракт ParsedUserInterface
│   ├── parser.py        dict → ParsedUserInterface
│   ├── action.py        Action-данные (NoOp, ClickAt, RightClickAt,
│   │                    KeyPress, KeyHold, Sequence, VK)
│   ├── pack.py          Protocol tick(gs) -> List[Action]
│   ├── actuator.py      MockActuator + PyDirectInputActuator
│   ├── source.py        SanderlingSource (live, depth=15) + MockSource
│   └── runtime.py       цикл snapshot → tick → execute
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
│   ├── docked.json
│   ├── in_space.json
│   ├── with_route.json
│   ├── with_context_menu_gate.json
│   └── with_context_menu_station.json
├── check.py
├── README.md
├── PROJECT_STATE.md     (этот файл)
├── ABYSS-STAGE-1.md
├── REFACTOR-PLAN.md
├── alternate-ui-static\alternate-ui.html
├── openspec\
├── lib\                 (DLL)
├── Sanderling-main\     (исходники)
└── .gitignore
```

**Статусы:**
| Файл | Статус |
|---|---|
| `core/__init__.py`, `state.py`, `parser.py` | ✅ Phase 1+2 + context_menus |
| `core/action.py`, `pack.py`, `actuator.py`, `source.py`, `runtime.py` | ✅ готовы, тесты прошли (mock + live) |
| `tools/capture.py`, `debug.py`, `inspect_menu.py` | ✅ работают live |
| `tools/spike_*.py` (5 штук) | ✅ спайки пройдены |
| `check.py` | ✅ работает |
| `samples/*.json` (5 штук) | ✅ сняты |
| `README.md`, `PROJECT_STATE.md`, `ABYSS-STAGE-1.md`, `REFACTOR-PLAN.md` | ✅ готовы |
| `samples/with_targets.json`, `with_inventory.json` | ⏳ нужно снять (для Бездны) |

---

## ✅ СВЯЗКА РАБОТАЕТ END-TO-END (проверено live)

### Парсер
`docked` / `in_space` / `with_route` / `with_context_menu_gate` / `with_context_menu_station` — все проверены, значения стабильны.

Ключевые проверки:
- `docked`: `station=True, undock=True, ship_ui=False`.
- `in_space`: `station=False, ship_ui=True, 19 entries`.
- `with_route`: `route markers: 18`.
- gate: `context_menus: 1`, `entry: Jump Through Stargate`.
- station: `context_menus: 1`, `entry: Dock`.

### Core layer (mock + live)

**`core/action.py`** — `python -c "from core.action import ..."` → OK.
- `ClickAt(x=120, y=210)`, `VK.F1=112`, `VK.LCONTROL=162`.

**`core/pack.py`** — `from core.pack import BehaviorPack` → OK.

**`core/actuator.py`** — `MockActuator` пишет лог; `PyDirectInputActuator()` инициализируется → OK.

**`core/source.py`**:
- `MockSource.from_file("samples/with_route.json")` → `ship_ui=True, route markers=18, cached=True`.
- `SanderlingSource(pid=600)` (live) → первый запуск `ship_ui=False` (в доке), после undock `ship_ui=True` (depth=15). ✅

**`core/runtime.py`**:
- mock: 3 тика с `StubPack` (Docked → клик Undock) → 3 клика в `MockActuator.log`. ✅
- live: 5 тиков с `EchoPack` (только NoOp) → 5 NoOp в логе. ✅

**Итог:** core layer полностью рабочий. Все компоненты протестированы отдельно и в связке.

---

## ✅ SPIKE pydirectinput — пройден (шаги 1–5, live)

### Координатная модель
- Окно EVE: **borderless fullscreen 1600×1000**, `rect=(0,0,1600,1000)` — screen coords = client coords.
- DPI окна EVE = **96** (100%), Windows scaling = 100%.
- `DisplayRegion` из Sanderling **совпадает с экранными пикселями 1:1**.
- Центр кнопки: `(x + w//2, y + h//2)`.

### Шаги
- **1–2:** `Undock` кнопка `total_display_region = (1314, 278, 260, 40)` → центр **(1444, 298)**. `pydirectinput.moveTo(1444, 298)` — точно на кнопке. Обязательно `SetProcessDpiAwareness(2)` + `SetForegroundWindow(hwnd)` перед кликом. `GetDpiForWindow` — в **user32.dll** (не shcore).
- **3:** `pydirectinput.moveTo(...) → sleep(0.1) → click()` → `station=False ship=True` через 5 с. ✅
- **4:** ПКМ по `markers[0].ui_node.total_display_region` → через 0.8 с появляется `context_menu`. Клик по `entry.ui_node.total_display_region` → меню закрывается, `maneuver: Warp`. ✅
  - **Важно:** текст для BM — `'Warp to Within (0 m)'` **со скобками**. Матчить `startswith("Warp to Within")`, не `==`.
- **5:** автопилот v0 (без формального core): `undock → markers=2 → Jump Through Stargate → Warp → markers=1 → Jump Through Stargate → Warp`. Логика цикла работает.

### Известные проблемы v0 (для v1)
1. **Скорость:** `depth=999` на каждый `snapshot()` → ~25–40 с между действиями. Нужен `fast_tick` (depth=15/20) + `full_dump` только перед кликом.
2. **Нет учёта `maneuver`:** при `Warp` цикл всё равно ПКМ-ит. Нужен блок `if maneuver in ("Warp","Jump"): NoOp`.
3. **`sleep(4)` слепой** — заменить polling состояния.
4. **`esc` при отсутствии меню** — retry + диагностика.

---

## ✅ Phase 1+2 парсера (без изменений)

- **0–14:** `parse_from_json_dict` … `parse_user_interface_from_ui_tree`.
- **12.5:** `parse_context_menus_from_ui_tree_root` — `LayerCore name='l_menu'` → `ContextMenu name='menuview'` → `MenuEntryView` (text из `TextBody`).

**Тексты для автопилота (live-подтверждено):**
| Что | Точный текст |
|---|---|
| Stargate | `Jump Through Stargate` |
| Station | `Dock` |
| BM (warp-to) | `Warp to Within (0 m)` ← **скобки! `startswith`** |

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

**Сэмплов нет** — снимаем свои (`with_targets.json`, `with_inventory.json`).

---

## ⚠️ Главный технический риск — СНИЖЕН (был research → теперь engineering)

~~Слой действий через `pydirectinput` — исследовательская часть.~~ **Доказан на spike (шаги 1–5) + формализован в `core/actuator.py`.**

**Остаточные риски:**
- **Другие разрешения / UI scale.** Проверено только на 1600×1000 / 100%. При смене — перепроверить spike 1–2.
- **Переподключение при смене PID / `root_addr`.** `SanderlingSource` при релоге упадёт; нужно переинициализировать. В v1: обернуть в retry — при ошибке пересоздать `SanderlingSource`.
- **Stuck detection.** В v1: таймауты по фазам + `esc`/перезаход.
- **Death handling.** Только «→ Critical».
- **Скорость `snapshot()`.** depth=15 → ~100–300 мс. Для v1 приемлемо; full_dump (depth=999) только перед кликом.

**Аккаунт — не риск.**

---

## ⏳ Точка продолжения

1. **Автопилот v1** (следующий шаг). Формальный пакет `packs/autopilot/` на базе core-слоя:
   - `AutopilotPack.tick(gs)` — HFSM: `Docked → Undocking → Idle → Warping/Jumping → Docking`.
   - **Варп-детект (hybrid):** `maneuver_type == "Warp"` → `warp_seen=True`; `warp_seen` + `maneuver_type != "Warp"` **2 тика подряд** → прибыли; таймауты 30 с (не начался) / 60 с (не закончился) → Idle (retry).
   - **Jump:** аналогично + `current_solar_system_name` изменился.
   - **Docking:** клик Dock → ждём `station_window != None`, таймаут 30 с.
   - **Route:** ПКМ по `markers[0]` → `ClickInContextMenu` через хелпер в пакете. Для последнего маркера — `Dock`, иначе `Jump Through Stargate` / `Warp to Within*` (`startswith`).
   - **Скорость:** `fast_tick` (depth=15) для логики, `full_dump` (depth=999) только перед кликом по маркеру/меню.
   - **Стоп:** `docked && markers == 0`.
   - Образец — `tools/spike_autopilot.py` (доработать до формального v1).
2. **Phase 3** парсеры (для Бездны): снять `with_targets.json`, `with_inventory.json` → `parse_targets`, `parse_overview_windows` (расширить), `parse_inventory_windows`, `parse_module_button_tooltip`.
3. **`packs/abyss`** (Kestrel T0 Dark) по `ABYSS-STAGE-1.md`.
4. **(Опционально)** Разбить `parser.py` → `core/parser/` по `REFACTOR-PLAN.md`.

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
- Скрипты в `tools\` делают `sys.path.insert(0, str(Path(__file__).resolve().parent.parent))`.
- **`SetForegroundWindow`** обязателен перед кликом.
- **`GetDpiForWindow`** — в **user32.dll** (не shcore).
- **`MemoryReaderFromLiveProcess(pid)`** — обязателен для `ReadUITreeFromAddress`.
- `python -c "..."` не понимает `\n` внутри — для многострочных проверок писать файлы.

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

**Core layer — тест связки (без EVE):**
```powershell
python -c "from core.source import MockSource; from core.runtime import Runtime; from core.actuator import MockActuator; print('core OK')"
```
