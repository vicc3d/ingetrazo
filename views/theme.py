"""Light / dark UI chrome that follows the desktop, or a fixed choice.

Window ▸ Preferences ▸ Theme stores ``general/theme``: ``dark`` (the
default — IngeTrazo's look, Marco 2026-09-22: the user opts into the rest),
``light``, or ``system``, which follows the OS colour scheme and flips live
when the user switches it — GNOME/KDE portals, Windows 10/11 and macOS all
report it to Qt through ``QStyleHints.colorScheme``. Only the
chrome changes: the 3D viewport keeps the model's display style, and the
composer's paper stays paper.

The palettes are complete on purpose (Light/Midlight/Mid/Dark/Shadow too):
stylesheets reference ``palette(mid)`` and ``palette(midlight)``, and a role
left unset falls back to whatever the platform theme hands Qt, which is how
a dark window ends up with light hover strips.

Secondary text in stylesheets is written with ``{muted}`` through
:func:`style`, which re-applies the rule on every theme change — a literal
grey is always too dark on one of the two backgrounds.
"""

from __future__ import annotations

from PySide6.QtCore import QObject, QSettings, Qt
from PySide6.QtGui import QColor, QGuiApplication, QPalette

SYSTEM, LIGHT, DARK = "system", "light", "dark"
THEMES = (SYSTEM, LIGHT, DARK)
_KEY = "general/theme"

# The one accent both themes share — selection and the IngeTrazo blue.
_HIGHLIGHT = QColor(42, 93, 143)


def saved_theme() -> str:
    mode = str(QSettings().value(_KEY, DARK) or DARK)
    return mode if mode in THEMES else DARK


def save_theme(mode: str) -> None:
    QSettings().setValue(_KEY, mode if mode in THEMES else DARK)


# ---- theme family: the colours (and shapes) a mode is painted with ----------
#
# A theme is a file in resources/themes/ (papel.json, grafito.json,
# contraste.json — the interface proposal of the community contest, #299):
# one set of tokens for dark and one for light, plus radii and density. The
# type face is NOT part of a theme (resources/themes/sistema.json): it is
# the program's identity, and text lengths in six languages are checked
# once. "clasico" keeps the palettes below, exactly as they were.

FAMILY_KEY = "general/palette"
CLASSIC = "clasico"
DEFAULT_FAMILY = "papel"


def _themes_dir():
    from core.paths import app_root
    return app_root() / "resources" / "themes"


def families() -> list[str]:
    """Theme files available, plus the classic palettes."""
    found = sorted(p.stem for p in _themes_dir().glob("*.json")
                   if p.stem != "sistema")
    return found + [CLASSIC]


def saved_family() -> str:
    fam = str(QSettings().value(FAMILY_KEY, DEFAULT_FAMILY) or DEFAULT_FAMILY)
    return fam if fam in families() else DEFAULT_FAMILY


def save_family(fam: str) -> None:
    QSettings().setValue(FAMILY_KEY, fam)


def _mix(a: str, b: str, t: float) -> str:
    ca, cb = QColor(a), QColor(b)
    return QColor(round(ca.red() + (cb.red() - ca.red()) * t),
                  round(ca.green() + (cb.green() - ca.green()) * t),
                  round(ca.blue() + (cb.blue() - ca.blue()) * t)).name()


_active: dict = {}      # tokens of the theme in force ({} = classic)


def load_tokens(family: str, dark: bool) -> dict:
    """The theme's tokens for one mode, with the derived ones (hover,
    pressed) and its shape values, as plain strings for templates."""
    import json
    data = json.loads((_themes_dir() / f"{family}.json").read_text("utf-8"))
    t = dict(data["oscuro" if dark else "claro"])
    t["hover"] = _mix(t["superficie"], t["texto"], 0.07)
    t["presionado"] = _mix(t["superficie"], t["texto"], 0.13)
    t["acento_hover"] = _mix(t["acento"], t["texto"], 0.15)
    # Levels instead of shadows (P3 of the contest proposal): the window's
    # edges (top row, status bar) sit deepest, the toolbars on «fondo»,
    # what belongs to the work in hand (tool options, command line, panel
    # groups) one step up; «linea» divides rows, a step firmer than
    # «borde». Derived, so every theme gets them (Victor, 12-10: «se ve
    # muy plano»).
    if dark:
        t["hondo"] = _mix(t["fondo"], "#000000", 0.28)
        t["elevada"] = _mix(t["superficie"], t["texto"], 0.06)
    else:
        t["hondo"] = _mix(t["fondo"], t["texto"], 0.05)
        t["elevada"] = t["superficie"]
    t["linea"] = _mix(t["borde"], t["texto"], 0.12)
    t["muted"] = t["texto_2"]
    t["r_control"] = str(data["radio"]["control"])
    t["r_panel"] = str(data["radio"]["panel"])
    t["alto"] = str(data["alto_control"])
    sistema = json.loads((_themes_dir() / "sistema.json").read_text("utf-8"))
    tipo = sistema["tipografia"]
    t["base"] = str(tipo["base"])
    t["pequena"] = str(tipo["pequena"])
    t["peso_titulo"] = str(tipo["peso_titulo"])
    return t


def accent() -> QColor | None:
    """The theme's accent (icons' endpoints, active geometry); None on the
    classic palettes, which keep IngeTrazo's orange."""
    return QColor(_active["acento"]) if _active else None


def _palette_from_tokens(t: dict) -> QPalette:
    p = QPalette()
    for role, key in ((QPalette.Window, "fondo"), (QPalette.WindowText, "texto"),
                      (QPalette.Base, "campo"), (QPalette.AlternateBase, "superficie"),
                      (QPalette.Text, "texto"), (QPalette.Button, "superficie"),
                      (QPalette.ButtonText, "texto"), (QPalette.Highlight, "acento"),
                      # «texto», not «sobre_acento»: the sheet paints a selected
                      # row with the SOFT accent, and a delegate drawing its own
                      # text (the F3 box) took the dark ink meant for the solid
                      (QPalette.HighlightedText, "texto"),
                      (QPalette.ToolTipBase, "superficie"), (QPalette.ToolTipText, "texto"),
                      (QPalette.PlaceholderText, "desactivado"), (QPalette.Link, "acento"),
                      (QPalette.BrightText, "peligro"), (QPalette.Light, "superficie"),
                      (QPalette.Midlight, "borde"), (QPalette.Mid, "borde"),
                      (QPalette.Dark, "borde"), (QPalette.Shadow, "fondo")):
        p.setColor(role, QColor(t[key]))
    for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText,
                 QPalette.HighlightedText):
        p.setColor(QPalette.Disabled, role, QColor(t["desactivado"]))
    return p


def _stylesheet(t: dict) -> str:
    """resources/styles/main.qss with the theme's tokens ($name)."""
    from string import Template
    from core.paths import app_root
    qss = app_root() / "resources" / "styles" / "main.qss"
    return Template(qss.read_text("utf-8")).safe_substitute(
        dict(t, **_handle_images(t["texto_2"])))


_HANDLE_DIR = None


def _handle_images(color: str) -> dict:
    """The toolbars' drag handle (the contest proposal: two thin parallel
    lines, Victor 13-10) in the theme's secondary ink. QSS takes an image,
    not a colour, so one small SVG per colour, written once per session:
    $asa_h stands upright (horizontal toolbar), $asa_v lies down."""
    global _HANDLE_DIR
    import tempfile
    from pathlib import Path
    if _HANDLE_DIR is None:
        _HANDLE_DIR = Path(tempfile.mkdtemp(prefix="ingetrazo-asas-"))
    name = color.lstrip("#").lower()
    h, v = _HANDLE_DIR / f"asa-h-{name}.svg", _HANDLE_DIR / f"asa-v-{name}.svg"
    if not h.exists():
        line = f'stroke="{color}" stroke-width="1" stroke-linecap="round"'
        h.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 8 16" '
                     f'width="8" height="16"><path d="M2.5,2V14M5.5,2V14" {line}/></svg>')
        v.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 8" '
                     f'width="16" height="8"><path d="M2,2.5H14M2,5.5H14" {line}/></svg>')
    return {"asa_h": h.as_posix(), "asa_v": v.as_posix()}


def install_fonts() -> None:
    """The bundled type face (static files, one per weight: Qt does not pick
    a weight out of a variable font — a SemiBold title came out as a
    synthetic bold of the Regular)."""
    from PySide6.QtGui import QFontDatabase
    from core.paths import app_root
    for f in (app_root() / "resources" / "fonts").glob("*/*.ttf"):
        QFontDatabase.addApplicationFont(str(f))


def _apply_font(app, t: dict) -> None:
    import json
    from PySide6.QtGui import QFont, QFontDatabase
    tipo = json.loads((_themes_dir() / "sistema.json").read_text("utf-8"))["tipografia"]
    fams = [f for f in tipo["familias"] if f in QFontDatabase.families()]
    if not fams:
        return
    f = QFont(app.font())
    f.setFamilies(fams)
    f.setPixelSize(int(t["base"]))
    app.setFont(f)


def is_dark(mode: str, system_scheme: Qt.ColorScheme) -> bool:
    """Which palette a mode resolves to. The system saying nothing (an old
    desktop, a bare X session) keeps the dark chrome IngeTrazo always had."""
    if mode == LIGHT:
        return False
    if mode == DARK:
        return True
    return system_scheme != Qt.ColorScheme.Light


def dark_palette() -> QPalette:
    window = QColor(45, 45, 48)
    text = QColor(224, 224, 224)
    disabled = QColor(128, 128, 128)
    p = QPalette()
    p.setColor(QPalette.Window, window)
    p.setColor(QPalette.WindowText, text)
    p.setColor(QPalette.Base, QColor(37, 37, 40))
    p.setColor(QPalette.AlternateBase, window)
    p.setColor(QPalette.Text, text)
    p.setColor(QPalette.PlaceholderText, disabled)
    p.setColor(QPalette.Button, window)
    p.setColor(QPalette.ButtonText, text)
    p.setColor(QPalette.BrightText, QColor(255, 96, 96))
    p.setColor(QPalette.ToolTipBase, QColor(58, 58, 61))
    p.setColor(QPalette.ToolTipText, text)
    p.setColor(QPalette.Highlight, _HIGHLIGHT)
    p.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    p.setColor(QPalette.Link, QColor(74, 163, 224))
    # The shades Fusion derived here when the scheme was forced dark —
    # pinned so the dark look does not move with the platform theme.
    p.setColor(QPalette.Light, QColor(0x34, 0x34, 0x34))
    p.setColor(QPalette.Midlight, QColor(0x2F, 0x2F, 0x2F))
    p.setColor(QPalette.Mid, QColor(0x2F, 0x2F, 0x2F))
    p.setColor(QPalette.Dark, QColor(0x25, 0x25, 0x25))
    p.setColor(QPalette.Shadow, QColor(0x02, 0x02, 0x02))
    for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText,
                 QPalette.HighlightedText):
        p.setColor(QPalette.Disabled, role, disabled)
    return p


def light_palette() -> QPalette:
    # Fusion's own light shades, with IngeTrazo's accent.
    window = QColor(239, 239, 239)
    text = QColor(20, 22, 26)
    disabled = QColor(160, 160, 160)
    p = QPalette()
    p.setColor(QPalette.Window, window)
    p.setColor(QPalette.WindowText, text)
    p.setColor(QPalette.Base, QColor(255, 255, 255))
    p.setColor(QPalette.AlternateBase, QColor(247, 247, 247))
    p.setColor(QPalette.Text, text)
    p.setColor(QPalette.PlaceholderText, QColor(120, 124, 130))
    p.setColor(QPalette.Button, window)
    p.setColor(QPalette.ButtonText, text)
    p.setColor(QPalette.BrightText, QColor(200, 30, 30))
    p.setColor(QPalette.ToolTipBase, QColor(255, 255, 225))
    p.setColor(QPalette.ToolTipText, text)
    p.setColor(QPalette.Highlight, _HIGHLIGHT)
    p.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    p.setColor(QPalette.Link, QColor(26, 110, 190))
    p.setColor(QPalette.Light, QColor(255, 255, 255))
    p.setColor(QPalette.Midlight, QColor(0xCA, 0xCA, 0xCA))
    p.setColor(QPalette.Mid, QColor(0xB8, 0xB8, 0xB8))
    p.setColor(QPalette.Dark, QColor(0x9F, 0x9F, 0x9F))
    p.setColor(QPalette.Shadow, QColor(0x76, 0x76, 0x76))
    for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText,
                 QPalette.HighlightedText):
        p.setColor(QPalette.Disabled, role, disabled)
    return p


def tokens() -> dict[str, str]:
    """Colours a stylesheet template may name, for the palette in force:
    every token of the theme ({texto_2}, {acento}, {campo}…), and {muted}
    on the classic palettes too."""
    if _active:
        return dict(_active)
    app = QGuiApplication.instance()
    dark = (app is None
            or app.palette().color(QPalette.Window).lightness() < 128)
    # The classic palettes name the Measurements box's own original colours
    # (white box, yellow when typing), so a template written with theme
    # tokens looks exactly as before here — and never misses a name when
    # the user switches back to «clásico».
    return {"muted": "#8a94a0" if dark else "#5a6472",
            "texto": "#0F141B", "campo": "#FFFFFF", "borde": "#9aa3ad",
            "acento": "#E0A800", "acento_suave": "#FFF3C4", "r_control": "3"}


# ---- stylesheet templates that follow the theme ----------------------------

_styled: dict[int, tuple[object, str]] = {}


def style(widget, template: str) -> None:
    """``widget.setStyleSheet(template.format(**tokens()))``, and again on
    every theme change for as long as the widget lives."""
    widget.setStyleSheet(template.format(**tokens()))
    key = id(widget)
    if key not in _styled:
        widget.destroyed.connect(lambda *_a, k=key: _styled.pop(k, None))
    _styled[key] = (widget, template)


def _restyle() -> None:
    t = tokens()
    for widget, template in list(_styled.values()):
        try:
            widget.setStyleSheet(template.format(**t))
        except RuntimeError:            # C++ side already gone
            pass


def _repolish(app) -> None:
    """Qt resolves a stylesheet's ``palette(mid)`` — and the text colour of
    any widget that has a stylesheet — once, at polish time; a later
    ``setPalette`` does not reach them (the tray headers stayed light grey on
    the light theme). Re-setting the sheet re-polishes the widget and its
    children with the palette now in force."""
    from PySide6.QtWidgets import QWidget
    for top in app.topLevelWidgets():
        # Walk the live tree, not allWidgets(): that flat set can still list
        # a widget whose C++ half is gone (the test suite managed it with
        # dialogs whose parent was collected), and wrapping it segfaults.
        for w in [top, *top.findChildren(QWidget)]:
            sheet = w.styleSheet()
            if sheet:
                w.setStyleSheet(sheet)


def _redraw_icons(app) -> None:
    """The programmatic icons are painted in the palette's ink when built;
    anything tagged with an ``icon_key`` property gets repainted. (The main
    window keeps its own list — see MainWindow._refresh_toolbar_icons.)"""
    from PySide6.QtGui import QAction
    from PySide6.QtWidgets import QAbstractButton
    from views.icons import tool_icon
    for top in app.topLevelWidgets():
        for obj in (top.findChildren(QAction)
                    + top.findChildren(QAbstractButton)):
            key = obj.property("icon_key")
            if key:
                obj.setIcon(tool_icon(str(key)))
            ui = obj.property("ui_icon")         # the panels' action icons
            if ui:
                from views.icons import ui_icon
                obj.setIcon(ui_icon(str(ui), danger=bool(obj.property("ui_danger"))))


# ---- applying ---------------------------------------------------------------

class _Follower(QObject):
    """Re-applies the saved mode when the desktop scheme flips."""

    def on_scheme(self, _scheme) -> None:
        app = QGuiApplication.instance()
        if app is not None and saved_theme() == SYSTEM:
            apply_theme(app)


_follower: _Follower | None = None


def _system_scheme(app) -> Qt.ColorScheme:
    # With the override cleared (see apply_theme) styleHints reports the
    # desktop's own scheme.
    return app.styleHints().colorScheme()


def apply_theme(app, mode: str | None = None) -> bool:
    """Set the palette for ``mode`` (default: the saved one). Returns True
    when the dark palette was applied."""
    global _follower
    mode = saved_theme() if mode is None else mode
    hints = app.styleHints()
    # Clear any earlier override first so the desktop's answer is readable,
    # then pin the resolved scheme: it drives the platform pieces the
    # palette cannot reach (Wayland client-side title bar, native menus).
    hints.unsetColorScheme()
    dark = is_dark(mode, _system_scheme(app))
    if mode != SYSTEM:
        hints.setColorScheme(Qt.ColorScheme.Dark if dark
                             else Qt.ColorScheme.Light)
    # Once: with an app stylesheet the style in force is Qt's stylesheet
    # wrapper, whose name is not «fusion», and re-setting Fusion on every
    # theme change re-polished every widget for nothing (a quarter of the
    # switch time).
    if not app.property("ingetrazo_fusion"):
        if app.style().name().lower() != "fusion":
            app.setStyle("Fusion")
        app.setProperty("ingetrazo_fusion", True)
    global _active
    family = saved_family()
    if family == CLASSIC:
        _active = {}
        app.setPalette(dark_palette() if dark else light_palette())
        app.setStyleSheet("")
    else:
        _active = load_tokens(family, dark)
        app.setPalette(_palette_from_tokens(_active))
        _apply_font(app, _active)
        app.setStyleSheet(_stylesheet(_active))
    _restyle()
    _repolish(app)
    _redraw_icons(app)
    if _follower is None:
        _follower = _Follower(app)
        hints.colorSchemeChanged.connect(_follower.on_scheme)
    return dark
