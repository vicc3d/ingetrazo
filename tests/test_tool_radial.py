"""The tool radial (views/radial.py): hold V over the model, point,
release — the tool pointed at becomes the active one."""
from __future__ import annotations

import os

import pytest
from PySide6.QtCore import QEvent, QPoint, QPointF, QSettings, Qt
from PySide6.QtGui import QKeyEvent, QMouseEvent
from PySide6.QtWidgets import QApplication

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

# One application for the whole module, as the other test modules do: made
# inside the fixture it was a local, collected after the first test, and
# every later test (and test file) ran without one.
_app = QApplication.instance() or QApplication([])


@pytest.fixture
def window(tmp_path, monkeypatch):
    QSettings.setDefaultFormat(QSettings.IniFormat)
    QSettings.setPath(QSettings.IniFormat, QSettings.UserScope, str(tmp_path))
    # a first run: no workspace a window of an earlier test left saved
    import views.top_bar as tb
    for st in (QSettings(), tb.QSettings()):
        st.remove("ui/workspace")
        st.remove("ui/workspaces")
        st.remove("ui/window_state")
        # the compact top bar on: a classic-mode test before (Marco's
        # toolbar and tray tests) must not leave this one without it
        st.setValue("ui/compact_top_bar", "1")
    app = _app
    from views.main_window import MainWindow
    win = MainWindow()
    win.resize(1200, 800)
    win.show()
    app.processEvents()
    yield win
    win._saved_version = win.viewport.scene.version    # no «save changes?» on close
    win.close()
    # Destroyed, not just closed: a window left alive is re-polished by every
    # later theme change (an app stylesheet now), and test_theme crawled.
    win.deleteLater()
    QApplication.sendPostedEvents(None, QEvent.DeferredDelete)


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


# ---- the context radial: hold the right button -------------------------------

from PySide6.QtGui import QVector3D  # noqa: E402


def _face(scene):
    v = lambda x, y: QVector3D(float(x), float(y), 0.0)   # noqa: E731
    return scene.mesh.add_face([v(0, 0), v(2, 0), v(2, 2), v(0, 2)])


def _labels(items):
    return [i.label if i is not None else None for i in items]


def test_a_face_gets_its_actions_by_direction(window):
    face = _face(window.viewport.scene)
    window.viewport.scene.select([face])
    items = window.context_radial_items()
    assert len(items) == 8
    names = _labels(items)
    assert names[4] == "Delete" and names[7] == "Hide"          # S and NW, always
    assert names[0] == window._tool_actions["pushpull"].text().replace("&", "")   # N
    assert "Reverse Faces" in names and "Make Group" in names


def test_nothing_selected_offers_paste_undo_redo(window):
    window.viewport.scene.select([])
    names = _labels(window.context_radial_items())
    assert "Paste" in names and "Undo" in names and "Redo" in names


def test_reverse_from_the_radial_turns_the_face(window):
    scene = window.viewport.scene
    face = _face(scene)
    scene.select([face])
    before = face.normal()
    items = window.context_radial_items()
    next(i for i in items if i is not None and i.label == "Reverse Faces").run()
    assert QVector3D.dotProduct(face.normal(), before) < -0.99


def _right(vp, kind, pos=QPoint(400, 300)):
    from PySide6.QtCore import QEvent as E
    btn = Qt.RightButton
    ev = QMouseEvent(kind, QPointF(pos), QPointF(vp.mapToGlobal(pos)), btn,
                     btn if kind == E.MouseButtonPress else Qt.NoButton, Qt.NoModifier)
    (vp.mousePressEvent if kind == E.MouseButtonPress else vp.mouseReleaseEvent)(ev)


def test_a_short_right_click_still_opens_the_usual_menu(window, monkeypatch):
    opened = []
    monkeypatch.setattr(window, "show_viewport_context_menu",
                        lambda *a, **k: opened.append(a))
    vp = window.viewport
    _right(vp, QEvent.MouseButtonPress)
    _right(vp, QEvent.MouseButtonRelease)            # before the hold time
    assert opened and not window._context_radial.is_open


def test_holding_the_right_button_opens_the_radial_instead(window, monkeypatch):
    opened = []
    monkeypatch.setattr(window, "show_viewport_context_menu",
                        lambda *a, **k: opened.append(a))
    vp = window.viewport
    _right(vp, QEvent.MouseButtonPress)
    vp._ctx_hold()                                    # the hold time has passed
    assert window._context_radial.is_open and not opened
    window._context_radial.close_menu()


# ---- Window ▸ Ctrl+1 / 2 / 3: how the tools are reached ------------------------

from PySide6.QtWidgets import QToolBar  # noqa: E402


def _shown(win):
    # the tool options bar is contextual, not a toolbar: it stays (own test)
    return {tb.objectName() for tb in win.findChildren(QToolBar)
            if tb.isVisibleTo(win) and tb.objectName() != "tool_options"}


def test_immersive_hides_the_toolbars_and_brings_the_same_back(window):
    before = _shown(window)
    assert before, "the factory layout shows toolbars"
    window._set_tool_layout("immersive", announce=False)
    assert not _shown(window)
    assert window.menuBar().isVisibleTo(window)          # not the clean screen
    assert window._tool_radial.active
    window._set_tool_layout("both", announce=False)
    assert _shown(window) == before


def test_toolbars_only_switches_the_radials_off(window):
    vp = window.viewport
    window._set_tool_layout("toolbar", announce=False)
    _key(vp, QEvent.KeyPress)
    assert not window._tool_radial.is_open
    assert not vp._ctx_press(QMouseEvent(QEvent.MouseButtonPress, QPointF(10, 10), QPointF(10, 10),
                                         Qt.RightButton, Qt.RightButton, Qt.NoModifier))
    window._set_tool_layout("both", announce=False)
    _key(vp, QEvent.KeyPress)
    assert window._tool_radial.is_open
    window._tool_radial.close_menu()


def test_the_three_shortcuts_are_on_the_window(window):
    keys = {m: a.shortcut().toString() for m, a in window._tool_layout_actions.items()}
    assert keys == {"both": "Ctrl+1", "toolbar": "Ctrl+2", "immersive": "Ctrl+3"}


# ---- the Measurements box next to the cursor (views/cursor_box.py) ------------

def _over(vp, pos):
    QApplication.sendEvent(vp, QMouseEvent(QEvent.MouseMove, QPointF(pos), QPointF(vp.mapToGlobal(pos)),
                                           Qt.NoButton, Qt.NoButton, Qt.NoModifier))


def test_the_reading_rides_next_to_the_cursor(window):
    window._tool_actions["rectangle"].trigger()
    box, vp = window._cursor_box, window.viewport
    _over(vp, QPoint(300, 200))
    window._on_measurement("3,00 m; 2,40 m")
    assert box.isVisible() and box._value.text() == "3,00 m; 2,40 m"
    assert box.geometry().topLeft() == QPoint(300, 200) + QPoint(18, 16)
    assert not window._vcb_value.isVisibleTo(window)      # one reading, where the eye is


def test_typing_highlights_it(window):
    window._tool_actions["rectangle"].trigger()
    _over(window.viewport, QPoint(300, 200))
    window._vcb_buffer = "4,00;3,00"
    window._refresh_vcb()
    assert window._cursor_box._typing and window._cursor_box._value.text() == "4,00;3,00"
    window._vcb_buffer = ""


def test_it_goes_to_the_other_side_near_the_edge(window):
    window._tool_actions["rectangle"].trigger()
    vp = window.viewport
    window._on_measurement("3,00 m")
    edge = QPoint(vp.width() - 5, vp.height() - 5)
    _over(vp, edge)
    g = window._cursor_box.geometry()
    assert g.right() < edge.x() and g.bottom() < edge.y()


def test_switched_off_the_status_bar_box_comes_back(window):
    window._tool_actions["rectangle"].trigger()
    _over(window.viewport, QPoint(300, 200))
    window._on_measurement("3,00 m")
    window._set_measure_near_cursor(False)
    assert not window._cursor_box.isVisible()
    assert window._vcb_value.isVisibleTo(window)
    window._set_measure_near_cursor(True)


def test_select_measures_nothing_so_no_box(window):
    window._tool_actions["select"].trigger()
    _over(window.viewport, QPoint(300, 200))
    window._on_measurement("")
    assert not window._cursor_box.isVisible()


# ---- the compact top bar (views/top_bar.py): ☰ · document · workspaces -------

def test_every_menu_lives_under_the_burger(window):
    mb = window.menuBar()
    tops = [a for a in mb.actions() if a.menu() is not None]
    assert len(tops) == 1 and tops[0].menu() is window._burger_menu
    titles = [a.text().replace("&", "") for a in window._burger_menu.actions() if a.menu()]
    for name in ("File", "Edit", "Camera", "Draw", "Tools", "Window", "Help"):
        assert name in titles


def test_menu_shortcuts_still_fire(window):
    """The worry with moving menus: their actions' shortcuts. Ctrl+1/2/3
    (Window menu) must still switch the tool layout from the keyboard."""
    from PySide6.QtTest import QTest
    window.activateWindow()
    QApplication.processEvents()
    act = window._tool_layout_actions["toolbar"]
    fired = []
    act.triggered.connect(lambda *_: fired.append(True))
    QTest.keyClick(window, Qt.Key_2, Qt.ControlModifier)
    QApplication.processEvents()
    assert fired, "a menu shortcut stopped working"
    window._set_tool_layout("both", announce=False)


def test_the_document_says_whether_it_is_saved(window):
    row = window._top_row
    window.setWindowTitle("casa.igz * — IngeTrazo")
    assert row.name.text() == "casa.igz" and row.state.text() == "not saved"
    window.setWindowTitle("casa.igz — IngeTrazo")
    assert row.state.text() == "saved"


def _ws(window, key):
    row = window._top_row
    row.tabs.setCurrentIndex(row._keys.index(key))
    QApplication.processEvents()


def _side(window):
    from PySide6.QtWidgets import QDockWidget
    return {d.objectName() for d in window.findChildren(QDockWidget) if d.isVisible()}


def _bars(window):
    from views.top_bar import KNOWN_TOOLBARS
    return {tb.objectName() for tb in window.findChildren(QToolBar)
            if tb.isVisible() and tb.objectName() in KNOWN_TOOLBARS}


def test_workspaces_show_their_panel(window):
    _ws(window, "bim")
    assert window.bim_tray.isVisible()
    _ws(window, "model")
    assert window.tray.isVisible() and not window.bim_tray.isVisible()


def test_each_workspace_shows_only_its_own(window):
    from views.top_bar import FACTORY
    for key in ("bim", "site", "model"):
        _ws(window, key)
        window._top_row.reset()                              # its factory setup
        want = {d for d in FACTORY[key]["docks"]
                if window.findChild(__import__('PySide6.QtWidgets', fromlist=['QDockWidget']).QDockWidget, d) is not None}
        assert _side(window) == want, key
        assert _bars(window) == set(FACTORY[key]["toolbars"]), key


def _panels(window):
    return [g.keys for g in window.tray.studio.groups]


def test_each_workspace_places_its_own_panels(window):
    from views.top_bar import FACTORY
    for key in ("present", "bim", "model"):
        _ws(window, key)
        assert _panels(window) == FACTORY[key]["panels"], key
    _ws(window, "present")
    assert ["scenes"] in _panels(window)                     # Scenes on its own


def test_panel_arrangement_is_kept_per_workspace(window):
    _ws(window, "bim")
    st = window.tray.studio
    st.move("layers", None)                                  # the user's own
    mine = _panels(window)
    _ws(window, "model")
    assert _panels(window) != mine
    _ws(window, "bim")
    assert _panels(window) == mine
    window._top_row.reset()
    from views.top_bar import FACTORY
    assert _panels(window) == FACTORY["bim"]["panels"]


def test_a_workspace_keeps_what_the_user_changes(window):
    _ws(window, "site")
    window.toolbars["solids"].show()                         # the user's own
    _ws(window, "model")
    _ws(window, "site")
    assert window.toolbars["solids"].isVisible()
    window._top_row.reset()
    assert not window.toolbars["solids"].isVisible()


def test_a_workspace_of_ones_own(window):
    row = window._top_row
    key = row.add_workspace("Mi espacio")                   # from Modeling
    window.toolbars["walkthrough"].show()                   # changed in it
    assert row.tabs.tabText(row._keys.index(key)) == "Mi espacio"
    assert row.tabs.tabText(row.tabs.count() - 1) == "+"
    _ws(window, "model")
    assert not window.toolbars["walkthrough"].isVisible()
    _ws(window, key)
    assert window.toolbars["walkthrough"].isVisible()
    row.delete(row._keys.index(key))
    assert key not in row._keys and row._keys[row._current] == "model"


def test_document_opens_the_composer_and_stays_on_model(window, monkeypatch):
    opened = []
    monkeypatch.setattr(window, "_on_open_composer", lambda: opened.append(True))
    tabs = window._top_row.tabs
    tabs.setCurrentIndex(1)
    assert opened and tabs.currentIndex() == 0


def test_clean_screen_hides_and_brings_back_the_top_row(window):
    window._toggle_clean_screen(True)
    assert not window.menuBar().isVisible()
    window._toggle_clean_screen(False)
    assert window.menuBar().isVisible() and window._top_row.isVisible()


# ---- the tool options bar (views/tool_options.py) ---------------------------

def _options_bar(win):
    return win._tool_options


def test_options_bar_sits_above_the_drawing(window):
    bar = _options_bar(window)
    assert bar.parent() is window.viewport.parent()
    assert bar.isVisible() and bar.y() < window.viewport.y()


def test_options_bar_keeps_its_height_across_tools(window):
    bar = _options_bar(window)
    heights = set()
    for key in ("select", "rectangle", "line"):
        window._activate_tool(key)
        QApplication.processEvents()
        heights.add(bar.height())
    assert len(heights) == 1


def test_rectangle_shows_its_options_and_two_fields(window):
    window._set_measure_place("status")          # fields only then
    window._activate_tool("rectangle")
    QApplication.processEvents()
    bar = _options_bar(window)
    assert [b.text() for b in bar._checks] == ["From the centre", "Always square"]
    assert len(bar._fields) == 2


def test_square_option_locks_the_rectangle(window):
    window._activate_tool("rectangle")
    bar = _options_bar(window)
    tool = window.viewport.active_tool
    assert not tool._square_locked()
    bar._checks[1].setChecked(True)
    assert tool.square_option and tool._square_locked()


def test_from_centre_box_follows_the_tool(window):
    window._activate_tool("rectangle")
    bar = _options_bar(window)
    tool = window.viewport.active_tool
    bar._checks[0].setChecked(True)
    assert tool._from_center
    tool._set_from_center(window.viewport, False)        # Ctrl flips it back
    window._refresh_vcb()
    assert not bar._checks[0].isChecked()


def test_other_tools_show_no_options(window):
    window._set_measure_place("status")
    window._activate_tool("line")
    QApplication.processEvents()
    bar = _options_bar(window)
    assert bar._checks == []
    assert len(bar._fields) == 1


def test_options_bar_stays_in_immersive_mode(window):
    window._set_tool_layout("immersive", announce=False)
    QApplication.processEvents()
    assert _options_bar(window).isVisible()
    window._set_tool_layout("both", announce=False)


# ---- the command line (views/command_line.py) ---------------------------------

def test_command_line_is_hidden_until_chosen(window):
    assert not window._command_line.isVisible()
    window._set_measure_place("command")
    QApplication.processEvents()
    assert window._command_line.isVisible()
    assert not window._cursor_box.enabled
    assert not window._vcb_value.isVisible()
    window._set_measure_place("cursor")
    assert not window._command_line.isVisible()


def test_command_line_prompt_follows_the_tool(window):
    window._set_measure_place("command")
    window._activate_tool("rectangle")
    line = window._command_line
    assert "Dimensions" in line.prompt.text()
    assert "Command:" in line.history.text()


def test_command_line_mirrors_typing_over_the_model(window):
    window._set_measure_place("command")
    window._activate_tool("line")
    window._vcb_buffer = "2,5"
    window._refresh_vcb()
    assert window._command_line.field.text() == "2,5"


def test_command_line_runs_a_command_by_its_key(window):
    window._set_measure_place("command")
    window._activate_tool("select")
    line = window._command_line
    line.field.setText("R")
    line._enter()
    assert _active(window) == "rectangle"


def test_command_line_sends_numbers_to_the_tool(window, monkeypatch):
    window._set_measure_place("command")
    window._activate_tool("rectangle")
    got = []
    monkeypatch.setattr(window.viewport, "_handle_value_key",
                        lambda ev: got.append(window.viewport._value_buffer) or True)
    line = window._command_line
    line.field.setText("4;3")
    line._enter()
    assert got == ["4;3"]


def test_command_line_says_when_it_does_not_know(window):
    window._set_measure_place("command")
    line = window._command_line
    line.field.setText("zzqqxx")
    line._enter()
    assert "zzqqxx" in line.history.text()


def test_command_line_stays_in_immersive_mode(window):
    window._set_measure_place("command")
    window._set_tool_layout("immersive", announce=False)
    QApplication.processEvents()
    assert window._command_line.isVisible()
    window._set_tool_layout("both", announce=False)
    assert window._command_line.isVisible()


def test_old_near_cursor_setting_still_counts(window):
    window._set_measure_near_cursor(False)
    assert window._measure_place == "status"
    window._set_measure_near_cursor(True)
    assert window._measure_place == "cursor"


def test_command_line_sits_under_the_drawing_only(window):
    window._set_measure_place("command")
    QApplication.processEvents()
    line, vp = window._command_line, window.viewport
    assert line.parent() is vp.parent()
    assert line.width() == vp.width()                     # not under the panels


def test_f3_searches_in_the_command_line(window):
    window._set_measure_place("command")
    QApplication.processEvents()
    window._on_command_search()
    line = window._command_line
    line.field.setText("push")
    line._suggest("push")
    assert line._list.isVisible()
    line._enter()
    assert _active(window) == "pushpull"


def test_the_exact_key_leads_the_suggestions(window):
    line = window._command_line
    rows = line._list.matches("R")
    assert rows and rows[0].keys.casefold() == "r"


def test_sums_are_worked_out(window, monkeypatch):
    from views.command_line import calculate, resolve
    assert calculate("2,40*3") == pytest.approx(7.2)
    assert calculate("3m+25cm") == pytest.approx(3.25)
    assert calculate("(4-0,15)/2") == pytest.approx(1.925)
    assert calculate("__import__('os')") is None
    assert calculate("2/0") is None
    assert resolve("5x") == ("5x", None)                 # copies stay copies
    assert resolve("/4") == ("/4", None)
    assert resolve("2,40*3;1+1")[0] == "7.2;2"
    window._set_measure_place("command")
    window._activate_tool("rectangle")
    got = []
    monkeypatch.setattr(window.viewport, "_handle_value_key",
                        lambda ev: got.append(window.viewport._value_buffer) or True)
    window._command_line.field.setText("2,40*3;2")
    window._command_line._enter()
    assert got == ["7.2;2"]
    assert "= 7,2" in window._command_line.history.text()


def test_tab_over_the_model_flips_immersive(window):
    vp = window.viewport
    window._set_tool_layout("toolbar", announce=False)
    QApplication.sendEvent(vp, QKeyEvent(QEvent.KeyPress, Qt.Key_Tab, Qt.NoModifier))
    assert window._tool_layout == "immersive"
    QApplication.sendEvent(vp, QKeyEvent(QEvent.KeyPress, Qt.Key_Tab, Qt.NoModifier))
    assert window._tool_layout == "toolbar"                # back where it was
    window._set_tool_layout("both", announce=False)


def test_tab_in_a_field_still_moves_on(window):
    field = window._command_line.field
    QApplication.sendEvent(field, QKeyEvent(QEvent.KeyPress, Qt.Key_Tab, Qt.NoModifier))
    assert window._tool_layout != "immersive"



# ---- one entry per thing (Victor, 12-10) ---------------------------------------

def test_measure_fields_only_with_the_box_in_the_status_bar(window):
    window._activate_tool("rectangle")
    bar = _options_bar(window)
    for place, fields in (("cursor", 0), ("command", 0), ("status", 2)):
        window._set_measure_place(place)
        assert len(bar._fields) == fields, place
    assert [b.text() for b in bar._checks] == ["From the centre", "Always square"]


def test_pushpull_keeps_the_face_from_the_box(window):
    window._activate_tool("pushpull")
    bar = _options_bar(window)
    assert [b.text() for b in bar._checks] == ["Keep the starting face"]
    bar._checks[0].setChecked(True)
    assert window.viewport.active_tool.keep_option


def test_move_copy_box_is_the_ctrl_toggle(window):
    window._activate_tool("move")
    bar = _options_bar(window)
    tool = window.viewport.active_tool
    bar._checks[0].setChecked(True)
    assert tool._copy
    tool.on_key(window.viewport, Qt.Key_Control, Qt.NoModifier)   # Ctrl: off
    window._refresh_vcb()
    assert not bar._checks[0].isChecked()


def test_the_command_line_asks_and_the_status_bar_does_not_repeat(window):
    window._set_measure_place("command")
    window._activate_tool("pushpull")
    window._update_status_hint()
    line = window._command_line
    assert "Click a face" in line.field.placeholderText()
    assert "Click a face" not in window.status_hint
    window._set_measure_place("cursor")
    window._update_status_hint()
    assert "Click a face" in window.status_hint


def test_studio_groups_take_only_what_they_hold(window):
    st = getattr(window.tray, "studio", None)
    if st is None:
        pytest.skip("stacked tray")
    QApplication.processEvents()
    layers = st.group_of("layers")
    page = layers.stack.currentWidget().widget()
    foot = layers.feet.height() if layers.feet.isVisible() else 0      # its pinned actions
    assert layers.height() <= layers.head.sizeHint().height() + page.sizeHint().height() + foot + 4



def test_values_typed_over_the_model_go_in_the_history(window):
    window._set_measure_place("command")
    window._activate_tool("line")
    vp, line = window.viewport, window._command_line
    vp._set_value_buffer("2,5")
    vp._handle_value_key(QKeyEvent(QEvent.KeyPress, Qt.Key_Return, Qt.NoModifier, "\r"))
    assert "2,5" in line.history.text().splitlines()[-1]
    vp._set_value_buffer("zz")
    vp._handle_value_key(QKeyEvent(QEvent.KeyPress, Qt.Key_Return, Qt.NoModifier, "\r"))
    assert "zz" in line.history.text().splitlines()[-1]


def test_a_value_from_the_line_is_said_once(window):
    window._set_measure_place("command")
    window._activate_tool("line")
    line = window._command_line
    line._lines = []
    line.field.setText("1+1")
    line._enter()
    assert line.history.text().count("1+1") == 1



# ---- workspaces keep Marco's tray rules for their own side -------------------

def test_the_window_menu_brings_any_tray_into_the_workspace(window):
    _ws(window, "model")
    assert window.georef_tray.isHidden()                     # not Modeling's
    window.set_tray_shown(window.georef_tray, True)          # Window ▸ Panels
    assert not window.georef_tray.isHidden()
    _ws(window, "bim")
    _ws(window, "model")
    assert not window.georef_tray.isHidden()                 # kept in Modeling


def test_no_tray_floats_after_a_workspace_switch(window):
    from PySide6.QtWidgets import QDockWidget
    _ws(window, "present")
    d = window.findChild(QDockWidget, "extension_render_blender")
    if d is None:
        pytest.skip("no Render extension in this build")
    d.setFeatures(d.features() | QDockWidget.DockWidgetFloatable)
    d.setFloating(True)
    _ws(window, "model")
    _ws(window, "present")
    assert not d.isFloating()



# ---- the sidebar switch (top row) and the chevron on the line ---------------

def test_the_top_row_switch_folds_the_sidebar(window):
    row = window._top_row
    assert window._act_sidebar.isChecked()
    row.side.click()
    QApplication.processEvents()
    assert not window._act_sidebar.isChecked() and window.tray.isHidden()
    assert row.side.property("ui_icon") == "sidebar-closed"
    row.side.click()
    QApplication.processEvents()
    assert window._act_sidebar.isChecked() and not window.tray.isHidden()


def test_the_chevron_shows_only_near_the_line(window):
    h = window._sidebar_handle
    window._handle_near = False
    window._place_sidebar_handle()
    assert not h.isVisible()
    window._handle_near = True
    window._place_sidebar_handle()
    assert h.isVisible()


def test_the_value_reads_once_box_or_label(window):
    """Next to the cursor, the box shows the measurement, so the label IngeTrazo
    draws on the model steps aside (it read twice, Victor 15-10). The status
    bar and the command line keep the label on the model, as always."""
    vp = window.viewport
    window._set_measure_place("cursor")
    assert not vp._shows_length_label()
    window._set_measure_place("status")
    assert vp._shows_length_label()
    window._set_measure_place("command")
    assert vp._shows_length_label()
    window._set_measure_place("cursor")
    assert not vp._shows_length_label()


def _type(vp, text, enter=True):
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QKeyEvent
    from PySide6.QtCore import QEvent
    for ch in text:
        mods = Qt.ShiftModifier if ch in "+*()" else Qt.NoModifier
        key = {"+": Qt.Key_Plus, "*": Qt.Key_Asterisk, "(": Qt.Key_ParenLeft,
               ")": Qt.Key_ParenRight, "-": Qt.Key_Minus, "/": Qt.Key_Slash,
               ";": Qt.Key_Semicolon, ",": Qt.Key_Comma, ".": Qt.Key_Period}.get(
            ch, getattr(Qt, f"Key_{ch.upper()}", 0))
        QApplication.sendEvent(vp, QKeyEvent(QEvent.KeyPress, key, mods, ch))
    if enter:
        QApplication.sendEvent(vp, QKeyEvent(QEvent.KeyPress, Qt.Key_Return, Qt.NoModifier, "\r"))


def test_sums_typed_over_the_model_reach_the_command_line(window):
    """3m+25cm typed with the model focused (Victor, 15-10: the + did not
    go in): on the command line the sum is typed and worked out on Enter;
    the box keeps IngeTrazo's own grammar."""
    vp = window.viewport
    got = []
    vp.valueEntered.connect(lambda text, ok: got.append((text, ok)))
    window._set_measure_place("command")
    window._tool_actions["move"].trigger()
    _type(vp, "3m+25cm", enter=False)
    assert vp._value_buffer == "3m+25cm"
    _type(vp, "", enter=True)
    assert got[-1] == ("3m+25cm", True)
    _type(vp, "(4-0,15)/2")
    assert got[-1] == ("(4-0,15)/2", True)
    window._set_measure_place("cursor")          # the box: no sums, as before
    _type(vp, "2+1", enter=False)
    assert "+" not in vp._value_buffer


def test_esc_closes_an_open_radial_and_nothing_else(window):
    """The window's Esc (Cancel) takes the key before the viewport: it must
    close an open radial first, and leave the tool and selection alone
    (Victor, 15-10: the radial only closed by picking a tool)."""
    from PySide6.QtCore import QPoint
    vp = window.viewport
    window._tool_actions["line"].trigger()
    r = window._tool_radial
    r.open_at(QPoint(vp.width() // 2, vp.height() // 2))
    r._sticky = True                       # a tap: it stays open
    assert r.is_open
    window._cancel_tool()                  # what the Esc shortcut runs
    assert not r.is_open
    assert type(vp.active_tool).__name__ == "LineTool"   # the tool stays


def test_copy_shows_at_once_box_and_plus_on_the_pointer(window):
    """Ctrl with Move: the options bar's Copy box ticks at once (it waited
    for the next mouse move) and the pointer gains its + (Victor, 15-10).
    The box does the same to the pointer."""
    from PySide6.QtCore import QEvent, Qt
    from PySide6.QtGui import QKeyEvent
    vp = window.viewport
    window._tool_actions["move"].trigger()
    QApplication.processEvents()
    box = window._tool_options._checks[0]
    plain = vp.cursor().pixmap().cacheKey()
    QApplication.sendEvent(vp, QKeyEvent(QEvent.KeyPress, Qt.Key_Control, Qt.ControlModifier))
    assert vp.active_tool._copy and box.isChecked()
    assert vp.active_tool.cursor_plus
    plus = vp.cursor().pixmap().cacheKey()
    assert plus != plain
    box.click()                                    # the box turns it off again
    assert not vp.active_tool._copy
    assert vp.cursor().pixmap().cacheKey() != plus


def test_the_command_line_keeps_and_recalls_its_history(window):
    """The whole session is kept, two lines show, a click unfolds the last
    fifteen; ↑ / ↓ on the line bring back what was typed, over the model
    too (Victor, 15-10, as AutoCAD's line)."""
    from PySide6.QtCore import QEvent, Qt
    from PySide6.QtGui import QKeyEvent
    window._set_measure_place("command")
    cl = window._command_line
    for i in range(20):
        cl._say(f"line {i}")
    assert len(cl._lines) >= 20
    assert cl.history.text().count("\n") == 1                 # two in sight
    cl.toggle_history()
    assert cl.history.text().count("\n") == 14                # fifteen
    assert cl.history.text().endswith("line 19")
    cl.toggle_history()
    assert cl.history.text().count("\n") == 1
    window._tool_actions["move"].trigger()
    _type(window.viewport, "2.5")                             # over the model
    cl._remember("3m+25cm")                                   # on the line

    def key(k):
        QApplication.sendEvent(cl.field, QKeyEvent(QEvent.KeyPress, k, Qt.NoModifier))

    key(Qt.Key_Up)
    assert cl.field.text() == "3m+25cm"
    key(Qt.Key_Up)
    assert cl.field.text() == "2.5"
    key(Qt.Key_Down)
    assert cl.field.text() == "3m+25cm"
    key(Qt.Key_Down)
    assert cl.field.text() == ""
