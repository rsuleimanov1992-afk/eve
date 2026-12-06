# 📄 ABYSS-STAGE-1.md — Бот Бездны, Этап 1: Kestrel (ракетный путь)

Документ фиксирует решения по `packs/abyss` для **первой версии бота**: ракетный фрегат Kestrel, T0 Dark. **Курс — только ракетные корабли** (без дронов). Логика боя и навигации — порт проверенных паттернов из `tehbot`, EVE University и обсуждений сообщества. Реализация — на Sanderling + PyAutoGUI.

---

## 🎯 Контекст

- **Персонаж:** новый альфа-клон, 1 млн SP по рефералке.
- **Цель:** автоматическое прохождение Бездн по циклу `dock → undock → activate filament → combat → loot → conduit → dock`.
- **Приоритет:** **простота и надёжность** первой версии.
- **Принцип 1:** логика решений берётся из референсов, не изобретается. Реализация действий — своя (Sanderling, не ISXEVE).
- **Принцип 2:** **только ракетные корабли.** Дроны не рассматриваем — они усложняют логику (запуск, отзыв, HP, позиционирование) без выигрыша на старте.

---

## 🔀 Граница «логика / реализация»

| | `tehbot` (ISXEVE, LavishScript) | Мы (Sanderling, Python) |
|---|---|---|
| **Данные** | Готовые структуры (TypeID, дистанции, HP) | Сырое UI-дерево → `parser.py` |
| **Действия** | `EVE:ActivateModule`, `EVE:Undock`, `EVE:WarpTo` | Клик по координатам / клавиша (PyAutoGUI) |
| **Надёжность** | Высокая (API игры) | Ниже (зависит от UI, координат, задержек) |

**Что берём из `tehbot`:**
- Логику решений: приоритизация целей, пороги (40/50%), перегрев при угрозе.
- Архитектуру: MiniModes, StateQueue, `FightOrFlight`.
- Паттерны движения: orbit 1 км, пульс AB, `Skybreaker` → overheat.

**Что НЕ берём:**
- Код действий (`EVE:*` команды, LavishScript).
- Инъекцию в клиент.
- Привязку к конкретному фиту (`tehbot` универсален).

**Вывод:** портируем проверенные решения на другой стек.

---

## 🚀 Корабль: Kestrel (ракетный фрегат)

**Почему Kestrel:**
- Одна сущность (цель) — нет управления дронами.
- Больше запас по танку (33 EHP/s) — важно для бота с задержками реакции.
- Меньше состояний HFSM → меньше отладки.
- Проверен сообществом (Macro Laboratory): Kestrel + T2 лёгкие ракеты (DPS ~120) для Electrical Calm — «outlast all spawns day in and day out», 15–18M ISK/ч.

**Базовый фит (EVE University):**
| Параметр | Значение |
|---|---|
| DPS | 82 (120 с T2 launchers) |
| Танк | 33 EHP/s |
| Цена фита | ~4.4M ISK |
| Требуется SP | ~800k (у нас 1 млн) |
| Тип филамента | **Dark** T0 |

**Роль Kestrel:** тестовый стенд для всего цикла. Потеря ~4M ISK — не катастрофа.

---

## 📈 Tier: T0 (Tranquil), филамент **Dark**

| Параметр | Значение |
|---|---|
| Tier | T0 Tranquil |
| Тип урона | **Dark** (под ракеты Kestrel) |
| Доход | ~12–25M ISK/ч |
| Риск | Минимальный, потеря фрегата ~4M ISK |
| Таймер | 20 минут (потом корабль и капсула уничтожаются) |

**Почему T0:** самый дешёвый способ отладить цикл. T1+ — после 10+ стабильных T0 забегов.

---

## 📋 Пререквизиты (готовит человек, не бот)

1. **Филаменты в карго** — бот не покупает и не летит за ними.
2. **Две «зелёные» букмарки в текущей системе:**
   - **Станция** — стыковка, пополнение боезапаса, ремонт.
   - **Safe Spot** — активация филамента (чтобы не ганкнули у станции).
3. **Боезапас на станции** — пополнение между забегами.
4. **Kestrel фичен и в доке** — бот стартует из `Docked`.
5. **Настройка**: какой филамент (Dark T0), станция, safe spot.

**Бот НЕ делает:** покупку, фит, логистику, продажу лута.

---

## 🛡️ Стратегия выживания (КРИТИЧНО)

**В Бездне нельзя варпать.** Экземпляр изолирован, клоакинг недоступен. Единственные выходы:
- Активировать **Transfer** / **Origin** кондуит.
- Дождаться 20-минутного таймера → корабль и капсула уничтожаются.

Поэтому «план Б» в виде «варп в safe spot» **не существует**. Стратегия строится на трёх принципах:

### 1. Приоритизация угроз (Target Prioritization) — из `tehbot/obj_PrioritizedTargets`
Порядок:
1. **`Skybreaker Disparu Troop`** — «overheat everything so it dies as fast as possible».
2. **`Devoted Hunter`** — «orbit him at 500m», «both reppers running».
3. **`LANCE`** — фокус при появлении.
4. Остальные NPC — **ближайший** («work down from closest to furthest»).
5. Кэш / Wreck (для лута) — последнее.

### 2. Контроль дистанции (Range Control) — из EVE Uni + форумов
- Базовая орбита — **1 км** (Maeden Anthar: «Setting orbit to 1k has worked for me… some rats move fast enough that the bit of extra distance meant missiles were not making it»).
- `Devoted Hunter` — **500 м**.
- Опция «кайтинг» — до **10 км**, не дальше (vorton arc = 10 км).
- Против быстрых — **пульс AB** на 7–8 км, чтобы сократить разрыв.

### 3. Перегрев и «Fight or Flight» — из `tehbot/FightOrFlight.iss` + EVE Uni
- При `Skybreaker`/`Devoted Hunter` — **сразу перегрев** оружия/харднеров.
- В «страшных» DPS-комнатах (Needles, Hunters) — перегрев **при щите ≤50%**.
- Если щит продолжает падать и цель не умирает — **подход к кондуиту** (единственный реальный выход).
- **Не бой до конца**, если бой проигран.

---

## 🔄 Цикл работы (HFSM)

```
Docked
  ↓ (есть филамент, safe spot, станция известны)
Undocking
  ↓
WarpToSafeSpot
  ↓
ActivatingFilament
  ↓
InAbyssCombat
  ├─ prioritize_targets() — Skybreaker > Devoted Hunter > LANCE > ближайший
  ├─ maintain_range() — orbit 1 км / Devoted Hunter 500 м / кайтинг 10 км
  ├─ manage_modules() — перегрев при угрозе, шилд-бустер/репперы
  ├─ if shield < threshold and no progress → EmergencyExit (подход к кондуиту)
  ├─ reload_ammo() (если боезапас < X)
  └─ loot() (MTU 1 км LootAll / Wreck 2 км)
  ↓
ActivatingConduit (approach ≤2.5 км → Activate)
  ↓ (Transfer / Origin)
WarpToStation
  ↓
Docking
  ↓
Docked (цикл замыкается, если есть ещё филаменты)
```

**При потере корабля** — цикл прерывается, бот → `Critical`.

---

## 🧭 Что нужно для `packs/abyss`

### Парсеры (Phase 3) — только для ракетного бота

1. **`parse_targets`** — цели в баре (тип, `isActiveTarget`) — **критично для приоритизации**.
2. **`parse_overview_windows`** — цели, типы (`Skybreaker`, `Devoted Hunter`, `LANCE`), дистанции — **критично для range control**.
3. **`parse_context_menus`** — Orbit (1 км / 500 м / 10 км), Approach, Loot All.
4. **`parse_inventory_windows`** — филаменты, аммо, карго.
5. **`parse_module_button_tooltip`** — `optimalRange` (проверка дистанции).

**Не нужны (и не будут):**
- ~~`parse_drones_window`~~ — дроны вне курса.
- ~~`parse_squadrons_ui`~~ — carriers/fighters вне курса.

### Действия (`core/action.py`) — реализация на PyAutoGUI

- `ClickAt(region)` — клик по UI (замена `EVE:*` команд).
- `ClickInContextMenu(text)` — Orbit / Approach / Loot All.
- `KeyPress(vk)` — F1–F2 (launchers), Ctrl+клик (lock target), Shift+клик (overheat).
- `NoOp(reason)` — с логом.

**Важно:** каждое действие — клик/клавиша. Никакого прямого API. Задержки 50–150 мс между кликами (антидетект + время на отрисовку UI).

### Состояния HFSM (Kestrel)

`Docked`, `Undocking`, `WarpToSafeSpot`, `ActivatingFilament`, `InAbyssCombat`, `PrioritizeTargets`, `MaintainRange`, `ManageModules`, `EmergencyExit`, `ReloadingAmmo`, `Looting`, `ActivatingConduit`, `WarpToStation`, `Docking`, `Critical`.

---

## 🚀 Ракетный путь развития (без дронов)

Отказ от дронов — не тупик. Внутри ракетного класса есть проверенная прогрессия, которая позволяет масштабировать бота без смены «школы».

| Этап | Корабль | Tier | Роль |
|---|---|---|---|
| **1 (сейчас)** | **Kestrel** | T0 Dark | Тестовый стенд, отладка цикла |
| **2** | **Corax** (эсминец) или **Hookbill** (фрегат) | T1 Calm | «Более прощающий» (Corax) / «превосходный» (Hookbill) |
| **3** | **Caracal** | T1–T2 | Базовый ракетный крейсер, работает на альфе |
| **4** | **Caracal Navy Issue** | T2–T3 | Улучшенный урон/живучесть |
| **5** | **Cerberus** | T4–T6 | Топ линейки, HAC |

**Логика бота не меняется** при смене корабля: `PrioritizeTargets`, `MaintainRange`, `ManageModules` — те же. Меняются только конкретные параметры (дистанции, пороги, названия модулей в конфиге).

**Почему это правильно:**
- Одна «школа» (missiles) → одна логика наведения/урона.
- Нет `DroneControl` → меньше состояний HFSM, меньше отладки.
- Прогрессия проверена сообществом (Caldari missile line — стандарт для альфа-абисс-бота).
- Рост дохода без переписывания архитектуры.

---

## ⚠️ Рекомендации (адаптировано из референсов)

1. **Безопасность = контроль, не побег.** В Бездне нельзя варпать — выживание через приоритизацию, кайтинг и своевременный выход через кондуит.
2. **AB предпочтительнее MWD** — лучший контроль дистанции.
3. **«Человеческое» поведение** — случайные задержки 50–150 мс.
4. **Знать «run-enders»** — `Skybreaker`, `Devoted Hunter`. Против них — перегрев + фокус или выход.
5. **T0 → T1** — не прыгать выше, пока T0 не стабилен 10+ забегов.
6. **Ракеты = предсказуемость.** Rакета всегда попадёт, если цель в радиусе — проще логика `MaintainRange`, чем для турелей.

---

## 📚 Референсы (что откуда взято)

| Источник | Что дал |
|---|---|
| `tehbot/behavior/Abyssal.iss` | HFSM + StateQueue, пороги 40%, `TouchTheConduit`, логика reload/loot |
| `tehbot/obj_PrioritizedTargets.iss` | логика приоритизации целей (адаптирована под Kestrel) |
| `tehbot/FightOrFlight.iss` | принципы «бой или отступление» (переосмыслено для Бездны) |
| `tehbot/AutoModule.iss` | автоматическое управление харднерами/репперами |
| `viir-bots` (Elm) | эталон парсера (targets, context_menus, inventory) |
| EVE University wiki | фит Kestrel для T0, SP, цели-«run-enders», orbit 1 км, перегрев при 50% щита |
| Macro Laboratory форум | Kestrel + T2 launchers, доходность, кайтинг 10 км, прогрессия Caracal → Cerberus |

**Важно:** из `tehbot` берём **логику решений**, не код. Реализация — на Sanderling + PyAutoGUI.

---

## 🎯 Итоговое решение (Этап 1)

- **Корабль:** Kestrel (ракетный фрегат, ~4.4M ISK).
- **Tier:** T0 Tranquil, филамент **Dark**.
- **Доход:** ~12–25M ISK/ч.
- **Курс:** только ракетные корабли (missiles), без дронов.
- **Стратегия выживания:** приоритизация → кайтинг → выход через кондуит при угрозе (не варп).
- **Логика:** портируется из `tehbot` (obj_PrioritizedTargets, FightOrFlight, AutoModule) + EVE Uni + форумы.
- **Реализация:** Sanderling + PyAutoGUI (клики/клавиши, не API).
- **Приоритет парсеров:** targets + overview → context_menus → inventory → tooltips.
- **Что вне бота:** покупка, фит, логистика.
- **Следующий этап** (после стабильного T0): Corax/Hookbill на T1, затем Caracal. Дроны не рассматриваем.