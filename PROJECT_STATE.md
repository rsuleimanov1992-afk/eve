Отвечай очень кратко и по сути

## 📌 Саммери проекта (для новой сессии)

### 🎯 Цель
Создать бота для EVE Online на базе **Sanderling** (чтение памяти) + **DeepSeek Harness** (AI-логика) + **OpenSpec** (планирование). Начать с простого **автопилота**, затем перейти к Безднам.

### ✅ Что уже сделано
- **Окружение (Windows 10 LTSC x64):** Node.js 26.13.1, npm 11.20, pnpm 12.23, Corepack, Git 2.56, Python 3.15, VS Code 1.148.
- **DSH CLI:** установлен глобально `@deepseek-ai/dsh@0.2.2-rc.5`, веб-интерфейс работает (`dsh web` → `http://127.0.0.1:3080/`).
- **OpenSpec:** CLI 2.2.0 установлен, `openspec init` выполнен в `D:\develop\eve`, созданы 7 нативных навыков в `~/.agents/skills/`, команды `/openspec-*` в DSH распознаются. Старый плагин `@dragon-talon/dsh-openspec` удалён как ненужный.
- **VS Code:** расширение `Xizhi1024.dsh-vs-sidebar` установлено (опционально, основной интерфейс — веб).
- **Sanderling:** репозиторий клонирован в `D:\develop\eve\Sanderling`. Решено собирать **библиотеку `.dll`** (не `.exe`) для быстрого чтения памяти.

### ⏳ Что осталось / следующие шаги
1. **API-ключ DeepSeek** — не куплен. Получить на `platform.deepseek.com`, ввести в DSH (**Settings → Models → DeepSeek**, Model ID: `deepseek-flash`).
2. **Собрать `read-memory-64-bit` как библиотеку:**
   - Открыть `Sanderling.sln` в Visual Studio.
   - В свойствах проекта `read-memory-64-bit` сменить **Output type** с `Exe` на `Library`.
   - Build → получить `read-memory-64-bit.dll`.
3. **Проверить чтение памяти:** запустить EVE, сделать снимок процесса, получить JSON состояния.
4. **Написать Python-парсер** (через `pythonnet` для вызова `.dll`) — извлечь щит, броню, конденсатор, цели, статус варпа.
5. **Реализовать автопилот:** FSM `Idle → NeedWarp → Warping → Arrived → Dock` + симуляция ввода (`pyautogui`) + рандомные задержки.
6. **Тестировать на Singularity (Sisi)**, не на Tranquility.

### ⚠️ Важные заметки
- **Если offsets устарели** (пустой JSON / NULL): обновить релиз Sanderling, использовать руководство по адаптации, адаптировать `EveOnline64.cs` с помощью DeepSeek.
- **Рабочая папка проекта:** `D:\develop\eve`.

### 🗣️ Ключевые команды для быстрого старта в новой сессии
```powershell
cd D:\develop\eve
dsh web                     # запуск DSH
openspec --version          # проверить OpenSpec
dsh plugin --list --profile web  # проверить плагины
```

Готов продолжить с сборки библиотеки — скажите, когда будете у Visual Studio.

----------------------------------------------------------------------------------

# 📌 Саммери проекта (объединённое, для новой сессии)

## 🎯 Цель
Бот для EVE Online на базе **Sanderling** (чтение памяти) + **DeepSeek Harness** (AI-логика) + **OpenSpec** (планирование). Начать с **автопилота**, затем перейти к Безднам.

---

## ✅ Что уже сделано

### 1. Окружение (Windows 10 LTSC x64)
- Node.js 26.13.1, npm 11.20, pnpm 12.23, Corepack, Git 2.56, **Python 3.15.2**, VS Code 1.148, **.NET SDK 11.0.100**.
- Установленные рантаймы .NET: 6.0.36, 8.0.34, **10.0.15**, 11.0.0 (+ WindowsDesktop для всех).

### 2. DSH / OpenSpec
- DSH CLI `@deepseek-ai/dsh@0.2.2-rc.5` установлен глобально, `dsh web` работает (`http://127.0.0.1:3080/`).
- OpenSpec CLI 2.2.0, `openspec init` выполнен в `D:\develop\eve`, 7 нативных навыков в `~/.agents/skills/`, команды `/openspec-*` распознаются.
- **API-ключ DeepSeek ещё не куплен** — нужен `platform.deepseek.com`, Model ID `deepseek-flash`, вводить в DSH → **Settings → Models → DeepSeek**.

### 3. Sanderling — библиотека собрана ✅
- **Реальный путь:** `D:\develop\eve\Sanderling-main\implement\read-memory-64-bit\` (в папке и `.csproj`, и `.slnx`).
- `.csproj` отредактирован (только через **блокнот**, не через here-string PowerShell — он ломает файл):
  - `<OutputType>Library</OutputType>`
  - `<PlatformTarget>x64</PlatformTarget>`
  - `<TargetFramework>net10.0-windows</TargetFramework>` (не менялось)
- Сборка: `dotnet build .\read-memory-64-bit.csproj -c Release` — OK (warning CS8632 безобидный).
- **Publish со всеми зависимостями** в рабочую папку:
  ```
  dotnet publish .\read-memory-64-bit.csproj -c Release -r win-x64 --self-contained false -o D:\develop\eve\lib
  ```
- Содержимое `D:\develop\eve\lib`: `read-memory-64-bit.dll`, `Pine.Core.dll`, `McMaster.Extensions.CommandLineUtils.dll`, `System.Drawing.Common.dll`, `Microsoft.Extensions.*`, `System.Private.Windows.*`, `runtimes/`, `win/`, `.deps.json`, `.pdb`.

### 4. Python ↔ .NET мост проверен ✅
- `pythonnet` **3.2.1** (wheel под cp315), `pip` 26.3.
- По умолчанию pythonnet поднимал .NET Framework → **обязательно** `$env:PYTHONNET_RUNTIME = "coreclr"` **в каждой новой сессии PowerShell** (или прописать в User-env).
- Проверено без EVE:
  - `MemoryReaderFromLiveProcess(999999)` — создаётся.
  - `EnumeratePossibleAddressesForUIRootObjectsFromProcessId(999999)` → `[]` (корректно, без падений).
  - `SerializeMemoryReadingNodeToJson(None)` → `"null"`.
  - **Вывод: библиотека полностью функциональна без игры**; не проверено только реальное чтение offsets.

### 5. Разведанное API библиотеки
| Метод `EveOnline64` | Сигнатура |
|---|---|
| `EnumeratePossibleAddressesForUIRootObjectsFromProcessId` | `IImmutableList<ulong>(Int32 pid)` |
| `ReadUITreeFromAddress` | `UITreeNode(UInt64 addr, IMemoryReader, Int32)` |
| `SerializeMemoryReadingNodeToJson` | `String(Object)` |

Конструктор reader: `MemoryReaderFromLiveProcess(Int32 pid)`.

Черновик `D:\develop\eve\read_eve.py` создан (PID — заглушка).

---

## ⏳ Что осталось / следующие шаги

1. **Установить EVE Online на Singularity (Sisi)** и запустить.
2. **Проверить чтение памяти:** подставить реальный PID в `read_eve.py`, получить JSON состояния.
   ```powershell
   Get-Process exefile | Select-Object Id, ProcessName, MainWindowTitle
   ```
   Если адреса пусты / JSON `null` — **offsets устарели** → обновить релиз Sanderling / адаптировать `EveOnline64.cs` через DeepSeek.
3. **Купить API-ключ DeepSeek** и ввести в DSH.
4. **Каркас Python-проекта** `D:\develop\eve\bot\` (можно делать параллельно, без игры):
   - `state.py` — dataclass `ShipState` (щит/броня/капа/цели/варп/докинг)
   - `parser.py` — парсер JSON Sanderling → `ShipState`
   - `fsm.py` — FSM `Idle → NeedWarp → Warping → Arrived → Dock`
   - `input.py` — абстракция + реализация на `pyautogui` с рандомными задержками
   - `mock_reader.py` — мок-reader для тестов без игры
   - `tests/` — прогон FSM на мок-состояниях
5. **Интеграция** реального `read_eve.py` вместо мока.
6. **Тесты — только на Sisi** (не на Tranquility).

---

## ⚠️ Важные заметки
- **PowerShell-ловушки** (проверено на практике):
  - here-string `@'...'@` **ломает порядок строк** → править файлы только через `notepad`.
  - многострочные команды выполняются в обратном порядке → **всегда по одной команде**, дожидаясь `PS>`.
  - `dotnet restore/build` в папке с `.csproj`+`.slnx` → **указывать `.csproj` явно**.
  - `$env:PYTHONNET_RUNTIME = "coreclr"` сбрасывается при новой сессии PowerShell.
- **Рабочие папки:**
  - проект: `D:\develop\eve`
  - исходники Sanderling: `D:\develop\eve\Sanderling-main`
  - библиотека для pythonnet: `D:\develop\eve\lib`

---

# 🛠️ Инструкция: пересборка библиотеки и перенос в рабочую папку

Все команды — в **PowerShell**. Выполнять **по одной**, дожидаясь `PS>`.

## Шаг 1. Перейти в папку проекта
```powershell
cd D:\develop\eve\Sanderling-main\implement\read-memory-64-bit
```

## Шаг 2. Проверить `.csproj`
```powershell
Get-Content .\read-memory-64-bit.csproj
```
В `<PropertyGroup>` должны быть:
```xml
<OutputType>Library</OutputType>
<TargetFramework>net10.0-windows</TargetFramework>
<PlatformTarget>x64</PlatformTarget>
```
Если нужно править — **только** `notepad .\read-memory-64-bit.csproj` (не через here-string!).

## Шаг 3. Собрать
```powershell
dotnet build .\read-memory-64-bit.csproj -c Release
```
Ожидаем `bin\Release\net10.0-windows\read-memory-64-bit.dll`.

## Шаг 4. Опубликовать со всеми зависимостями сразу в рабочую папку
```powershell
dotnet publish .\read-memory-64-bit.csproj -c Release -r win-x64 --self-contained false -o D:\develop\eve\lib
```
`-o` перезапишет содержимое `lib` свежими файлами.

## Шаг 5. Проверить `lib`
```powershell
Get-ChildItem D:\develop\eve\lib | Select-Object Name, Length
```
Должны быть: `read-memory-64-bit.dll`, `Pine.Core.dll`, `McMaster.Extensions.CommandLineUtils.dll`, `System.Drawing.Common.dll`, `Microsoft.Extensions.*`, `System.Private.Windows.*`, `runtimes/`, `win/`.

## Шаг 6. Проверить загрузку из Python
```powershell
cd D:\develop\eve
$env:PYTHONNET_RUNTIME = "coreclr"
python -c "import clr; clr.AddReference(r'D:\develop\eve\lib\read-memory-64-bit.dll'); import read_memory_64_bit as r; print('OK', r.EveOnline64)"
```
Ожидаем `OK <class 'read_memory_64_bit.EveOnline64'>`.

> 💡 `$env:PYTHONNET_RUNTIME = "coreclr"` нужно задавать **в каждой новой сессии PowerShell** (или прописать в User-env: `[Environment]::SetEnvironmentVariable('PYTHONNET_RUNTIME','coreclr','User')`).

---

## 🗣️ Быстрый старт в новой сессии
```powershell
cd D:\develop\eve
$env:PYTHONNET_RUNTIME = "coreclr"      # обязательно для pythonnet + .NET 10
dsh web                                  # запуск DSH
openspec --version                       # проверить OpenSpec
dsh plugin --list --profile web          # проверить плагины
```

**Точка продолжения:** установка EVE на Sisi → проверка чтения памяти через `read_eve.py` (с реальным PID).


------------------------------------------------------------------------

## 📌 Финальное саммери проекта

### 🎯 Цель
Бот для EVE Online на базе **Sanderling** (чтение памяти) + **DeepSeek Harness** (AI-логика) + **OpenSpec** (планирование). Начать с **автопилота**, затем перейти к Безднам.

---

### ✅ Что сделано

#### 1. Окружение (Windows 10 LTSC x64) — очищено и стабильно
- Node.js 26.13.1, npm 11.20, pnpm 12.23, Corepack, Git 2.56, **Python 3.15.2**, VS Code 1.148.
- **.NET SDK 10.0.404** + рантаймы 6.0.36, 8.0.34, 10.0.15 (+ WindowsDesktop) — `C:\Program Files\dotnet\`.
- **Visual Studio и Installer удалены** — сборка через PowerShell + `dotnet build` (~1 с).
- .NET 9 и старая папка `C:\Users\adm\AppData\Local\Microsoft\dotnet` удалены.
- **User-env закреплено:** `DOTNET_ROOT = C:\Program Files\dotnet`, `PYTHONNET_RUNTIME = coreclr`.
- Очищено ~1,34 ГБ в `C:\Users\adm` (драйвер AMD, установщик Tor, npm-cache, пакет EVE, thumbcache, Chrome Cache).

#### 2. DSH / OpenSpec
- DSH CLI `@deepseek-ai/dsh@0.2.2-rc.5` установлен глобально, `dsh web` → `http://127.0.0.1:3080/`.
- OpenSpec CLI 2.2.0, `openspec init` в `D:\develop\eve`, 7 навыков в `~/.agents/skills/`.
- **API-ключ DeepSeek не куплен** — нужен `platform.deepseek.com`, Model ID `deepseek-flash`, вводить в DSH → Settings → Models → DeepSeek.

#### 3. Sanderling — библиотека собирается и грузится ✅
- Исходники: `D:\develop\eve\Sanderling-main\implement\read-memory-64-bit\`.
- `.csproj` (править только через **notepad**): `<OutputType>Library</OutputType>`, `<PlatformTarget>x64</PlatformTarget>`, `<TargetFramework>net10.0-windows</TargetFramework>`.
- **Сборка:**
  ```powershell
  cd D:\develop\eve\Sanderling-main\implement\read-memory-64-bit
  dotnet build .\read-memory-64-bit.csproj -c Release
  dotnet publish .\read-memory-64-bit.csproj -c Release -r win-x64 --self-contained false -o D:\develop\eve\lib
  ```
  (~1 с, `Сборка успешно выполнено`)
- `D:\develop\eve\lib` содержит `read-memory-64-bit.dll`, `Pine.Core.dll`, `System.Drawing.Common.dll`, `Microsoft.Extensions.*`, `runtimes/`, `win/`, `.deps.json`.
- **Проверка из Python:** `OK <class 'read_memory_64_bit.EveOnline64'>` ✅

#### 4. Python ↔ .NET мост — работает ✅
- `pythonnet` 3.2.1 (cp315), `pip` 26.3.
- **API `EveOnline64`:**
  | Метод | Сигнатура |
  |---|---|
  | `EnumeratePossibleAddressesForUIRootObjectsFromProcessId` | `IImmutableList<ulong>(Int32 pid)` |
  | `ReadUITreeFromAddress` | `UITreeNode(UInt64 addr, IMemoryReader, Int32 depth)` — **третий аргумент = глубина** |
  | `SerializeMemoryReadingNodeToJson` | `String(Object)` |
- Reader: `MemoryReaderFromLiveProcess(Int32 pid)`.

#### 5. Чтение памяти EVE — подтверждено на живом клиенте ✅
- EVE на **Sisi**, PID **5024**, персонаж `Nuuri Asine Sunji`, в ангаре.
- `read_eve.py`: 16 кандидатов, `UIRoot` на индексе 1, адрес `2539061739192`, `Desktop 1600×1000`.
- `ui_tree_full.json` — полный дамп (598 КБ, глубина 999, ~19 с).
- **Структура `UIRoot`:** `l_hint`, `l_dragging`, `l_menu`, `l_mloading`, `l_modal` (→ `SystemMenu:l_systemmenu`), `l_utilmenu`, `l_alwaysvisible`, `l_abovemain` (→ уведомления), `l_videoOverlay`, `l_infoBubble`, `l_main` (→ `ChatWindowStack`, **`LobbyWnd:lobbyWnd`**), `l_viewstate` (→ **`HangarLayer:l_hangar`**).
- Панель корабля (щит/броня/капа) — внутри `l_hangar` или `lobbyWnd`, глубже 2-го уровня.

#### 6. Скорость чтения — замерена ✅
- Инициализация (поиск `UIRoot`) — **~20 с**, один раз при старте бота.
- Тик (`ReadUITreeFromAddress(root, mem, 1..3)`) — **11–13 мс**, 12–37 КБ.
- Вывод: для бота — инициализация 20 с один раз, дальше точечные чтения 10–15 мс.

#### 7. Alternate UI — рабочая схема (статическая) ✅
- **PineVM (`pine.exe`) не работает**: компиляция Elm падает по памяти (`VirtualAlloc MEM_COMMIT failed`) или виснет. **Удалён.**
- **Рабочая схема — статический Alternate UI:**
  - Файл: `D:\develop\eve\alternate-ui-static\alternate-ui.html`.
  - Сервер: `cd D:\develop\eve\alternate-ui-static` → `python -m http.server 8000`.
  - Открыть: `http://localhost:8000/alternate-ui.html` (Firefox: `D:\progs\FirefoxPortable\App\Firefox64\firefox.exe`).
  - Режим **`From file`** → загрузить `D:\develop\eve\ui_tree_full.json`.
  - Живой режим (`From live game client process`) недоступен без `pine.exe`.

#### 8. Git-репозиторий — чистый и синхронизированный ✅
- **GitHub:** https://github.com/rsuleimanov1992-afk/eve
- Ветка `main`, `working tree clean`, синхронизировано с `origin/main`.
- **В git:** `.gitignore`, `README.md`, `read_eve.py`, `fast_tick.py`, `alternate-ui-static/alternate-ui.html`, `openspec/` (config.yaml, .gitkeep).
- **Вне git (в `.gitignore`):** `lib/`, `Sanderling-main/`, `ui_tree.json`, `ui_tree_full.json`, `deepseek`, `__pycache__`, `.venv`, `.vscode`, `*.log`.
- Скрипты `scan_users.ps1`, `clean_users.ps1` удалены из git и с диска.
- README содержит: структуру, окружение, быстрый старт, API библиотеки, скорость, дальнейшие шаги, PowerShell-ловушки.

---

### 📁 Текущее состояние `D:\develop\eve`
```
alternate-ui-static/   — alternate-ui.html (просмотрщик дерева)
lib/                   — read-memory-64-bit.dll + зависимости (вне git)
openspec/              — планирование
Sanderling-main/       — исходники Sanderling (вне git)
deepseek               — старое саммери (вне git)
fast_tick.py           — быстрый тик (глубина 1–3, замер)
read_eve.py            — полное чтение дерева + дамп JSON
ui_tree.json           — лёгкий дамп (глубина 0, вне git)
ui_tree_full.json      — полный дамп (598 КБ, вне git)
README.md              — документация проекта
.gitignore             — исключения
```

---

### ⏳ Следующие шаги

1. **Разобрать `ui_tree_full.json`** → найти в `l_viewstate/l_hangar` и `l_main/lobbyWnd` узлы щита/брони/капы, индикатор варпа, кнопку дока.
2. **Купить API-ключ DeepSeek** и ввести в DSH.
3. **Каркас Python-проекта** `D:\develop\eve\bot\`:
   - `state.py` — dataclass `ShipState`
   - `parser.py` — JSON Sanderling → `ShipState` (точечные чтения по кэшированным адресам)
   - `fsm.py` — FSM `Idle → NeedWarp → Warping → Arrived → Dock`
   - `input.py` — `pyautogui` + рандомные задержки
   - `mock_reader.py` — мок для тестов без игры
   - `tests/` — прогон FSM на моках
4. **Интеграция** `read_eve.py` вместо мока.
5. **Тесты — только на Sisi.**

---

### ⚠️ Важные заметки

- **PowerShell-ловушки:**
  - here-string `@'...'@` ломает порядок строк → файлы править только через `notepad`.
  - Многострочные команды выполняются в обратном порядке → по одной, дожидаясь `PS>`.
  - При копировании длинных команд теряются первые буквы → вводить внимательно.
  - `dotnet restore/build` в папке с `.csproj`+`.slnx` → указывать `.csproj` явно.
  - Файлы `.ps1` сохранять в **UTF-8**, иначе кириллица ломает парсер.
- **PineVM/живой Alternate UI — тупик** на этой машине (память). Не тратить время, использовать статический `From file`.
- **Python грузит .NET 10** из `C:\Program Files\dotnet`; `DOTNET_ROOT` в User-env обязателен.

---

### 🗣️ Быстрый старт в новой сессии
```powershell
cd D:\develop\eve
dsh web
openspec --version
```

**Просмотр дерева:**
```powershell
cd D:\develop\eve\alternate-ui-static
python -m http.server 8000
# Firefox: http://localhost:8000/alternate-ui.html → From file → ui_tree_full.json
```

**Чтение памяти (после запуска EVE):**
```powershell
cd D:\develop\eve
python .\read_eve.py
```

**Пересборка библиотеки:**
```powershell
cd D:\develop\eve\Sanderling-main\implement\read-memory-64-bit
dotnet publish .\read-memory-64-bit.csproj -c Release -r win-x64 --self-contained false -o D:\develop\eve\lib
```

**Точка продолжения:** разбор `ui_tree_full.json` (`l_viewstate/l_hangar`, `l_main/lobbyWnd`) → элементы щита/брони/капы → каркас `D:\develop\eve\bot\`.


-----------------------------------

# 📌 Саммери-дополнение (референсы для Бездн)

## ✅ Что сделано в этой сессии
Клонированы 5 референсных репозиториев в `D:\develop\` (рядом с проектом, **не внутри** `D:\develop\eve`):

| Папка | URL | Что даёт |
|---|---|---|
| `tehbot` | `francisco-franks/tehbot` | Логика Бездн в `behavior/Abyssal.iss` (язык ISXEVE, инъекционный — только как источник идей для FSM) |
| `a-bot` | `alexmckenley/A-Bot` | Архитектура бота на Sanderling: парсинг памяти, задачи, управление кораблём |
| `sanderling-upstream` | `Arcitectus/Sanderling` | Свежие offsets и исходники ядра — для обновления `read-memory-64-bit.dll` |
| `viir-bots` | `Viir/bots` | Современные примеры ботов (Elm/BotLab), включая **автопилот** `eve-online-warp-to-0-autopilot` |
| `eve-cv-bot` | `darkmatter2222/EVE-Online-Bot` | Альтернативный подход через CV/ML (не Sanderling) |

## ⚠️ Ключевые нюансы
- **`botengine-de/A-Bot`** — не «новее», а форк/зеркало 2018 г. Оригинал `alexmckenley/A-Bot` остаётся базовым.
- **`tehbot`** использует ISXEVE (инъекция) — подход **небезопасный**, брать только логику, не код.
- **`viir-bots`** на Elm + BotLab — прямой интеграции с Python/DLL нет, брать архитектурные идеи.
- **`eve-cv-bot`** (~90 МБ, много моделей) — резервный подход, если чтения памяти не хватит.

## ⏳ Следующие шаги (без изменений в основном плане)
1. **Разобрать `tehbot/behavior/Abyssal.iss`** — этапы прохождения Бездны → набросок FSM.
2. **Посмотреть `a-bot/src` и `a-bot/lib`** — как устроен парсинг памяти и задачи на Sanderling.
3. **Глянуть `viir-bots` автопилот** — свежие идеи для FSM `Idle → NeedWarp → ...`.
4. Вернуться к основному плану: разбор `ui_tree_full.json` → каркас `D:\develop\eve\bot\`.

## 🗣️ Быстрый старт в новой сессии
```powershell
cd D:\develop\eve
dsh web
openspec --version
```

**Референсы лежат рядом:**
```powershell
cd D:\develop
ls   # a-bot, eve, eve-cv-bot, sanderling-upstream, tehbot, viir-bots
```

**Точка продолжения:** открыть `D:\develop\tehbot\behavior\Abyssal.iss` и `D:\develop\a-bot\src` → извлечь этапы/архитектуру для `bot/fsm.py` и `bot/parser.py`.


---------------------------


# 📌 Саммери (с последнего дополнения)

## ✅ Что сделано

### 1. Обновление OpenSpec
- `openspec version --check` → 2.2.0, доступна **2.3.0**
- `npm install -g @fission-ai/openspec@latest` → OK (были безобидные `npm warn cleanup ENOTEMPTY` при удалении временной папки)
- `openspec update` в `D:\develop\eve` → **обновлены 7 навыков** в `~/.agents/skills` до v2.3.0

### 2. Обновление DSH
- Было: `0.2.2-rc.5` → стало: **`0.2.3-alpha.2`** (через `npm install -g @deepseek-ai/dsh@alpha`)
- `dsh plugin --profile web update` → OK (pnpm 12.23.0)

### 3. Решён конфликт порта 3080
- `dsh web` упал с `EADDRINUSE` — старый `node.exe` (PID **10960**) висел с прошлой сессии
- `Stop-Process -Id 10960 -Force` → порт освобождён (остались только `TIME_WAIT`, исчезают сами)

### 4. DSH запущен
```
dsh web: http://127.0.0.1:3080/?token=DoGDkScDdiTX1mcywutos2RVrxngsKnpl4TmEPKx0o0
```
- Модели загружены: `[llm-deepseek-account] model listing ... loaded 2 model(s), skipped 0`
- В логах есть некритичные ошибки `[deepseek-account] response rejected` (status 202, `parse-json`) — служебные запросы к аккаунту DeepSeek, на диалог с моделью не влияют

## ⚠️ Решение
**Оставить как есть** (не откатываться на стабильную `0.2.2-rc.5`). Ошибка `deepseek-account` в alpha — косметическая, DSH работает. Если начнёт мешать — откат одной командой: `npm install -g @deepseek-ai/dsh@latest` + `dsh plugin --profile web update`.

## ⏳ Следующие шаги (без изменений в основном плане)
1. **Разобрать `D:\develop\tehbot\behavior\Abyssal.iss`** — этапы Бездны → набросок FSM.
2. **Посмотреть `D:\develop\a-bot\src` / `lib`** — как на Sanderling устроены парсинг памяти и задачи.
3. **Глянуть автопилот в `D:\develop\viir-bots`** — идеи для `Idle → NeedWarp → Warping → Arrived → Dock`.
4. Вернуться к основному плану: разбор `ui_tree_full.json` (`l_viewstate/l_hangar`, `l_main/lobbyWnd`) → каркас `D:\develop\eve\bot\`.

## 🗣️ Быстрый старт в новой сессии
```powershell
cd D:\develop\eve
dsh web
openspec --version          # ожидаем 2.3.0
dsh --version               # ожидаем 0.2.3-alpha.2
```

**Точка продолжения:** открыть `D:\develop\tehbot\behavior\Abyssal.iss` → извлечь этапы прохождения Бездны для `bot/fsm.py`.


-------------------------------

## 📌 Саммери сессии

### 🎯 Итог обсуждения
Перешли от «сделать бота для Бездны» к **универсальной обвязке** — рантайм для любых ботов (автопилот, Бездна, майнинг) как сменных пакетов поведения поверх общего ядра.

### 🏗️ Архитектура (согласована)
```
core/           — не зависит от packs/
  source.py     — MemorySource, SanderlingSource, MockSource
  state.py      — GameState (нормализованный)
  action.py     — декларативные Action
  actuator.py   — PyAutoGUIActuator / NoOpActuator
  runtime.py    — snapshot → pack.tick → execute
  recorder.py   — запись/воспроизведение
packs/
  autopilot/    — BehaviorPack + BT
  abyss/        — BehaviorPack + BT
llm/            — DeepSeek: только выбор pack/цели, не Action
specs/          — OpenSpec-контракты для каждого pack
```
- **Верхний уровень — HFSM** (`Docked → InSpace → InAbyss → Critical`)
- **Внутри — Behavior Tree**
- **LLM** только планирует, Action не выдаёт

### 📚 Контракт `GameState`
Готовый эталон — **`ParsedUserInterface`** из Elm-модуля `EveOnline.ParseUserInterface` (Viir/bots, BotLab). Библиотека `read-memory-64-bit` **не отдаёт** такой формат — она даёт сырое дерево (`ui_tree_full.json`). Нужен **свой слой парсера на Python**, портированный с Elm.

### ⚖️ Решение: порт на Python, не Elm
| | Порт на Python | Elm через JS-порты |
|---|---|---|
| Языков | 1 | 3 (Py+JS+Elm) |
| Отладка | простая | сложная |
| FFI | прямой | только через ports |

Вывод: **портировать нужные функции** из `ParseUserInterface.elm` на Python. Не всё — начиная с `parseLocation`, `parseShipUI`, `parseOverview`.

### 📁 Найденные файлы (эталон — `viir-bots/.../eve-online-warp-to-0-autopilot/`)
| Файл | Путь | Размер |
|---|---|---|
| `ParseUserInterface.elm` | `...\EveOnline\ParseUserInterface.elm` | 139 КБ (типы в строках 27–288, всё в одном файле) |
| `Common.elm` | `...\Common.elm` | 5,6 КБ |

Отдельного `EveOnline.elm` во всём `D:\develop` **нет** — типы внутри `ParseUserInterface.elm`.

### ⏳ Точка продолжения
1. Пользователь выполняет сборку в один файл:
```powershell
$out = "D:\develop\_for_deepseek.txt"
Remove-Item $out -ErrorAction SilentlyContinue
"===== Common.elm =====" | Out-File $out -Encoding utf8
Get-Content "D:\develop\viir-bots\implement\applications\eve-online\eve-online-warp-to-0-autopilot\Common.elm" | Out-File $out -Append -Encoding utf8
"`n===== ParseUserInterface.elm (1-320) =====" | Out-File $out -Append -Encoding utf8
Get-Content "D:\develop\viir-bots\implement\applications\eve-online\eve-online-warp-to-0-autopilot\EveOnline\ParseUserInterface.elm" -TotalCount 320 | Out-File $out -Append -Encoding utf8
```
2. Присылает содержимое `_for_deepseek.txt` (**Common.elm целиком + ParseUserInterface.elm строки 1–320**).
3. Я разбираю импорты, уточняю, нужен ли родительский `EveOnline.elm` (для `UITreeNodeWithDisplayRegion`), и выдаю:
   - Python-датакласс `GameState` 1:1 с Elm-типами;
   - список функций парсера для первого порта (автопилот → 3–4 функции, Бездна → +2–3).

### ⚠️ PowerShell-ловушки (подтверждены)
- Блок из нескольких строк выполняется **в обратном порядке** → по одной команде, ждать `PS>`.
- Вывод обрезается `...` → использовать `ForEach-Object { "$($_.FullName)" }` вместо `Select-Object`.
- `$dir` надо задать **до** `Select-String`/`Get-ChildItem` (не после).
- `-Filter` с массивом имён не работает → `ForEach-Object` по одному.




=============================



# 📌 Саммери проекта (актуальное)

## 🎯 Цель
Универсальная обвязка (рантайм) для ботов EVE Online. Сменные пакеты поведения поверх общего ядра. Стек: Sanderling (память) + DeepSeek (LLM) + OpenSpec (спеки).

---

## ✅ Окружение (Windows 10 LTSC x64)
- Node 26.13.1, Python 3.15.2, .NET SDK 10.0.404 + рантаймы 6/8/10.
- DSH `0.2.3-alpha.2` (`dsh web` → http://127.0.0.1:3080/), OpenSpec 2.3.0.
- `PYTHONNET_RUNTIME = coreclr` (env User + в каждой сессии PowerShell).
- API-ключ DeepSeek **не куплен** (нужен `platform.deepseek.com`, Model ID `deepseek-flash`).

---

## ✅ Sanderling + pythonnet
- DLL: `D:\develop\eve\lib\read-memory-64-bit.dll` (собран из `Sanderling-main\implement\read-memory-64-bit`, Library/x64/net10.0-windows).
- pythonnet 3.2.1, загрузка `OK <class 'read_memory_64_bit.EveOnline64'>`.
- **API:** `EnumeratePossibleAddressesForUIRootObjectsFromProcessId(pid)`, `ReadUITreeFromAddress(addr, reader, depth)`, `SerializeMemoryReadingNodeToJson(node)` → JSON-строка → `json.loads` → dict.
- Чтение: init ~20 с (один раз), тик depth 1–3 → 11–13 мс, 12–37 КБ.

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
- `core/state.py` = контракт (dataclass'ы, 1:1 с Elm `ParsedUserInterface` от Viir). Без логики, без импортов кроме stdlib.
- `core/parser.py` = единственный мост: dict → `ParsedUserInterface`. Не импортирует `lib/`.
- `core/source.py` = единственная точка соприкосновения с DLL (`SanderlingSource` / `MockSource`).

---

## ✅ Источник контракта — Elm Viir
Файлы прочитаны и зафиксированы:
- `Common.elm` (5,6 КБ) — утилиты.
- `ParseUserInterface.elm` (139 КБ) — все типы + `parse_*` функции.
- `MemoryReading.elm` — форма `UITreeNode`: `pythonObjectAddress`, `pythonObjectTypeName`, `dictEntriesOfInterest: Dict[str, Value]`, `children: Maybe (List UITreeNodeChild)`.

`EveOnline.elm` отдельно не существует — типы внутри `ParseUserInterface.elm`.

**Решение:** парсер принимает `dict` (результат `json.loads` от `SerializeMemoryReadingNodeToJson`), не .NET-объект. Рефлексия pythonnet не нужна.

---

## ✅ Ключевое решение: один парсер, все поля Optional
Дерево в ангаре и в космосе разное, но **файл сэмпла — один на состояние**, парсер — **один**. Различие по полям:
- `station_window != None` → в ангаре
- `station_window == None` и `ship_ui != None` → в космосе
- `ship_ui.indication.maneuver_type` → Warp/Jump/Orbit/Approach

FSM читает поля и решает. Двух парсеров нет. Так делают Viir, A-Bot, tehbot.

---

## ✅ Файлы в проекте (5 + сэмплы)
```
D:\develop\eve\
├── core\
│   ├── __init__.py      (пустой)
│   ├── state.py         контракт ParsedUserInterface
│   └── parser.py        dict → ParsedUserInterface
├── tools\
│   └── capture.py       PID → samples/*.json
├── samples\
│   ├── docked.json
│   └── in_space.json
├── check.py             samples/*.json → печать полей
└── ui_tree_full.json    (старый, = docked по содержанию)
```

В git: `core/`, `tools/`, `check.py`, `README.md`, `.gitignore`, `openspec/`, `alternate-ui-static/alternate-ui.html`. Вне git: `lib/`, `Sanderling-main/`, `samples/*.json`, `ui_tree*.json`, `__pycache__`, `.venv`.

---

## ✅ Phase 1+2 парсера — готово
Реализовано в `core/parser.py`:
- Секция 0: `parse_from_json_dict`, `parse_from_json_file`.
- Секция 1–3: `_to_int`, `_to_float`, `_to_bool`, `get_display_text` (включая Link-объект), `get_color_percent`, `get_rotation`, `get_opacity`.
- Секция 4–6: `DisplayRegion`, `subtract_region_from_region`, `as_ui_tree_node_with_display_region` (occlusion), `list_descendants_with_display_region`.
- Секция 7: `parse_number_truncating…`, `parse_overview_entry_distance_in_meters_from_text`.
- Секция 8: `parse_ship_ui_from_ui_tree_root` (HP, cap, indication, modules, heat).
- Секция 9: `parse_info_panel_container_from_ui_root` (location, route, agent missions, icons).
- Секция 10: `parse_overview_window`, `parse_overview_window_entry`.
- Секция 11–13: `parse_selected_item_window`, `parse_station_window` (undock/abort), `parse_neocom`, `parse_layer_abovemain`.
- Секция 14: `parse_user_interface_from_ui_tree` — собирает всё.

**Phase 3 (позже):** `parse_targets`, `parse_drones_window`, `parse_inventory_windows`, `parse_context_menus`, `parse_module_button_tooltip`, `parse_heat_status_tooltip`.

---

## 🚀 Как проверить (кратко)
```powershell
cd D:\develop\eve
$env:PYTHONNET_RUNTIME = "coreclr"

# 1. Снять (в ангаре)
python tools\capture.py 5024 samples\docked.json
# 2. Снять (в космосе)
python tools\capture.py 5024 samples\in_space.json
# 3. Проверить
python check.py samples\docked.json
python check.py samples\in_space.json
```

**Ожидаемо:**

| | docked | in_space |
|---|---|---|
| `station` | True | False |
| `undock` | True | — |
| `ship_ui` | True | True |
| `hp` | числа | числа |
| `overviews` | 0–1 | ≥1 |

Если `ship_ui: False` или `TypeError` — присылать вывод, чинить `state.py`/`parser.py`.

---

## ⏳ Точка продолжения
1. Прогнать `capture.py` + `check.py` на обоих состояниях.
2. Если зелёное — **Phase 3** парсера (targets, drones, inventory, context_menus, tooltips).
3. Затем `core/action.py`, `core/source.py` (`SanderlingSource`/`MockSource`), `core/pack.py` (Protocol).
4. Затем первый пакет — `packs/autopilot` (undock → warp → dock).
5. Затем `packs/abyss` по `tehbot/behavior/Abyssal.iss`.
6. Параллельно — `tests/contract/test_gamestate_invariants.py` (10 инвариантов).

---

## 🧭 Этапы HFSM Бездны (из `tehbot/behavior/Abyssal.iss`)
```
InStation? !StatusGreen → LoadAmmo/Drones→Repair→DropOff→Reload→Undock
InSpace & !InAbyss → CheckStatus (40% пороги) → GoToAbyss / GoToStation
InSpace & InAbyss → RunTheAbyss (JerksPresent: бой / зачистка → TouchTheConduit)
```
Хелперы для `packs/abyss/helpers.py`: `in_abyss`, `jerks_present`, `distant_trash` (Overmind/Tyrannos/Thunderchild/Leshak/Deepwatcher), `marshal_present` (TypeID 56176–56178), `lootboxes_present`, `mtu_deployed`.

---

## 📚 Референсы (`D:\develop\`, вне git)
| Папка | Что |
|---|---|
| `viir-bots` | Elm-эталон парсера + автопилот (главный референс) |
| `tehbot` | Логика Бездн (`behavior/Abyssal.iss`) |
| `a-bot` | Архитектура на Sanderling |
| `sanderling-upstream` | Свежие offsets, исходники ядра |
| `eve-cv-bot` | Альтернатива через CV (резерв) |

---

## ⚠️ PowerShell-ловушки
- Многострочные блоки выполняются в обратном порядке → по одной, ждать `PS>`.
- here-string `@'...'@` ломает порядок → файлы через `notepad`.
- `-Filter` с массивом не работает → `ForEach-Object`.
- `dotnet build/publish` — указывать `.csproj` явно (рядом `.slnx`).
- `.ps1` в UTF-8.

---

## 🗣️ Быстрый старт
```powershell
cd D:\develop\eve
$env:PYTHONNET_RUNTIME = "coreclr"
dsh web
openspec --version    # 2.3.0
dsh --version         # 0.2.3-alpha.2
python check.py samples\docked.json
```



=====================


## Про README и саммери

Это разные вещи, оба нужны:

| | README.md (в репо) | Саммери (в чате) |
|---|---|---|
| Для кого | Для тебя и GitHub | Для контекста LLM между сессиями |
| Что внутри | Как запустить, API, структура | Прогресс, решения, ловушки, точка продолжения |
| Где живёт | `D:\develop\eve\README.md`, в git | В чате / отдельном файле |

README я уже написал (предыдущее сообщение) — он готов, положи в `D:\develop\eve\README.md`. Саммери — ниже.

---

# 📌 Саммери проекта (актуальное, v5)

## 🎯 Цель
Универсальная обвязка для ботов EVE Online. Сменные пакеты поведения поверх общего ядра. Первые пакеты: автопилот → Бездна. Стек: Sanderling (память) + DeepSeek (LLM) + OpenSpec (спеки).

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
- **В git:** `core/`, `tools/`, `check.py`, `README.md`, `.gitignore`, `openspec/`, `alternate-ui-static/alternate-ui.html`, `read_eve.py`, `fast_tick.py`.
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
├── README.md            (готов, положить в корень)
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
| `README.md` | ✅ готов (вставить в корень) |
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

## ⏳ Phase 3 — что нужно и почему нет данных

**Парсеры:** `parse_targets`, `parse_drones_window`, `parse_inventory_windows`, `parse_context_menus`, `parse_module_button_tooltip`, `parse_heat_status_tooltip`.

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
| `with_drones.json` | открыть Drone Window (Shift+F) → дроны в космос | `python tools\capture.py <PID> samples\with_drones.json` |

После каждого — `python tools\debug.py samples\<файл>.json` → смотрим Top-25 типов → убеждаемся, что `TargetInBar` / `ContextMenu` / `InventoryPrimary` / `DroneView` реально в дереве.

**Минимум для старта Phase 3: 3 сэмпла** — targets, context_menu, inventory.

---

## ⚠️ Про гайд Sanderling (`how-to-collect-samples...`)

Гайд **не про наш сценарий**. Он про снятие **сырых слепков процесса** (ZIP с дампом памяти + скриншоты) для разработчиков Sanderling, чтобы чинили offsets. Нам это не нужно — DLL уже работает, отдаёт валидный JSON. `capture.py` — правильный инструмент для разработки парсера. Гайд пригодится **только если CCP сломает offsets** после патча.

---

## ⏳ Точка продолжения
1. `git add core\ tools\ check.py README.md` → commit → push (убедиться, что `samples/*.json` в `.gitignore`).
2. Снять 3 сэмпла: `with_targets`, `with_context_menu`, `with_inventory`.
3. Прогнать `debug.py` на каждом → зафиксировать реальные имена типов.
4. Написать Phase 3: сначала `parse_targets` (для Бездны), потом `parse_context_menus` (для автопилота), потом `parse_inventory_windows`.
5. Проверить через `check.py` (расширить вывод под targets/inventory/context).
6. `core/action.py`, `core/source.py`, `core/pack.py`, `core/runtime.py`.
7. Первый пакет — `packs/autopilot` (undock → warp → dock).
8. `packs/abyss`.
9. Параллельно — `tests/contract/test_gamestate_invariants.py`.

---

## 🧭 Этапы HFSM Бездны (из `tehbot/behavior/Abyssal.iss`)
```
InStation? !StatusGreen → LoadAmmo/Drones→Repair→DropOff→Reload→Undock
InSpace & !InAbyss → CheckStatus (40% пороги) → GoToAbyss / GoToStation
InSpace & InAbyss → RunTheAbyss (JerksPresent: бой / зачистка → TouchTheConduit)
```
**Подсостояния:**
- Бой: наркотики при щит/броня <40%; orbit Cache/Wreck 2.5 км, MTU 5 км, элитки 15–27 км, кондуит 15 км; Marshal 10 км.
- Зачистка: `CmdReloadAmmo` → ремонт HiSlot0 → loot → `CmdStopShip` → `TouchTheConduit`.
- `TouchTheConduit`: approach ≤2.5 км → Activate; Transfer = следующая, Origin = выход.

**Хелперы для `packs/abyss/helpers.py`:** `in_abyss`, `jerks_present`, `distant_trash` (Overmind/Tyrannos/Thunderchild/Leshak/Deepwatcher), `marshal_present` (TypeID 56176–56178), `lootboxes_present`, `mtu_deployed`.

---

## 📚 Референсы (`D:\develop\`, вне git)
| Папка | Что |
|---|---|
| `viir-bots` | Elm-эталон парсера + автопилот (главный референс) |
| `tehbot` | Логика Бездн (`behavior/Abyssal.iss`) |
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