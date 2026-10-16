"""The tool options bar: under the top row, what the active tool can do.

The interface proposal of the community contest (#299), principle P2: the
tool's choices sit where they can be seen and set with one click, instead
of living only in modifier keys (Ctrl = from the centre) and the status
bar. It shows

- the tool's name;
- its options, when it has any (Rectangle: «From the centre», «Square») —
  the same switches the keys flip, so the two stay in step;
- its measurements, editable (Rectangle: Width and Height; Line: Length…):
  they mirror the Measurements box, and a value typed here + Enter goes to
  the tool exactly as if typed over the model.

Built from MainWindow._refresh_vcb (every tool switch and measurement);
rebuilt when the tool changes, kept in step otherwise. A tool declares
options by name below (OPTIONS); most have none and show name + values.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (QCheckBox, QFrame, QHBoxLayout, QLabel,
                               QLineEdit, QWidget)

from core.i18n import tr

def _copy_toggle(t, vp, on) -> None:
    """Move / Rotate: Ctrl toggles a copy; the box flips it the same way,
    so the tool does whatever it does for the key (preview, wireframe)."""
    if bool(getattr(t, "_copy", False)) != on:
        t.on_key(vp, Qt.Key_Control, Qt.NoModifier)
        changed = getattr(vp, "_tool_state_changed", None)
        if callable(changed):
            changed()                    # the pointer gains / loses its +


# tool class name → [(label, getter(tool), setter(tool, viewport, on))]. The
# modifiers the status bar used to explain («Ctrl keeps the starting
# face»), as boxes that can be seen and set (Victor, 12-10).
OPTIONS = {
    "PushPullTool": [
        ("Keep the starting face",
         lambda t: bool(getattr(t, "keep_option", False)),
         lambda t, vp, on: setattr(t, "keep_option", on)),
    ],
    "MoveTool": [("Copy", lambda t: bool(getattr(t, "_copy", False)), _copy_toggle)],
    "RotateTool": [("Copy", lambda t: bool(getattr(t, "_copy", False)), _copy_toggle)],
    "EraserTool": [
        ("Hide instead",
         lambda t: bool(getattr(t, "hide_option", False)),
         lambda t, vp, on: setattr(t, "hide_option", on)),
    ],
    "RectangleTool": [
        ("From the centre",
         lambda t: bool(getattr(t, "_from_center", False)),
         lambda t, vp, on: t._set_from_center(vp, on)),
        ("Always square",
         lambda t: bool(getattr(t, "square_option", False)),
         lambda t, vp, on: setattr(t, "square_option", on)),
    ],
}

# vcb captions whose value is two numbers «w; h», shown as two fields
_PAIRS = {"Dimensions": ("Width", "Height")}


class ToolOptionsBar(QFrame):
    """Above the drawing, in the model area (the command line is under it):
    not a toolbar — the window's toolbar layout never has to make room for
    it once the window is up (re-seating one then repainted the model
    mid-layout)."""

    def __init__(self, window, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("tool_options")
        self._row = QHBoxLayout(self)
        self._row.setContentsMargins(4, 4, 6, 4)
        self._row.setSpacing(6)
        # One height for every tool: the model under it never resizes as
        # tools change (a resize repaints the model there and then).
        self.setFixedHeight(QLineEdit().sizeHint().height() + 10)
        self._window = window
        self._tool = None
        self._checks: list = []
        self._fields: list = []
        self._caption = None
        self._with_fields = None

    # ---- rebuild / sync ---------------------------------------------------------
    def refresh(self, caption, value: str, typing: bool) -> None:
        tool = self._window.viewport.active_tool
        # The measurements here only with the box in the status bar, far
        # from the eye; next to the cursor or on the command line they are
        # already where one types (Victor, 12-10: one entry per thing).
        fields = getattr(self._window, "_measure_place", "status") == "status"
        if tool is not self._tool or caption != self._caption or fields != self._with_fields:
            self._with_fields = fields
            self._rebuild(tool, caption if fields else None)
            self._caption = caption
        self.sync_checks()
        if not typing:
            parts = [p.strip() for p in value.split(";")] if len(self._fields) > 1 else [value]
            for field, text in zip(self._fields, parts):
                if not field.hasFocus():
                    field.setText(text)

    def sync_checks(self) -> None:
        """The boxes from the tool's state (a key may have changed it)."""
        tool = self._window.viewport.active_tool
        if tool is not self._tool:
            return
        for (label, get, _set), box in zip(self._options(tool), self._checks):
            box.blockSignals(True)
            box.setChecked(get(tool))
            box.blockSignals(False)

    def _options(self, tool):
        return OPTIONS.get(type(tool).__name__, []) if tool is not None else []

    def addWidget(self, w: QWidget) -> None:
        self._row.addWidget(w)

    def addSeparator(self) -> None:
        line = QFrame(objectName="opciones_separador")
        line.setFrameShape(QFrame.VLine)
        line.setFixedWidth(1)
        self._row.addWidget(line)

    def clear(self) -> None:
        while self._row.count():
            item = self._row.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.deleteLater()

    def _rebuild(self, tool, caption) -> None:
        self.clear()
        self._checks, self._fields = [], []
        self._tool, self._caption = tool, caption
        if tool is None:
            return
        name = QLabel(tr(getattr(tool, "name", "") or ""))
        name.setObjectName("opciones_nombre")
        self.addWidget(_pad(name, 10, 4))
        opts = self._options(tool)
        if opts:
            self.addSeparator()
            for label, get, put in opts:
                box = QCheckBox(tr(label))
                box.setChecked(get(tool))
                box.toggled.connect(lambda on, p=put: self._set(p, on))
                self._checks.append(box)
                self.addWidget(_pad(box, 6, 14))
        if caption:
            self.addSeparator()
            labels = _PAIRS.get(caption, (caption,))
            for lab in labels:
                cap = QLabel(tr(lab))
                cap.setObjectName("opciones_etiqueta")
                self.addWidget(_pad(cap, 6, 4))
                field = QLineEdit()
                field.setObjectName("opciones_valor")
                field.setFixedWidth(96)
                field.returnPressed.connect(self._apply)
                self._fields.append(field)
                self.addWidget(field)
        self._row.addStretch(1)

    # ---- acting ------------------------------------------------------------------
    def _set(self, put, on: bool) -> None:
        vp = self._window.viewport
        if self._tool is not None:
            put(self._tool, vp, on)
        vp.update()
        vp.setFocus()

    def _apply(self) -> None:
        """Typed here + Enter: the value buffer and Enter, as over the model."""
        vp = self._window.viewport
        texts = [f.text().strip() for f in self._fields]
        if not any(texts):
            return
        vp._set_value_buffer(";".join(t for t in texts if t))
        vp._handle_value_key(QKeyEvent(QEvent.KeyPress, Qt.Key_Return, Qt.NoModifier, "\r"))
        vp.setFocus()
        vp.update()


def _pad(widget: QWidget, left: int, right: int) -> QWidget:
    widget.setContentsMargins(left, 0, right, 0)
    return widget
