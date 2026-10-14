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

Workspaces (Affinity's Personas): each is a whole working setup — which
panels the side holds, stacked in one column, and which toolbars show
(FACTORY below). Switching shows only that; whatever the user changes is
kept for that workspace, across sessions (ui/workspace/<key>). Right-click
a tab: Reset this workspace; «+» makes a workspace of one's own from the
current one, with a name (renamed or deleted from its tab). Documentar opens
the sheet composer, its own window. Phase 1 of the proposal: whole panels
and toolbars; single panels (Scenes on its own in Presentar) are phase 2.
"""

from __future__ import annotations

import json

from PySide6.QtCore import QEvent, QObject, QSettings, Qt
from PySide6.QtWidgets import (QDockWidget, QGridLayout, QHBoxLayout, QLabel,
                               QMenu, QTabBar, QToolBar, QWidget)

from core.i18n import tr

WORKSPACES = ("model", "document", "bim", "site", "present")

#: Each workspace's factory setup: the side panels (dock objectNames, top to
#: bottom in one column — a missing one, an extension's, is skipped) and the
#: toolbars it shows. The table agreed with Victor (12-10), plus Annotate in
#: Modeling (Tape, Dimension and Text live there).
FACTORY = {
    # "docks": the side, top to bottom; "split": how its height is shared;
    # "panels": how this workspace arranges the Properties tray's panels
    # (phase 2: Scenes alone in Presentation, Entity info under BIM…)
    "model": {"docks": ["tray_properties"],
              "panels": [["entity"], ["layers", "scenes", "components", "parts"],
                         ["materials"]],
              "toolbars": ["main", "draw", "modify", "annotate", "solids", "view"]},
    "bim": {"docks": ["tray_bim", "tray_properties"], "split": [3, 2],
            "panels": [["entity"], ["layers", "components"]],
            "toolbars": ["main", "draw", "modify", "sections"]},
    "site": {"docks": ["tray_georef", "dock_profile"], "split": [3, 2],
             "panels": [["entity"], ["layers"]],
             "toolbars": ["main", "draw", "view", "views"]},
    "present": {"docks": ["extension_render_blender", "tray_properties"],
                "split": [2, 3],
                "panels": [["scenes"], ["layers"]],
                "toolbars": ["walkthrough", "view", "views", "panels_toolbar"]},
}

#: The toolbars a workspace decides on; any other (an extension's) is left
#: as it is.
KNOWN_TOOLBARS = {"main", "draw", "modify", "annotate", "sections", "solids",
                  "walkthrough", "view", "views", "panels_toolbar"}
CUSTOM_KEY = "ui/workspaces/custom"         # [{"key": "c1", "name": "…"}]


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


def _customs() -> list:
    try:
        data = json.loads(str(QSettings().value(CUSTOM_KEY, "") or "[]"))
    except ValueError:
        return []
    return [c for c in data if isinstance(c, dict) and c.get("key") and c.get("name")]


def apply_factory(window, key: str) -> None:
    """The workspace ``key`` as it comes: only its panels at the side,
    stacked in one column in its order, and only its toolbars (an
    extension's toolbar is left alone)."""
    setup = FACTORY.get(key, FACTORY["model"])
    docks = {d.objectName(): d for d in window.findChildren(QDockWidget)}
    wanted = [docks[n] for n in setup["docks"] if n in docks]
    for d in docks.values():
        if d not in wanted:
            d.hide()
    prev = None
    for d in wanted:
        d.setFloating(False)
        if prev is None:
            window.addDockWidget(Qt.RightDockWidgetArea, d)
        else:
            window.splitDockWidget(prev, d, Qt.Vertical)
        d.show()
        prev = d
    split = setup.get("split")
    if split and len(wanted) > 1:
        weights = (split + [1] * len(wanted))[:len(wanted)]
        total = max(1, window.height())
        window.resizeDocks(wanted, [int(total * w / sum(weights)) for w in weights],
                           Qt.Vertical)
    for tb in window.findChildren(QToolBar):
        if tb.objectName() in KNOWN_TOOLBARS:
            tb.setVisible(tb.objectName() in setup["toolbars"])
    _one_row(window)


def _studio(window):
    return getattr(getattr(window, "tray", None), "studio", None)


def fit_new_dock(window, dock) -> None:
    """A panel an extension adds after start-up (Render) belongs to the
    workspace whose factory setup has it: in another one it starts hidden.
    One no workspace knows stays as Marco's code leaves it (shown)."""
    row = getattr(window, "_top_row", None)
    if row is None:
        return
    name = dock.objectName()
    if not any(name in f["docks"] for f in FACTORY.values()):
        return
    key = row._keys[row._current]
    setup = FACTORY.get(key)
    if setup is not None and name not in setup["docks"]:
        dock.hide()


def _one_row(window) -> None:
    """The workspace's top toolbars on one line when they fit: Marco's
    factory layout put View on a second line, and with the fewer toolbars
    a workspace shows that line held six icons and ~40 px of nothing
    (Victor, 13-10). Too wide for the screen: the lines are left as they
    are (Qt does not wrap toolbars by itself)."""
    tops = [tb for tb in window.findChildren(QToolBar)
            if tb.objectName() in KNOWN_TOOLBARS and not tb.isHidden()
            and window.toolBarArea(tb) == Qt.TopToolBarArea]
    if len(tops) < 2:
        return
    room = window.width()
    if room < 600:                               # not laid out yet
        screen = window.screen()
        room = screen.availableGeometry().width() if screen is not None else 1280
    if sum(tb.sizeHint().width() for tb in tops) + 24 > room:
        return
    for tb in tops:
        if window.toolBarBreak(tb):
            window.removeToolBarBreak(tb)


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
    update = getattr(window, "_update_title", None)
    if update is not None:                       # the document first, now
        update()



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
        # every tab in sight: the bold current one widened the bar and hid
        # «+» behind a scroll arrow
        self.tabs.setUsesScrollButtons(False)
        # Own source strings: «Model» is already «Modelo» (the sheet strip's
        # noun); a workspace is what you are doing.
        for label in (tr("Modeling"), tr("Documentation"), tr("BIM"),
                      tr("Site"), tr("Presentation")):
            self.tabs.addTab(label)
        # the user's own workspaces, then «+» to make one from the current
        self._keys = list(WORKSPACES)
        for entry in _customs():
            self.tabs.addTab(entry["name"])
            self._keys.append(entry["key"])
        self.tabs.addTab("+")
        self.tabs.setTabToolTip(self.tabs.count() - 1,
                                tr("A workspace of your own: made from the "
                                   "current one, with the name you give it."))
        self.tabs.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tabs.customContextMenuRequested.connect(self._tab_menu)
        self.tabs.setToolTip(tr("Workspaces: each shows its panel and keeps "
                                "its own arrangement of toolbars and panels."))
        c.addWidget(self.tabs)
        grid.addWidget(capsule, 0, 1, Qt.AlignCenter)
        # right end: the side panel's own switch (Figma, VS Code): the line
        # between the model and the panel keeps only a chevron that shows
        # when the mouse comes near (Victor, 13-10)
        right = QWidget()
        rh = QHBoxLayout(right)
        rh.setContentsMargins(0, 0, 0, 0)
        rh.addStretch(1)
        from PySide6.QtWidgets import QToolButton
        self.side = QToolButton(objectName="boton_lateral")
        self.side.setAutoRaise(True)
        self.side.setCursor(Qt.PointingHandCursor)
        self.side.clicked.connect(self._toggle_side)
        rh.addWidget(self.side)
        grid.addWidget(right, 0, 2)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(2, 1)
        self._current = 0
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
        # «name * — IngeTrazo» (views/main_window.py _compose_title), or the
        # classic «IngeTrazo — name *»
        if title.endswith(" — IngeTrazo"):
            text = title[: -len(" — IngeTrazo")]
        else:
            text = title.split(" — ", 1)[1] if " — " in title else title
        dirty = text.endswith(" *")
        self.name.setText(text[:-2] if dirty else text)
        self.state.setText(tr("not saved") if dirty else tr("saved"))

    # ---- the workspaces ---------------------------------------------------
    def _toggle_side(self) -> None:
        act = getattr(self._window, "_act_sidebar", None)
        if act is not None:
            act.setChecked(not act.isChecked())

    def show_side_state(self, on: bool) -> None:
        """The switch shows the panel open (column filled) or folded."""
        from PySide6.QtCore import QSize
        from views.icons import ui_icon
        key = "sidebar" if on else "sidebar-closed"
        self.side.setIcon(ui_icon(key))
        self.side.setProperty("ui_icon", key)          # re-tinted with the theme
        self.side.setIconSize(QSize(18, 18))
        tip = tr("Show or hide the sidebar")
        self.side.setToolTip(f"{tip} (Ctrl+F5)")

    def _studio_profile(self, key: str) -> None:
        studio = _studio(self._window)
        if studio is None:
            return
        base = key if key in FACTORY else "model"
        made = QSettings().value(f"ui/workspace/{key}/panels")
        groups = json.loads(made) if made else FACTORY[base]["panels"]
        studio.set_profile(key, groups)

    def start(self) -> None:
        """At startup, once the window's saved arrangement is restored: back
        on the workspace the last session ended in; on a first run,
        Modeling as it comes."""
        st = QSettings()
        key = str(st.value("ui/workspace/current", "") or "")
        if key in self._keys:
            self._select(self._keys.index(key))
            self._studio_profile(key)
            # Marco's start-up rule (every tray opens unless the Window menu
            # closed it) opened them all just before: the workspace decides
            saved = st.value(f"ui/workspace/{key}")
            if saved is None or not self._window.restoreState(saved):
                apply_factory(self._window, key if key in FACTORY else "model")
        else:
            self._select(0)
            self._studio_profile("model")
            apply_factory(self._window, "model")
            st.setValue("ui/workspace/current", "model")
        self._keep_docked()
        act = getattr(self._window, "_act_sidebar", None)
        if act is not None:
            act.toggled.connect(self.show_side_state)
            self.show_side_state(act.isChecked())

    def _keep_docked(self) -> None:
        """Marco's rule (29-09): no tray floats; one a workspace saved
        floating goes back to the side."""
        keep = getattr(self._window, "_keep_docked", None)
        if keep is not None:
            for d in self._window._sidebar_docks():
                keep(d)

    def save_current(self, state=None) -> None:
        """The workspace in use keeps what the user made of it (on every
        switch, and when the window closes — then with the state the
        window saves, which is not the clean screen's all-hidden one)."""
        QSettings().setValue(f"ui/workspace/{self._keys[self._current]}",
                             state if state is not None else self._window.saveState())

    def _select(self, i: int) -> None:
        self.tabs.blockSignals(True)
        self.tabs.setCurrentIndex(i)
        self.tabs.blockSignals(False)
        self._current = i

    def _switch(self, i: int) -> None:
        win = self._window
        if i == self.tabs.count() - 1:            # «+»
            self._select(self._current)
            self._new_workspace()
            return
        key = self._keys[i]
        if key == "document":
            # The composer is its own window: open it, and the model window
            # stays in the workspace it was in.
            self._select(self._current)
            win._on_open_composer()
            return
        self.save_current()
        self._current = i
        self._studio_profile(key)
        st = QSettings()
        saved = st.value(f"ui/workspace/{key}")
        if saved is None or not win.restoreState(saved):
            apply_factory(win, key)
        self._keep_docked()
        st.setValue("ui/workspace/current", key)
        # immersive: the workspace's toolbars come back when it ends, not now
        if getattr(win, "_tool_layout", "both") == "immersive":
            shown = [tb.objectName() for tb in win.findChildren(QToolBar)
                     if tb.isVisibleTo(win)]
            st.setValue("ui/immersive_shown", shown)
            for tb in win.findChildren(QToolBar):
                tb.hide()

    def reset(self, i: int | None = None) -> None:
        """Back to the factory setup (a workspace of one's own: to the
        arrangement it was made with)."""
        i = self._current if i is None else i
        key = self._keys[i]
        st = QSettings()
        studio = _studio(self._window)
        if key in FACTORY:
            st.remove(f"ui/workspace/{key}")
            if studio is not None:
                st.remove(studio.profile_key(key))
        if i != self._current:
            self.tabs.setCurrentIndex(i)
            return
        if studio is not None:
            made = st.value(f"ui/workspace/{key}/panels")
            groups = (FACTORY[key]["panels"] if key in FACTORY
                      else json.loads(made) if made else FACTORY["model"]["panels"])
            studio.reset_profile(key, groups)
        saved = None if key in FACTORY else st.value(f"ui/workspace/{key}/made")
        if saved is None or not self._window.restoreState(saved):
            apply_factory(self._window, key if key in FACTORY else "model")

    def _new_workspace(self) -> None:
        from PySide6.QtWidgets import QInputDialog
        name, ok = QInputDialog.getText(
            self._window, tr("New workspace"),
            tr("Name of the workspace (it starts as the current one):"))
        name = (name or "").strip()
        if ok and name:
            self.add_workspace(name)

    def add_workspace(self, name: str) -> str:
        customs = _customs()
        n = 1 + max([int(c["key"][1:]) for c in customs if c["key"][1:].isdigit()] or [0])
        key = f"c{n}"
        customs.append({"key": key, "name": name})
        st = QSettings()
        st.setValue(CUSTOM_KEY, json.dumps(customs))
        state = self._window.saveState()
        st.setValue(f"ui/workspace/{key}", state)
        st.setValue(f"ui/workspace/{key}/made", state)
        studio = _studio(self._window)
        if studio is not None:
            st.setValue(f"ui/workspace/{key}/panels",
                        json.dumps([g.keys for g in studio.groups + studio.floating]))
        at = self.tabs.count() - 1                # before «+»
        self.save_current()
        if studio is not None:
            studio.copy_profile(key)
        self.tabs.blockSignals(True)
        self.tabs.insertTab(at, name)
        self.tabs.blockSignals(False)
        self._keys.insert(at, key)
        self._select(at)
        st.setValue("ui/workspace/current", key)
        return key

    def _tab_menu(self, pos) -> None:
        i = self.tabs.tabAt(pos)
        if i < 0 or i == self.tabs.count() - 1 or self._keys[i] == "document":
            return
        menu = QMenu(self)
        key = self._keys[i]
        menu.addAction(tr("Reset this workspace"), lambda: self.reset(i))
        if key not in FACTORY:
            menu.addAction(tr("Rename…"), lambda: self._rename(i))
            menu.addAction(tr("Delete this workspace"), lambda: self.delete(i))
        menu.exec(self.tabs.mapToGlobal(pos))

    def _rename(self, i: int) -> None:
        from PySide6.QtWidgets import QInputDialog
        name, ok = QInputDialog.getText(self._window, tr("Rename workspace"),
                                        tr("Name:"), text=self.tabs.tabText(i))
        name = (name or "").strip()
        if ok and name:
            customs = _customs()
            for c in customs:
                if c["key"] == self._keys[i]:
                    c["name"] = name
            QSettings().setValue(CUSTOM_KEY, json.dumps(customs))
            self.tabs.setTabText(i, name)

    def delete(self, i: int) -> None:
        key = self._keys[i]
        if key in FACTORY:
            return
        if i == self._current:
            self.tabs.setCurrentIndex(0)           # leave it first
        QSettings().setValue(CUSTOM_KEY, json.dumps(
            [c for c in _customs() if c["key"] != key]))
        st = QSettings()
        st.remove(f"ui/workspace/{key}")
        st.remove(f"ui/workspace/{key}/made")
        st.remove(f"ui/workspace/{key}/panels")
        studio = _studio(self._window)
        if studio is not None:
            st.remove(studio.profile_key(key))
        self.tabs.blockSignals(True)
        self.tabs.removeTab(i)
        self.tabs.blockSignals(False)
        self._keys.pop(i)
        if self._current > i:
            self._current -= 1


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
