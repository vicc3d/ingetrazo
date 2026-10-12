"""The command line: the Measurements box as AutoCAD's, under the model.

The interface proposal of the community contest (#299), P2's second form
(Victor, 12-10): instead of next to the cursor, the box sits under the
model as a command line —

- its prompt says what the tool is asking for («Rectangle · Dimensions:»),
  or «Command:» with no question pending;
- what is typed over the model shows in it as it is typed (the same value
  buffer the box always had), and Enter applies it there as ever;
- typed IN it: numbers go to the tool as a typed value; anything else is a
  command — first by its key (R, P, M…), then by name through the same
  search as F3 («empujar», «grupo»…);
- two lines of history above say what was done.

Window ▸ Measurements box ▸ Command line. Esc in it gives the model back.
"""

from __future__ import annotations

import re

from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QLineEdit, QToolBar,
                               QVBoxLayout, QWidget)

from core.i18n import tr

#: What reads as a typed value, not a command: a number first («4», «-2»,
#: «,5»), or the bracket and angle forms some tools take.
_VALUE = re.compile(r"^\s*([-+]?[\d.,]|[\[<])")
_HISTORY = 2


class CommandLine(QToolBar):
    def __init__(self, window) -> None:
        super().__init__(tr("Command line"), window)
        self.setObjectName("command_line")
        self.setMovable(False)
        self._window = window
        self._tool = None
        self._lines: list = []
        box = QWidget()
        v = QVBoxLayout(box)
        v.setContentsMargins(6, 2, 6, 2)
        v.setSpacing(2)
        self.history = QLabel(objectName="linea_historial")
        self.history.setTextFormat(Qt.PlainText)
        self.history.setAlignment(Qt.AlignLeft | Qt.AlignBottom)
        v.addWidget(self.history)
        row = QHBoxLayout()
        row.setSpacing(8)
        self.prompt = QLabel(objectName="linea_pregunta")
        self.field = QLineEdit(objectName="linea_campo")
        self.field.returnPressed.connect(self._enter)
        self.field.installEventFilter(self)
        row.addWidget(self.prompt)
        row.addWidget(self.field, 1)
        v.addLayout(row)
        self.addWidget(box)
        self._show_history()

    # ---- what the model says ------------------------------------------------
    def refresh(self, caption, value: str, typing: bool) -> None:
        vp = self._window.viewport
        tool = vp.active_tool
        name = tr(getattr(tool, "name", "") or "") if tool is not None else ""
        if tool is not self._tool:
            self._tool = tool
            if name:
                self._say(tr("Command:") + " " + name)
        if caption:
            self.prompt.setText(f"{name} · {tr(caption)}:" if name else f"{tr(caption)}:")
        else:
            self.prompt.setText(tr("Command:"))
        if self.field.property("tecleando") != typing:
            self.field.setProperty("tecleando", typing)   # lit, as the box was
            self.field.style().unpolish(self.field)
            self.field.style().polish(self.field)
        if self.field.hasFocus():
            return
        # typed over the model: shown as it is typed; else the live reading
        self.field.setText(value if typing else "")
        self.field.setPlaceholderText("" if typing else (value or tr("type a value or a command")))

    # ---- typed here ------------------------------------------------------------
    def eventFilter(self, obj, ev) -> bool:
        if obj is self.field and ev.type() == QEvent.KeyPress and ev.key() == Qt.Key_Escape:
            self.field.clear()
            self._window.viewport.setFocus()
            return True
        return False

    def _enter(self) -> None:
        text = self.field.text().strip()
        self.field.clear()
        vp = self._window.viewport
        if text:
            if _VALUE.match(text) and vp.active_tool is not None:
                self._say(f"{self.prompt.text()} {text}")
                vp._set_value_buffer(text)
                vp._handle_value_key(QKeyEvent(QEvent.KeyPress, Qt.Key_Return,
                                               Qt.NoModifier, "\r"))
            else:
                self._run(text)
        vp.setFocus()
        vp.update()

    def _run(self, text: str) -> None:
        from views import command_search as cs
        pool = [c for c in cs.commands(self._window) if c.action.isEnabled()]
        wanted = text.casefold()
        hit = next((c for c in pool if c.keys and c.keys.casefold() == wanted), None)
        if hit is None:
            found = cs.search(self._window, text, pool=pool, recent={})
            hit = found[0] if found else None
        if hit is None:
            self._say(tr("Unknown command: {text}", text=text))
            return
        self._tool = None if hit.action.isCheckable() else self._tool
        if not hit.action.isCheckable():
            self._say(tr("Command:") + " " + hit.name)
        cs.remember(hit.action)
        hit.action.trigger()

    # ---- history ---------------------------------------------------------------
    def _say(self, line: str) -> None:
        self._lines = (self._lines + [line])[-_HISTORY:]
        self._show_history()

    def _show_history(self) -> None:
        self.history.setText("\n".join(self._lines))
        # room for every line, at the font the theme gives it
        self.history.setFixedHeight(_HISTORY * self.history.fontMetrics().lineSpacing() + 2)

    def changeEvent(self, ev) -> None:          # a theme change: new font
        super().changeEvent(ev)
        if ev.type() in (QEvent.FontChange, QEvent.StyleChange) and hasattr(self, "history"):
            self._show_history()
