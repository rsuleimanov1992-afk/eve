## Да, нужно — в README остались устаревшие вещи

После решений v6 (ракетный курс, отказ от дронов, `ABYSS-STAGE-1.md`) в README устарело:

| Место | Что не так |
|---|---|
| Статус | «Phase 3 (targets, drones, inventory, context_menus) — в работе» — дроны не нужны, Phase 3 ещё не начат |
| Phase 3 список | `parse_drones_window` — **не нужен** (курс — ракеты) |
| Точка продолжения п.2 | «…→ `parse_drones_window` → tooltips» — убрать дронов |
| Известные ограничения | «`parse_targets`, `drones`, `inventory`, `context_menus` — не реализованы» — дроны не будут реализованы |
| Нет ссылки | На `ABYSS-STAGE-1.md` |
| Нет упоминания | Ракетного курса (Kestrel → Corax/Hookbill → Caracal → …) |
| Структура | Нет `ABYSS-STAGE-1.md` в дереве |

---

## Что исправить (минимально)

1. **Статус:** «Phase 1+2 готовы. Phase 3 (targets, overview, context_menus, inventory, tooltips) — следующий шаг. **Курс — только ракетные корабли, дроны не рассматриваем.**»
2. **Phase 3 список:** убрать `parse_drones_window`, добавить ссылку «подробности — `ABYSS-STAGE-1.md`».
3. **Точка продолжения п.2:** без `parse_drones_window`.
4. **Известные ограничения:** «`parse_drones_window` — не планируется (курс — ракеты)».
5. **Структура:** добавить `ABYSS-STAGE-1.md`.
6. **Новый короткий раздел** «Бездна — Этап 1»: 3–4 строки + ссылка на `ABYSS-STAGE-1.md`.
7. **Git:** добавить `ABYSS-STAGE-1.md` в список «В git».

---

## Обновлённый README.md (целиком)

```markdown
# EVE Online Bot

Универсальная обвязка (рантайм) для ботов EVE Online: чтение памяти через **Sanderling**, нормализованный контракт `GameState`, сменные пакеты поведения поверх общего ядра. Стек: Sanderling (память) + DeepSeek (LLM-планировщик) + OpenSpec (спеки). Первые пакеты: автопилот → Бездна.

**Текущий статус:** связка `DLL → JSON → parser → state` проверена end-to-end на живом клиенте (docked + in_space). Phase 1+2 парсера готовы. Phase 3 (targets, overview, context_menus, inventory, tooltips) — следующий шаг.

**Курс Бездны:** только ракетные корабли (missiles). Дроны не рассматриваем. Подробности — `ABYSS-STAGE-1.md`.

**Документы:**
- `README.md` (этот файл) — как запустить.
- `PROJECT_STATE.md` — состояние кода, прогресс, точка продолжения.
- `ABYSS-STAGE-1.md` — аналитика Бездны Этап 1 (Kestrel, T0 Dark, ракетный путь).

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
│   └── debug.py               # Counter типов, LobbyWnd, InfoPanel
├── samples\                   # сэмплы деревьев (вне git)
│   ├── docked.json
│   └── in_space.json
├── check.py                   # samples/*.json → печать полей GameState
│
├── alternate-ui-static\       # статический просмотрщик дерева (alternate-ui.html)
├── lib\                       # read-memory-64-bit.dll + зависимости (pythonnet)
├── Sanderling-main\           # исходники Sanderling
├── openspec\                  # планирование (OpenSpec)
│
├── read_eve.py                # старый полный дамп (≈ capture.py)
├── fast_tick.py               # старый замер скорости тика
├── ui_tree.json               # лёгкий дамп (depth 0)
├── ui_tree_full.json          # полный дамп (598 КБ, ≈ docked)
├── README.md                  # этот файл
├── PROJECT_STATE.md           # состояние кода
└── ABYSS-STAGE-1.md           # аналитика Бездны Этап 1 (Kestrel)
```

**В git:** `core/`, `tools/`, `check.py`, `README.md`, `PROJECT_STATE.md`, `ABYSS-STAGE-1.md`, `.gitignore`, `openspec/`, `alternate-ui-static/alternate-ui.html`, `read_eve.py`, `fast_tick.py`.

**Вне git:** `lib/`, `Sanderling-main/`, `samples/*.json`, `ui_tree*.json`, `__pycache__`, `.venv`, `.vscode`, `*.log`.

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
- **Python 3.15.2** + `pythonnet` 3.2.1
- **Node.js 26.13.1**, npm 11.20, pnpm 12.23
- **Git 2.56**, VS Code 1.148 (Visual Studio удалена)
- **DSH CLI** `@deepseek-ai/dsh@0.2.3-alpha.2` (`dsh web` → http://127.0.0.1:3080/)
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
dsh --version         # 0.2.3-alpha.2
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

Если `ship_ui: False` в космосе или `TypeError` — прогнать `python tools\debug.py samples\in_space.json` и посмотреть реальные `pythonObjectTypeName`.

### Просмотр дерева UI

```powershell
cd D:\develop\eve\alternate-ui-static
python -m http.server 8000
```
Firefox: `http://localhost:8000/alternate-ui.html` → **From file** → `ui_tree_full.json`.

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

Reader: `MemoryReaderFromLiveProcess(Int32 pid)`.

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
- Полный дамп (depth 999) — **~20–26 с**, ~640 КБ (док) / ~1,2 МБ (космос).

`root_addr` меняется при релоге — `capture.py` подбирает сам (перебирает 16 кандидатов, берёт тот, где в дереве есть `l_main` или `ShipUI`).

---

## Что реализовано в парсере (Phase 1+2)

- **Дерево:** `parse_from_json_dict`, `parse_ui_tree_with_display_region_from_ui_tree`, `list_descendants_with_display_region`, `subtract_region_from_region` (occlusion).
- **Примитивы:** `_to_int` (в т.ч. `int_low32`), `_to_float`, `_to_bool`, `get_display_text` (включая Link-объект), `get_color_percent`, `get_rotation`, `get_opacity`.
- **ShipUI:** HP (`shieldGauge`/`armorGauge`/`structureGauge` через `_lastValue`), capacitor по `pmark`, `indication.maneuver_type` (Warp/Jump/Orbit/Approach + Korean), модули (`ShipSlot`/`ModuleButton`), heat gauges.
- **InfoPanel:** `current_solar_system_name`, `security_status_percent`, `InfoPanelRoute` (маркеры автопилота), agent missions, icons.
- **Overview:** `parse_overview_window`, `parse_overview_window_entry` — `cells_texts`, `object_distance_in_meters`, `common_indications` (targeting/jamming/warp disrupting).
- **Station:** `undock_button`, `abort_undock_button` по тексту кнопки.
- **Прочее:** `SelectedItemWindow.orbit_button`, `Neocom.clock`, `LayerAbovemain.quick_message`.

**Phase 3 (следующий шаг):** `parse_targets` → `parse_overview_windows` (расширить) → `parse_context_menus` → `parse_inventory_windows` → `parse_module_button_tooltip` → `parse_heat_status_tooltip`. Подробности — `ABYSS-STAGE-1.md`.

**Не планируется:** `parse_drones_window` (курс — только ракеты, без дронов).

---

## Бездна — Этап 1 (кратко)

- **Корабль:** Kestrel (ракетный фрегат, ~4.4M ISK, DPS 82, танк 33 EHP/s, ~800k SP).
- **Tier:** T0 Tranquil, филамент **Dark**, доход ~12–25M ISK/ч.
- **Стратегия выживания:** в Бездне нельзя варпать — выживание через приоритизацию целей, кайтинг (orbit 1 км, `Devoted Hunter` 500 м), перегрев при угрозе, **выход через кондуит** при провале.
- **Логика:** портируется из `tehbot` (`obj_PrioritizedTargets`, `FightOrFlight`, `AutoModule`) + EVE Uni + форумы. Реализация — своя (Sanderling + PyAutoGUI).

**Полный документ:** `ABYSS-STAGE-1.md`.

---

## Известные ограничения

- `info_panel_route` не проверялся на маршруте (только в космосе без route).
- `module_buttons: 3` — зависит от корабля; проверить на боевом с 8+ модулями.
- `entries_headers` в Overview на Sisi могут отличаться от Elm-эталона — проверить `cells_texts` на боевых целях.
- RU-клиент не поддерживается: тексты кнопок и system-name приходят с `<localized>`-обёрткой.
- `parse_targets`, `inventory`, `context_menus` — не реализованы (Phase 3).
- `parse_drones_window` — **не планируется** (курс — ракеты).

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

1. `git add core\ tools\ check.py README.md PROJECT_STATE.md ABYSS-STAGE-1.md` → commit → push (убедиться, что `samples/*.json` в `.gitignore`).
2. **Phase 3** парсера (порядок — под Kestrel T0, см. `ABYSS-STAGE-1.md`):
   - Снять 3 сэмпла: `with_targets`, `with_context_menu`, `with_inventory`.
   - Прогнать `debug.py` → зафиксировать реальные имена типов.
   - Написать `parse_targets` → `parse_overview_windows` (расширить) → `parse_context_menus` → `parse_inventory_windows` → `parse_module_button_tooltip`.
3. `core/action.py`, `core/source.py`, `core/pack.py`, `core/runtime.py`.
4. Первый пакет — `packs/autopilot` (undock → warp → dock) — разминка.
5. `packs/abyss` по `ABYSS-STAGE-1.md` (Kestrel T0 Dark).
6. `tests/contract/test_gamestate_invariants.py`.

### Референсы (`D:\develop\`, вне git)

| Папка | Что |
|---|---|
| `viir-bots` | Elm-эталон парсера + автопилот (главный референс) |
| `tehbot` | Логика Бездн (`Abyssal.iss`, `obj_PrioritizedTargets`, `FightOrFlight`, `AutoModule`) |
| `a-bot` | Архитектура на Sanderling |
| `sanderling-upstream` | Свежие offsets, исходники ядра |
| `eve-cv-bot` | Альтернатива через CV (резерв) |
```

---

**Что изменилось:** курс только ракеты, добавлен `ABYSS-STAGE-1.md` (в документы, структуру, git, точку продолжения), убран `parse_drones_window` везде, Phase 3 переупорядочен под Kestrel, добавлен короткий раздел «Бездна — Этап 1».