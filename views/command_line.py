"""The command line: the Measurements box as AutoCAD's, under the model.

The interface proposal of the community contest (#299), P2's second form
(Victor, 12-10): instead of next to the cursor, the box sits under the
drawing (the panels keep the full height beside it) as one entry for
everything typed —

- its prompt says what the tool is asking for («Rectangle · Dimensions:»),
  or «Command:» with no question pending;
- what is typed over the model shows in it as it is typed (the same value
  buffer the box always had), and Enter applies it there as ever;
- typed IN it: a value goes to the tool; a sum is worked out first
  («2,40*3», «3m+25cm», «(4-0,15)/2», as Blender does in its fields) —
  but what IngeTrazo already reads keeps its meaning («5x» copies, «/4»
  divisions, «3:12» a slope); anything else is a command: its key (R, P,
  M…) or its name, with the F3 search's suggestions listed above the line
  as it is typed. With the command line on, F3 comes here: one place to
  search, the one the user chose;
- two lines of history above say what was done.

Window ▸ Measurements box ▸ Command line. Esc gives the model back.
"""

from __future__ import annotations

import ast
import operator
import re

from PySide6.QtCore import QEvent, QPoint, Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QLineEdit,
                               QListView, QVBoxLayout, QWidget)

from core.i18n import tr

#: What reads as a typed value, not a command: a number first («4», «-2»,
#: «,5», «(4-1)/2»), or the bracket and angle forms some tools take.
_VALUE = re.compile(r"^\s*([-+]?[\d.,(]|[\[<])")
_HISTORY = 2          # lines in sight; a click on them shows _HISTORY_OPEN
_HISTORY_OPEN = 15
_KEEP = 500           # what a session keeps (lines said, entries typed)
_SUGGESTIONS = 8


# ---- the calculator ----------------------------------------------------------
_NUMBER = re.compile(r"(\d+(?:[.,]\d*)?|[.,]\d+)\s*(mm|cm|m)?(?![a-z])", re.I)
_SCALE = {None: 1.0, "m": 1.0, "cm": 0.01, "mm": 0.001}
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
        ast.Mult: operator.mul, ast.Div: operator.truediv}


def _evaluate(node):
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        v = _evaluate(node.operand)
        return -v if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_evaluate(node.left), _evaluate(node.right))
    raise ValueError("not a sum")


def calculate(field: str):
    """A sum in metres («2,40*3» → 7.2, «3m+25cm» → 3.25), or None. Only
    numbers, units, + - * / and brackets: nothing else is ever run."""
    text = field.strip()
    if not text or not re.search(r"[-+*/()]", text.lstrip("-+")):
        return None
    expr = _NUMBER.sub(lambda m: repr(float(m.group(1).replace(",", "."))
                                      * _SCALE[(m.group(2) or "").lower() or None]), text)
    if re.search(r"[^\d.eE+\-*/() ]", expr):
        return None
    try:
        value = _evaluate(ast.parse(expr, mode="eval"))
    except (SyntaxError, ValueError, ZeroDivisionError, RecursionError):
        return None
    return value if value == value and abs(value) != float("inf") else None


def resolve(text: str, comma_lists: bool = False):
    """What goes to the tool for ``text``: itself when IngeTrazo already
    reads it, else each «;» field worked out. (entry, shown) or None."""
    from views.viewport import Viewport
    if Viewport._parse_value_buffer(text, comma_lists) is not None:
        return text, None
    out, shown = [], []
    for field in text.split(";"):
        if Viewport._parse_value_buffer(field) is not None:
            out.append(field.strip())
            shown.append(field.strip())
            continue
        value = calculate(field)
        if value is None:
            return None
        num = f"{value:.6f}".rstrip("0").rstrip(".")
        out.append(num)
        shown.append(num.replace(".", ",") if "," in text else num)
    return ";".join(out), "; ".join(shown)


# ---- the line ------------------------------------------------------------------
class CommandLine(QFrame):
    def __init__(self, window, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("command_line")
        self._window = window
        self._tool = None
        self._lines: list = []          # the whole session, said
        self._typed: list = []          # what was typed, for ↑ / ↓
        self._recall = None             # where ↑ / ↓ is in _typed
        self._open = False              # the history unfolded
        self._searching = False
        self._hint = ""
        v = QVBoxLayout(self)
        v.setContentsMargins(8, 3, 8, 4)
        v.setSpacing(2)
        self.history = QLabel(objectName="linea_historial")
        self.history.setTextFormat(Qt.PlainText)
        self.history.setAlignment(Qt.AlignLeft | Qt.AlignBottom)
        self.history.setCursor(Qt.PointingHandCursor)
        self.history.setToolTip(tr("Click: the whole history (and again to fold it)"))
        self.history.mousePressEvent = lambda _e: self.toggle_history()
        v.addWidget(self.history)
        row = QHBoxLayout()
        row.setSpacing(8)
        self.prompt = QLabel(objectName="linea_pregunta")
        self.field = QLineEdit(objectName="linea_campo")
        self.field.returnPressed.connect(self._enter)
        self.field.textEdited.connect(self._suggest)
        self.field.installEventFilter(self)
        row.addWidget(self.prompt)
        row.addWidget(self.field, 1)
        v.addLayout(row)
        self._list = _Suggestions(window, self)
        self._sending = False
        # what is typed over the model goes in the history too, as
        # AutoCAD's tells the whole exchange (Victor, 12-10)
        window.viewport.valueEntered.connect(self._entered)
        self._show_history()

    # ---- what the model says ------------------------------------------------
    def refresh(self, caption, value: str, typing: bool) -> None:
        tool = self._window.viewport.active_tool
        name = tr(getattr(tool, "name", "") or "") if tool is not None else ""
        if tool is not self._tool:
            self._tool = tool
            if name:
                self._say(tr("Command:") + " " + name)
        if caption:
            self.prompt.setText(f"{name} · {tr(caption)}:" if name else f"{tr(caption)}:")
        else:
            self.prompt.setText(f"{name}:" if name else tr("Command:"))
        if self.field.property("tecleando") != typing:
            self.field.setProperty("tecleando", typing)   # lit, as the box was
            self.field.style().unpolish(self.field)
            self.field.style().polish(self.field)
        if self.field.hasFocus():
            return
        # typed over the model: shown as it is typed; else the live reading
        # and what the tool asks for (the status bar no longer says it)
        self._live, self._typing = ("" if typing else value), typing
        self.field.setText(value if typing else "")
        self._show_placeholder()

    def set_hint(self, hint: str) -> None:
        """What the tool asks for now (views/status_hints.py), from the
        window's status-hint refresh."""
        if hint != self._hint:
            self._hint = hint
            self._show_placeholder()

    def _show_placeholder(self) -> None:
        if getattr(self, "_typing", False):
            self.field.setPlaceholderText("")
            return
        ask = self._hint or tr("type a value, a sum or a command (F3)")
        live = getattr(self, "_live", "")
        self.field.setPlaceholderText(f"{live}   ·   {ask}" if live else ask)

    # ---- F3 ------------------------------------------------------------------------
    def start_search(self) -> None:
        """F3 with the command line on: the search is the line itself."""
        self._searching = True
        self.field.setFocus(Qt.ShortcutFocusReason)
        self.field.selectAll()
        self._suggest(self.field.text())

    def _suggest(self, text: str) -> None:
        if (text.strip() and _VALUE.match(text)) or not (text.strip() or self._searching):
            self._list.hide()
            return
        self._list.fill(text)

    # ---- typed here ------------------------------------------------------------
    def eventFilter(self, obj, ev) -> bool:
        if obj is self.field and ev.type() == QEvent.KeyPress:
            if ev.key() == Qt.Key_Escape:
                if self._open:
                    self.toggle_history(False)
                    return True
                if self._list.isVisible():
                    self._list.hide()
                    self._searching = False
                    return True
                self.field.clear()
                self._window.viewport.setFocus()
                return True
            if ev.key() in (Qt.Key_Up, Qt.Key_Down) and self._list.isVisible():
                self._list.step(-1 if ev.key() == Qt.Key_Up else 1)
                return True
            if ev.key() in (Qt.Key_Up, Qt.Key_Down) and self._typed:
                # what was typed before, as AutoCAD's line: ↑ older, ↓ newer
                n = len(self._typed)
                i = n if self._recall is None else self._recall
                i = max(0, i - 1) if ev.key() == Qt.Key_Up else min(n, i + 1)
                self._recall = i
                self.field.setText(self._typed[i] if i < n else "")
                return True
        if obj is self.field and ev.type() == QEvent.FocusOut:
            self._list.hide()
            self._searching = False
        return False

    def _remember(self, text: str) -> None:
        if text and (not self._typed or self._typed[-1] != text):
            self._typed = (self._typed + [text])[-_KEEP:]
        self._recall = None

    def _enter(self) -> None:
        text = self.field.text().strip()
        self._remember(text)
        picked = self._list.current() if self._list.isVisible() else None
        self._list.hide()
        self._searching = False
        self.field.clear()
        vp = self._window.viewport
        if picked is not None:
            self._run_command(picked)
        elif text:
            if _VALUE.match(text) and vp.active_tool is not None:
                self._send_value(text)
            else:
                self._run(text)
        vp.setFocus()
        vp.update()

    def _send_value(self, text: str) -> None:
        vp = self._window.viewport
        got = resolve(text, bool(getattr(vp.active_tool, "vcb_comma_lists", False)))
        if got is None:
            self._say(tr("Not understood: {text}", text=text))
            return
        entry, shown = got
        self._say(f"{self.prompt.text()} {text}" + (f" = {shown}" if shown else ""))
        vp._set_value_buffer(entry)
        self._sending = True            # said above, with its sum
        try:
            vp._handle_value_key(QKeyEvent(QEvent.KeyPress, Qt.Key_Return,
                                           Qt.NoModifier, "\r"))
        finally:
            self._sending = False

    def _entered(self, text: str, understood: bool) -> None:
        if self._sending:
            return
        self._remember(text)            # typed over the model: recallable too
        if understood:
            self._say(f"{self.prompt.text()} {text}")
        else:
            self._say(tr("Not understood: {text}", text=text))

    def _run(self, text: str) -> None:
        rows = self._list.matches(text)
        if not rows:
            self._say(tr("Unknown command: {text}", text=text))
            return
        self._run_command(rows[0])

    def _run_command(self, cmd) -> None:
        from views import command_search as cs
        if not cmd.action.isEnabled():
            return
        if cmd.action.isCheckable():
            self._tool = None          # a tool: refresh() says its name
        else:
            self._say(tr("Command:") + " " + cmd.name)
        cs.remember(cmd.action)
        cmd.action.trigger()

    # ---- history ---------------------------------------------------------------
    def _say(self, line: str) -> None:
        self._lines = (self._lines + [line])[-_KEEP:]
        self._show_history()

    def toggle_history(self, on=None) -> None:
        """The whole session's history above the line, or back to two lines
        (Victor, 15-10). F2, AutoCAD's key for it, is Zoom Extents here."""
        self._open = (not self._open) if on is None else bool(on)
        self._show_history()

    def _show_history(self) -> None:
        rows = _HISTORY_OPEN if self._open else _HISTORY
        self.history.setText("\n".join(self._lines[-rows:]))
        # room for every line, at the font the theme gives it
        self.history.setFixedHeight(rows * self.history.fontMetrics().lineSpacing() + 2)

    def changeEvent(self, ev) -> None:          # a theme change: new font
        super().changeEvent(ev)
        if ev.type() in (QEvent.FontChange, QEvent.StyleChange) and hasattr(self, "history"):
            self._show_history()


class _Suggestions(QFrame):
    """The F3 search's rows, listed above the line as it is typed: the
    command whose key is exactly what was typed first, then the search's."""

    def __init__(self, window, line: CommandLine) -> None:
        super().__init__(window)
        from views import command_search as cs
        self.setObjectName("linea_sugerencias")
        self._window, self._line = window, line
        lay = QVBoxLayout(self)
        lay.setContentsMargins(2, 2, 2, 2)
        self._model = cs._Results(self)
        self._view = QListView()
        self._view.setModel(self._model)
        self._view.setItemDelegate(cs._RowDelegate(self._view))
        self._view.setUniformItemSizes(True)
        self._view.setFrameShape(QFrame.NoFrame)
        self._view.setFocusPolicy(Qt.NoFocus)    # the typing stays in the line
        self._view.clicked.connect(self._clicked)
        lay.addWidget(self._view)
        self.hide()

    def matches(self, text: str) -> list:
        from views import command_search as cs
        pool = cs.commands(self._window)
        wanted = text.strip().casefold()
        exact = [c for c in pool if wanted and c.keys and c.keys.casefold() == wanted
                 and c.action.isEnabled()]
        rest = [c for c in cs.search(self._window, text, pool) if c not in exact]
        return exact + rest

    def fill(self, text: str) -> None:
        rows = self.matches(text)[:50]
        # the list never has the focus: paint its current row as active, or
        # the row Enter would run is barely told apart (as the F3 box does)
        from PySide6.QtGui import QPalette
        from PySide6.QtWidgets import QApplication
        pal = QApplication.palette(self._view)
        for role in (QPalette.Highlight, QPalette.HighlightedText):
            pal.setColor(QPalette.Inactive, role, pal.color(QPalette.Active, role))
        self._view.setPalette(pal)
        self._model.set_rows(rows)
        if not rows:
            self.hide()
            return
        first = next((i for i, c in enumerate(rows) if c.action.isEnabled()), 0)
        self._view.setCurrentIndex(self._model.index(first))
        self._place(min(len(rows), _SUGGESTIONS))
        self.show()
        self.raise_()

    def _place(self, shown: int) -> None:
        field = self._line.field
        row = max(self._view.sizeHintForRow(0), field.fontMetrics().height() + 6)
        h = row * shown + 8
        w = min(560, field.width())
        at = field.mapTo(self._window, QPoint(0, 0))
        self.setGeometry(at.x(), at.y() - self._line.history.height() - h - 4, w, h)

    def step(self, d: int) -> None:
        n = self._model.rowCount()
        i = self._view.currentIndex().row()
        for _ in range(n):
            i = (i + d) % n
            if self._model.rows[i].action.isEnabled():
                break
        self._view.setCurrentIndex(self._model.index(i))

    def current(self):
        i = self._view.currentIndex()
        return self._model.rows[i.row()] if i.isValid() else None

    def _clicked(self, index) -> None:
        self._view.setCurrentIndex(index)
        self._line._enter()
