# EVE Online Bot

Бот для EVE Online: чтение памяти через **Sanderling** + AI-логика **DeepSeek Harness (DSH)** + планирование **OpenSpec**. Старт — автопилот, далее — Бездны.

## Структура

```
D:\develop\eve\
├── alternate-ui-static\   # статический просмотрщик дерева UI (alternate-ui.html)
├── lib\                   # read-memory-64-bit.dll + зависимости (pythonnet)
├── openspec\              # планирование (OpenSpec)
├── Sanderling-main\       # исходники Sanderling (библиотека read-memory-64-bit)
├── bot\                   # каркас бота (в разработке)
├── clean_users.ps1        # очистка C:\Users\adm (кэши, установщики)
├── scan_users.ps1         # анализ размеров папок в C:\Users\adm
├── read_eve.py            # полное чтение дерева UI + дамп JSON
├── fast_tick.py           # быстрый тик (глубина 1–3, замер скорости)
├── ui_tree.json           # лёгкий дамп дерева (глубина 0)
├── ui_tree_full.json      # полный дамп дерева (598 КБ)
└── README.md
```

## Окружение

- **Windows 10 LTSC x64**
- **.NET SDK 10.0.404** + рантаймы 6.0.36, 8.0.34, 10.0.15 (`C:\Program Files\dotnet`)
- **Python 3.15.2** + `pythonnet` 3.2.1
- **Node.js 26.13.1**, npm 11.20, pnpm 12.23
- **Git 2.56**, VS Code 1.148 (Visual Studio удалена — не нужна)
- **DSH CLI** `@deepseek-ai/dsh@0.2.2-rc.5` (`dsh web` → http://127.0.0.1:3080/)
- **OpenSpec CLI** 2.2.0

### Переменные окружения (User-env)

| Переменная | Значение |
|---|---|
| `DOTNET_ROOT` | `C:\Program Files\dotnet` |
| `PYTHONNET_RUNTIME` | `coreclr` |

## Быстрый старт

```powershell
cd D:\develop\eve
dsh web
openspec --version
```

### Чтение памяти EVE

1. Запустить EVE Online (Sisi), узнать PID:
   ```powershell
   Get-Process exefile | Select-Object Id, ProcessName, MainWindowTitle
   ```
2. Подставить PID в `read_eve.py` (переменная `PID`), запустить:
   ```powershell
   python .\read_eve.py
   ```
   Результат: `ui_tree_full.json`.

### Просмотр дерева UI

```powershell
cd D:\develop\eve\alternate-ui-static
python -m http.server 8000
```
Открыть в Firefox: `http://localhost:8000/alternate-ui.html` → **From file** → загрузить `ui_tree_full.json`.

Живой режим (`From live game client process`) недоступен: PineVM (`pine.exe`) не работает на этой машине (компиляция Elm падает по памяти).

### Пересборка библиотеки Sanderling

```powershell
cd D:\develop\eve\Sanderling-main\implement\read-memory-64-bit
dotnet build .\read-memory-64-bit.csproj -c Release
dotnet publish .\read-memory-64-bit.csproj -c Release -r win-x64 --self-contained false -o D:\develop\eve\lib
```

## API библиотеки (`read_memory_64_bit.EveOnline64`)

| Метод | Сигнатура |
|---|---|
| `EnumeratePossibleAddressesForUIRootObjectsFromProcessId` | `IImmutableList<ulong>(Int32 pid)` |
| `ReadUITreeFromAddress` | `UITreeNode(UInt64 addr, IMemoryReader, Int32 depth)` — **3-й аргумент = глубина** |
| `SerializeMemoryReadingNodeToJson` | `String(Object)` |

Reader: `MemoryReaderFromLiveProcess(Int32 pid)`.

## Скорость

- Инициализация (поиск `UIRoot`) — **~20 с**, один раз.
- Тик (`ReadUITreeFromAddress(root, mem, 1..3)`) — **11–13 мс**, 12–37 КБ.

## Важно

- **PowerShell-ловушки:**
  - here-string `@'...'@` ломает порядок строк → файлы править только через `notepad`.
  - Многострочные команды выполняются в обратном порядке → по одной, дожидаясь `PS>`.
  - При копировании длинных команд теряются первые буквы → вводить внимательно.
  - `dotnet restore/build` в папке с `.csproj`+`.slnx` → указывать `.csproj` явно.
  - Файлы `.ps1` сохранять в **UTF-8**, иначе кириллица ломает парсер.
