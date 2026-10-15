"""The Properties tray as a studio (views/studio.py): the same panels in
groups of tabs, folded and moved by the user, remembered."""
from __future__ import annotations

import os

import pytest
from PySide6.QtCore import QEvent, QSettings
from PySide6.QtWidgets import QApplication

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
_app = QApplication.instance() or QApplication([])


@pytest.fixture
def window(tmp_path):
    QSettings.setDefaultFormat(QSettings.IniFormat)
    QSettings.setPath(QSettings.IniFormat, QSettings.UserScope, str(tmp_path))
    QSettings().clear()
    QSettings().setValue("ui/compact_top_bar", "1")
    from views.main_window import MainWindow
    win = MainWindow()
    win.resize(1300, 850)
    win.show()
    _app.processEvents()
    yield win
    win._saved_version = win.viewport.scene.version
    win.close()
    win.deleteLater()
    QApplication.sendPostedEvents(None, QEvent.DeferredDelete)


def _layout(win):
    return [g.keys for g in win.tray.studio.groups]


def test_factory_groups(window):
    assert _layout(window) == [["entity"], ["layers", "scenes", "components", "parts"],
                               ["materials"]]


def test_the_panels_are_the_trays_own(window):
    st, tray = window.tray.studio, window.tray
    assert st._pages["layers"].widget() is tray.layers
    assert st._pages["materials"].widget() is tray.materials


def test_folding_gives_the_room_away(window):
    st = window.tray.studio
    g = st.group_of("layers")
    g.fold(True)
    _app.processEvents()
    assert not g.stack.isVisible()
    assert g.height() <= g.head.sizeHint().height() + 4


def test_moving_a_panel_and_back_to_factory(window):
    st = window.tray.studio
    st.show_panel("scenes")
    st.move("scenes", None)                         # a group of its own
    assert ["scenes"] in _layout(window)
    st.move("scenes", st.group_of("materials"))
    assert st.group_of("materials").keys == ["materials", "scenes"]
    st.reset()
    assert _layout(window) == [["entity"], ["layers", "scenes", "components", "parts"],
                               ["materials"]]


def test_the_arrangement_is_remembered(window):
    from views.studio import Studio
    st = window.tray.studio
    st.move("parts", None)
    st.group_of("materials").fold(True)
    tray = window.tray
    again = Studio([(k, k, w.widget()) for k, w in st._pages.items()],
                   factory=st._factory, natural=("entity",))
    assert [g.keys for g in again.groups] == _layout(window)
    assert again.group_of("materials").folded
    again.deleteLater()


def test_off_brings_the_stacked_sections_back(window, monkeypatch):
    from views import tray as tray_mod
    QSettings().setValue("ui/studio_tray", "0")
    t = tray_mod.Tray(window)
    assert not hasattr(t, "studio")
    t.deleteLater()


def test_a_group_goes_out_as_a_window_and_back(window):
    st = window.tray.studio
    g = st.group_of("materials")
    g.b_float.setChecked(True)
    _app.processEvents()
    assert g.is_floating and g.isWindow() and g.isVisible()
    assert g not in st.groups and g in st.floating
    assert st.group_of("materials") is g
    g.b_float.setChecked(False)
    _app.processEvents()
    assert not g.is_floating and not g.isWindow()
    assert st.groups[-1] is g                              # back in its place


def test_closing_the_window_docks_the_group(window):
    st = window.tray.studio
    g = st.group_of("layers")
    g.set_floating(True)
    _app.processEvents()
    g.close()
    _app.processEvents()
    assert not g.is_floating and g in st.groups
    assert st.groups.index(g) == 1


def test_a_floating_group_is_remembered(window):
    from views.studio import Studio
    st = window.tray.studio
    st.group_of("materials").set_floating(True)
    _app.processEvents()
    again = Studio([(k, k, QLabelLike()) for k in st._pages], factory=st._factory)
    import json
    data = json.loads(QSettings().value("ui/studio_tray/layout"))
    assert "materials" in data["floating"]
    st.group_of("materials").set_floating(False)
    again.deleteLater()


def test_moving_a_panel_keeps_other_groups_out(window):
    st = window.tray.studio
    st.group_of("materials").set_floating(True)
    _app.processEvents()
    st.move("parts", None)
    assert st.group_of("materials").is_floating
    st.reset()
    assert not st.floating


def QLabelLike():
    from PySide6.QtWidgets import QLabel
    return QLabel("x")


def test_only_the_shown_panel_has_its_actions_in_sight(window):
    """Each tab's pinned row in the group's foot, one at a time: Layers'
    Assign and Scenes' Update sat painted on top of each other (Victor,
    14-10)."""
    st = window.tray.studio
    g = st.group_of("layers")
    for key in g.keys:
        st.show_panel(key)
        _app.processEvents()
        seen = [k for k in g.keys if k in st._feet and st._feet[k].isVisible()]
        assert seen == ([key] if key in st._feet else [])
    st._build(st._factory)                          # a rebuilt studio too
    _app.processEvents()
    g = st.group_of("layers")
    assert sum(st._feet[k].isVisible() for k in g.keys if k in st._feet) <= 1


def test_a_floating_group_moves_from_its_head(window, monkeypatch):
    """Out as a window it has no system title bar (Victor, 15-10): a press on
    the head's empty part, the tab bar's included, starts the system move;
    a press on a tab stays a tab's."""
    from PySide6.QtCore import QPointF, Qt, QEvent
    from PySide6.QtGui import QMouseEvent
    st = window.tray.studio
    g = st.group_of("materials")
    g.set_floating(True, save=False)
    _app.processEvents()
    assert g.windowFlags() & Qt.FramelessWindowHint
    moves = []
    monkeypatch.setattr(g, "_start_move", lambda: moves.append(1) or True)

    def press(widget, x, y):
        ev = QMouseEvent(QEvent.MouseButtonPress, QPointF(x, y), QPointF(x, y),
                         Qt.LeftButton, Qt.LeftButton, Qt.NoModifier)
        return g.eventFilter(widget, ev)

    tab = g.tabs.tabRect(0)
    assert not press(g.tabs, tab.center().x(), tab.center().y())   # a tab
    assert press(g.tabs, g.tabs.width() - 4, tab.center().y())      # empty part
    assert moves == [1]
    g.set_floating(False, save=False)
