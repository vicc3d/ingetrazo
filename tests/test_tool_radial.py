"""The tool radial (views/radial.py): hold V over the model, point,
release — the tool pointed at becomes the active one."""
from __future__ import annotations

import os

import pytest
from PySide6.QtCore import QEvent, QPoint, QPointF, QSettings, Qt
from PySide6.QtGui import QKeyEvent, QMouseEvent
from PySide6.QtWidgets import QApplication

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture
def window(tmp_path, monkeypatch):
    QSettings.setDefaultFormat(QSettings.IniFormat)
    QSettings.setPath(QSettings.IniFormat, QSettings.UserScope, str(tmp_path))
    app = QApplication.instance() or QApplication([])
    from views.main_window import MainWindow
    win = MainWindow()
    win.resize(1200, 800)
    win.show()
    app.processEvents()
    yield win
    win.close()


def _key(vp, kind, key=Qt.Key_V):
    ev = QKeyEvent(kind, key, Qt.NoModifier)
    (vp.keyPressEvent if kind == QEvent.KeyPress else vp.keyReleaseEvent)(ev)


def _move(radial, pos):
    radial.mouseMoveEvent(QMouseEvent(QEvent.MouseMove, QPointF(pos), QPointF(pos),
                                      Qt.NoButton, Qt.NoButton, Qt.NoModifier))


def _active(win):
    return next(k for k, a in win._tool_actions.items() if a.isChecked())


def test_holding_v_and_pointing_east_picks_rectangle(window, monkeypatch):
    vp, radial = window.viewport, window._tool_radial
    monkeypatch.setattr("views.radial._TAP_S", -1.0)     # always a hold
    _key(vp, QEvent.KeyPress)
    assert radial.is_open
    c = radial._centre
    _move(radial, c + QPoint(140, 0))                      # E = Rectangle
    _key(vp, QEvent.KeyRelease)
    assert not radial.is_open
    assert _active(window) == "rectangle"


def test_releasing_on_the_centre_changes_nothing(window, monkeypatch):
    vp, radial = window.viewport, window._tool_radial
    monkeypatch.setattr("views.radial._TAP_S", -1.0)
    before = _active(window)
    _key(vp, QEvent.KeyPress)
    _move(radial, radial._centre + QPoint(3, 2))
    _key(vp, QEvent.KeyRelease)
    assert not radial.is_open and _active(window) == before


def test_a_tap_keeps_it_open_until_a_click(window):
    vp, radial = window.viewport, window._tool_radial
    _key(vp, QEvent.KeyPress)
    _key(vp, QEvent.KeyRelease)                             # quick, no move: a tap
    assert radial.is_open
    p = radial._centre + QPoint(-100, 100)                 # SW = Move
    radial.mousePressEvent(QMouseEvent(QEvent.MouseButtonPress, QPointF(p), QPointF(p),
                                       Qt.LeftButton, Qt.LeftButton, Qt.NoModifier))
    assert not radial.is_open and _active(window) == "move"


def test_esc_closes_it(window):
    vp, radial = window.viewport, window._tool_radial
    _key(vp, QEvent.KeyPress)
    _key(vp, QEvent.KeyRelease)
    _key(vp, QEvent.KeyPress, Qt.Key_Escape)
    assert not radial.is_open


def test_every_sector_is_a_real_action_or_the_search(window):
    for key in window._tool_radial.sectors:
        assert key == "search" or key in window._tool_actions, key
