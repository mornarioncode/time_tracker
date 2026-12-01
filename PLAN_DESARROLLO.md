# Plan de desarrollo — Time Tracker

- **Fecha:** 2026-11-18
- **Fuente:** Solicitud del usuario (requisitos de producto) + investigación técnica del agente de planificación
- **Propósito:** Guía de implementación fase a fase de una aplicación de time tracking estilo Toggl, de concepto sencillo, escrita en Python con Flet, con persistencia SQLite y prioridad en Windows.

---

## 1. Resumen del proyecto y objetivos

Time Tracker es una aplicación de seguimiento de tiempo con un concepto muy simple:

1. Al iniciar el programa se **crea una sesión de trabajo** o se **selecciona una existente**.
2. Se crean **tareas** (solo nombre) en un **catálogo global** reutilizable entre sesiones *(cambio de modelo del usuario, 18/11/2026; ver §5)*.
3. Al **seleccionar una tarea** se guarda fecha/hora de inicio. Al **cambiar de tarea** o al **terminar la sesión** se guarda fecha/hora de fin, y el intervalo resultante se añade a una lista.
4. La aplicación ofrece **reporting con estadísticas** de la actividad (totales por tarea, día, semana, filtros y gráficos).

**Objetivos:**

- Interfaz **muy limpia**, estilo Material, sin fricción para el usuario.
- **Persistencia** de sesiones, tareas e intervalos entre arranques (SQLite).
- Plataformas: **Windows (prioritario)**, Android (Fase 5). iPhone/iPad **pospuesto: pendiente de Fase 6 (ruta gratuita CI + AltStore)** — ya **NO** es "fuera de alcance por no tener Mac" (decisión del usuario, 26/11/2026); sigue **sin ser prioridad frente a Android** (ver §6 Fase 5/6 y §8, riesgo 2).
- Todo el código en **Python** (requisito explícito del usuario).

**Fuera de alcance del MVP:** sincronización en la nube, multiusuario, colaboración, estimaciones/presupuestos, plugins, notificaciones de escritorio, modo offline multi-dispositivo.

---

## 2. Punto de partida (estado actual y decisión de empezar de cero)

El repositorio contiene hoy un esqueleto CLI casi vacío:

| Fichero | Contenido actual |
|---|---|
| `main.py` | Menú CLI con 5 opciones (cargar sesión, nueva sesión, listar, eliminar, salir) cuyo cuerpo está **sin implementar**. Incluye un *leftover* irrelevante: `load_dotenv()` para una API key de OpenAI (`python-dotenv`), que no guarda relación con el proyecto. |
| `time_tracking.py` | Clase `session` con `start()`, `stop()`, `get_duration()`, `add_task()`, `get_tasks()`. Sin modelo `Task`, sin persistencia, sin UI. `add_task` solo hace `list.append` de un objeto genérico. |
| `README.md` | Solo la línea `# time_tracker`. |
| Otros | `.venv`, `.git`, `.gitignore`, `.env` (este último, también heredado del leftover de OpenAI). |

**Decisión: empezar de cero.** *Justificación:* el código existente no aporta lógica reutilizable (no hay modelo de datos, ni persistencia, ni UI, y la única clase `session` se reescribiría casi entera al introducir SQLite y entry intervals), así que eliminarlo evita lastre y el *leftover* de OpenAI/.env queda descartado de fábrica. Esta decisión está **autorizada expresamente por el usuario**.

Consecuencias:

- `main.py` y `time_tracking.py` se **eliminan** en Fase 0 (junto con `.env` y la dependencia `python-dotenv`).
- `README.md` se reescribe (fase posterior al MVP o al final de la Fase 0, según se decida) — *mínimo requerido: rellenarlo con instrucciones de arranque*.
- `.gitignore` se revisa/conserva (es útil tal cual; se ampliará con entradas de builds, `.venv`, `dist/`, `build/`, `*.db`).
- No se migra ningún dato previo porque **no existe persistencia previa**.

---

## 3. Stack tecnológico y justificación

### 3.1 Stack elegido

| Capa | Elección |
|---|---|
| Lenguaje | Python 3.11+ (requisito del usuario) |
| UI | **Flet** (elegido explícitamente por el usuario) |
| Persistencia | **SQLite** vía `sqlite3` de la stdlib (recomendación aceptada) |
| Charts | `flet-charts` (gráficos de barras/líneas/tarta para reporting) |
| Tests | `pytest` (+ `pytest-cov` opcional) |
| Empaquetado Windows | `flet build windows` (prioritario) / PyInstaller (alternativa) |
| Empaquetado Android | `flet build apk` |
| Empaquetado iOS | `flet build ipa` — **solo en macOS** → **GitHub Actions con runner macOS** + sideload con **AltStore/Sideloadly** (Apple ID gratuito); **pospuesto a la Fase 6** (ruta gratuita, 0 $) |
| Gestión de dependencias | **`uv`** — **fijado** (decisión del usuario), con `pyproject.toml` |

### 3.2 Investigación técnica (comparativa resumida)

Comparativa realizada: **Flutter / Flet / BeeWare / Kivy / PySide6 / React Native + RN for Windows / Tauri / .NET MAUI**.

**Gana Flet** para este caso porque:

- **Reutiliza Python**: no hay que abandonar el lenguaje (requisito duro del usuario).
- **Curva mínima**: API declarativa simple, ideal para un concepto sencillo.
- **UI estilo Material limpia** de serie, justo lo que pide el producto.
- `flet build windows` genera un **.exe** sin escribir código nativo.
- Soporta **SQLite** directamente y **charts** (`flet-charts`) para reporting.
- `flet build` genera también **APK** para Android desde Windows/Linux.

**Riesgos conocidos de Flet (ver también §8):**

- Debe **Flutter por debajo**, lo que implica un *cold start* mayor (más visible en móvil).
- Ecosistema de extensiones más pequeño que Flutter/React.
- **iOS: compilar requiere un Mac** (o CI con Mac, p. ej. GitHub Actions con `runs-on: macos-*`); **no hay Mac** → la ruta elegida es **CI con runner macOS + sideload con AltStore/Sideloadly (Apple ID gratuito)**, **pospuesta a la Fase 6** (ver §6 Fase 6).
- Móvil **menos probado que desktop**: se prioriza Windows primero, se validan Android/iOS después.
- Posibles cambios de **licencia/estrategia** de la empresa detrás de Flet (Flet tiene modelo freemium en su SDK cloud; el uso local/CLI es open source hoy — verificar versión al fijar dependencias).

**Alternativas descartadas (motivo breve):**

| Alternativa | Por qué se descarta |
|---|---|
| Flutter | Exigiría abandonar Python (Dart). |
| Qt (PySide6) | Sin vía oficial a móviles; licencias/peso innecesarios aquí. |
| Kivy | UI poco pulida; estética alejada del "muy limpio" pedido. |
| React Native + RNW | Soporte de Windows efímero/madurez dudosa; abandona Python. |
| Tauri | Móvil inmaduro; requiere Rust/JS. |
| .NET MAUI | Reescritura total en C#/XAML. |
| BeeWare | Ecosistema y tooling de builds menos fiables que Flet para este alcance. |

---

## 4. Arquitectura de la aplicación

Arquitectura en **capas** con dependencias unidireccionales: `ui → core → storage`, donde `core` no conoce a `ui` ni a `storage` (la persistencia se abstraerá tras un repositorio).

```
time-tracker/
├── main.py                  # punto de entrada: arranca la app Flet
├── pyproject.toml           # dependencias (uv)
├── README.md
├── PLAN_DESARROLLO.md
├── core/                    # lógica de negocio (sin Flet, sin SQL directo)
│   ├── __init__.py
│   ├── models.py            # dataclasses: Session, Task, TimeEntry
│   ├── services.py          # TimeTrackerService: reglas de negocio
│   ├── repository.py        # abstractas: SessionRepository, EntryRepository
│   └── exceptions.py        # errores de dominio (SesionAbiertaError, etc.)
├── storage/                 # persistencia SQLite
│   ├── __init__.py
│   ├── db.py                # conexión, migraciones/schema, PRAGMAs
│   ├── schema.sql           # DDL inicial (opcional: embebido en db.py)
│   └── sqlite_repository.py # implementación de los repositorios
├── ui/                      # presentación Flet
│   ├── __init__.py
│   ├── app.py               # montaje de la app, rutas/tema
│   ├── theme.py             # tema, colores, tipografía (limpieza visual)
│   ├── components/          # widgets reutilizables (cronómetro, fila de entry…)
│   └── pages/
│       ├── home_page.py         # crear/seleccionar sesión
│       ├── session_page.py      # tareas, cronómetro, switch, lista de intervalos
│       └── report_page.py       # reporting y gráficos
├── reports/                  # consultas/agregaciones de reporting (Fase 3)
│   └── stats.py
└── tests/
    ├── test_models.py
    ├── test_service.py
    ├── test_storage.py
    └── test_reports.py
```

**Responsabilidades:**

- **`core/models`**: entidades inmutables o dataclasses; validación básica (fin ≥ inicio, nombre no vacío).
- **`core/services`**: operaciones de caso de uso — `crear_sesion`, `seleccionar_sesion`, `añadir_tarea`, `iniciar_tarea` (cierra la entry abierta si la hay y abre la nueva), `detener_tarea`, `cerrar_sesion` (cierra la entry abierta), `listar_intervalos`, `eliminar_sesion`. Toda escritura a BD pasa por aquí.
- **`storage`**: **una única conexión por proceso** (`sqlite3.connect(..., check_same_thread=False)`) protegida por un `threading.RLock` que serializa las operaciones — *decisión de diseño fijada para Fase 1* (la app es monousuario/escritorio, la UI Flet puede tocar la BD desde su hilo de eventos; con una sola conexión + WAL no hay "database is locked" y se evita el coste de abrir/cerrar por operación; alternativa "conexión por operación" descartada por simplicidad, salvo que los tests la exijan), `PRAGMA foreign_keys = ON`, `PRAGMA journal_mode = WAL`, y **migraciones numeradas** desde el día uno (aplicadas con `PRAGMA user_version`; esquema v1 → **v2** con el refactor de tareas globales, ver §5.2 y Fase 1b).
- **`ui/pages`**: solo compone controles y llama a servicios; **nunca** contiene SQL ni reglas de negocio. El cronómetro se refresca con un `page.run_task`/timer periódico (1 s) leyendo el `start` de la entry activa.
- **`reports/stats`**: agregaciones (SUM de segundos) parametrizadas por rango/tarea, devolviendo estructuras listas para pintar.

**API v2 del servicio para la Fase 2 (UI) — contrato tras el refactor de tareas globales (Fase 1b):**

| Operación | Sesión requerida | Comportamiento |
|---|---|---|
| `añadir_tarea(nombre)` | **No** | Escribe en el **catálogo global** (`Task`: `name` + `created_at`; **sin `session_id`**). Homónimo → `DuplicateTaskError`. |
| `listar_tareas()` | **No** | Devuelve el catálogo global completo (independiente de la sesión seleccionada). |
| `iniciar_tarea(task_id)` | **Sí (seleccionada)** | Crea la `TimeEntry` con `task_id` + `session_id` de la sesión **seleccionada**; debe estar **abierta** → `SessionClosedError` si está cerrada; `ValidationError` si no hay sesión seleccionada. |
| `crear_sesion` / `seleccionar_sesion` / `listar_sesiones` / `listar_intervalos` / `cerrar_sesion` | según caso | Igual que en §4 (la sesión seleccionada vive en el servicio: `sesion_actual`). |

Notas para la UI:

- **`TimeEntry.session_id` es obligatorio**; `Task` **no** tiene `session_id` pero sí `created_at` (la UI puede mostrar "creada el …").
- **Modelos inmutables** (`frozen=True`): los objetos devueltos por el servicio son **snapshots**. Tras cualquier escritura la UI debe **releer** con `listar_intervalos()` / `listar_sesiones()` (y `sesion_actual`) en lugar de reutilizar la referencia anterior. **Ojo con el snapshot de `crear_sesion`**: devuelve la sesión recién creada, pero el auto-cierre de la sesión anterior (§5.3.2) y cierres posteriores solo se ven al releer.

**Principios a mantener durante la implementación:**

- Timestamps guardados en **UTC** (columnas `*_at`, texto ISO-8601 terminado en `Z`, p. ej. `2026-11-18T09:12:00Z`); se localizan al mostrar.
- Duraciones almacenadas como **entero de segundos**; se formatean (`1 h 23 min`) solo en UI.
- La UI depende de `core`, nunca al revés → los tests de dominio corren sin Flet.

---

## 5. Modelo de datos

### 5.1 Entidades

- **Session**: grupo de trabajo (p. ej. "Semana 47 — App web"). Tiene nombre, fecha de creación, opcionalmente `ended_at` (null = sesión abierta).
- **Task**: **tarea global del catálogo** *(decisión del usuario, 18/11/2026 — modelo estilo Toggl)*. Solo **nombre + fecha de creación** (`created_at`), **única en toda la BD** (el `UNIQUE` aplica tras `strip()`; homónimos se rechazan con `DuplicateTaskError`). Se crea una vez y **se reutiliza en todas las sesiones** (p. ej. "Correo", "Reuniones"). Sustituye al modelo v1, donde la tarea estaba encapsulada en la sesión (`UNIQUE(session_id, name)`). Las tareas **no se borran en cascada** al borrar una sesión: sobreviven al catálogo.
- **TimeEntry (intervalo)**: `task_id` + `session_id`, `started_at`, `ended_at` (null mientras está corriendo). Con `task_id` + `session_id` el tramo queda anclado a **"qué tarea"** y **"qué sesión/jornada"**. **Una sola entry abierta a la vez** (regla de negocio: al cambiar de tarea se cierra la anterior y se abre la nueva).

> Nota de naming: el usuario habla de "tareas" e "intervalos"; en el código se usan `Task` y `TimeEntry`. La lista que ve el usuario ("lista de intervalos") son los `TimeEntry`.

### 5.2 Esquema SQLite — **DDL v2** *(decisión del usuario, 18/11/2026; sustituye al v1)*

```sql
PRAGMA foreign_keys = ON;

-- v1 → v2: sessions SIN CAMBIOS
CREATE TABLE IF NOT EXISTS sessions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    created_at  TEXT    NOT NULL,   -- ISO-8601 UTC, p. ej. 2026-11-18T09:12:00Z
    ended_at    TEXT                -- NULL = sesión abierta
);

-- v2: tareas GLOBALES (sin session_id); se crean una vez y se reutilizan
-- en todas las sesiones. UNIQUE aplica tras strip(); homónimos → DuplicateTaskError.
CREATE TABLE IF NOT EXISTS tasks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL UNIQUE,
    created_at  TEXT    NOT NULL
);

-- v2: añade session_id → el tramo queda anclado a "qué tarea" y "qué sesión/jornada"
CREATE TABLE IF NOT EXISTS time_entries (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id     INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    session_id  INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    started_at  TEXT    NOT NULL,
    ended_at    TEXT                -- NULL = intervalo en curso
);

CREATE INDEX IF NOT EXISTS idx_entries_task     ON time_entries(task_id);
CREATE INDEX IF NOT EXISTS idx_entries_started  ON time_entries(started_at);
CREATE INDEX IF NOT EXISTS idx_entries_session  ON time_entries(session_id);
-- idx_tasks_session (v1) eliminado: tasks ya no tiene session_id
```

**`PRAGMA user_version` → 2.** Migración desde v1 vía `ALTER TABLE` / rebuild de tablas. **La app es pre-lanzamiento y la BD v1 solo existe en entorno de dev: migración *best-effort* aceptable** (la implementa *makerman*).

**Migración v1→v2 — criterios implementados y smoke-verificados (Fase 1b, 19/11/2026):**

1. **Transaccional**: todo el rebuild corre dentro de **UNA transacción** (DDL transaccional en SQLite); si falla → `ROLLBACK` y la BD queda **intacta en v1** (`user_version = 1`).
2. **Homónimos fusionados**: en v1 el `UNIQUE(session_id, name)` permitía "Correo" en varias sesiones; en v2 `tasks.name` es global. La migración **fusiona** por nombre conservando la tarea **más antigua** (`MIN(id)` y `MIN(created_at)`).
3. **Entries re-ancladas**: cada `time_entries` hereda el `session_id` de la **task vieja** (`tasks_v1.session_id`) y su `task_id` se **remapea** al superviviente fusionado.
4. **Huérfanos descartados**: entries con `task_id` o `session_id` inexistente (solo posibles con FK OFF) se **eliminan** en el `JOIN` de la migración (best-effort documentado); tras migrar, `PRAGMA foreign_key_check` queda **limpio**.
5. **Idempotente**: re-ejecutar `initialize()` no cambia nada; el estado final es `user_version = 2` y se aplican solo las migraciones con `version > current`.
6. **Sin restos de v1**: se eliminan las tablas `*_v1`, el índice `idx_tasks_session` y se crean los índices v2 (`idx_entries_session` incluido).

**Reglas de integridad (aplicadas en servicio + asserts/tests):**

1. Como máximo **un** `time_entries.ended_at IS NULL` en toda la base (intervalo en curso).
2. Al cerrar un intervalo: `ended_at >= started_at`.
3. Borrar una sesión borra en cascada sus **entries** (`time_entries.session_id` → `ON DELETE CASCADE`); las **tareas globales NO se borran**: quedan huérfanas de entries pero **vivas en el catálogo** (confirmación en UI previa al borrar).
4. Cambiar de tarea = `UPDATE ... SET ended_at = now` (entry anterior) + `INSERT` (entry nueva) en **una transacción**.

### 5.3 Decisiones de negocio registradas en la implementación (Fases 0–1)

1. **No-op al re-seleccionar la tarea en curso.** Si `iniciar_tarea` se invoca sobre la tarea que ya está corriendo, no se cierra ni se reabre el intervalo: se devuelve la entry existente. Evita *micro-intervalos* por dobles clics o re-selecciones accidentales.
2. **Solo UNA sesión de trabajo abierta a la vez (decisión del usuario, 18/11/2026) — ✅ IMPLEMENTADA.** Iniciar una nueva sesión **cierra automáticamente la sesión anterior** (auto-cierre en `crear_sesion`, guardando su `ended_at`); todas las sesiones abiertas + la entry global se cierran en **una transacción con un único `now`**. Se mantiene la restricción global de **como máximo 1 `time_entries` abierta** en toda la BD. **Decisión: `seleccionar_sesion` no cierra ni reabre sesiones** (solo cambia el puntero de sesión actual).
3. **Tareas globales *(decisión del usuario, 18/11/2026).*** `añadir_tarea` escribe en el **catálogo global** de `tasks` (no ligado a una sesión). `iniciar_tarea` crea la entry con `task_id` **y** `session_id` de la sesión **actualmente abierta/seleccionada**. Reutilizar una tarea (p. ej. "Correo") en otra sesión solo requiere iniciarla de nuevo — no hay que recrearla.
4. **Sesiones cerradas = historial de solo lectura *(decisión del usuario, 18/11/2026; semántica confirmada por el coordinador, 19/11/2026).*** Las sesiones cerradas **NO se reabren**. Al iniciar el programa solo se puede: **(a)** crear sesión nueva, o **(b)** continuar la sesión **actualmente abierta**. **Semántica confirmada:** `seleccionar_sesion` sobre una sesión cerrada **NO lanza** — la sesión cerrada es **consultable** (historial de solo lectura: `listar_intervalos`, `listar_tareas`, etc. funcionan); las **escrituras** sobre ella (`iniciar_tarea`, `cerrar_sesion`) lanzan **`SessionClosedError`**. Conserva la regla de **sesión única abierta** del punto 2.

---

## 6. Funcionalidades por fases (roadmap)

Cada fase termina en entregables verificables. No empezar una fase sin cerrar la anterior (salvo Fase 4/5, que pueden solaparse con Fase 3). La **Fase 6 es opcional y pospuesta**: no bloquea el MVP ni el resto del roadmap.

### Fase 0 — Proyecto limpio

**Objetivo:** partir de cero sin lastre. — **✅ Completada (18/11/2026).**

- [x] Eliminar `main.py` y `time_tracking.py` (código CLI descartado).
- [x] Eliminar `.env` y la dependencia `python-dotenv` / leftover de OpenAI.
- [x] Ampliar `.gitignore` (`.venv/`, `dist/`, `build/`, `*.db`, `__pycache__/`, `.flet/`).
- [x] Crear la estructura de paquetes de §4 (carpetas con `__init__.py` vacíos).
- [x] Crear `pyproject.toml` con dependencias: `flet`, `flet-charts`, `pytest`; gestor de dependencias **`uv` (fijado, decisión del usuario)**. *Hecho con `flet==1.1.2` + `flet-cli` + `flet-desktop` fijados (desviación justificada: Flet 1.x no empaqueta la CLI en `flet`; ver Historial de cambios).*
- [x] `main.py` nuevo mínimo: arranca una app Flet con una sola página "Hola" (humo).
- [x] Reescribir `README.md`: qué es, requisitos, cómo ejecutar (`uv run flet run main.py` / equivalente), cómo testear.
- [x] Confirmar: `flet run main.py` abre la ventana en Windows.

**Entregables:** repo sin restos de OpenAI, estructura por capas, arranque de Flet comprobado, README útil.

### Fase 1 — Núcleo de dominio + persistencia SQLite + tests

**Objetivo:** todo el comportamiento sin UI, cubierto por tests. — **✅ Completada (18/11/2026); cerrada con la Fase 1b el 19/11/2026.**

- [x] `core/models.py`: `Session`, `Task`, `TimeEntry` (dataclasses + validaciones).
- [x] `storage/db.py`: conexión (única por proceso con `check_same_thread=False` + `threading.RLock`, §4), PRAGMAs, creación/migración de esquema v1 (§5.2; hoy DDL **v2** — ver Fase 1b).
- [x] `storage/sqlite_repository.py`: CRUD de sesiones/tareas/entries + `get_open_entry()`, `close_open_entry(now)`.
- [x] `core/services.py`: casos de uso de §4 con transacción en `iniciar_tarea` y `cerrar_sesion`.
- [x] `core/exceptions.py`.
- [x] `tests/`: modelos, servicio y repositorio contra un `tmp_path/*.db` real (no mocks). **Suite del agente tester: 147 tests, todos en verde (19/11/2026).**
- [x] Cobertura sobre `core` + `storage` (objetivo orientativo ≥ 80 %): **100 % medida con `uv run pytest --cov=core --cov=storage` (19/11/2026).**

**Entregables:** librería `core+storage` usable por REPL, suite `pytest` en verde, esquema migrable (aplicar `user_version`).

### Fase 1b — Refactor a modelo global (tareas globales + `session_id`) — **✅ Completada (19/11/2026, verificada por el coordinador)**

**Objetivo:** llevar el núcleo al **DDL v2** (§5.2): tareas globales estilo Toggl y `time_entries.session_id`. Trabajo dentro de la Fase 1.

- [x] **DDL v2 + migración**: `tasks` sin `session_id` (`UNIQUE(name)`), `time_entries.session_id` NOT NULL + `idx_entries_session`, `PRAGMA user_version = 2`; migración v1→v2 *best-effort* (pre-lanzamiento, BD v1 solo en dev). **Implementada y smoke-verificada**: transaccional (rollback → BD intacta en v1), idempotente (`user_version = 2`), homónimos fusionados con `MIN(id)`/`MIN(created_at)`, entries re-ancladas a `session_id` de la task vieja, huérfanos descartados y `PRAGMA foreign_key_check` limpio (criterios en §5.2).
- [x] **Modelos**: `Task` sin `session_id` (con `created_at`); `TimeEntry` con `session_id` obligatorio; `DuplicateTaskError` y `SessionClosedError` en `core/exceptions.py`.
- [x] **Servicios/repos**: `añadir_tarea` al catálogo global (sin sesión); `listar_tareas()` global; `iniciar_tarea` con `task_id` + `session_id` de la sesión seleccionada; `SessionClosedError` al **escribir** sobre sesión cerrada (selección y consultas no lanzan — §5.3.4); cascada de borrado de sesión solo en `time_entries` (las tareas sobreviven).
- [x] **Tests afectados**: modelos, servicio y storage (unicidad global de tareas, anclado `session_id`, cascadas, sesión única abierta, sesiones cerradas en solo lectura). **147 tests → ✅ 147 passed, 0 failed, 0 xfail; cobertura `core`+`storage` = 100 %.** El antiguo **xfail FK fue retirado**: el bug FK-vs-UNIQUE está corregido y cubierto en verde.

**Entregables:** núcleo en verde contra el DDL v2. **✅ Verificado por el coordinador (19/11/2026).**

### Fase 2 — UI Flet en Windows

**Objetivo:** MVP funcional de tracking. — **✅ Completada y verificada (20/11/2026).**

> **Estado: ✅ completada y verificada (20/11/2026).** La verificación del coordinador (pasada del tester) está hecha: **225 tests → 225 passed, 0 failed, 0 xfail** (78 tests nuevos de UI), cobertura **100 % en `core`+`storage` y también 100 % en `ui/`**, **sin bugs** en la UI. Decisiones cerradas de la implementación, ver §6.1 (Fase 2).

- [x] `ui/app.py` + `ui/theme.py`: tema Material limpio, tipografía y espaciados coherentes.
- [x] **home_page**: lista de sesiones existentes (nombre, fecha, duración total), botón "Nueva sesión", "Continuar sesión", "Eliminar" con confirmación.
- [x] **session_page**:
  - Crear tarea (campo de texto + Enter/botón) — escribe en el **catálogo global** (§5.3.3).
  - Lista de tareas; al pulsar una → cierra entry abierta (si la hay) y abre nueva.
  - **Cronómetro visible** (hh:mm:ss) de la tarea en curso, con estado claro de "corriendo".
  - Botón **Detener** (guarda `ended_at`) y **Terminar sesión** (cierra entry + marca `sessions.ended_at`).
  - **Lista de intervalos** de la sesión: tarea, inicio, fin, duración formateada.
- [x] Persistencia entre arranques: al reabrir la app se recupera la sesión y la entry en curso.
- [x] Tests de UI mínimos (ver §7): **78 tests de UI en verde** — `test_ui_format` 17, `test_ui_logica` 19, `test_ui_app` 26, `test_ui_vistas` 9, `test_ui_errores` 7 (ayudante `tests/ui_util.py`); verifican el contrato §6.1, incluido el **test clave**: sesión cerrada = **ni botones ni TextField de escritura**.

**Entregables:** app usable de punta a punta en Windows: crear sesión → tareas → cronómetro → intervalos persistidos. **✅ Verificado por el coordinador (20/11/2026):** 225 tests en verde (78 de UI), 100 % de cobertura (`core`+`storage`+`ui`), sin bugs en la UI.

#### 6.1 Decisiones cerradas en la implementación de la Fase 2 (19/11/2026) — **✅ completada y verificada (20/11/2026)**

> Todas las decisiones de este apartado están **cerradas** (fuente indicada en cada una). El estado de la fase es **"✅ completada y verificada (20/11/2026)"**: la pasada de verificación del coordinador/tester está hecha (225 tests en verde, 100 % de cobertura `core`+`storage`+`ui`, sin bugs).

**Estructura de la UI (diseño para testabilidad sin GUI):**

| Módulo | Responsabilidad |
|---|---|
| `ui/app.py` | `TimeTrackerApp`: navegación por rutas `/` (portada/inicio) y `/sesion/<id>`; **pila con "atrás" nativo** de Flet; **relee la BD y repinta tras cada acción** (los modelos son *snapshots* inmutables, §4). |
| `ui/theme.py` | Tema **Material 3** con **semilla índigo**; ventana **1120×800** (mínimo **800×600**); **columna centrada de 740 px con scroll**. |
| `ui/pages/inicio.py` | Portada: lista de sesiones, crear/continuar/eliminar. |
| `ui/pages/sesion.py` | Vista de sesión: tareas, cronómetro, detener, terminar sesión, lista de intervalos. |
| `ui/format.py`, `ui/errores.py`, `ui/logica.py` | **Capas puras sin Flet** (formateo, mapeo de errores a mensaje de usuario, lógica de presentación): **diseño pensado para testear sin GUI**. |

**UX decidida (decisiones CERRADAS):**

- **Tema: `ThemeMode.SYSTEM`** — la app respeta el modo claro/oscuro del sistema *(decisión del usuario)*.
- **"Terminar sesión": diálogo de confirmación SOLO si hay tarea cronometrada en curso**; si no hay tarea, cierra directo *(decisión del usuario)*.
- **Formatos** *(decisión del coordinador)*: totales de **portada legibles** (`1 h 23 min`); **intervalos precisos `hh:mm:ss`** (soporta **> 23 h**).
- **Sin snackbar de éxito al añadir tarea**: la fila nueva es el feedback — menos ruido *(decisión del coordinador)*.
- **Errores de dominio → SnackBar de 4 s** con `mensaje_usuario()`: el error de dominio se muestra **tal cual, en español**; `StorageError` y excepciones inesperadas → **mensaje genérico**, **jamás una traza** al usuario.
- **Confirmación modal también en "eliminar sesión"**, advirtiendo de que **el catálogo de tareas se conserva** (las tareas globales no se borran en cascada, §5.2).
- **Cronómetro**: *tick* de **1 s** con `page.run_task`, **recalculado desde el `started_at` real** de la entry → **persiste entre arranques** de la app (no depende de estado en memoria).
- **Sesión cerrada = solo lectura, DOS veces**: en **servicio** (`SessionClosedError` al escribir, §5.3.4) y en **presentación** (la vista de sesión cerrada **no contiene ningún control de escritura**).

### Fase 3 — Reporting

**Objetivo:** estadísticas de la actividad. — **✅ Completada y verificada (21/11/2026).**

> **Estado: ✅ completada y verificada (21/11/2026).** Verificación del coordinador: **308 tests → 308 passed, 0 failed, 0 xfail** (+83 nuevos: `tests/test_reports.py` 45, `tests/test_ui_informe.py` 38); cobertura **100 %** en `core`+`storage`+`ui` **y `reports/stats.py`** (1127/1127 statements); **sin bugs**. Decisiones de implementación en **§6.2**.

- [x] `reports/stats.py`: totales agrupados por **tarea**, por **día**, por **semana**; rangos: hoy / 7 días / 30 días / todo / rango personalizado.
- [x] Filtros: por sesión, por tarea, por rango de fechas.
- [x] **report_page** con `flet-charts`: barras (duración por día), tarta o barras horizontales (reparto por tarea), tabla detallada exportable (CSV opcional).
- [x] Ignorar entries sin `ended_at` en los cálculos (o contarlas hasta ahora — decidir y documentar; **recomendado: excluir y marcar visualmente**).
- [x] Tests de `reports/stats` con datos sembrados: **45 tests** (`tests/test_reports.py`) + **38 de UI** (`tests/test_ui_informe.py`); **cobertura `reports/stats.py` = 100 %**.

**Entregables:** página de informes con al menos 3 vistas y filtros funcionando. **✅ Verificado por el coordinador (21/11/2026):** 308 tests en verde, 100 % de cobertura (`core`+`storage`+`ui`+`reports/stats.py`), sin bugs.

#### 6.2 Decisiones cerradas en la implementación de la Fase 3 (Reporting) — **✅ completada y verificada (21/11/2026)**

> Todas las decisiones de este apartado están **cerradas**. Fuente: implementación de la Fase 3, verificada por el coordinador (21/11/2026).

**Navegación:**

- Portada → botón **"Informes y estadísticas"** → ruta **`/informes`** (constante `logica.RUTA_INFORMES`); la pila queda **`[inicio, informes]`** con el "atrás" nativo de Flet (mismo patrón que `/sesion/<id>`, §6.1).

**`reports/stats.py` — lógica pura, sin Flet ni SQL:**

- Recibe **modelos materializados** (snapshots ya cargados por el servicio); no toca la BD ni depende de la UI → testeable headless con datos sembrados.
- **Rangos (`PRESETS_RANGO`)**: `("hoy", "7d", "30d", "todo", "personalizado")`.
  - **hoy** = desde la **medianoche local**;
  - **7d / 30d incluyen hoy**; el `fin` del `Rango` es **exclusivo**;
  - **personalizado** con validaciones (`desde ≤ hasta`, fechas válidas) — los casos inválidos se rechazan antes de calcular.
- **Filtros por `started_at`**: las entries **abiertas (sin `ended_at`) se EXCLUYEN de los cálculos y se marcan visualmente** (decisión sobre el criterio del checklist de Fase 3).
- **Agregaciones**:
  - **Totales por tarea** (orden descendente; las entries sin task válido se agrupan como **`"Tarea #id"`**);
  - **Totales por día** (día **local**, con relleno de días a **0** hasta un **tope de 92 días** — `_DIAS_MAX_RANGO`; el preset **"todo"** solo pinta días con datos);
  - **Totales por semana** (inicio **lunes ISO**, puede **cruzar años**).
- **`informe(...)`**: construye un **snapshot** del informe con los filtros/rango dados.
- **`csv_detalle(...)`**: tabla de detalle serializada a CSV con separador **`;`**.

**UI (`ui/pages/informe.py` + `ui/app.py` + `ui/logica.py`):**

- **3 vistas** intercambiables: **barras por día** (con `flet-charts`), **tarta por tarea** y **tabla de detalle** con botón **"Exportar CSV"**.
- **Filtros**: presets de rango, **`DatePicker`** para el rango personalizado y **dropdowns de sesión y tarea**; el estado vive en **`app._filtros`** (objeto `logica.FiltrosInforme`, persistente entre repintados) con **saneo de ids borrados** (si la sesión/tarea del filtro ya no existe → se resetea a `None`; el `preset`/`vista` inválidos se rechazan con snack sin alterar el filtro).
- **Aviso ámbar** (icono `WARNING`) de **intervalos en curso excluidos** del recuento.
- **Snacks en español, sin trazas**: errores de rango/preset/disco → mensaje limpio (mismo criterio que §6.1: jamás un `Traceback` en pantalla).

**Decisión de ubicación del CSV — revisada y cerrada en Fase 4 (ver §6.3):**

- El CSV se escribe en el **directorio de trabajo actual (`Path.cwd()`)**, con nombre `informe_<marca>.csv` y codificación **`utf-8-sig`** (BOM para que Excel detecte tildes). Es una decisión documentada de la Fase 3 y queda **pendiente de revisar al empaquetar (Fase 4)**, como candidato a escribirse en **`~/Documents`** (al empaquetar el cwd del .exe no es un directorio predecible). *No bloquea nada en Fase 3.* — **Resuelto en Fase 4: CSV ahora en `~/Documents` con fallback al CWD, ver §6.3.**

**Límite no testeable headless (alcance razonable documentado):**

- No se pueden cubrir en tests: el **renderizado real de Flutter de los gráficos** y el **cierre nativo de los `DatePicker`/diálogos**. Los **objetos Python** correspondientes (handlers, callbacks, estado de filtros, construcción de las `ft.View`) **sí están cubiertos al 100 %**; la validación visual se hace con la prueba manual de la checklist (§7).

### Fase 4 — Empaquetado Windows

**Objetivo:** .exe distribuible. — **✅ Completada y verificada (21/11/2026)**, con **un pendiente manual no bloqueante**: probar en máquina limpia sin Python.

- [x] Probar `flet build windows` y validar que el ejecutable arranca (smoke en la máquina de desarrollo: arranque 2,5 s con perfil — ≤15 s la primera vez; ver §6.3).
- [ ] **Pendiente manual del usuario (NO bloqueante):** validar el ejecutable en una **máquina limpia sin Python**. El artefacto ya está construido y smoke-verificado; falta solo esta comprobación final.
- [x] Alternativa: PyInstaller (`--onedir --windowed`) si `flet build` da problemas; documentar cuál se queda → **se queda `flet build windows`** (sin PyInstaller), ver §6.3.
- [x] Nombre/versión/icono del producto en `pyproject.toml` + `assets/` → `[tool.flet]` con `product = "Time Tracker"` y `build_number = 1`; versión tomada de `project.version` (0.1.0); **icono por defecto de Flet** (`assets/icon.png` pendiente de diseño), ver §6.3.
- [x] Nota: primera ejecución genera el perfil de Flet/Flutter (cold start); comprobar que el arranque es aceptable → **2,5 s con perfil** (≤15 s la primera vez), ver §6.3.

**Entregables:** instalador o carpeta con `.exe` funcionando en Windows limpio. **✅ Artefacto validado (21/11/2026):** `build/windows/time-tracker.exe` (75 KB) + carpeta autocontenida de **123 MB / 3.115 ficheros** — **no requiere Python ni VC++ redist en el destino, sin red en runtime**. **Falta:** prueba en máquina limpia (pendiente manual, arriba).

#### 6.3 Decisiones y gotchas de la Fase 4 (Empaquetado Windows) — **✅ completada y verificada (21/11/2026)**

> Fuente: implementación de la Fase 4 verificada por el coordinador (21/11/2026). **Suite: 309 tests → ✅ 309 passed, 0 failed; cobertura 100 %** (`core`+`storage`+`ui`+`reports`, 1134 statements).

**CSV → `~/Documents` con fallback al CWD (cierre del pendiente de §6.2):**

- La exportación CSV ya **no escribe en `Path.cwd()`**: `ui/app.py` expone `destino_csv()`, que devuelve **`~/Documents`** (creada con `mkdir(parents=True, exist_ok=True)`) y, si eso falla (**`OSError`**: permisos, disco, home inaccesible), **cae al directorio de trabajo actual (`Path.cwd()`)**. Nunca lanza traza.
- El código es de la **Fase 3** (commit Fase 3); en la **Fase 4 se ajustaron los tests**: los tests de exportación **parchean `destino_csv` a `tmp_path`** (hermético: no escriben en rutas reales) y se añadió un **test nuevo que cubre ambas ramas** (home válido → `tmp_path/Documents`; home apuntado a un fichero → `mkdir` lanza `OSError` real → cwd).
- Codificación **`utf-8-sig`** (BOM para Excel) y separador **`;`** sin cambios.

**Herramienta de build: `flet build windows` (sin PyInstaller):**

- **Decisión: se mantiene `flet build windows`**; PyInstaller queda como alternativa documentada pero **no se usa**.
- **Comando exacto:**

```bash
PYTHONIOENCODING=utf-8 PYTHONUTF8=1 uv run flet build windows --yes --log-format plain
```

- **Gotcha UTF-8:** sin `PYTHONIOENCODING=utf-8` + `PYTHONUTF8=1`, rich/emoji del log provoca **`UnicodeEncodeError`** en la consola **cp1252** de Windows.
- **Gotcha Modo de Desarrollo de Windows:** **obligatorio** por los **symlinks de los plugins Flutter** (registro `AllowDevelopmentWithoutDevLicense=1`) — **ya activado** en la máquina de desarrollo.
- **Duración del build:** ~4–5 min.
- **Requisitos de build:** **Flutter SDK 3.47.9**, **VS Community con C++/MSVC** y **red** (pub.dev).

**`[tool.flet]` en `pyproject.toml`:**

- `product = "Time Tracker"` (nombre visible: título de ventana / menú Inicio) y `build_number = 1`.
- La versión mostrada sale de **`project.version`** (0.1.0).
- **Icono:** sin `assets/icon.png` el build usa el **icono por defecto de Flet**; **`assets/icon.png` pendiente de diseño**.
- **Sin dependencias nuevas** en esta fase.

**Próximo build — `--exclude tests` (decisión del usuario, anotada):**

- Añadir **`--exclude tests`** al comando de build para **no empaquetar `tests/` y los `.md` (845 KB)**. **Pendiente de aplicar en el siguiente rebuild** (el artefacto validado aún los incluye).

**Validación smoke (21/11/2026):**

1. Arranque **2,5 s con perfil** (**≤15 s la primera vez**, que genera el perfil de Flet/Flutter).
2. BD `~/.time_tracker` OK (`integrity_check` ok).
3. Cronómetro, informes, gráfico y exportación **CSV** OK.
4. Cierre **sin huérfanos** de proceso, **sin eventos de crash**.

**Pendiente manual (no bloqueante):** **prueba en máquina limpia sin Python** — queda a cargo del usuario; el resto de la fase está cerrado.

### Fase 5 — Android (APK) — iOS pospuesto (ver Fase 6) — **✅ Completada y verificada (01/12/2026)**

**Objetivo:** móvil Android. **Solo después de validar Windows (Fases 0–4).** — **✅ Completada y verificada (01/12/2026)**, con **UN entregable pendiente marcado**: el smoke en dispositivo/emulador. Decisiones y resultados de la fase en **§6.4**.

- [x] **Android:** `flet build apk` ejecutado con éxito y **verificado estáticamente** (comando exacto, artefacto, paquete, firma y verificaciones en **§6.4**). *Riesgo de cold start mayor por Flutter*: heredado de Flet/Flutter y **no medido aún en dispositivo real** (queda dentro del pendiente de smoke de abajo).
- [ ] **⏳ Pendiente manual del usuario: smoke en dispositivo/emulador** — probar touch, cronómetro en background y permisos. **Decisión del usuario (01/12/2026): dejarlo pendiente** porque **no hay AVDs ni `adb devices`** disponibles y **crear un emulador de >1 GB no está aprobado**. El APK ya está construido y validado estáticamente; solo falta esta prueba manual. **NO bloquea** el cierre de la fase.
- [x] **iOS:** **pospuesto — pendiente de la Fase 6** (ya **no** está "fuera de alcance por no tener Mac": decisión del usuario 26/11/2026 → ruta gratuita con CI + AltStore, ver Fase 6). **Sigue sin ser prioridad frente a Android**: esta Fase 5 es la que se ataca primero; iOS solo se retoma tras ella. *(Marcado como decisión cerrada de esta fase; la Fase 6 en sí **no** está hecha.)*
- [x] Adaptar layouts a pantallas pequeñas — **compatibilidad móvil implementada** (riesgos 1, 2-B, 3 y 4 cerrados, ver **§6.4**): `base_almacenamiento()`, exportación CSV con hoja de compartir en móvil, guard de `page.window` con `es_movil()` y `ancho_columna()` responsive (**sin cambios visuales en Windows**: 1120 → 740 px).

**Entregables:** APK generado y verificado estáticamente — `build/apk/time-tracker.apk` (~142 MB, 3 ABIs, §6.4). **Falta:** prueba en dispositivo/emulador (pendiente manual del usuario, arriba). **iOS no es entregable de esta fase** (pospuesto a la Fase 6, opcional).

#### 6.4 Decisiones, gotchas y resultados de la Fase 5 (Android / APK) — **✅ completada y verificada (01/12/2026)**

> Fuente: implementación de la Fase 5 verificada por el coordinador (01/12/2026). **Suite: 345 tests → ✅ 345 passed, 0 failed** (+36 nuevos de compat móvil); **cobertura 100 % por líneas Y por ramas** (`core`+`storage`+`ui`+`reports`, **1166 stmts, 276 ramas**). **Único pendiente:** smoke en dispositivo/emulador (decisión del usuario, ver checklist de Fase 5).

**Comando de build exacto:**

```bash
PYTHONIOENCODING=utf-8 PYTHONUTF8=1 uv run flet build apk --yes --log-format plain --exclude tests --exclude PLAN_DESARROLLO.md --exclude README.md
```

- **Gotcha: el target es `apk`** (no `android`).
- **Gotcha UTF-8:** `PYTHONIOENCODING=utf-8` + `PYTHONUTF8=1` son obligatorios (mismo motivo que Fase 4, §6.3: `UnicodeEncodeError` de rich/emoji en la consola cp1252 de Windows).
- **`--exclude`** aplica la decisión de Fase 4 de no empaquetar `tests/` ni los `.md` (§6.3).

**Artefacto:**

- **Ruta:** `build/apk/time-tracker.apk` (+ `.sha1`), **~142 MB**.
- **3 ABIs:** `arm64-v8a`, `armeabi-v7a`, `x86_64`; **minSdk 24 / targetSdk 36**.
- **Permisos:** solo `INTERNET` + `ACCESS_NETWORK_STATE`.
- **Firma debug** — **decisión del usuario: uso personal, sin keystore release**.

**Paquete:**

- `org = "com.javie.timetracker"` en `[tool.flet]` de `pyproject.toml` → bundle id **`com.javie.timetracker.time_tracker`** (**decisión del usuario**). **Cambio de org = reinstalar** (Android no actualiza sobre la app anterior con otro `applicationId`).

**Gotcha clave — `flet-cli` movido a `[dependency-groups]` (group `dev`):**

- Su dependencia **`watchdog` no tiene ruedas Android** y rompía el *cross-install* del bundle. Al estar en el group `dev`, los **futuros rebuilds desde Windows no empaquetan `flet_cli`** — **correcto**: la CLI no es runtime de la app.

**Toolchain auto-descargada por el build (transparencia):**

- cmdline-tools **12.0**, platforms **35/36**, **NDK 28.2 (2,2 GB)**, **CMake**, wrapper de **Gradle 9.3.1 (761 MB)**; **licencias aceptadas por `--yes`**.

**Verificaciones estáticas del APK (hechas por el coordinador):**

- **`sqlite3` presente** en el APK.
- **`tests/`**, los **`.md`** y **`flet_cli`/`watchdog` fuera del bundle**.
- **`apksigner` OK**.
- **share_plus embebido bajo el org nuevo**.

**Compatibilidad móvil implementada (riesgos cerrados):**

| Riesgo (compat) | Implementación |
|---|---|
| **1 — almacenamiento** | `base_almacenamiento()` en `storage/db.py`: usa `Path.home()` si sirve, si no `FLET_APP_STORAGE_DATA` (carpeta privada de la app en Android). La BD pasa de `~/.time_tracker/...` a esa base también en `destino_csv()`. |
| **2-B — exportación CSV** | **Hoja de compartir (`share_plus` / `ft.Share`) en móvil** y **snack de confirmación en escritorio**. **Decisión del coordinador: opción B** (descartada la carpeta pública). |
| **3 — `page.window`** | Guard de `page.window` con **`es_movil()`** (`flet.utils.platform_utils.is_mobile`): en móvil no se tocan atributos de ventana (no existen). |
| **4 — layout** | `ancho_columna()` = **`max(320, min(740, page.width - 24))`** + filas con **`wrap`/`scroll`** en filas de ancho fijo. **Sin cambios visuales en Windows** (columna sigue en 740 px con ventana de 1120). |

**Pendiente de la fase:** **smoke en dispositivo/emulador** (touch, cronómetro en background, permisos, cold start) — pendiente manual del usuario (sin AVDs/`adb`; emulador de >1 GB no aprobado).

### Fase 6 (opcional/pospuesta): iPhone vía CI + AltStore — **⏸ POSPUESTA (decisión del usuario, 26/11/2026)**

**Objetivo:** instalar la app en el **iPhone personal del usuario SIN publicar en la App Store**, con **ruta gratuita (0 $)**, compilar en **CI** y *sideload* con **Apple ID gratuito**. — **⏸ No iniciada; pospuesta tras la Fase 5 (Android sigue siendo la prioridad móvil).**

> **Decisión del usuario (26/11/2026):** quiere usar la app en su **iPhone personal sin publicar en la App Store**, por **ruta gratuita**: compilar en **GitHub Actions con runner macOS** (`flet build ipa`) y **sideload con AltStore/Sideloadly usando Apple ID gratuito** → caduca cada **7 días** (re-firmar periódicamente; **AltServer en el PC** para auto-refresh en la misma red). **No tiene Mac.** Coste **0 $**; **Apple Developer Program (99 $) descartado por ahora**. Alternativa estudiada y **descartada por ahora**: `flet build web`. iPhone pasa de "fuera de alcance" a **Fase 6 pospuesta** (no a "en curso").

**Fuente técnica:** documentación oficial de Flet — `flet.dev/docs/publish/ios` (verificada el 26/11/2026) y la guía CI/CD de Flet.

**Requisitos de build (según la doc oficial de Flet):**

- **`flet build ipa` solo funciona en macOS** → al no haber Mac, se usa **GitHub Actions con runner macOS** (`runs-on: macos-*`), con un workflow tipo el de la **guía CI/CD de Flet**.
- **Xcode 15+**, **CocoaPods**, **iOS mínimo 15**.
- **Firma en CI:** certificado **`.p12`** + **perfil de provisioning** guardados como **secrets** de GitHub *si aplica*; o generación del perfil con **Apple ID gratuito** *(detalle del flujo exacto en CI con Apple ID libre: `[PENDIENTE]` — poco documentado, validar al ejecutar la fase)*.

**Firma/sideload SIN certificado de pago (Apple ID gratuito):**

- El workflow genera el **`.xcarchive`/`.ipa`** (build en macOS); la **firma se hace en Windows** con **Sideloadly** o **AltStore** usando el **Apple ID gratuito** del usuario.
- Las apps firmadas con **Apple ID gratuito caducan a los 7 días** → hay que **re-firmar/reinstalar periódicamente**; **AltServer** (PC, misma red Wi-Fi que el iPhone) permite el **auto-refresh** de AltStore.
- **Apple Developer Program (99 $): descartado por ahora** (mantendría la firma 12 meses, pero cuesta).

**Entregable:** **`.ipa` instalable en el iPhone personal** del usuario, **sin App Store**. *(Si más adelante se quisiera publicar, haría falta Apple Developer Program — fuera de esta fase.)*

**Riesgos y límites:**

- **Caducidad semanal** (7 días): la app deja de abrir hasta re-firmar; olvido → iPhone sin app.
- **Flujos de firma con Apple ID libre poco documentados en CI** (generación de `.p12`/perfil desde cuenta gratuita): puede requerir prueba y error al montar el workflow.
- **Cuota de GitHub Actions en repos privados**: los runners **macOS cuestan ~10× minutos** que los Linux/Windows → consumir cuota rápido; mitigar con builds manuales (dispatch) en vez de push.
- **Compatibilidad iOS pendiente:** el **CSV en `~/Documents`** (`destino_csv()`, §6.3) y **`Path.home()`** (BD en `~/.time_tracker`) habrá que **revisarlos para iOS** — mismo trabajo de compatibilidad móvil que la Fase 5 detectará para Android.
- Sin Mac local: depender siempre de CI para cada rebuild; el desarrollo diario sigue en Windows.

**Checklist de pasos (cuando se retome):**

1. [ ] **Workflow de GitHub Actions** con runner **macOS** (tipo guía CI/CD de Flet): instalar Xcode 15+/CocoaPods, `flet build ipa`; secrets `.p12` + perfil si aplica (o generación con Apple ID libre).
2. [ ] **Build en CI:** ejecutar el workflow y descargar el artefacto (`.xcarchive`/`.ipa`).
3. [ ] **Firmar en Windows** con **Sideloadly/AltStore** + **Apple ID gratuito** (caduca en 7 días; preparar **AltServer** para auto-refresh).
4. [ ] **Instalar en el iPhone personal** (cable/red); si procede, **"Trust" del desarrollador** en Ajustes → General → VPN y gestión de dispositivos.
5. [ ] Smoke manual en dispositivo: arranque, BD, cronómetro, informes, CSV (revisar `~/Documents` y `Path.home()` para iOS) y ciclo de re-firmado a los 7 días.

**Estado:** **⏸ pospuesta — no iniciada.** No bloquea el MVP ni la Fase 5; solo se ataca tras cerrar Android.

---

## 7. Pruebas

| Nivel | Qué | Herramienta | Fase |
|---|---|---|---|
| Unitarias de dominio | modelos, validaciones, reglas (una entry abierta, cierre al cambiar de tarea) | `pytest` | 1 |
| Integración persistencia | repositorio contra SQLite real en `tmp_path`; cascadas e integridad | `pytest` | 1 |
| Reporting | **45 tests en verde (21/11/2026)**: agregaciones con datasets sembrados (incl. bordes: días sin datos, relleno hasta 92 días, entry en curso excluida, rangos que cruzan años) | `pytest` (`tests/test_reports.py`) | 3 |
| UI | **148 tests de UI en verde (01/12/2026)** (recuento con `pytest --collect-only`): las 116 de Fases 2–3 + los añadidos en Fases 4–5, entre ellos **`tests/test_ui_theme.py` 13** (tema/ventana responsive móvil-escritorio): montaje **headless** de páginas con datos falsos (`PaginaFalsa`) y verificación de controles clave — **sin plugin de Flet para pytest** (las `ft.View` se construyen headless); el resto, **pruebas manuales** con checklist | `pytest` (+ ayudante propio `tests/ui_util.py`) | 2–3, 5 |
| Smoke final | checklist manual de los criterios de §9 en Windows limpio | manual | 4 |
| Smoke Android | arranque, touch, cronómetro en background y permisos en dispositivo/emulador | manual | 5 (**⏳ pendiente del usuario**) |

- **Fase 5 — Android (01/12/2026):** **345 tests → ✅ 345 passed, 0 failed** (+36 nuevos de compat móvil); **cobertura 100 % por líneas Y por ramas** (`core`+`storage`+`ui`+`reports`, **1166 stmts, 276 ramas**). Áreas nuevas: **`tests/test_ui_theme.py` (13)** — `ancho_columna()`/ventana responsive; **ramas de `base_almacenamiento()`** (home válido vs `FLET_APP_STORAGE_DATA`); **rama móvil de export CSV con `ft.Share` mockeado** (hoja de compartir vs snack de escritorio); **invariantes `wrap`/`scroll`/`expand`** en filas de ancho fijo. **Pendiente:** smoke en dispositivo/emulador (decisión del usuario, no bloqueante).
- **Fase 4 — empaquetado (21/11/2026):** **309 tests en verde, 100 % de cobertura** (`core`+`storage`+`ui`+`reports`, 1134 statements). **Smoke manual del `.exe` hecho** (arranque, BD, cronómetro, informes, gráfico, CSV, cierre sin huérfanos — §6.3); **falta la prueba en máquina limpia sin Python** (pendiente manual, no bloqueante).
- **Tests herméticos del CSV:** los tests de exportación **parchean `ui.app.destino_csv` a `tmp_path`** (no escriben en `~/Documents` ni en rutas reales); un test dedicado cubre **ambas ramas** de `destino_csv()` (Documents OK / `OSError` → cwd).
- No se usan *mocks* de SQLite: se prueba contra una BD real temporal (más fiable y detecta errores de SQL).
- **Cobertura (01/12/2026): 100 % por líneas Y por ramas en `core`, `storage`, `ui/` y `reports/`** (**345 tests en verde**; **1166 stmts, 276 ramas** — en Fase 4 era 100 % de líneas con 309 tests y 1134 statements). **Único fichero no cubierto: `main.py`** (bootstrap Flet real, que requiere GUI) — **alcance razonable** documentado al cerrar la Fase 2. **Límite headless:** el renderizado real de Flutter de los gráficos y el cierre nativo de los diálogos (`DatePicker`) no se pueden testear sin GUI (los objetos Python sí están cubiertos — §6.2).
- **Zona horaria en tests (Windows):** en Windows **no existe `time.tzset`**, así que los tests de rangos se basan en el **offset real del sistema**: derivan la medianoche local esperada con `astimezone()`/`utcoffset()` en lugar de fijar una tz concreta, por lo que **pasan sea cual sea la tz local** de la máquina (no dependen de un offset concreto).
- Checklist manual por fase: crear sesión, cambiar de tarea repetidamente, matar el proceso y reabrir, verificar que los tiempos cuadran.
- **CI (GitHub Actions) con `pytest`: opcional recomendado, pendiente de decisión del usuario.** No bloquea la Fase 1 ni el MVP: la suite corre y se exige en local (`pytest` en verde, §9.8); el CI solo añade repetibilidad y **además pasaría a ser necesario para la Fase 6** (iOS con runner macOS — el mismo workflow podría correr `pytest` antes de `flet build ipa`).

---

## 8. Riesgos y mitigaciones

| # | Riesgo | Impacto | Mitigación |
|---|---|---|---|
| 1 | Flet depende de Flutter → *cold start* alto, sobre todo en móvil | Arranque lento percibido | Priorizar Windows (menos sensible); medir arranque en Fase 4/5; evitar trabajo pesado al inicio |
| 2 | **iOS requiere Mac** (o CI con runner macOS); no hay Mac | iPhone/iPad no sale hasta la Fase 6 | **Decisión (26/11/2026): iOS pospuesto a la Fase 6** — ruta gratuita: build en **GitHub Actions runner macOS** (`flet build ipa`) + **sideload AltStore/Sideloadly** con **Apple ID gratuito** (caduca cada **7 días**, re-firmar; AltServer para auto-refresh); **0 $**, sin App Store, sin Mac. **Fase 5 sigue limitada a Android** (iOS no prioridad); no bloquea el MVP. Ver §6 Fase 6 |
| 3 | Ecosistema de extensiones de Flet pequeño | Falten widgets/gráficos | Limitarse a widgets Material nativos + `flet-charts`; lógica propia en `core` |
| 4 | Móvil menos probado que desktop | Bugs en Android | Orden estricto: Windows primero; diseñar UI responsive desde Fase 2 |
| 5 | Cambios de licencia/estrategia de la empresa detrás de Flet | Ruptura de toolchain | Fijar versión en `pyproject.toml`; abstraer UI en `ui/` para migrar con menor coste; revisar changelog antes de actualizar |
| 6 | Corrupción de datos / pérdida por crash con entry abierta | Pérdida de tiempos | WAL + transacciones; entry abierta se recuperan al arrancar; backup puntual del `.db` documentado |
| 7 | Concurrencia de hilos con `sqlite3` | Errores "database is locked" | **Decisión fijada (§4):** conexión única por proceso con `check_same_thread=False` + `threading.RLock`; todo acceso (incluido el hilo de eventos de Flet) serializado por ese lock |
| 8 | Cambios de esquema futuros | BDs existentes incompatibles | Migraciones versionadas (`PRAGMA user_version`) desde v1 |
| 9 | Sobredimensionar el alcance | Retrasos | MVP = Fases 0–3; empaquetado y móvil son post-MVP |

---

## 9. Criterios de aceptación del MVP

El MVP se considera terminado cuando, en **Windows**:

1. La app arranca y muestra la pantalla de crear/seleccionar sesión con una interfaz limpia y sin ruido visual.
2. Se puede crear una sesión con nombre o **continuar la sesión actualmente abierta**; **la lista de sesiones persiste entre arranques** y las cerradas se consultan en **solo lectura** (no se reabren).
3. Se pueden crear **tareas en el catálogo global** (solo nombre, únicas por `strip()`) y se persisten; se reutilizan entre sesiones.
4. Al pulsar una tarea se registra la fecha/hora de inicio; al cambiar de tarea, la anterior guarda su `ended_at` y la nueva empieza — **nunca hay dos intervalos abiertos a la vez**.
5. El cronómetro de la tarea en curso se ve avanzando en pantalla.
6. Al terminar la sesión se cierra el intervalo abierto, la sesión queda cerrada y **toda la lista de intervalos es visible y persiste**.
7. El reporting muestra totales por tarea, por día y por semana, con al menos un filtro de rango de fechas y un gráfico.
8. `pytest` pasa en verde (dominio, persistencia y reporting).
9. Los cálculos de duración cuadran con la suma de intervalos (verificado con datos de prueba conocidos).

**No exigido para el MVP** (fases posteriores): .exe empaquetado (Fase 4), Android (Fase 5). **iOS queda pospuesto a la Fase 6** (opcional: ruta gratuita CI + AltStore, ver §6 Fase 6), por lo que no forma parte de los criterios de aceptación.

---

## Historial de cambios

| Fecha | Cambio | Autor |
|---|---|---|
| 2026-11-18 | Creación inicial del plan (Fases 0–5, modelo de datos y arquitectura) | Agente de planificación |
| 2026-11-18 | Decisiones del usuario aplicadas: `uv` fijado como gestor de dependencias; iOS pospuesto y fuera del alcance actual (Fase 5 = solo Android APK); CI con pytest marcado como opcional recomendado pendiente de decisión (no bloquea Fase 1); estrategia de hilos de SQLite fijada (conexión única por proceso con `check_same_thread=False` + lock). Se retiran todas las marcas `[PENDIENTE]` | Agente bibliotecario |
| 2026-11-18 | **Fases 0 y 1 completadas** (núcleo + persistencia; roadmap actualizado y README reescrito). Decisiones de diseño de implementación fijadas por **makerman**: timestamps **UTC aware** + **ISO-8601 terminado en `Z`**; duraciones en **enteros de segundos**; conexión SQLite **única por proceso** con **`RLock`** + **WAL** (+ `foreign_keys = ON`, `synchronous = NORMAL`); migraciones por **`PRAGMA user_version = 1`**; **reloj inyectable** (`now: Callable[[], datetime]`) para tests; dependencias fijadas **`flet==1.1.2`** (+ `flet-cli`, `flet-desktop` — **desviación justificada**: Flet 1.x no las empaqueta en `flet`; sin `flet-cli`, `flet.exe` se autoinstala en el Python del sistema); BD por defecto en **`~/.time_tracker/time_tracker.db`** (+ `-wal`/`-shm`). Decisiones de negocio: **no-op al re-seleccionar la tarea en curso** (evita micro-intervalos); **se permiten varias sesiones abiertas** (solo 1 entry abierta global — *decisión de diseño de implementación, confirmar con usuario*; **sustituida por la decisión de sesión única abierta, ver filas siguientes**). La suite `tests/` queda **a cargo del agente tester** (puede no existir aún o estar en curso). §4 y §8 ajustados: `threading.Lock` → `threading.RLock`; notación de columnas de timestamp corregida. | Agente bibliotecario (implementación: makerman) |
| 2026-11-18 | **Decisiones del usuario (§5 actualizado):** **(1) Nuevo modelo de datos — tareas globales estilo Toggl** (motivo: reutilizar tareas como "Correo"/"Reuniones" entre días/sesiones): `tasks` **sin `session_id`** (`name UNIQUE` tras `strip()`, homónimos → `DuplicateTaskError`), `time_entries` **añade `session_id`** (FK a `sessions` `ON DELETE CASCADE` + `idx_entries_session`) — **DDL v2, `PRAGMA user_version = 2`** (migración v1 *best-effort* por *makerman*; app pre-lanzamiento, BD v1 solo en dev). Al borrar una sesión se borran sus entries en cascada pero **las tareas sobreviven al catálogo**. **(2) Sesiones cerradas = historial de solo lectura**: no se reabren; al arrancar solo crear sesión nueva o continuar la abierta; operar sobre una cerrada lanza `SessionClosedError`. **(3)** Regla de **sesión única abierta: ya IMPLEMENTADA** (auto-cierre en `crear_sesion`, abiertas + entry global en una transacción con un único `now`; `seleccionar_sesion` no cierra ni reabre). | Agente bibliotecario |
| 2026-11-18 | **Implementación (Fase 1):** regla de **sesión única abierta** implementada por **makerman**; añadido **`pytest-cov>=6`** al group `dev` de `pyproject.toml` (resuelto 7.1.0 + coverage 7.17.3). **Corrección FK-vs-UNIQUE** en `storage/sqlite_repository.py`: por `sqlite_errorcode`, `SQLITE_CONSTRAINT_UNIQUE` → `DuplicateTaskError`; FK u otra integridad → `StorageError`. Normalización `strip()` ahora en **dos capas** (servicio y modelo, idempotente). `.gitignore` ampliado. **Nota:** la Fase 1 queda "completada con refactor de modelo en curso" (ver Fase 1b). | Agente bibliotecario |
| 2026-11-19 | **Cierre de Fase 1b (modelo de tareas globales), verificado por el coordinador.** DDL v2 (`user_version = 2`) + migración v1→v2 implementada y smoke-verificada: **transaccional** (rollback → BD intacta en v1), **idempotente** (`user_version = 2`), homónimos **fusionados con `MIN(id)`/`MIN(created_at)`**, entries heredan `session_id` de la task vieja, **huérfanos descartados**, `foreign_key_check` limpio. **Suite: 147 tests → ✅ 147 passed, 0 failed, 0 xfail; cobertura `core`+`storage` = 100 %** (`uv run pytest --cov=core --cov=storage`); **retirado el antiguo xfail FK** (bug FK-vs-UNIQUE corregido y en verde). **Decisión confirmada:** `seleccionar_sesion` sobre sesión cerrada **NO lanza** (historial consultable de solo lectura); las escrituras `iniciar_tarea`/`cerrar_sesion` sobre ella → **`SessionClosedError`** (§5.3.4 actualizado). Roadmap: Fase 1b checklist ✅ completo y Fase 1 sin la nota "refactor en curso". Añadida en §4 la **API v2 para la Fase 2 (UI)**. README actualizado (estado + comando de cobertura). | Agente bibliotecario |
| 2026-11-19 | **Fase 2 (UI Flet) — implementada, EN VERIFICACIÓN (checklist sin marcar).** Estructura cerrada: `ui/app.py` (`TimeTrackerApp`, rutas `/` y `/sesion/<id>`, pila con atrás nativo, relee BD y repinta tras cada acción), `ui/theme.py` (Material 3, semilla índigo, ventana 1120×800 mín. 800×600, columna centrada 740 px con scroll), `ui/pages/inicio.py`, `ui/pages/sesion.py` y capas puras sin Flet `ui/format.py`, `ui/errores.py`, `ui/logica.py` (testabilidad sin GUI). **Decisiones UX cerradas** (§6.1 nuevo): tema **`ThemeMode.SYSTEM`** (usuario); **"Terminar sesión" con confirmación SOLO si hay tarea cronometrada** (usuario); **formatos** — totales de portada legibles `1 h 23 min`, intervalos precisos `hh:mm:ss` con >23 h (coordinador); **sin snackbar de éxito al añadir tarea** (coordinador); **errores de dominio → SnackBar 4 s** con `mensaje_usuario()` (dominio en español; `StorageError`/inesperadas → genérico, **jamás traza**); **confirmación modal en "eliminar sesión"** advirtiendo que el **catálogo de tareas se conserva**; **cronómetro** con *tick* 1 s vía `page.run_task` **recalculado desde `started_at` real** (persiste entre arranques); **sesión cerrada = solo lectura en dos capas** (`SessionClosedError` en servicio + vista sin controles de escritura). README actualizado al estado "Fase 2 implementada (en verificación)". **Falta:** pasada de verificación del coordinador/tester — checklist de Fase 2 **NO marcado**. | Agente bibliotecario |
| 2026-11-20 | **Cierre de Fase 2 (UI Flet), completada y verificada por el coordinador.** **Suite: 225 tests → ✅ 225 passed, 0 failed, 0 xfail** (78 tests nuevos de UI: `test_ui_format` 17, `test_ui_logica` 19, `test_ui_app` 26, `test_ui_vistas` 9, `test_ui_errores` 7; ayudante `tests/ui_util.py`). **Cobertura 100 % en `core`+`storage` y también 100 % en `ui/`**; **sin bugs** en la UI; **sin plugin de Flet para pytest** (las `ft.View` se construyen headless). Tests de UI verifican el contrato §6.1, incluido el **test clave**: sesión cerrada = **ni botones ni TextField de escritura**; handlers con `PaginaFalsa` (crear/abrir/terminar con confirmación **solo si hay entry en curso**; eliminar con aviso de catálogo); `ThemeMode.SYSTEM`; cronómetro **recalculado desde `started_at`**. **Único no cubierto: `main.py`** (bootstrap Flet real, requiere GUI) — **alcance razonable** anotado en §7. Roadmap: checklist de Fase 2 **✅ completo** y notas de §6/§6.1 actualizadas a "completada y verificada (20/11/2026)". §7 ajustado a la realidad (tests de UI hechos, cobertura `ui/`). README actualizado (estado "Fases 0-2 completadas" + 225 tests). | Agente bibliotecario |
| 2026-11-21 | **Cierre de Fase 3 (Reporting), completada y verificada por el coordinador.** **Suite: 308 tests → ✅ 308 passed, 0 failed, 0 xfail** (+83 nuevos: `tests/test_reports.py` 45, `tests/test_ui_informe.py` 38); **cobertura 100 % en `core`+`storage`+`ui` y `reports/stats.py`** (1127/1127 statements); **sin bugs**. Roadmap: checklist de Fase 3 **✅ completo** (incluido "Tests de `reports/stats`" con las cifras anteriores). **§6.2 nuevo — decisiones cerradas de la Fase 3**: navegación portada → botón "Informes y estadísticas" → ruta **`/informes`** (pila `[inicio, informes]`); `reports/stats.py` **lógica pura sin Flet ni SQL** (recibe modelos materializados) con `PRESETS_RANGO` (hoy = medianoche local; 7d/30d incluyen hoy; `fin` exclusivo; personalizado validado), filtros por `started_at` con **entries abiertas EXCLUIDAS y marcadas visualmente**, totales por tarea (desc, huérfanas `"Tarea #id"`), día (local, relleno a 0 con **tope 92 días**; "todo" solo días con datos) y semana (ISO lunes, cruza años), `informe(...)` snapshot y `csv_detalle` con separador **`;`**; UI con **3 vistas** (barras por día con `flet-charts`, tarta por tarea, tabla + **Exportar CSV**), filtros con presets/`DatePicker`/dropdowns (estado en `_filtros`, saneo de ids borrados), **aviso ámbar** de intervalos en curso y snacks en español sin trazas. **CSV en `Path.cwd()` con `utf-8-sig`** — decisión documentada, **pendiente de revisar en Fase 4** (candidato a `~/Documents` al empaquetar). **Límite headless documentado** (§6.2/§7): renderizado real de Flutter de los gráficos y cierre nativo de diálogos (los objetos Python sí se cubren al 100 %). §7 ajustado a la realidad (fila Reporting con 45 tests, UI 116, cobertura `reports/`, nota de tz local Windows **sin `tzset`** — tests basados en offset real del sistema). README actualizado (estado "Fases 0-3 completadas", 308 tests, pantalla `/informes`, `reports/` ya no vacío). | Agente bibliotecario |
| 2026-11-21 | **Cierre de Fase 4 (Empaquetado Windows), completada y verificada por el coordinador** — **pendiente manual no bloqueante: prueba en máquina limpia sin Python**. **Suite: 309 tests → ✅ 309 passed, 0 failed; cobertura 100 %** (`core`+`storage`+`ui`+`reports`, 1134 statements). **Artefacto validado:** `build/windows/time-tracker.exe` (75 KB) + carpeta autocontenida de **123 MB / 3.115 ficheros** (**sin Python ni VC++ redist en el destino, sin red en runtime**). Roadmap: checklist de Fase 4 **✅ completo** salvo "validar en máquina limpia" (marcado como pendiente manual del usuario). **§6.3 nuevo — decisiones/gotchas**: CSV ahora en **`~/Documents` con fallback al CWD bajo `OSError`** (`destino_csv()`, código de Fase 3; tests ajustados en Fase 4 parcheando `destino_csv` a `tmp_path` + test nuevo de ambas ramas); **`flet build windows` se mantiene** (sin PyInstaller) con comando exacto **`PYTHONIOENCODING=utf-8 PYTHONUTF8=1 uv run flet build windows --yes --log-format plain`** (sin UTF-8 → `UnicodeEncodeError` en rich/emoji en consola cp1252; **Modo de Desarrollo de Windows obligatorio** por symlinks de plugins Flutter — registro `AllowDevelopmentWithoutDevLicense=1`, ya activado; ~4–5 min; requisitos: Flutter SDK 3.47.9, VS Community con C++/MSVC, red/pub.dev); **`[tool.flet]`** (`product = "Time Tracker"`, `build_number = 1`, versión de `project.version`, **icono por defecto de Flet** — `assets/icon.png` pendiente de diseño, sin dependencias nuevas); **próximo build: añadir `--exclude tests`** (evita empaquetar `tests/` y los `.md`, 845 KB — decisión del usuario); **smoke OK** (arranque 2,5 s con perfil ≤15 s primera vez, BD `integrity_check` ok, cronómetro/informes/gráfico/CSV, cierre sin huérfanos, sin crash). §7 ajustado (309 tests, 1134 statements, nota hermética del CSV, smoke con pendiente de máquina limpia); §6.2 apunta a §6.3 (CSV resuelto). README actualizado (estado "Fases 0-4 completadas", 309 tests, sección de empaquetado). | Agente bibliotecario |
| 2026-11-26 | **Decisión del usuario sobre iPhone: de "fuera de alcance" a "Fase 6 pospuesta" (ruta gratuita CI + AltStore).** Quiere usar la app en su **iPhone personal SIN publicar en la App Store**, con **coste 0 $**: compilar en **GitHub Actions con runner macOS** (`flet build ipa`) y **sideload con AltStore/Sideloadly usando Apple ID gratuito** → caduca cada **7 días** (re-firmar periódicamente; AltServer en el PC para auto-refresh). **No tiene Mac**; **Apple Developer Program (99 $) descartado por ahora**; alternativa `flet build web` **estudiada y descartada por ahora**. §1, §3.1 y §3.2 ya no dicen "fuera de alcance por no tener Mac" sino **pospuesto: pendiente de Fase 6** (sigue sin ser prioridad frente a Android/Fase 5); Fase 5 (título, checklist iOS y entregables) reescrita; §7 (CI), §8 (riesgo 2) y §9 ajustados. **Nueva sección §6 "Fase 6 (opcional/pospuesta): iPhone vía CI + AltStore"** (fuente: `flet.dev/docs/publish/ios`, verificado 26/11/2026): requisitos de build (`flet build ipa` solo en macOS → runner macOS de GitHub Actions, Xcode 15+, CocoaPods, iOS mínimo 15, `.p12`/perfil como secrets si aplica), firma en Windows con Sideloadly/AltStore con Apple ID gratuito (7 días, re-firmar, AltServer auto-refresh), entregable `.ipa` instalable sin App Store, riesgos (caducidad semanal, flujos de firma poco documentados en CI, cuota de GitHub Actions ≈10× en macOS para repos privados, revisar CSV `~/Documents` y `Path.home()` para iOS) y checklist de 5 pasos. **Fases 5 y 6 NO marcadas como completadas.** README sin cambios (no menciona iOS). | Agente bibliotecario |
| 2026-12-01 | **Cierre de Fase 5 (Android / APK), completada y verificada por el coordinador** — **UN entregable pendiente marcado: smoke en dispositivo/emulador (decisión del usuario: dejarlo pendiente — no hay AVDs ni `adb devices`; crear un emulador de >1 GB no aprobado; no bloqueante)**. **Suite: 345 tests → ✅ 345 passed, 0 failed** (+36 nuevos de compat móvil); **cobertura 100 % por líneas Y por ramas** (`core`+`storage`+`ui`+`reports`, **1166 stmts, 276 ramas**). Roadmap: checklist de Fase 5 **✅ completo** salvo el smoke en dispositivo (marcado "⏳ pendiente manual del usuario" con nota); iOS queda como decisión cerrada de posponer (**la Fase 6 NO está hecha**). **§6.4 nuevo — decisiones/gotchas/resultados**: **comando de build exacto** `PYTHONIOENCODING=utf-8 PYTHONUTF8=1 uv run flet build apk --yes --log-format plain --exclude tests --exclude PLAN_DESARROLLO.md --exclude README.md` (target **`apk`** no `android`; UTF-8 obligatorio; `--exclude` aplica la decisión de Fase 4); **artefacto** `build/apk/time-tracker.apk` (**~142 MB**, 3 ABIs arm64-v8a/armeabi-v7a/x86_64, minSdk 24/targetSdk 36, permisos solo INTERNET+ACCESS_NETWORK_STATE, **firma debug** — uso personal, sin keystore release); **paquete** `org = "com.javie.timetracker"` → bundle id **`com.javie.timetracker.time_tracker`** (decisión del usuario; cambiarlo después = reinstalar, no actualiza sobre la app anterior); **gotcha clave**: `flet-cli` movido a **`[dependency-groups] dev`** (su dependencia `watchdog` no tiene ruedas Android y rompía el cross-install; futuros rebuilds no empaquetan `flet_cli`, correcto al no ser runtime); **toolchain auto-descargada** (cmdline-tools 12.0, platforms 35/36, NDK 28.2 de 2,2 GB, CMake, Gradle 9.3.1 wrapper de 761 MB, licencias por `--yes`); **verificaciones estáticas** (`sqlite3` presente, `tests/`+`.md`+`flet_cli`/`watchdog` fuera del bundle, `apksigner` OK, share_plus embebido bajo el org nuevo); **compat implementada** — riesgo 1 `base_almacenamiento()` (`Path.home()` si sirve, si no `FLET_APP_STORAGE_DATA`), riesgo 2-B CSV con **hoja de compartir (`share_plus`) en móvil** y snack en escritorio (opción B, decisión del coordinador), riesgo 3 guard de `page.window` con `es_movil()` (`is_mobile`), riesgo 4 `ancho_columna()` = `max(320, min(740, page.width-24))` + `wrap`/`scroll` en filas de ancho fijo (**sin cambios visuales en Windows**: 1120→740). §7 ajustado (fila Fase 5, fila Smoke Android pendiente, cobertura 01/12/2026 con líneas+ramas, fila UI con recuento de 148 tests de UI y `test_ui_theme` 13). README actualizado (estado "Fases 0-5 completadas… 345 tests, 100 % cobertura", sección Android con comando/artefacto/paquete/firma/pendiente, roadmap Fase 6 pospuesta). | Agente bibliotecario |
