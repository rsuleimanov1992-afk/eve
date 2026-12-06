# 📌 Состояние проекта (v8)

## 🎯 Цель
Универсальная обвязка для ботов EVE Online. Сменные пакеты поведения поверх общего ядра. **Порядок: сначала автопилот, потом Бездна.** Стек: Sanderling (память) + DeepSeek (LLM) + OpenSpec (спеки).

**Документы:**
- `PROJECT_STATE.md` (этот файл) — состояние кода, прогресс, точка продолжения.
- `ABYSS-STAGE-1.md` — аналитика Бездны Этап 1 (Kestrel, T0 Dark, ракетный путь).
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
Phase 3 парсер → core/action + actuator + source + runtime
    → packs/autopilot (undock → warp → dock)   ← РАЗМИНКА
    → packs/abyss (Kestrel T0 Dark)            ← ОСНОВНАЯ ЦЕЛЬ
```

**Почему автопилот первым:**
1. Отладка слоя действий (клики, задержки, stuck) в **дешёвых условиях** — без 20-мин таймера и потери корабля.
2. Проверка `SanderlingSource` и `Runtime` на простой логике.
3. `packs/abyss` потом строится на проверенном фундаменте.

**Бездна — после автопилота.** На тестовом аккаунте можно пробовать раньше, но по плану — после MVP автопилота.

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

---

## ✅ Alternate UI (статический)
- **PineVM (`pine.exe`) не работает** (падает по памяти). Удалён.
- Рабочая схема:
  ```powershell
  cd D:\develop\eve\alternate-ui-static
  python -m http.server 8000
  # Firefox: http://localhost:8000/alternate-ui.html → From file → ui_tree_full.json
  ```

---

## ✅ Git
- **GitHub:** https://github.com/rsuleimanov1992-afk/eve, `main`, синхронизировано с `origin/main`.
- **В git:** `core/`, `tools/`, `check.py`, `README.md`, `PROJECT_STATE.md`, `ABYSS-STAGE-1.md`, `.gitignore`, `openspec/`, `alternate-ui-static/alternate-ui.html`, `read_eve.py`, `fast_tick.py`.
- **Вне git:** `lib/`, `Sanderling-main/`, `samples/*.json`, `ui_tree*.json`, `deepseek`, `__pycache__`, `.venv`, `.vscode`, `*.log`.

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
│   └── debug.py         Counter типов + LobbyWnd + InfoPanel
├── samples\
│   ├── docked.json      ~636 KB
│   └── in_space.json    ~1177 KB
├── check.py             samples/*.json → печать полей
├── README.md            как запустить
├── PROJECT_STATE.md     (этот файл)
├── ABYSS-STAGE-1.md     аналитика Бездны Этап 1 (Kestrel)
├── ui_tree_full.json    (старый, ≈ docked)
├── ui_tree.json         (лёгкий, depth 0)
├── read_eve.py          (старый, полный дамп)
├── fast_tick.py         (старый, замер)
├── alternate-ui-static\alternate-ui.html
├── openspec\
├── lib\                 (DLL)
├── Sanderling-main\     (исходники)
└── .gitignore
```

**Статусы:**
| Файл | Статус |
|---|---|
| `core/__init__.py`, `state.py`, `parser.py` | ✅ готовы |
| `tools/capture.py`, `tools/debug.py` | ✅ работают live |
| `check.py` | ✅ работает |
| `samples/docked.json`, `samples/in_space.json` | ✅ сняты |
| `README.md`, `PROJECT_STATE.md`, `ABYSS-STAGE-1.md` | ✅ готовы |
| `samples/with_targets.json` и др. | ⏳ нужно снять |

---

## ✅✅ СВЯЗКА РАБОТАЕТ END-TO-END (проверено live)

**`docked.json`** (PID 11540, EN, в доке):
```
ship_ui: False          ← норма, ShipUI в доке не отрисовывается
station: True
  undock: True
  abort: False
overviews: 0
system: Mettle sec: 100
```

**`in_space.json`** (PID 11540, EN, в космосе):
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
```

**Вывод:** `DLL → json.loads → parser.py → state.py → check.py` работает. FSM уже может работать.

**Что показал `debug.py` на `docked.json`:**
- Top-типы: `Container`(158), `Sprite`(76), `EveLabelMedium`(46), `ContainerAutoSize`(31), `ResizeHandle`(26), `Line`(24), `ButtonIndicator`(19), `Icon`(18), `LayerCore`(14), `StretchSpriteHorizontal`(14), `Frame`(12), …
- ShipUI/Capacitor/Gauge в доке — **только `SkillGauge`/`SkillPlanGauge`** (скилл-план).
- `LobbyWnd` (region 1304,16,280,840) содержит `UndockButton` (name=`undockButton`), дочерний `EveLabelMedium` text=`Undock`, `CorvetteButton`, `AcademyShipButton`, …
- InfoPanel: `headerLabelSystemName` text=`Mettle`; `nearestLocationInfo` text=`<url=showinfo:59956//60015198 alt='Current Station'>Mettle IV - AIR Laboratories</url>`.

---

## ✅ Phase 1+2 парсера — реализовано
- **0:** `parse_from_json_dict`, `parse_from_json_file`.
- **1–3:** `_to_int` (в т.ч. `int_low32`), `_to_float`, `_to_bool`, `get_display_text` (включая Link), `get_color_percent`, `get_rotation`, `get_opacity`.
- **4–6:** `DisplayRegion`, `subtract_region_from_region`, `as_ui_tree_node_with_display_region` (occlusion), `list_descendants_with_display_region`.
- **7:** `parse_number_truncating…`, `parse_overview_entry_distance_in_meters_from_text`.
- **8:** `parse_ship_ui_from_ui_tree_root` (HP, cap, indication, modules, heat).
- **9:** `parse_info_panel_container_from_ui_root` (location, route, agent missions, icons).
- **10:** `parse_overview_window`, `parse_overview_window_entry`.
- **11–13:** `parse_selected_item_window`, `parse_station_window`, `parse_neocom`, `parse_layer_abovemain`.
- **14:** `parse_user_interface_from_ui_tree`.

**Ограничения Phase 1+2:**
- `info_panel_route` не проверялся с активным маршрутом.
- `module_buttons: 3` — зависит от корабля.
- `entries_headers` Overview на Sisi — проверить `cells_texts["Name"]/["Type"]/["Distance"]`.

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

## ⏳ Phase 3 — парсеры

**Порядок (под Kestrel T0):**

| Приоритет | Парсер | Зачем |
|---|---|---|
| 1 | `parse_targets` | Приоритизация целей в баре |
| 2 | `parse_overview_windows` (расширить) | Типы целей (`Skybreaker`, `Devoted Hunter`), дистанции |
| 3 | `parse_context_menus` | Orbit/Approach/Loot All |
| 4 | `parse_inventory_windows` | Филаменты, аммо, карго |
| 5 | `parse_module_button_tooltip` | `optimalRange` |
| 6 | `parse_heat_status_tooltip` | Heat status (перегрев) |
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
| `with_context_menu.json` | правый клик по объекту, мышь не двигать | `python tools\capture.py <PID> samples\with_context_menu.json` |
| `with_inventory.json` | открыть Inventory (Alt+T) → карго | `python tools\capture.py <PID> samples\with_inventory.json` |

После каждого — `python tools\debug.py samples\<файл>.json` → Top-25 типов → убедиться, что `TargetInBar` / `ContextMenu` / `InventoryPrimary` реально в дереве.

**Минимум для старта Phase 3: 3 сэмпла** — targets, context_menu, inventory.

---

## ⚠️ Про гайд Sanderling (`how-to-collect-samples...`)

Гайд **не про наш сценарий**. Он про снятие **сырых слепков процесса** (ZIP с дампом памяти + скриншоты) для разработчиков Sanderling, чтобы чинили offsets. Нам это не нужно — DLL уже работает, отдаёт валидный JSON. `capture.py` — правильный инструмент. Гайд пригодится **только если CCP сломает offsets** после патча.

---

## ⚠️ Главный технический риск

**Слой действий через PyAutoGUI — исследовательская часть.**
- Никто в референсах не делал этого через PyAutoGUI — все через ISXEVE (API) или прямую инъекцию. Мы — первые в этой нише.
- Попадёт ли клик в кнопку при разном разрешении / UI scale?
- Успеет ли EVE отрисовать UI до клика?
- Работает ли Ctrl+клик по Overview стабильно?
- Работает ли Shift+клик (перегрев)?
- **Если слой не заработает — проект стопорится.**

**Митигация:** отлаживать на `packs/autopilot` (дешёвые ошибки), **не на Бездне**.

**Другие риски:**
- PID/root_addr меняются → переподключение не спроектировано.
- Stuck detection → не спроектировано.
- Death handling → только «→ Critical».

**Аккаунт — не риск.** Тестовый, бесплатный, бан не критичен.

---

## 🔮 Запланированный рефакторинг: разбиение parser.py

**Статус:** НЕ делать сейчас. Сделать **перед Phase 3** (когда начнём добавлять `parse_targets`). 800 строк работают, рефакторинг — механическая операция на ~1.5 часа.

**Проблема:** `core/parser.py` — ~800 строк (Phase 1+2). После Phase 3 → ~1500, тяжело поддерживать.

**Целевая структура — по частоте изменений:**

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

**Правило импортов (без циклов):**

```
foundation/*  →  доменные файлы  →  top_level.py  →  __init__.py
```

- `foundation/*` **не** импортирует из доменных.
- Доменные **не** импортируют друг из друга (кроме `overview` → `numbers`).
- `top_level.py` — единственный, кто собирает всё.
- `__init__.py` — реэкспорт публичного API. `check.py`, `tools/debug.py` **не меняются**.

**Что даёт:**
- `foundation/` — «библиотека», меняется только при багах.
- CCP rename (`ShipUI` → `ShipUI_v2`) → 1 строка в 1 файле.
- Phase 3 пишется в новых файлах, не задевая foundation.
- Циклические импорты — невозможны.

**Порядок (безопасный, с проверкой после каждого шага):**

1. Создать `core/parser/foundation/` (primitives, text, tree, numbers). Проверка: `python -c "from core.parser.foundation.primitives import _to_int; print('OK')"`.
2. Доменные файлы (`ship_ui.py`, `info_panel.py`, `overview.py`, `station.py`, `neocom.py`). Импорт-проверка после каждого.
3. `top_level.py` — `parse_user_interface_from_ui_tree`.
4. `__init__.py` — реэкспорт с `__all__`.
5. `python check.py samples\docked.json` + `samples\in_space.json` — **1-в-1 с до-рефакторинга**.
6. Удалить `core/parser.py`.
7. `python check.py` — снова зелёный.
8. `git add core\parser\` + `git rm core\parser.py` + commit: `refactor: split parser into foundation/ + domain parsers (no logic changes)`.

**Критерий правильности:**
- `check.py` зелёный на обоих сэмплах — цифры идентичны.
- Внешний код (`check.py`, `tools/debug.py`) не меняется.
- `foundation/*` не импортирует из доменных.

---

## ⏳ Точка продолжения

1. `git add core\ tools\ check.py README.md PROJECT_STATE.md ABYSS-STAGE-1.md` → commit → push.
2. Снять 3 сэмпла: `with_targets`, `with_context_menu`, `with_inventory`.
3. Прогнать `debug.py` → зафиксировать имена типов.
4. **(Опционально, но рекомендуется)** Разбить `parser.py` → `core/parser/` (см. «Запланированный рефакторинг»).
5. Написать Phase 3: `parse_targets` → `parse_overview_windows` → `parse_context_menus` → `parse_inventory_windows` → `parse_module_button_tooltip`.
6. **`core/action.py`, `core/actuator.py`, `core/source.py`, `core/pack.py`, `core/runtime.py`.**
7. **Первый пакет — `packs/autopilot` (undock → warp → dock).** Разминка.
8. **`packs/abyss` (Kestrel T0 Dark).**
9. Параллельно — `tests/contract/test_gamestate_invariants.py`.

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
python check.py samples\docked.json
python check.py samples\in_space.json
```
