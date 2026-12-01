---
name: UI/UX Time Tracker
description: Usar al crear o modificar la interfaz de Time Tracker (páginas Flet, theme, navegación, feedback, layouts responsive, gráficos). Fija las convenciones visuales y el flujo de trabajo antes de tocar ui/.
---

# UI/UX — Time Tracker (Flet 1.1.2)

Antes de cambiar nada en `ui/`: lee `PLAN_DESARROLLO.md` §6.1 (decisiones UX cerradas), §6.2 (reporting) y §6.4 (compat móvil). Las decisiones ya cerradas NO se replantean sin proponerlo explícitamente al usuario; si un cambio las deroga, hay que actualizar el plan.

## Estructura de la UI

- `ui/app.py` — `TimeTrackerApp`: navegación por rutas (`/`, `/sesion/<id>`, `/informes`), pila con "atrás" nativo, y **regla de oro: releer la BD y repintar tras cada acción** (los modelos son dataclasses congeladas: un snapshot nunca se actualiza).
- `ui/theme.py` — Material 3, semilla índigo, `ThemeMode.SYSTEM`; ventana 1120×800 (min 800×600) **solo si `not es_movil()`**; `ancho_columna(page) = max(320, min(740, page.width-24))` (fallback 740 si `page.width` no es numérico, p. ej. `None` antes de la hidratación) — usar SIEMPRE `vista()`/`contenedor()`, jamás un ancho fijo.
- `ui/pages/` — `inicio.py`, `sesion.py`, `informe.py`; reciben `page` como kwarg opcional para el ancho.
- Capas **puras sin Flet** que la UI consume: `ui/format.py` (formateo: `hhmmss` >23 h, `duracion_legible`, fechas en español), `ui/errores.py` (`mensaje_usuario(exc)`), `ui/logica.py` (rutas, cálculos). Mantenlas sin imports de Flet (son el tejido de los tests headless).

## Convenciones visuales cerradas

- **Idioma**: toda la UI en español.
- **Errores** → SnackBar con `mensaje_usuario()`: mensaje de dominio en español tal cual; `StorageError`/inesperadas → genérico; **jamás una traza**. Si el error depende de un campo escrito, NO refrescar la vista (conserva lo escrito) — patrón ya usado en `ui/app.py`.
- **Confirmación modal solo en acciones destructivas**: eliminar sesión (siempre; avisa de que el catálogo de tareas se conserva) y terminar sesión **solo si hay intervalo en curso**. El resto, acción directa.
- **Sin snack de éxito al añadir tarea** (§6.1): el feedback es el propio cambio en pantalla (p. ej. la fila nueva al añadir tarea). Sí se usan snacks informativos puntuales en acciones mayores: `Sesión '…' eliminada`, `Sesión terminada…`, `CSV guardado en …`.
- **Formatos**: totales legibles (`1 h 23 min`), intervalos precisos `hh:mm:ss`; duraciones en segundos enteros; fechas locales al mostrar (en BD, UTC ISO `...Z`).
- **Cronómetro**: tick 1 s con `page.run_task`, recalculado desde `started_at` real (persiste entre arranques).

## Responsive / invariantes de layout (obligatorios)

- Filas con hijos de ancho fijo (segmentados, cabeceras, botones) → `wrap=True` **o** `scroll=ft.ScrollMode.AUTO`.
- **Nunca mezclar `wrap` + `scroll` en la misma fila**: en Flet 1.1.2 `wrap=True` cambia el eje del scroll a vertical (fuente: `row.dart` de Flet → `scrollDirection: wrap ? Axis.vertical : Axis.horizontal`), de modo que wrap+scroll no da el scroll horizontal buscado. **Tampoco en filas con hijos `expand=True`**: `Expanded` (un `ParentDataWidget<FlexParentData>`) rompe dentro de un `Wrap` (`WrapParentData`); esa fila ya es adaptable sola.
- `es_movil()` (lee `FLET_PLATFORM`) decide el guard de ventana y la rama de compartir. En escritorio (tests sin la env) todo debe comportarse exactamente igual que hoy.

## Reporting (`/informes`)

3 vistas con `flet-charts` 1.1.2: barras por día, tarta por tarea, tabla de detalle + Exportar CSV. Intervalos en curso excluidos y avisados en ámbar. El CSV: `~/Documents` con fallback; en móvil, hoja de compartir (`ft.Share.share_files` vía `page.run_task`), en escritorio snack.

## Flujo de trabajo (equipo multiagente de este workspace)

1. Propón el cambio al usuario si afecta a decisiones cerradas del plan.
2. makerman implementa (solo código); **tester** añade/ajusta tests (headless con `PaginaFalsa` de `tests/ui_util.py`, `ft.Share` mockeado, nada de GUIs reales); **bibliotecario** documenta (plan + historial).
3. Criterio de "hecho": `uv run pytest` en verde (345+) y cobertura 100% sin bajar; si el cambio añade ramas de UI, cubrirlas.
