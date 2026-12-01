# AGENTS.md

App de *time tracking* estilo Toggl (Python + Flet 1.1.2 + SQLite). **Fuentes maestras**: `PLAN_DESARROLLO.md` (decisiones, arquitectura, roadmap, §6.1–§6.4 por fase) y `README.md`. Lee el plan antes de tocar código.

## Comandos

- `uv sync` — dependencias (**uv**, no pip/poetry).
- `uv run pytest` — suite completa (345 tests; debe estar **en verde** antes y después de cualquier cambio).
- `uv run pytest tests/test_storage.py::test_nombre` — un solo test (la suite completa tarda ~7 s; no hace falta paralelizar).
- `uv run pytest --cov=core --cov=storage --cov=ui --cov=reports` — cobertura: **objetivo 100% líneas y ramas**, no bajar.
- `uv run flet run main.py` — arrancar la app (la primera vez muestra *"Preparing Flet v1.1.2…"*: es normal, preparación de assets).

## Builds (gotchas)

- **Siempre** `PYTHONIOENCODING=utf-8 PYTHONUTF8=1` delante de `flet build …`: sin ello, `UnicodeEncodeError` en rich/emoji por la consola cp1252 de Windows.
- `flet build windows --yes --log-format plain` → `build/windows/time-tracker.exe`; **`flet build apk`** (el target es `apk`, **no** `android`) → `build/apk/time-tracker.apk`. Añade siempre `--exclude tests --exclude PLAN_DESARROLLO.md --exclude README.md`.
- **No mover `flet-cli` de `[dependency-groups] dev`**: arrastra `watchdog` (sin ruedas Android) y rompe el build de APK; y sin ella, `flet.exe` se autoinstala en el Python del sistema. `flet`/`flet-desktop`/`flet-charts` sí van en `dependencies`. Versiones **fijadas exactas** (`==1.1.2`): no subir sin reconstruir y validar los dos builds.

## Arquitectura (lo que no deduces de los nombres)

- Capas **`ui → core → storage`**; `core` no importa de `ui` ni de `storage` (persistencia tras los ABC de `core/repository.py`).
- **Capas puras, sin Flet ni SQL**, pensadas para tests headless — mantenlas así: `ui/format.py`, `ui/errores.py`, `ui/logica.py`, `reports/stats.py`.
- Modelos = **dataclasses congeladas**: un snapshot en memoria NO se actualiza; tras cada acción la UI debe releer (`listar_intervalos()`, `listar_sesiones()`).
- Reglas de negocio: **máx. 1 intervalo abierto global** · **máx. 1 sesión abierta** (`crear_sesion` cierra la anterior en la misma transacción) · sesiones cerradas = **solo lectura** (escrituras → `SessionClosedError`; `seleccionar_sesion` sobre una cerrada **no** lanza) · tareas **globales** con `UNIQUE(name)` (homónimo → `DuplicateTaskError`).
- SQLite: **conexión única por proceso** con `RLock` + WAL, transacciones explícitas; esquema versionado con `PRAGMA user_version` (**v2 actual**: tareas globales; la migración 1→2 es automática e idempotente).
- Fechas: datetimes **aware en UTC** guardados como ISO-8601 terminado en `Z`; duraciones en **segundos enteros**. Reloj inyectable: `create_service(db_path, now=…)` → tests deterministas sin mocks.
- Errores de dominio → SnackBar con `mensaje_usuario()` (`ui/errores.py`): mensaje en español propio del error, genérico para `StorageError`/inesperadas, **jamás una traza**.

## Tests (convenciones herméticas)

- **Nunca escribir en rutas reales**: los tests parchean `destino_csv`, `Path.home` y `db_path` a `tmp_path`. Ejecutar la suite no debe tocar `~/Documents` ni `~/.time_tracker/time_tracker.db`.
- Vistas Flet **headless**: se construyen `ft.View` sin `Page` real. Patrón y helpers en `tests/ui_util.py` (`PaginaFalsa`, walker de controles, `ancho_columna_de`, `filas`).
- No abrir GUIs, emuladores ni hojas de compartir en tests: `ft.Share` siempre mockeado.
- Rama móvil/escritorio: `theme.es_movil()` lee `FLET_PLATFORM` y `base_almacenamiento()` lee `FLET_APP_STORAGE_DATA` — fijarlos con `monkeypatch`. Sin `FLET_PLATFORM` → escritorio (por defecto Windows).

## Estado y pendientes

- Fases 0-5 completadas; **Fase 6 (iPhone vía CI + AltStore) pospuesta**. Pendientes manuales no bloqueantes: smoke del APK en dispositivo, `.exe` en máquina limpia sin Python, icono propio (`assets/icon.png`), próximo rebuild de Windows con `--exclude tests`.
