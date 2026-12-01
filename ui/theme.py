"""Tema Material limpio y disposición común de todas las ventanas (Fase 2).

Decisiones de diseño (prioridad del usuario: "muy limpia"):
- Material 3 con semilla índigo; el modo claro/oscuro lo decide el sistema
  (`ThemeMode.SYSTEM`: respeta el tema del SO en el arranque).
- Contenido en una columna centrada de ancho fijo (`ANCHO_CONTENIDO`) para que
  en escritorio el texto no se estire de borde a borde. En pantallas
  estrechas (móvil, Fase 5 / riesgo 4) el ancho se adapta al de la página
  sin bajar de `ANCHO_MINIMO`; en escritorio el resultado sigue siendo 740.
- Tarjetas (`Card`) como único contenedor de secciones: título + cuerpo.
- La geometría de ventana solo se aplica fuera de móvil (riesgo 3): en
  Android/iOS la gestiona el sistema operativo.
"""

from __future__ import annotations

import flet as ft
from flet.utils.platform_utils import is_mobile

ANCHO_CONTENIDO = 740  # columna centrada (legible en escritorio)
ANCHO_MINIMO = 320     # suelo de la columna en pantallas estrechas
MARGEN_LATERAL = 24    # holgura total (12 px por lado) al calcular el ancho


def es_movil() -> bool:
    """`True` en Android/iOS; `False` en escritorio y en los tests.

    Lee `FLET_PLATFORM` (variable que la app empaquetada fija al arrancar);
    sin esa variable — p. ej. `uv run python main.py` o la página simulada
    de los tests — devuelve `False`, es decir, el comportamiento de escritorio.
    """
    return is_mobile()


def ancho_columna(page: ft.Page | None) -> int:
    """Ancho efectivo de la columna centrada (riesgo 4 / Fase 5).

    `max(ANCHO_MINIMO, min(ANCHO_CONTENIDO, page.width - MARGEN_LATERAL))`:
    - 740 en escritorio (la ventana nace en 1120 → `740`, sin cambio visual);
    - 336 en un móvil de 360 px;
    - `ANCHO_MINIMO` como suelo en pantallas muy estrechas.

    Si la página aún no reporta su ancho (`page.width` es `None`: antes de la
    hidratación o en la página simulada de los tests) se devuelve
    `ANCHO_CONTENIDO`, es decir, el ancho fijo de la Fase 2.
    """
    ancho = getattr(page, "width", None)
    if isinstance(ancho, bool) or not isinstance(ancho, (int, float)):
        return ANCHO_CONTENIDO
    return max(ANCHO_MINIMO, min(ANCHO_CONTENIDO, int(ancho) - MARGEN_LATERAL))


def configurar_pagina(page: ft.Page) -> None:
    """Tema Material + geometría de la ventana (solo escritorio, riesgo 3)."""
    page.title = "Time Tracker"
    page.theme_mode = ft.ThemeMode.SYSTEM
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.INDIGO, use_material3=True)
    if es_movil():
        # Android/iOS: la ventana la gestiona el SO (pantalla completa).
        # Fijar tamaño o mínimos sobre ella no tiene efecto y en iOS sería un
        # no-op, así que el bloque de geometría solo aplica en escritorio.
        return
    page.window.width = 1120
    page.window.height = 800
    page.window.min_width = 800
    page.window.min_height = 600


def contenedor(
    controles: list[ft.Control], *, page: ft.Page | None = None
) -> ft.Control:
    """Fila centrada con la columna de ancho adaptativo: base de todas las vistas."""
    interior = ft.Container(
        ft.Column(controles, spacing=12, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
        width=ancho_columna(page),
    )
    return ft.Row([interior], alignment=ft.MainAxisAlignment.CENTER)


def vista(
    route: str,
    appbar: ft.AppBar,
    controles: list[ft.Control],
    *,
    page: ft.Page | None = None,
) -> ft.View:
    """`View` estándar: appbar + contenido con scroll y ancho centrado."""
    return ft.View(
        route=route,
        appbar=appbar,
        controls=[contenedor(controles, page=page)],
        scroll=ft.ScrollMode.AUTO,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        spacing=0,
    )


def tarjeta(controles: list[ft.Control]) -> ft.Card:
    """Card Material con su contenido espaciado y a ancho completo."""
    return ft.Card(
        content=ft.Container(
            ft.Column(
                controles,
                spacing=10,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            padding=16,
        )
    )


def titulo(texto: str) -> ft.Text:
    """Título de sección de tarjeta (16 px, negrita)."""
    return ft.Text(texto, size=16, weight=ft.FontWeight.BOLD)


def apoyo(texto: str) -> ft.Text:
    """Texto secundario de apoyo (12 px, gris)."""
    return ft.Text(texto, size=12, color=ft.Colors.OUTLINE)
