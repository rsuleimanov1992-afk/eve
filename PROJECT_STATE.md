# PROJECT_STATE.md (v6)

```markdown
# 📌 Состояние проекта (v6)

## 🎯 Цель
Универсальная обвязка для ботов EVE Online. Сменные пакеты поведения поверх общего ядра. Первые пакеты: автопилот → Бездна. Стек: Sanderling (память) + DeepSeek (LLM) + OpenSpec (спеки).

**Документы:**
- `PROJECT_STATE.md` (этот файл) — состояние кода, прогресс, точка продолжения.
- `ABYSS-STAGE-1.md` — аналитика Бездны Этап 1 (Kestrel, T0 Dark, ракетный путь).
- `README.md` — как запустить.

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
- Персонаж `Nuuri Asine Sunji`, система **Mettle** (sec 100%), станция `Mettle IV - AIR Laboratories`.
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
                                              packs/autopilot, packs/abyss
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
│   ├── capture.py       PID → samples/*.json (через clr.AddReference)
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
| `README.md` | ✅ готов |
| `ABYSS-STAGE-1.md` | ✅ готов |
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
- Top-типы: `Container`(158), `Sprite`(76), `EveLabelMedium`(46), `ContainerAutoSize`(31), `ResizeHandle`(26), `Line`(24), `ButtonIndicator`(19), `Icon`(18), `LayerCore`(14), `StretchSpriteHorizontal`(14), `Frame`(12), `XmppChatUserEntry`(11), `FlagIconWithState`(11), `ButtonWindow`(11), `Fill`(10), `StationServiceBtn`(9), `Label`(9), …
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

### Корабль и Tier
- **Kestrel** (ракетный фрегат), фит ~4.4M ISK, DPS 82 (120 с T2 launchers), танк 33 EHP/s, требуется ~800k SP.
- **T0 Tranquil, филамент Dark.** Доход ~12–25M ISK/ч. Таймер 20 мин.
- Потеря ~4M ISK — не катастрофа, тестовый стенд для всего цикла.

### Курс — только ракетные корабли (missiles)
- **Отказ от дронов.** Дроны усложняют логику (запуск, отзыв, HP, позиционирование) без выигрыша на старте.
- **`parse_drones_window` НЕ нужен** и не будет нужен.
- Прогрессия без смены логики: **Kestrel (T0) → Corax/Hookbill (T1) → Caracal → Caracal Navy Issue → Cerberus**.

### Стратегия выживания (КРИТИЧНО)
- **В Бездне нельзя варпать.** «Варп в safe spot» **не существует** — единственные выходы: Transfer/Origin кондуит или 20-мин таймер.
- Выживание через: (1) приоритизацию целей, (2) кайтинг (orbit 1 км / Devoted Hunter 500 м / кайтинг 10 км), (3) перегрев при угрозе, (4) **выход через кондуит** при провале.

### Логика из референсов, реализация — своя
- **Из `tehbot`:** `obj_PrioritizedTargets` (приоритеты), `FightOrFlight` (бой/выход), `AutoModule` (харднеры/перегрев), `Abyssal.iss` (HFSM цикла).
- **Из EVE Uni / форумов:** фит Kestrel, «run-enders» (`Skybreaker Disparu Troop`, `Devoted Hunter`), orbit 1 км, перегрев при щите ≤50%.
- **НЕ берём:** код `EVE:*` (LavishScript/ISXEVE), инъекцию. У нас Sanderling + PyAutoGUI (клики/клавиши).

### Пререквизиты (готовит человек)
1. Филаменты Dark T0 в карго.
2. Две «зелёные» букмарки: **Станция** + **Safe Spot**.
3. Боезапас на станции.
4. Kestrel фичен и в доке.

**Бот НЕ делает:** покупку, фит, логистику, продажу лута.

---

## ⏳ Phase 3 — что нужно и в каком порядке

**С учётом курса «только ракеты, Kestrel T0»:**

| Приоритет | Парсер | Зачем |
|---|---|---|
| 1 | `parse_targets` | Приоритизация целей в баре |
| 2 | `parse_overview_windows` (расширить) | Типы целей (`Skybreaker`, `Devoted Hunter`), дистанции |
| 3 | `parse_context_menus` | Orbit/Approach/Loot All — основа цикла |
| 4 | `parse_inventory_windows` | Филаменты, аммо, карго |
| 5 | `parse_module_button_tooltip` | `optimalRange` (проверка дистанции) |
| 6 | `parse_heat_status_tooltip` | Heat status (перегрев) |
| ❌ | ~~`parse_drones_window`~~ | **Не нужен** (курс — ракеты) |

**Референс:** `ParseUserInterface.elm` (полный, 139 КБ) — код есть по чему писать.

**Сэмплов нужных состояний нет** — ни публично, ни в репах Viir. Поэтому снимаем свои.

### Как снимать (уже проверенный `capture.py`)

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

После каждого — `python tools\debug.py samples\<файл>.json` → смотрим Top-25 типов → убеждаемся, что `TargetInBar` / `ContextMenu` / `InventoryPrimary` реально в дереве.

**Минимум для старта Phase 3: 3 сэмпла** — targets, context_menu, inventory.

---

## ⚠️ Про гайд Sanderling (`how-to-collect-samples...`)

Гайд **не про наш сценарий**. Он про снятие **сырых слепков процесса** (ZIP с дампом памяти + скриншоты) для разработчиков Sanderling, чтобы чинили offsets. Нам это не нужно — DLL уже работает, отдаёт валидный JSON. `capture.py` — правильный инструмент для разработки парсера. Гайд пригодится **только если CCP сломает offsets** после патча.

---

## ⏳ Точка продолжения
1. `git add core\ tools\ check.py README.md PROJECT_STATE.md ABYSS-STAGE-1.md` → commit → push (убедиться, что `samples/*.json` в `.gitignore`).
2. Снять 3 сэмпла: `with_targets`, `with_context_menu`, `with_inventory`.
3. Прогнать `debug.py` на каждом → зафиксировать реальные имена типов.
4. Написать Phase 3 в порядке приоритета (см. таблицу выше): `parse_targets` → `parse_overview` (расширить) → `parse_context_menus` → `parse_inventory_windows` → `parse_module_button_tooltip`.
5. Проверить через `check.py` (расширить вывод под targets/inventory/context).
6. `core/action.py`, `core/source.py`, `core/pack.py`, `core/runtime.py`.
7. Первый пакет — `packs/autopilot` (undock → warp → dock) — как разминка перед `abyss`.
8. `packs/abyss` по `ABYSS-STAGE-1.md` (Kestrel T0 Dark).
9. Параллельно — `tests/contract/test_gamestate_invariants.py`.

---

## 🧭 HFSM Бездны (адаптировано под Kestrel T0, см. ABYSS-STAGE-1.md)
```
Docked → Undocking → WarpToSafeSpot → ActivatingFilament →
InAbyssCombat:
  ├─ PrioritizeTargets (Skybreaker > Devoted Hunter > LANCE > ближайший)
  ├─ MaintainRange (orbit 1 км / Devoted Hunter 500 м / кайтинг 10 км)
  ├─ ManageModules (перегрев при угрозе, шилд-бустер)
  ├─ EmergencyExit (подход к кондуиту при провале)
  ├─ ReloadingAmmo
  └─ Looting (MTU 1 км LootAll / Wreck 2 км)
→ ActivatingConduit → WarpToStation → Docking → Docked
```
**При потере корабля** → `Critical`.

**Отличие от `tehbot`:** `tehbot` использует дроновую логику (`DroneControl`, `JerksPresent` → 2 подсостояния); мы — только ракеты и Kestrel T0.

---

## 📚 Референсы (`D:\develop\`, вне git)
| Папка | Что |
|---|---|
| `viir-bots` | Elm-эталон парсера + автопилот (главный референс) |
| `tehbot` | Логика Бездн (`Abyssal.iss`, `obj_PrioritizedTargets`, `FightOrFlight`, `AutoModule`) |
| `a-bot` | Архитектура на Sanderling |
| `sanderling-upstream` | Свежие offsets, исходники ядра |
| `eve-cv-bot` | Альтернатива через CV (резерв) |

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
```

---

**Что изменилось от v5:**
- Добавлен раздел `## ✅ Аналитика Бездны — Этап 1 (кратко)` со ссылкой на `ABYSS-STAGE-1.md`.
- В `Phase 3` — таблица приоритетов под Kestrel, `parse_drones_window` помечен ❌.
- В `Точку продолжения` — `ABYSS-STAGE-1.md` в git, порядок парсеров, `packs/abyss` после автопилота.
- В `HFSM Бездны` — заменено на Kestrel-версию, указано отличие от `tehbot`.
- В `Git`, `Файлы проекта`, `Референсы` — добавлен `ABYSS-STAGE-1.md` и модули `tehbot` (`obj_PrioritizedTargets`, `FightOrFlight`, `AutoModule`).

**Размер:** ~18–20 КБ. Если в файле больше — что-то лишнее.




================


### Следующий шаг (1 час)

**2. Снять 3 сэмпла для Phase 3**

```powershell
$env:PYTHONNET_RUNTIME = "coreclr"
Get-Process exefile | Select-Object Id, MainWindowTitle
```

| Сэмпл | Действие в EVE |
|---|---|
| `with_targets.json` | Залочить 3–4 цели |
| `with_context_menu.json` | Правый клик, мышь не двигать |
| `with_inventory.json` | Открыть Inventory → карго |

```powershell
python tools\capture.py <PID> samples\with_targets.json
python tools\capture.py <PID> samples\with_context_menu.json
python tools\capture.py <PID> samples\with_inventory.json
```

**3. Прогнать `debug.py`** на каждом, прислать вывод. Зафиксируем реальные имена типов.

---

### После сэмплов (2–3 дня)

**4. Phase 3 парсера** в порядке:
1. `parse_targets` — приоритизация целей
2. `parse_overview_windows` (расширить) — типы `Skybreaker`/`Devoted Hunter`, дистанции
3. `parse_context_menus` — Orbit/Approach/Loot All
4. `parse_inventory_windows` — филаменты, аммо, карго
5. `parse_module_button_tooltip` — `optimalRange`

Каждый — по шаблону Phase 1+2: функция → сэмпл → `check.py` → сверка.

---

### Потом (1–2 недели)

**5. Действия** — `core/action.py`, `core/actuator.py`, `core/source.py`, `core/runtime.py`, `core/pack.py`.

**6. Первый пакет** — `packs/autopilot` (undock → warp → dock). Разминка перед `abyss`.

**7. `packs/abyss`** — Kestrel T0 Dark по `ABYSS-STAGE-1.md`.

---

## Критерий перехода к Phase 3

3 сэмпла сняты, `debug.py` показал `TargetInBar` / `ContextMenu` / `InventoryPrimary`. Тогда начинаю писать `parse_targets` сразу с правильными именами — без угадывания.


===========

# Белые пятна

## Глобально — не всё готово. Есть 3 категории пробелов

Разделю честно: **что твёрдо**, **что решаемо в ближайшие дни**, **что пока белое пятно**.

---

## ✅ Твёрдо (проверено)

| Область | Статус |
|---|---|
| Окружение (Python/.NET/DLL) | ✅ работает |
| `state.py` (контракт) | ✅ 1:1 с Elm, готов |
| `parser.py` Phase 1+2 | ✅ проверено live |
| `capture.py` / `debug.py` / `check.py` | ✅ работают |
| Архитектура (core/packs/llm) | ✅ согласована |
| Аналитика Kestrel T0 (ABYSS-STAGE-1.md) | ✅ зафиксирована |

**Этого достаточно, чтобы продолжать.** Блокеров нет.

---

## ⚠️ Решаемо в ближайшие дни (Phase 3 + действия)

### Парсеры (нужны сэмплы)
- `parse_targets` — код по Elm есть, сэмпла нет
- `parse_overview_windows` — работает, но `cells_texts` не проверены на реальных целях
- `parse_context_menus` — код по Elm есть, сэмпла нет
- `parse_inventory_windows` — код по Elm есть, сэмпла нет
- `parse_module_button_tooltip` / `parse_heat_status_tooltip` — код по Elm есть, сэмплов нет

### Слой действий (не начат)
- `core/action.py` — декларативные действия
- `core/actuator.py` — PyAutoGUI: клики, клавиши, задержки
- `core/source.py` — `SanderlingSource` / `MockSource`
- `core/pack.py` — Protocol
- `core/runtime.py` — цикл `snapshot → pack.tick → execute`

### Не проверено на живом клиенте
- **Клики по координатам** — работают ли попадания в кнопки UI, какая нужна задержка
- **Горячие клавиши** (F1–F8, Ctrl+клик lock) — как EVE их принимает
- **Overview `cells_texts`** — совпадают ли заголовки на Sisi с Elm-эталоном
- **Модули 8+** — на текущем корабле было только 3
- **`info_panel_route` с активным маршрутом** — не тестировали

---

## ❌ Белые пятна (не начато, не спроектировано)

### Логистика / игровые сценарии
| Вопрос | Статус |
|---|---|
| **Как бот находит Safe Spot / Station BM?** | Не спроектировано. Bookmarks в `InfoPanelRoute`? Отдельное окно Locations? |
| **Как проверяет филамент в карго?** | Не спроектировано. Открывать Inventory каждый раз? |
| **Как выбирает филамент из стека?** | Не спроектировано |
| **Reload ammo** — как, где, сколько? | Не спроектировано |
| **Loot: MTU vs Wreck** — когда skip? | Логика есть в `tehbot`, не адаптирована |
| **Transfer vs Origin conduit** — как различить? | Не спроектировано |
| **Death handling** — что делать при потере корабля? | Только «→ Critical», деталей нет |
| **Стыковка** — как найти станцию в Overview / через route? | Не спроектировано |
| **Anti-detection** — какие паузы, рандомизация | Только принцип 50–150 мс, не реализовано |

### Технические
| Вопрос | Статус |
|---|---|
| **PID/root_addr меняются** — как переподключаться без рестарта? | Не спроектировано |
| **Таймауты / stuck detection** — бот завис на 30 с, что делать? | Не спроектировано |
| **Recorder** — запись/воспроизведение для тестов | Не начато |
| **Contract tests** (invariants) | Не начато |
| **OpenSpec-спеки** (`specs/gamestate`, `specs/parser`) | Не начато |
| **LLM-слой** (DeepSeek) | Не начат, нет API-ключа |

### Аналитические
| Вопрос | Статус |
|---|---|
| **Точный фит Kestrel** — EVE Uni фит не получен дословно | Не проверен |
| **Полный список спавнов T0** — знаем только Skybreaker / Devoted Hunter | Не изучен |
| **Kestrel реально тянет все спавны T0?** | Сообщество говорит «да», мы не проверяли |
| **Optimal orbit** — источники противоречат (1 км vs 10 км) | Не решено, какой дефолт |
| **Pace** — сколько длится T0-забег, когда loot, когда conduit | Не изучено |

---

## Приоритизация белых пятен

### Критично для MVP (нельзя без этого)
1. **Найти Station / Safe Spot** — без этого `WarpToSafeSpot` и `Docking` невозможны.
2. **Действия (action/actuator)** — без кликов/клавиш ничего не работает.
3. **Переподключение при смене PID/root_addr** — бот умрёт после релога.
4. **Stuck detection** — иначе бот «зависнет» и не восстановится.

### Важно, но можно отложить
5. Recorder / contract tests / OpenSpec — без этого можно запустить MVP, но сложнее отлаживать.
6. Anti-detection — можно грубо на старте, доработать позже.
7. Death handling — можно логировать и останавливаться.

### Можно отложить надолго
8. LLM-слой — пока не нужен, бот справляется без LLM.
9. Полный анализ спавнов — можно учиться по ходу.
10. OpenSpec-спеки — полезно, но не блокер.

---

## Итог

**Для аналитики** — почти всё есть. ABYSS-STAGE-1.md покрывает стратегию. Белые пятна — **технические** (найти BM, переподключение, stuck detection), не стратегические.

**Для реализации** — есть фундамент (state + parser Phase 1+2), но нет **слоя действий**. Это следующая большая работа после Phase 3.

**Чего критично не хватает прямо сейчас:**
1. Сэмплы Phase 3 (targets, context_menu, inventory) — **твой шаг**.
2. Дизайн «как найти BM Station / Safe Spot» — **нужно спроектировать**.
3. Слой действий (`action`/`actuator`) — **нужно написать**.

---

## Что делать

**Ты:** коммит + 3 сэмпла + `debug.py` (сегодня–завтра).

**Я (после сэмплов):** Phase 3 парсеры → потом `core/action.py` + `actuator.py` + `source.py` + `runtime.py` → потом `packs/autopilot` как разминка → потом `packs/abyss`.

**Отдельно** (можно параллельно): спроектировать «как найти Station / Safe Spot» — это блокер для любого пакета, не только abyss. Могу расписать варианты — сказать?