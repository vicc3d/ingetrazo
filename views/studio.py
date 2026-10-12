"""The tray as a studio: groups of tabbed panels instead of one long scroll.

The interface proposal of the community contest (#299), the right panel
(Victor, 12-10: «el panel derecho… te había quedado muy bueno», the bench's
panels in the Affinity style). The Properties tray stacked six sections in
one scroll — the reader hunted for Materials under Scenes. Here the same
panels sit in groups, each with ONE row on top:

    tabs · fold · ⋯

- a tab shows its panel; tabs can be dragged into another order;
- fold (or a double click on the row) leaves only the row and gives the
  room to the other groups;
- ⋯ moves the panel shown to another group or to a group of its own, and
  sets the factory arrangement back;
- the arrangement (groups, order, folded) is remembered.

The panels are the tray's own objects (tray.layers, tray.materials…):
only where they are shown changes, so everything that talks to them works
as before. Off with ui/studio_tray = 0: the stacked sections, as ever.
"""

from __future__ import annotations

import json

from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QMenu, QScrollArea,
                               QStackedWidget, QTabBar, QToolButton,
                               QVBoxLayout, QWidget)

from core.i18n import tr

KEY = "ui/studio_tray/layout"


def enabled() -> bool:
    return str(QSettings().value("ui/studio_tray", "1")) != "0"


class Studio(QWidget):
    """The groups, top to bottom. ``panels`` is [(key, title, widget)];
    ``factory`` the groups as lists of keys, ``natural`` the keys whose
    group takes only the height it needs (Entity info)."""

    def __init__(self, panels, factory, natural=()) -> None:
        super().__init__()
        self.setObjectName("estudio")
        self._titles = {k: t for k, t, _w in panels}
        self._pages = {}
        for k, _t, w in panels:
            self._pages[k] = _page(w)
        self._factory = [list(g) for g in factory]
        self._natural = set(natural)
        self._col = QVBoxLayout(self)
        self._col.setContentsMargins(4, 6, 6, 6)
        self._col.setSpacing(6)
        self.groups: list = []
        self._build(self._saved() or self._factory, self._saved_folded())

    # ---- arrangement ----------------------------------------------------------
    def _saved(self):
        try:
            data = json.loads(str(QSettings().value(KEY, "") or "{}"))
        except ValueError:
            return None
        groups = data.get("groups") if isinstance(data, dict) else None
        if not isinstance(groups, list):
            return None
        known, seen, out = set(self._pages), set(), []
        for g in groups:
            keys = [k for k in g if k in known and k not in seen] if isinstance(g, list) else []
            seen.update(keys)
            if keys:
                out.append(keys)
        missing = [k for g in self._factory for k in g if k not in seen]
        if missing:                       # a panel the saved layout never knew
            out.append(missing)
        return out or None

    def _saved_folded(self) -> set:
        try:
            data = json.loads(str(QSettings().value(KEY, "") or "{}"))
            return set(data.get("folded", [])) if isinstance(data, dict) else set()
        except ValueError:
            return set()

    def _save(self) -> None:
        QSettings().setValue(KEY, json.dumps({
            "groups": [g.keys for g in self.groups],
            "folded": [g.keys[0] for g in self.groups if g.folded and g.keys]}))

    def _build(self, layout, folded=()) -> None:
        for g in self.groups:
            for k in g.keys:
                g.stack.removeWidget(self._pages[k])
                self._pages[k].setParent(self)
            self._col.removeWidget(g)
            g.deleteLater()
        old = getattr(self, "_filler", None)
        if old is not None:
            self._col.removeWidget(old)
            old.deleteLater()
        self.groups = []
        for keys in layout:
            g = _Group(self, keys)
            self.groups.append(g)
            self._col.addWidget(g)
        # takes the room when every group is folded: the rows gather on top
        self._filler = QWidget()
        self._col.addWidget(self._filler)
        for g in self.groups:
            if g.keys and g.keys[0] in folded:
                g.fold(True, save=False)
        self._stretch()

    def _stretch(self) -> None:
        if not hasattr(self, "_filler"):
            return
        open_ = [g for g in self.groups if not g.folded]
        for i, g in enumerate(self.groups):
            grows = not g.folded and not (set(g.keys) <= self._natural)
            self._col.setStretch(i, 1 if grows else 0)
        if open_ and all(set(g.keys) <= self._natural for g in open_):
            self._col.setStretch(self.groups.index(open_[-1]), 1)
        self._col.setStretch(len(self.groups), 0 if open_ else 1)

    def move(self, key: str, target) -> None:
        """``key`` into the group ``target`` (a _Group), or a new one (None)."""
        layout = [[k for k in g.keys if k != key] for g in self.groups]
        at = next(i for i, g in enumerate(self.groups) if key in g.keys)
        if target is None:
            layout.insert(at + 1, [key])
        else:
            layout[self.groups.index(target)].append(key)
        folded = {g.keys[0] for g in self.groups if g.folded and g.keys and g.keys[0] != key}
        self._build([g for g in layout if g], folded)
        self.show_panel(key)
        self._save()

    def reset(self) -> None:
        QSettings().remove(KEY)
        self._build(self._factory)

    def show_panel(self, key: str) -> None:
        """Bring ``key`` to the front of its group, unfolded."""
        for g in self.groups:
            if key in g.keys:
                g.fold(False)
                g.tabs.setCurrentIndex(g.keys.index(key))

    def group_of(self, key: str):
        return next((g for g in self.groups if key in g.keys), None)


class _Group(QFrame):
    def __init__(self, studio: Studio, keys) -> None:
        super().__init__(studio)
        self.setObjectName("grupo_paneles")
        self.studio, self.keys, self.folded = studio, list(keys), False
        col = QVBoxLayout(self)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(0)
        self.head = QWidget(objectName="cabecera_grupo")
        self.head.setAttribute(Qt.WA_StyledBackground, True)
        h = QHBoxLayout(self.head)
        h.setContentsMargins(4, 0, 2, 0)
        h.setSpacing(0)
        self.tabs = QTabBar(objectName="pestanas_grupo")
        self.tabs.setDrawBase(False)
        self.tabs.setExpanding(False)
        self.tabs.setMovable(True)
        self.tabs.setElideMode(Qt.ElideRight)
        self.tabs.setUsesScrollButtons(True)
        h.addWidget(self.tabs, 1)
        self.b_fold = _button("▾", tr("Fold / unfold (double click on the row)"))
        self.b_fold.clicked.connect(lambda: self.fold(not self.folded))
        self.b_menu = _button("⋯", tr("Panel and group options"))
        self.b_menu.setPopupMode(QToolButton.InstantPopup)
        self.menu = QMenu(self.b_menu)
        self.menu.aboutToShow.connect(self._fill_menu)
        self.b_menu.setMenu(self.menu)
        h.addWidget(self.b_fold)
        h.addWidget(self.b_menu)
        self.head.mouseDoubleClickEvent = lambda _e: self.fold(not self.folded)
        self.tabs.tabBarDoubleClicked.connect(lambda _i: self.fold(not self.folded))
        col.addWidget(self.head)
        self.stack = QStackedWidget()
        col.addWidget(self.stack, 1)
        for k in self.keys:
            self.tabs.addTab(studio._titles[k])
            self.stack.addWidget(studio._pages[k])
        self.tabs.currentChanged.connect(self._shown)
        self.tabs.tabMoved.connect(self._moved)

    def _shown(self, i: int) -> None:
        if 0 <= i < len(self.keys):
            self.stack.setCurrentWidget(self.studio._pages[self.keys[i]])

    def _moved(self, a: int, b: int) -> None:
        self.keys.insert(b, self.keys.pop(a))
        self.studio._save()

    def fold(self, on: bool, save: bool = True) -> None:
        if on == self.folded:
            return
        self.folded = on
        self.stack.setVisible(not on)
        # folded: the row and nothing more, whatever the layout would give
        self.setMaximumHeight(self.head.sizeHint().height() + 2 if on else 16777215)
        self.b_fold.setText("▸" if on else "▾")
        self.studio._stretch()
        if save:
            self.studio._save()

    def current(self):
        i = self.tabs.currentIndex()
        return self.keys[i] if 0 <= i < len(self.keys) else None

    def _fill_menu(self) -> None:
        """One ⋯: the panel shown, then the group."""
        self.menu.clear()
        key = self.current()
        if key is not None:
            name = self.studio._titles[key]
            if len(self.keys) > 1:
                self.menu.addAction(tr("Move «{name}» to a group of its own", name=name),
                                    lambda: self.studio.move(key, None))
            for g in self.studio.groups:
                if g is not self:
                    others = " · ".join(self.studio._titles[k] for k in g.keys)
                    self.menu.addAction(tr("Move «{name}» next to «{others}»",
                                           name=name, others=others),
                                        lambda g=g: self.studio.move(key, g))
            self.menu.addSeparator()
        self.menu.addAction(tr("Fold this group") if not self.folded else tr("Unfold this group"),
                            lambda: self.fold(not self.folded))
        self.menu.addAction(tr("Reset the panels"), self.studio.reset)


def _button(text: str, tip: str) -> QToolButton:
    b = QToolButton(objectName="boton_grupo")
    b.setText(text)
    b.setToolTip(tip)
    b.setAutoRaise(True)
    return b


def _page(widget: QWidget) -> QScrollArea:
    """A panel in its own scroll: a long one scrolls inside its group."""
    from views.tray import _let_narrow
    scroll = QScrollArea()
    scroll.setObjectName("pagina_panel")
    scroll.setFrameShape(QFrame.NoFrame)
    scroll.setWidgetResizable(True)
    _let_narrow(widget)
    scroll.setWidget(widget)
    return scroll
