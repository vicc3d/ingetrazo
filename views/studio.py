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
- ⧉ takes the group out as a window of its own (the system's, to move and
  size) and the same button docks it back — so does closing the window: a
  panel is never lost. A button, not a drag back: on Wayland the system
  moves a floating window, not Qt, and dropping it home was unreliable
  (the bench, 9-10);
- ⋯ moves the panel shown to another group or to a group of its own, and
  sets the factory arrangement back;
- the arrangement (groups, order, folded) is remembered.

The panels are the tray's own objects (tray.layers, tray.materials…):
only where they are shown changes, so everything that talks to them works
as before. Off with ui/studio_tray = 0: the stacked sections, as ever.
"""

from __future__ import annotations

import json

from PySide6 import QtCore
from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QMenu, QScrollArea,
                               QSizeGrip, QStackedWidget, QTabBar, QToolButton,
                               QVBoxLayout, QWidget)

from core.i18n import tr

KEY = "ui/studio_tray/layout"
HEAD_HEIGHT = 34


def _settings():
    """Looked up at each use, not bound at import: a test that swaps
    QtCore.QSettings for its own file must not leave this module reading
    that file for the rest of the run."""
    return QtCore.QSettings()


def enabled() -> bool:
    return str(_settings().value("ui/studio_tray", "1")) != "0"


class Studio(QWidget):
    """The groups, top to bottom. ``panels`` is [(key, title, widget)];
    ``factory`` the groups as lists of keys, ``natural`` the keys whose
    group takes only the height it needs (Entity info)."""

    def __init__(self, panels, factory, natural=(), key: str = KEY) -> None:
        super().__init__()
        self._key = key                 # each tray remembers its own
        self.setObjectName("estudio")
        self._titles = {k: t for k, t, _w in panels}
        self._pages = {}
        self._feet = {}                 # key → the panel's pinned actions row
        for k, _t, w in panels:
            foot = getattr(w, "actions", None)
            if isinstance(foot, QWidget):
                foot.setParent(None)              # out of the scrolled panel
                self._feet[k] = foot
            self._pages[k] = _page(w)
        self._factory = [list(g) for g in factory]
        self._natural = set(natural)
        self._col = QVBoxLayout(self)
        # 0 on top: the first group's line meets the tool options bar's
        # beside it (Victor, 13-10: «un pequeño escalón»); 4 at the bottom:
        # the last group ends where the command line does
        self._col.setContentsMargins(4, 0, 6, 4)
        self._col.setSpacing(6)
        self.groups: list = []          # docked, top to bottom
        self.floating: list = []        # out as windows
        self._build(self._saved() or self._factory, self._saved_folded())
        # out again once the tray is in its window (it is not yet, here)
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, self, self._float_saved)

    # ---- arrangement ----------------------------------------------------------
    def _saved(self):
        try:
            data = json.loads(str(_settings().value(self._key, "") or "{}"))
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
            data = json.loads(str(_settings().value(self._key, "") or "{}"))
            return set(data.get("folded", [])) if isinstance(data, dict) else set()
        except ValueError:
            return set()

    def _save(self) -> None:
        import base64
        _settings().setValue(self._key, json.dumps({
            "groups": [g.keys for g in self.groups + self.floating],
            "folded": [g.keys[0] for g in self.groups if g.folded and g.keys],
            "floating": {g.keys[0]: base64.b64encode(bytes(g.saveGeometry())).decode()
                         for g in self.floating if g.keys}}))

    def _float_saved(self) -> None:
        import base64
        from PySide6.QtCore import QByteArray
        try:
            data = json.loads(str(_settings().value(self._key, "") or "{}"))
            out = data.get("floating", {}) if isinstance(data, dict) else {}
        except ValueError:
            return
        if not isinstance(out, dict):
            return
        for g in list(self.groups):
            if g.keys and g.keys[0] in out:
                try:
                    geo = QByteArray(base64.b64decode(out[g.keys[0]]))
                except (ValueError, TypeError):
                    geo = None
                g.set_floating(True, geo, save=False)

    def _dock_all(self) -> dict:
        """Every floating group back in (before a rebuild); what was out,
        by first key → geometry, to send it out again after."""
        out = {g.keys[0]: g.saveGeometry() for g in self.floating if g.keys}
        for g in list(self.floating):
            g.set_floating(False, save=False)
        return out

    def _build(self, layout, folded=()) -> None:
        for g in self.groups:
            for k in g.keys:
                self._pages[k].widget().removeEventFilter(g)
                g.stack.removeWidget(self._pages[k])
                self._pages[k].setParent(self)
                if k in self._feet:
                    g.feet.removeWidget(self._feet[k])
                    self._feet[k].setParent(self)
            self._col.removeWidget(g)
            g.hide()                 # gone now, not at the next event turn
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
        placed = {k for g in self.groups for k in g.keys}
        for k, page in self._pages.items():      # a workspace without them
            if k not in placed:
                page.setParent(self)
                page.hide()
                if k in self._feet:
                    self._feet[k].setParent(self)
                    self._feet[k].hide()
        # takes the room when every group is folded: the rows gather on top
        self._filler = QWidget()
        self._col.addWidget(self._filler)
        for g in self.groups:
            if g.keys and g.keys[0] in folded:
                g.fold(True, save=False)
        self._stretch()

    def _take_out(self, g) -> None:
        i = self.groups.index(g)
        self.groups.pop(i)
        self.floating.append(g)
        g._home = i
        self._col.removeWidget(g)
        self._stretch()

    def _bring_in(self, g) -> None:
        self.floating.remove(g)
        i = min(getattr(g, "_home", len(self.groups)), len(self.groups))
        self.groups.insert(i, g)
        self._col.insertWidget(i, g)
        self._stretch()

    def _stretch(self) -> None:
        """Each open group grows, but never past what it holds (_Group.cap):
        the room left goes to the ones with more to show — a «Nothing
        selected» or three layers no longer take a third of the tray
        while Materials scrolls (Victor, 12-10)."""
        if not hasattr(self, "_filler"):
            return
        open_ = [g for g in self.groups if not g.folded]
        for i, g in enumerate(self.groups):
            g.cap()
            # groups ≫ filler: the filler only takes what no group can
            # (at 100 : 1 it leaked ~9 px under the last one)
            self._col.setStretch(i, 0 if g.folded else 10000)
        # what no group can take gathers at the bottom, not between them —
        # and only then is the filler there: present with nothing to take,
        # its spacing left a gap under the last group
        self._col.setStretch(len(self.groups), 1)
        m = self._col.contentsMargins()
        room = self.height() - m.top() - m.bottom() - self._col.spacing() * max(0, len(self.groups) - 1)
        wants = sum(g.maximumHeight() for g in self.groups)
        self._filler.setVisible(bool(self.groups) and wants < room)

    def resizeEvent(self, ev) -> None:
        super().resizeEvent(ev)
        for g in self.groups:               # the feet, at the width they have
            g._show_foot()
        self._stretch()

    def move(self, key: str, target) -> None:
        """``key`` into the group ``target`` (a _Group), or a new one (None)."""
        was_out = self._dock_all()
        layout = [[k for k in g.keys if k != key] for g in self.groups]
        at = next(i for i, g in enumerate(self.groups) if key in g.keys)
        if target is None:
            layout.insert(at + 1, [key])
        else:
            layout[self.groups.index(target)].append(key)
        folded = {g.keys[0] for g in self.groups if g.folded and g.keys and g.keys[0] != key}
        self._build([g for g in layout if g], folded)
        for g in list(self.groups):              # out again, where they were
            if g.keys and g.keys[0] in was_out and key not in g.keys:
                g.set_floating(True, was_out[g.keys[0]], save=False)
        self.show_panel(key)
        self._save()

    # ---- workspaces (views/top_bar.py): one arrangement each ----------------
    def profile_key(self, profile: str) -> str:
        return KEY if profile == "model" else f"ui/studio_tray/{profile}"

    def set_profile(self, profile: str, factory) -> None:
        """Show the arrangement of the workspace ``profile``: the one the
        user left there, or ``factory`` (groups of panel keys). The one
        shown so far is kept for its own workspace first."""
        self._dock_all()
        self._save()
        self._key = self.profile_key(profile)
        self._factory = [[k for k in g if k in self._pages] for g in factory]
        self._factory = [g for g in self._factory if g]
        self._build(self._saved() or self._factory, self._saved_folded())
        self._float_saved()

    def reset_profile(self, profile: str, groups) -> None:
        """``profile`` back to ``groups``, discarding what it was made into
        (not saved first, as a switch would)."""
        self._dock_all()
        self._key = self.profile_key(profile)
        self._factory = [[k for k in g if k in self._pages] for g in groups]
        self._factory = [g for g in self._factory if g]
        _settings().remove(self._key)
        self._build(self._factory)
        self._save()

    def copy_profile(self, profile: str) -> None:
        """The arrangement shown now becomes ``profile``'s (a workspace of
        one's own starts as the current one)."""
        self._save()
        data = _settings().value(self._key, "")
        _settings().setValue(self.profile_key(profile), data)
        self._key = self.profile_key(profile)

    def reset(self) -> None:
        self._dock_all()
        _settings().remove(self._key)
        self._build(self._factory)

    def show_panel(self, key: str) -> None:
        """Bring ``key`` to the front of its group, unfolded (raised, when
        the group is out as a window)."""
        for g in self.groups + self.floating:
            if key in g.keys:
                g.fold(False)
                g.tabs.setCurrentIndex(g.keys.index(key))
                if g.is_floating:
                    g.raise_()

    def group_of(self, key: str):
        return next((g for g in self.groups + self.floating if key in g.keys), None)


class _Group(QFrame):
    def __init__(self, studio: Studio, keys) -> None:
        super().__init__(studio)
        self.setObjectName("grupo_paneles")
        self.studio, self.keys, self.folded = studio, list(keys), False
        self.is_floating = False
        col = QVBoxLayout(self)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(0)
        self.head = QWidget(objectName="cabecera_grupo")
        self.head.setAttribute(Qt.WA_StyledBackground, True)
        # out as a window it has no system title bar: the head moves it
        # and this grip, bottom right, sizes it
        self.head.installEventFilter(self)
        self._grip = QSizeGrip(self)
        self._grip.hide()
        # the tool options bar's height (35 = 1 line + 34): both rows end on
        # the same pixel, the side and the model read as one band
        self.head.setFixedHeight(HEAD_HEIGHT)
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
        self.tabs.installEventFilter(self)      # its empty part moves a window too
        self.b_fold = _button("▾", tr("Fold / unfold (double click on the row)"))
        self.b_fold.clicked.connect(lambda: self.fold(not self.folded))
        self.b_float = _button("⧉", tr("Out as a window / dock back"))
        self.b_float.setCheckable(True)
        self.b_float.toggled.connect(lambda on: self.set_floating(on))
        self.b_menu = _button("⋯", tr("Panel and group options"))
        self.b_menu.setPopupMode(QToolButton.InstantPopup)
        self.menu = QMenu(self.b_menu)
        self.menu.aboutToShow.connect(self._fill_menu)
        self.b_menu.setMenu(self.menu)
        h.addWidget(self.b_fold)
        h.addWidget(self.b_float)
        h.addWidget(self.b_menu)
        self.head.mouseDoubleClickEvent = lambda _e: self.fold(not self.folded)
        self.tabs.tabBarDoubleClicked.connect(lambda _i: self.fold(not self.folded))
        col.addWidget(self.head)
        self.stack = QStackedWidget()
        col.addWidget(self.stack, 1)
        # the panel's actions, pinned at the foot: always in sight
        self.feet = QStackedWidget(objectName="pie_grupo")
        self.feet.setAttribute(Qt.WA_StyledBackground, True)
        col.addWidget(self.feet)
        self._blank = QWidget()
        self.feet.addWidget(self._blank)
        for k in self.keys:
            self.tabs.addTab(studio._titles[k])
            self.stack.addWidget(studio._pages[k])
            studio._pages[k].widget().installEventFilter(self)
            if k in studio._feet:
                # the stack shows only the current one: an explicit show()
                # here left every panel's row painted on top of each other
                self.feet.addWidget(studio._feet[k])
        self.tabs.currentChanged.connect(self._shown)
        self._show_foot()
        self.tabs.tabMoved.connect(self._moved)

    def _shown(self, i: int) -> None:
        if 0 <= i < len(self.keys):
            self.stack.setCurrentWidget(self.studio._pages[self.keys[i]])
            self._show_foot()
            self.cap()                       # another tab, another height

    def _show_foot(self) -> None:
        key = self.current()
        foot = self.studio._feet.get(key)
        self.feet.setCurrentWidget(foot if foot is not None else self._blank)
        self.feet.setVisible(foot is not None and not self.folded)
        if foot is not None:
            # the height the row takes at the width it has (a wrapping row
            # asked on its own says one button per line)
            lay = foot.layout()
            w = max(120, self.width() - 2)
            h = (lay.heightForWidth(w) if lay is not None and lay.hasHeightForWidth()
                 else foot.sizeHint().height())
            self.feet.setFixedHeight(h + 8)
        if hasattr(self, "_blank"):
            self.cap()                       # the group's most, with its foot

    def _moved(self, a: int, b: int) -> None:
        self.keys.insert(b, self.keys.pop(a))
        self.studio._save()

    def cap(self) -> None:
        """The most this group can use: its row and its panel in full."""
        if self.is_floating:                  # a window: the user sizes it
            self.setMaximumHeight(16777215)
            self.setMinimumHeight(0)
            return
        if self.folded:
            self.setMaximumHeight(self.head.sizeHint().height() + 2)
            self.setMinimumHeight(0)
            return
        page = self.stack.currentWidget()
        inner = page.widget() if page is not None else None
        need = 0
        if inner is not None:
            # a row of buttons that wraps (FlowLayout) asks, on its own, for
            # the height it would take at its narrowest — one button per
            # line: Layers kept ~45 px empty under its buttons. Asked for
            # the width it has, it says what it really takes.
            width = page.viewport().width() if page.viewport().width() > 50 else self.width()
            need = (inner.heightForWidth(width) if inner.hasHeightForWidth() else -1)
            if need < 0:
                need = inner.sizeHint().height()
        foot = self.feet.height() if self.feet.isVisibleTo(self) else 0
        most = self.head.sizeHint().height() + need + foot + 4
        self.setMaximumHeight(most)
        # a short panel that only says something (Entity info) keeps all of
        # it: a group with many tabs asks for its tallest one and the
        # layout took the room from the smallest
        natural = set(self.keys) <= self.studio._natural
        self.setMinimumHeight(most if natural else 0)

    def _start_move(self) -> bool:
        handle = self.windowHandle()
        return handle is not None and handle.startSystemMove()

    def eventFilter(self, obj, ev) -> bool:
        # out as a window: dragging the head's empty part moves it (the
        # system does it, so it works on Wayland too)
        # (the tab bar stretches to the buttons: its part with no tab counts)
        if (self.is_floating and ev.type() == QEvent.MouseButtonPress
                and ev.button() == Qt.LeftButton
                and (obj is self.head
                     or (obj is self.tabs
                         and self.tabs.tabAt(ev.position().toPoint()) < 0))):
            if self._start_move():
                return True
        # a panel that grows or shrinks (a selection fills Entity info)
        if ev.type() == QEvent.LayoutRequest:
            self.cap()
        return False

    def set_floating(self, on: bool, geometry=None, save: bool = True) -> None:
        """Out as a window of its own, or back in its place."""
        if on == self.is_floating:
            return
        st = self.studio
        if on:
            if self.folded:
                self.fold(False, save=False)
            st._take_out(self)
            self.is_floating = True
            # above IngeTrazo, without the system's title bar: the head
            # already names it and ⧉ brings it back (Victor, 15-10)
            self.setParent(st.window(), Qt.Tool | Qt.FramelessWindowHint)
            self._grip.show()
            self.setWindowTitle(" · ".join(st._titles[k] for k in self.keys))
            self.cap()
            if geometry is None or not self.restoreGeometry(geometry):
                w = max(280, st.width())
                self.resize(w, max(240, min(520, self.sizeHint().height())))
                at = st.mapToGlobal(st.rect().topLeft())
                self.move(at.x() - w - 16, at.y() + 40)
            self.show()
        else:
            self.is_floating = False
            self.hide()
            self._grip.hide()
            self.setParent(st)
            st._bring_in(self)
            self.show()
        self.b_fold.setEnabled(not on)
        self.b_float.blockSignals(True)
        self.b_float.setChecked(on)
        self.b_float.blockSignals(False)
        if save:
            st._save()

    def closeEvent(self, ev) -> None:
        # the window's ✕ docks the group back: a panel is never lost — but
        # IngeTrazo closing is not the user docking it: it stays out
        main = self.parentWidget()
        if self.is_floating and main is not None and main.isVisible():
            ev.ignore()
            self.set_floating(False)
            return
        super().closeEvent(ev)

    def moveEvent(self, ev) -> None:
        super().moveEvent(ev)
        if self.is_floating and self.isVisible():
            self.studio._save()

    def resizeEvent(self, ev) -> None:
        # one handler: a second definition used to replace the first, so the
        # pinned foot never re-measured itself at a new width
        super().resizeEvent(ev)
        if ev.size().width() != ev.oldSize().width():
            self._show_foot()
        g = self._grip
        g.move(self.width() - g.sizeHint().width(), self.height() - g.sizeHint().height())
        g.raise_()
        if self.is_floating and self.isVisible():
            self.studio._save()

    def fold(self, on: bool, save: bool = True) -> None:
        if on == self.folded or (on and self.is_floating):
            return
        self.folded = on
        self.stack.setVisible(not on)
        self._show_foot()
        _glyph(self.b_fold, "▸" if on else "▾")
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
        if not self.is_floating:
            self.menu.addAction(tr("Fold this group") if not self.folded
                                else tr("Unfold this group"),
                                lambda: self.fold(not self.folded))
        self.menu.addAction(tr("Dock this group back") if self.is_floating
                            else tr("Out as a window"),
                            lambda: self.set_floating(not self.is_floating))
        self.menu.addAction(tr("Reset the panels"), self.studio.reset)


_GLYPH_ICONS = {"▾": "chevron_down", "▸": "chevron_right", "⋯": "more", "⧉": "pop_window"}


def _button(text: str, tip: str) -> QToolButton:
    b = QToolButton(objectName="boton_grupo")
    b.setToolTip(tip)
    b.setAutoRaise(True)
    _glyph(b, text)
    return b


def _glyph(b: QToolButton, text: str) -> None:
    """The group row's buttons as the interface icons (resources/icons/ui),
    re-tinted with the theme; the character when there is no icon."""
    from PySide6.QtCore import QSize
    from views.icons import ui_icon
    key = _GLYPH_ICONS.get(text)
    icon = ui_icon(key) if key else None
    if icon is not None and not icon.isNull():
        b.setText("")
        b.setIcon(icon)
        b.setIconSize(QSize(16, 16))
        b.setProperty("ui_icon", key)
    else:
        b.setText(text)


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


class DockHead(QWidget):
    """The studio groups' header row for a panel that is a dock of its own
    (an extension's: Render, the AI tab): its title as the one tab, the
    same height and lines, so every panel at the side starts alike. Set as
    the dock's title-bar widget; the dock's content is left as it is."""

    def __init__(self, dock) -> None:
        super().__init__(dock)
        self.setObjectName("cabecera_dock")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setFixedHeight(HEAD_HEIGHT + 1)            # + the top line
        h = QHBoxLayout(self)
        h.setContentsMargins(5, 1, 2, 0)
        h.setSpacing(0)
        self.tabs = QTabBar(objectName="pestanas_grupo")
        self.tabs.setDrawBase(False)
        self.tabs.setExpanding(False)
        self.tabs.addTab(dock.windowTitle())
        dock.windowTitleChanged.connect(lambda t: self.tabs.setTabText(0, t))
        h.addWidget(self.tabs)
        h.addStretch(1)
