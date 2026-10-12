"""The compact top bar: ☰ · the document · the workspaces.

The interface proposal of the community contest (#299), «bar C»: the first
row holds three things with clear jobs — where you are (the document and
whether it is saved), what you are doing (the workspace, a segmented
capsule in the middle, GNOME's view-switcher pattern) and everything else
(☰). Ten menu titles competing with the workspaces read like another
program's top bar.

The menu bar is NOT replaced or hidden: the eight menus become submenus of
one «☰» menu inside it, so every shortcut on their actions keeps working
(Qt reaches them as it reaches any submenu's), and the clean screen keeps
hiding and showing it by name. The document and the capsule are the menu
bar's corner widget. On macOS the menu bar is the system's and this row is
not shown. Off with ui/compact_top_bar = 0 (the classic menu bar).

Workspaces, for now: each one shows its panel (Modelar the properties, BIM
its tray, Sitio the georeference tray, Presentar the Render panel when
present), Documentar opens the sheet composer, and each remembers its own
arrangement of toolbars and panels. What each workspace holds is the
proposal's next phase.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QSettings, Qt
from PySide6.QtWidgets import (QDockWidget, QGridLayout, QHBoxLayout, QLabel,
                               QMenu, QTabBar, QWidget)

from core.i18n import tr

WORKSPACES = ("model", "document", "bim", "site", "present", "custom")


def top_menus(window) -> list:
    """The window's menus as the user knows them (File, Edit…), whether they
    sit in the menu bar or inside ☰ — for code that walks the menus
    (command search paths, extensions)."""
    from PySide6.QtWidgets import QMenuBar
    bar = window.menuWidget()
    if not isinstance(bar, QMenuBar):
        return []
    out = []
    for act in bar.actions():
        menu = act.menu()
        if menu is None:
            continue
        if menu.objectName() == "menu_compacto":
            out.extend(a.menu() for a in menu.actions() if a.menu() is not None)
        else:
            out.append(menu)
    return out


def enabled() -> bool:
    return str(QSettings().value("ui/compact_top_bar", "1")) != "0"


def install(window) -> None:
    import sys
    if sys.platform == "darwin" or not enabled():
        return
    mb = window.menuBar()
    tops = [a for a in mb.actions() if a.menu() is not None]
    burger = QMenu("☰", mb)
    burger.setObjectName("menu_compacto")
    burger.menuAction().setToolTip(tr("Menu (File, Edit, Camera…)"))
    for act in tops:
        burger.addMenu(act.menu())
        mb.removeAction(act)
    mb.addMenu(burger)
    mb.setObjectName("barra_menu_compacta")      # its ☰ item is styled taller
    mb.style().unpolish(mb)                      # the sheet matched the old name
    mb.style().polish(mb)
    window._burger_menu = burger
    bar = _TopRow(window)
    mb.setCornerWidget(bar, Qt.TopRightCorner)
    window._top_row = bar
    mb.installEventFilter(_Stretch(bar, mb))


class _TopRow(QWidget):
    """Document (left) · workspace capsule (centre) · balance (right)."""

    def __init__(self, window) -> None:
        super().__init__(window.menuBar())
        self._window = window
        self.setObjectName("barra_superior")
        grid = QGridLayout(self)
        grid.setContentsMargins(8, 7, 8, 7)     # a taller row (Victor, 12-10)
        grid.setHorizontalSpacing(0)
        doc = QWidget()
        h = QHBoxLayout(doc)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(8)
        self.name = QLabel(objectName="documento")
        self.state = QLabel(objectName="documento_estado")
        h.addWidget(self.name)
        h.addWidget(self.state)
        h.addStretch(1)
        grid.addWidget(doc, 0, 0)
        capsule = QWidget(objectName="selector_espacios")
        capsule.setAttribute(Qt.WA_StyledBackground, True)
        c = QHBoxLayout(capsule)
        c.setContentsMargins(2, 2, 2, 2)
        self.tabs = QTabBar(objectName="espacios_seg")
        self.tabs.setDrawBase(False)
        self.tabs.setExpanding(False)
        # Own source strings: «Model» is already «Modelo» (the sheet strip's
        # noun); a workspace is what you are doing.
        for label in (tr("Modeling"), tr("Documentation"), tr("BIM"),
                      tr("Site"), tr("Presentation")):
            self.tabs.addTab(label)
        # «+»: the user's own workspace (Personalizado): starts from the
        # factory arrangement and keeps whatever the user makes of it.
        self.tabs.addTab("+")
        self.tabs.setTabToolTip(len(WORKSPACES) - 1,
                                tr("Custom workspace: arrange toolbars and "
                                   "panels your way; it is remembered."))
        self.tabs.setToolTip(tr("Workspaces: each shows its panel and keeps "
                                "its own arrangement of toolbars and panels."))
        c.addWidget(self.tabs)
        grid.addWidget(capsule, 0, 1, Qt.AlignCenter)
        grid.addWidget(QWidget(), 0, 2)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(2, 1)
        self._current = 0
        self._layouts: dict = {}
        self._want = 0              # the width _Stretch hands it
        self.tabs.currentChanged.connect(self._switch)
        window.windowTitleChanged.connect(self._title)
        self._title(window.windowTitle())

    def sizeHint(self):
        # QMenuBar lays its corner widget out by the size it ASKS for (a
        # fixed width alone left it at its natural 447 px, pushed off the
        # right edge): ask for the whole row right of ☰.
        hint = super().sizeHint()
        if self._want:
            hint.setWidth(self._want)
        return hint

    # ---- the document -----------------------------------------------------
    def _title(self, title: str) -> None:
        text = title.split(" — ", 1)[1] if " — " in title else title
        dirty = text.endswith(" *")
        self.name.setText(text[:-2] if dirty else text)
        self.state.setText(tr("not saved") if dirty else tr("saved"))

    # ---- the workspaces ---------------------------------------------------
    def _switch(self, i: int) -> None:
        win = self._window
        key = WORKSPACES[i]
        if key == "document":
            # The composer is its own window: open it, and the model window
            # stays in the workspace it was in.
            self.tabs.blockSignals(True)
            self.tabs.setCurrentIndex(self._current)
            self.tabs.blockSignals(False)
            win._on_open_composer()
            return
        self._layouts[self._current] = win.saveState()
        self._current = i
        saved = self._layouts.get(i)
        if saved is not None:
            win.restoreState(saved)
        panel = {"model": getattr(win, "tray", None),
                 "bim": getattr(win, "bim_tray", None),
                 "site": getattr(win, "georef_tray", None),
                 "present": self._render_dock()}.get(key)
        if panel is not None:
            panel.show()
            panel.raise_()

    def _render_dock(self):
        for dock in self._window.findChildren(QDockWidget):
            if dock.windowTitle().lower() in ("render", tr("Render").lower()):
                return dock
        return None


class _Stretch(QObject):
    """A corner widget gets its size hint; this one takes the whole row
    right of ☰, so the capsule sits in the middle of the window.

    The room for ☰ comes from its title alone: measured from its laid-out
    geometry it fed back on itself (a theme change → new font → the row
    re-seated → ☰ in or out of the overflow «»» → a new width…) and froze
    the program in an endless loop. Re-seating cannot re-enter either."""

    def __init__(self, row: _TopRow, menubar) -> None:
        super().__init__(menubar)
        self._row = row
        self._busy = False

    def eventFilter(self, obj, ev) -> bool:
        if self._busy or ev.type() not in (QEvent.Resize, QEvent.Show):
            return False
        mb = obj
        fm = mb.fontMetrics()
        used = sum(fm.horizontalAdvance(a.text()) + 40 for a in mb.actions())
        want = max(200, mb.width() - used - 12)
        if want != self._row._want:
            self._busy = True
            try:
                self._row._want = want
                self._row.updateGeometry()
                # re-seat it: QMenuBar re-reads the corner's size hint here
                mb.setCornerWidget(self._row, Qt.TopRightCorner)
            finally:
                self._busy = False
        return False
