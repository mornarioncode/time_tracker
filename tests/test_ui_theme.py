"""Tests de `ui/theme.py` — compatibilidad móvil (Fase 5, riesgos 3 y 4).

Sin GUI: solo se construyen controles Flet (objetos Python) y se lee su
geometría declarada. Cubre:

- `ancho_columna`: columna adaptativa `max(320, min(740, page.width - 24))`
  con suelo `ANCHO_MINIMO` y fallback `ANCHO_CONTENIDO` si la página aún no
  reporta ancho (`None`, no numérico o sin atributo).
- `es_movil` y el **guard de ventana** de `configurar_pagina`: en
  Android/iOS (`FLET_PLATFORM`) NO se toca `page.window` (lo gestiona el SO);
  en escritorio la geometría 1120×800 sigue intacta.
- `contenedor`/`vista` propagando el `page` opcional al ancho de la columna.
"""

from __future__ import annotations

from types import SimpleNamespace

import flet as ft

from ui import theme
from tests.ui_util import PaginaFalsa, ancho_columna_de, controles, valor


def _page(ancho) -> SimpleNamespace:
    """Página simulada mínima con un `width` concreto (o `None`)."""
    return SimpleNamespace(width=ancho)


# ------------------------------------------------------------- ancho_columna

def test_ancho_columna_sin_page_devuelve_740():
    """Sin `page` (los tests de Fase 1-4) → el ancho fijo de escritorio."""
    assert theme.ancho_columna(None) == theme.ANCHO_CONTENIDO == 740


def test_ancho_columna_con_page_sin_ancho_devuelve_740():
    """`page.width is None` (antes de hidratar) u objeto sin `width` → 740."""
    assert theme.ancho_columna(_page(None)) == 740
    assert theme.ancho_columna(object()) == 740        # sin atributo width
    assert theme.ancho_columna(_page("360")) == 740    # no numérico
    assert theme.ancho_columna(_page(True)) == 740     # bool no es un ancho


def test_ancho_columna_en_escritorio_es_la_columna_de_740():
    """Ventana nata 1120 px → 1120 - 24 < 740 ⇒ 740 (sin cambio visual)."""
    assert theme.ancho_columna(_page(1120)) == 740
    assert theme.ancho_columna(_page(764)) == 740      # 764 - 24 = 740


def test_ancho_columna_en_movil_resta_el_margen_lateral():
    """Móvil de 360 px → 360 - 24 = 336."""
    assert theme.MARGEN_LATERAL == 24
    assert theme.ancho_columna(_page(360)) == 336


def test_ancho_columna_con_pantalla_estrecha_toca_el_suelo():
    """Suelo `ANCHO_MINIMO` (320): 300 - 24 = 276 → 320, nunca menos."""
    assert theme.ANCHO_MINIMO == 320
    assert theme.ancho_columna(_page(300)) == 320
    assert theme.ancho_columna(_page(100)) == 320


# ------------------------------------------------------ es_movil / ventana

def test_es_movil_sin_flet_platform_es_falso(monkeypatch):
    """Escritorio (o los tests): sin `FLET_PLATFORM` → comportamiento clásico."""
    monkeypatch.delenv("FLET_PLATFORM", raising=False)
    assert theme.es_movil() is False


def test_es_movil_lee_flet_platform(monkeypatch):
    monkeypatch.setenv("FLET_PLATFORM", "android")
    assert theme.es_movil() is True
    monkeypatch.setenv("FLET_PLATFORM", "ios")
    assert theme.es_movil() is True
    monkeypatch.setenv("FLET_PLATFORM", "windows")
    assert theme.es_movil() is False


def test_configurar_pagina_en_movil_no_toca_la_ventana(monkeypatch):
    """Riesgo 3: en móvil el SO gestiona la ventana → `page.window` intacto."""
    monkeypatch.setenv("FLET_PLATFORM", "android")
    page = PaginaFalsa()

    theme.configurar_pagina(page)

    # tema sí…
    assert page.title == "Time Tracker"
    assert page.theme_mode == ft.ThemeMode.SYSTEM
    assert page.theme is not None
    # …geometría NO (sigue sin tocar: todo `None`)
    assert page.window.width is None
    assert page.window.height is None
    assert page.window.min_width is None
    assert page.window.min_height is None


def test_configurar_pagina_en_escritorio_fija_geometria(monkeypatch):
    monkeypatch.delenv("FLET_PLATFORM", raising=False)
    page = PaginaFalsa()

    theme.configurar_pagina(page)

    assert page.window.width == 1120
    assert page.window.height == 800
    assert page.window.min_width == 800
    assert page.window.min_height == 600


# ---------------------------------------------------- contenedor / vista

def _vista_con(page) -> ft.View:
    return theme.vista(
        "/",
        ft.AppBar(title=ft.Text("Time Tracker")),
        [ft.Text("contenido")],
        page=page,
    )


def test_contenedor_sin_page_usa_los_740_de_escritorio():
    assert theme.ancho_columna(None) == 740
    assert ancho_columna_de(_vista_con(None)) == 740


def test_vista_propaga_el_ancho_de_page_a_la_columna():
    """La única diferencia entre escritorio y móvil es el ancho declarado."""
    assert ancho_columna_de(_vista_con(_page(1120))) == 740
    assert ancho_columna_de(_vista_con(_page(360))) == 336
    assert ancho_columna_de(_vista_con(_page(300))) == 320
    assert ancho_columna_de(_vista_con(_page(None))) == 740


def test_vista_conserva_ruta_appbar_y_scroll_de_siempre():
    """El `page` opcional no cambia NADA del árbol salvo el ancho."""
    vista = _vista_con(_page(360))
    assert vista.route == "/"
    assert isinstance(vista.appbar, ft.AppBar)
    assert valor(vista, "scroll") == ft.ScrollMode.AUTO


def test_tarjeta_y_helpers_no_dependen_de_page():
    """`tarjeta`/`titulo`/`apoyo` siguen siendo puros (sin `page`)."""
    tarjeta = theme.tarjeta([theme.titulo("Título"), theme.apoyo("Apoyo")])
    contenidos = list(controles(tarjeta))
    assert any(
        isinstance(c, ft.Text) and c.value == "Título" for c in contenidos
    )
    assert any(
        isinstance(c, ft.Text) and c.value == "Apoyo" for c in contenidos
    )
