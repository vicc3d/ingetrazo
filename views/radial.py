"""Tool radial: hold V, point, release — the tool is chosen by direction.

Felipe Silva's proposal in the interface contest (#299), built into the
contest's interface proposal: eight sectors around the pointer, the one
pointed at lights up, and its name and one line of description show under
the centre. Muscle memory does the rest: the same direction is always the
same tool.

- Hold V, move toward a sector, release: that tool. Release on the centre
  (or Esc): nothing.
- Tap V (quick, without moving): the radial stays open until a click on a
  sector, for whoever would rather not hold the key.
- Fixed anchors: N = Select and S = Search (F3), so there is always a way
  out (03-menu-radial.md of the proposal).
- Nothing moves while it is open (sectors and labels stay put: a direction
  that has been learned must not become a moving target) and nothing is
  decorative: no shadow, no transparency, no animation.

The sectors fire the very same QActions as the toolbar buttons, so names,
translations, icons and the tool switch are the program's own.
"""

from __future__ import annotations

import math
import time

from PySide6.QtCore import QPoint, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import QWidget

# Modelar's factory content, clockwise from N: key of the tool action, or
# "search" for the command search (F3).
MODEL_SECTORS = ["select", "line", "rectangle", "pushpull",
                 "search", "move", "rotate", "tape"]

_CENTRE_R = 20          # dead zone / centre ring
_RX, _RY = 128, 104     # where the pills sit (an ellipse: labels are wide)
_PILL_H = 30
_TAP_S = 0.25           # a press shorter than this, without moving, is a tap


class ToolRadial(QWidget):
    def __init__(self, viewport, window) -> None:
        super().__init__(viewport)
        self._viewport = viewport
        self._window = window
        self.sectors = list(MODEL_SECTORS)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.NoFocus)
        self.hide()
        self._centre = QPoint()
        self._mouse = QPoint()
        self._pressed_at = QPoint()
        self._opened_at = 0.0
        self._sticky = False

    # ---- what each sector is ------------------------------------------------
    def _action(self, key):
        if key == "search":
            return None
        return getattr(self._window, "_tool_actions", {}).get(key)

    def _label(self, key) -> str:
        if key == "search":
            from core.i18n import tr
            return tr("Search") + " (F3)"
        act = self._action(key)
        return act.text().replace("&", "") if act is not None else key

    def _description(self, key) -> str:
        if key == "search":
            from core.i18n import tr
            return tr("Find any command by its name")
        act = self._action(key)
        return act.statusTip() if act is not None else ""

    def _icon(self, key):
        from views.icons import tool_icon
        icon = tool_icon("search" if key == "search" else key)
        if icon.isNull() and key == "search":
            icon = tool_icon("zoom")
        return icon

    def _run(self, key) -> None:
        if key == "search":
            self._window._on_command_search()
            return
        act = self._action(key)
        if act is not None and act.isEnabled():
            act.trigger()

    # ---- open / close ---------------------------------------------------------
    @property
    def is_open(self) -> bool:
        return self.isVisible()

    def open_at(self, pos: QPoint) -> None:
        r = self._viewport.rect()
        mx, my = _RX + 90, _RY + _PILL_H        # keep every pill on screen
        cx = min(max(pos.x(), mx), max(mx, r.width() - mx))
        cy = min(max(pos.y(), my), max(my, r.height() - my - 60))   # room for the description
        self._centre = QPoint(cx, cy)      # moved inward near the edges
        self._mouse = pos
        self._pressed_at = QPoint(pos)     # a tap is measured from HERE
        self._opened_at = time.monotonic()
        self._sticky = False
        self.setGeometry(r)
        self.show()
        self.raise_()
        self.grabMouse()
        self.update()

    def close_menu(self) -> None:
        if self.isVisible():
            self.releaseMouse()
            self.hide()

    def key_released(self) -> None:
        """V went up: a tap leaves the radial open; a hold picks or cancels."""
        moved = (self._mouse - self._pressed_at).manhattanLength()
        if time.monotonic() - self._opened_at < _TAP_S and moved < 8:
            self._sticky = True
            self.update()
            return
        self._choose()

    def _choose(self) -> None:
        i = self._sector()
        self.close_menu()
        if i is not None and self.sectors[i]:
            self._run(self.sectors[i])

    # ---- geometry -------------------------------------------------------------
    def _sector(self):
        d = self._mouse - self._centre
        if math.hypot(d.x(), d.y()) < _CENTRE_R + 4:
            return None
        ang = math.degrees(math.atan2(d.x(), -d.y())) % 360    # 0 = N, clockwise
        return int(((ang + 22.5) % 360) // 45)

    def _pill_centre(self, i: int) -> QPointF:
        a = math.radians(i * 45)
        return QPointF(self._centre) + QPointF(math.sin(a) * _RX, -math.cos(a) * _RY)

    # ---- events ---------------------------------------------------------------
    def mouseMoveEvent(self, ev) -> None:
        self._mouse = ev.position().toPoint()
        self.update()

    def mousePressEvent(self, ev) -> None:
        self._mouse = ev.position().toPoint()
        if ev.button() == Qt.LeftButton:
            self._choose()
        else:
            self.close_menu()

    # ---- painting ---------------------------------------------------------------
    def _colours(self) -> dict:
        from views.theme import tokens
        t = tokens()
        if "superficie" in t:
            return {k: QColor(t[k]) for k in
                    ("superficie", "borde", "texto", "texto_2", "acento", "acento_suave")}
        pal = self.palette()      # classic palettes: the palette's own roles
        hi = pal.highlight().color()
        soft = QColor(pal.window().color())
        soft = QColor((soft.red() + hi.red()) // 2, (soft.green() + hi.green()) // 2,
                      (soft.blue() + hi.blue()) // 2)
        return {"superficie": pal.window().color(), "borde": pal.mid().color(),
                "texto": pal.windowText().color(), "texto_2": pal.placeholderText().color(),
                "acento": QColor(243, 115, 41), "acento_suave": soft}

    def paintEvent(self, _ev) -> None:
        c = self._colours()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        o = QPointF(self._centre)
        hot = self._sector()
        # centre ring, and the direction pointed at as a short accent arc
        p.setPen(QPen(c["borde"], 1))
        p.setBrush(c["superficie"])
        p.drawEllipse(o, _CENTRE_R, _CENTRE_R)
        if hot is not None:
            p.setPen(QPen(c["acento"], 4, Qt.SolidLine, Qt.FlatCap))
            p.setBrush(Qt.NoBrush)
            p.drawArc(QRectF(o.x() - _CENTRE_R, o.y() - _CENTRE_R, 2 * _CENTRE_R, 2 * _CENTRE_R),
                      int((90 - hot * 45 - 20) * 16), int(40 * 16))
        fm = QFontMetrics(self.font())
        radius = 4
        try:
            from views.theme import tokens
            radius = int(tokens().get("r_control", 3)) + 2
        except (TypeError, ValueError):
            pass
        for i, key in enumerate(self.sectors):
            if not key:
                continue
            name = self._label(key)
            w = fm.horizontalAdvance(name) + 16 + 8 + 16
            pc = self._pill_centre(i)
            r = QRectF(pc.x() - w / 2, pc.y() - _PILL_H / 2, w, _PILL_H)
            on = i == hot
            p.setPen(QPen(c["acento"] if on else c["borde"], 1))
            p.setBrush(c["acento_suave"] if on else c["superficie"])
            p.drawRoundedRect(r, radius, radius)
            icon = self._icon(key)
            if not icon.isNull():
                icon.paint(p, int(r.x() + 8), int(r.y() + (_PILL_H - 16) / 2), 16, 16)
            p.setPen(c["texto"])
            p.drawText(QRectF(r.x() + 30, r.y(), w - 34, _PILL_H), Qt.AlignVCenter, name)
        # what the pointed sector is (Felipe's «Move — Move selected
        # entities»), or how to use it while nothing is pointed at
        if hot is not None and self.sectors[hot]:
            title, line = self._label(self.sectors[hot]), self._description(self.sectors[hot])
        else:
            from core.i18n import tr
            title = ""
            line = (tr("Click a tool, or Esc") if self._sticky
                    else tr("Point at a tool and release V"))
        # below the whole radial (under the S pill): right under the centre
        # it covered the SW and SE pills
        y = o.y() + _RY + _PILL_H / 2 + 10
        bold = QFont(self.font())
        bold.setBold(True)
        texts = [(bold, title, c["texto"]), (self.font(), line, c["texto_2"])]
        texts = [t for t in texts if t[1]]
        if texts:
            widths = [QFontMetrics(f).horizontalAdvance(s) for f, s, _ in texts]
            bw = max(widths) + 20
            bh = 8 + sum(QFontMetrics(f).height() for f, _, _ in texts) + 4
            box = QRectF(o.x() - bw / 2, y, bw, bh)
            p.setPen(QPen(c["borde"], 1))
            p.setBrush(c["superficie"])
            p.drawRoundedRect(box, radius, radius)
            ty = y + 4
            for f, s, col in texts:
                p.setFont(f)
                p.setPen(col)
                h = QFontMetrics(f).height()
                p.drawText(QRectF(box.x(), ty, bw, h), Qt.AlignHCenter | Qt.AlignVCenter, s)
                ty += h
        p.end()
