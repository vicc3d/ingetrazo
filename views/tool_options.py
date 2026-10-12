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
from PySide6.QtWidgets import QCheckBox, QLabel, QLineEdit, QToolBar, QWidget

from core.i18n import tr

# tool class name → [(label, getter(tool), setter(tool, viewport, on))]
OPTIONS = {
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


class ToolOptionsBar(QToolBar):
    def __init__(self, window) -> None:
        super().__init__(tr("Tool options"), window)
        self.setObjectName("tool_options")
        self.setMovable(False)
        self._window = window
        self._tool = None
        self._checks: list = []
        self._fields: list = []
        self._caption = None

    # ---- rebuild / sync ---------------------------------------------------------
    def refresh(self, caption, value: str, typing: bool) -> None:
        tool = self._window.viewport.active_tool
        if tool is not self._tool or caption != self._caption:
            self._rebuild(tool, caption)
        for (label, get, _set), box in zip(self._options(tool), self._checks):
            box.blockSignals(True)
            box.setChecked(get(tool))
            box.blockSignals(False)
        if not typing:
            parts = [p.strip() for p in value.split(";")] if len(self._fields) > 1 else [value]
            for field, text in zip(self._fields, parts):
                if not field.hasFocus():
                    field.setText(text)

    def _options(self, tool):
        return OPTIONS.get(type(tool).__name__, []) if tool is not None else []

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
