"""The Measurements box next to the cursor.

The interface proposal of the community contest (#299), principle P2: the
information goes where the eye already is. While drawing, the eye is on the
cursor, not on the status bar's bottom-right corner — so the box rides
along with it: the tool's caption («Length», «Dimensions»…), the live
reading, and what is being typed (highlighted, as in the status bar).

It mirrors MainWindow._refresh_vcb exactly — same caption, same value, same
moment — and never takes a click (mouse events go through it to the model).
Near the viewport's edges it moves to the other side of the cursor.
Window ▸ «Measurements next to the cursor» (on by default) switches back to
the box pinned in the status bar.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QPoint, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel

_OFFSET = QPoint(18, 16)     # down-right of the pointer's tip, clear of it

_IDLE = ("QFrame#caja_cursor {{ background:{campo}; border:1px solid {borde};"
         " border-radius:{r_control}px; }}"
         " QLabel {{ background:transparent; border:none; padding:0; }}"
         " QLabel#caja_nombre {{ color:{muted}; }}"
         " QLabel#caja_valor {{ color:{texto}; }}")
_TYPING = ("QFrame#caja_cursor {{ background:{acento_suave}; border:1px solid {acento};"
           " border-radius:{r_control}px; }}"
           " QLabel {{ background:transparent; border:none; padding:0; }}"
           " QLabel#caja_nombre {{ color:{muted}; }}"
           " QLabel#caja_valor {{ color:{texto}; }}")


class CursorBox(QFrame):
    def __init__(self, viewport) -> None:
        super().__init__(viewport)
        self._viewport = viewport
        self.setObjectName("caja_cursor")
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setFocusPolicy(Qt.NoFocus)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(8, 3, 8, 3)
        lay.setSpacing(8)
        self._name = QLabel(objectName="caja_nombre")
        self._value = QLabel(objectName="caja_valor")
        f = QFont(self._value.font())
        try:                      # tabular figures: the digits do not dance
            f.setFeature(QFont.Tag("tnum"), 1)
        except (AttributeError, TypeError):
            pass
        self._value.setFont(f)
        lay.addWidget(self._name)
        lay.addWidget(self._value)
        self.enabled = True
        self._reading = False     # the tool has something to show
        self._inside = False      # the pointer is over the model
        self._pos = QPoint()
        self._typing = None
        self.hide()
        viewport.installEventFilter(_Follower(self, viewport))

    def show_reading(self, caption, value: str, typing: bool) -> None:
        """Called from MainWindow._refresh_vcb with what the status bar box
        shows; caption None = the tool measures nothing."""
        self._reading = bool(caption) and bool(value or typing)
        if self._reading:
            self._name.setText(caption)
            self._value.setText(value)
            if typing != self._typing:
                from views.theme import style
                style(self, _TYPING if typing else _IDLE)
                self._typing = typing
            self.adjustSize()
        self._update()

    def follow(self, pos: QPoint) -> None:
        self._pos = QPoint(pos)
        self._inside = True
        self._update()

    def leave(self) -> None:
        self._inside = False
        self._update()

    def _update(self) -> None:
        if not (self.enabled and self._reading and self._inside):
            self.hide()
            return
        r = self._viewport.rect()
        x = self._pos.x() + _OFFSET.x()
        y = self._pos.y() + _OFFSET.y()
        if x + self.width() > r.right() - 4:          # the other side of the cursor
            x = self._pos.x() - _OFFSET.x() - self.width()
        if y + self.height() > r.bottom() - 4:
            y = self._pos.y() - _OFFSET.y() - self.height()
        self.move(max(4, x), max(4, y))
        if not self.isVisible():
            self.show()
        self.raise_()


class _Follower(QObject):
    """Moves the box with the pointer over the viewport (an event filter:
    the viewport's own mouse handling is left as it is)."""

    def __init__(self, box: CursorBox, parent) -> None:
        super().__init__(parent)
        self._box = box

    def eventFilter(self, obj, ev) -> bool:
        t = ev.type()
        if t == QEvent.MouseMove:
            self._box.follow(ev.position().toPoint())
        elif t in (QEvent.Leave, QEvent.Hide):
            self._box.leave()
        return False
