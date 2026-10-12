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
