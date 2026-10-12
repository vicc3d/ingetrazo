"""A soft shadow for what floats over the model — the radial and the
Measurements box next to the cursor, nothing else (Victor, 12-10).

The contest proposal keeps shadows out of bars and panels (P3: QSS has
none, and a QGraphicsEffect repaints its widget whole); these two are
drawn by hand with QPainter, so their shadow is a few strokes along their
own outline: cheap, and only while they are on screen.

Painted once into a pixmap and then only copied: the shape does not
change while it is on screen (the radial repaints on every mouse move:
4.3 ms a frame, 7.6 with the shadow painted each time, measured 12-10).
"""

from __future__ import annotations

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainterPath, QPen

#: (stroke width, alpha): wide and faint outside, narrow and firmer inside
_STEPS = ((12, 7), (8, 10), (5, 13), (2, 18))
#: light from above: the shadow falls a little down
DROP = QPointF(0, 2)
#: how far it reaches past the outline (the widest stroke's half)
REACH = 6


def paint(p, path: QPainterPath, drop: QPointF = DROP) -> None:
    """Strokes along ``path`` moved by ``drop``; the shape itself, painted
    after, covers the inner half."""
    p.save()
    p.setBrush(Qt.NoBrush)
    shifted = path.translated(drop)
    for width, alpha in _STEPS:
        pen = QPen(QColor(0, 0, 0, alpha), width)
        pen.setJoinStyle(Qt.RoundJoin)
        p.setPen(pen)
        p.drawPath(shifted)
    p.restore()


_cache: dict = {}


def pixmap(key, size, draw):
    """The shadow for ``key`` (anything that fixes its shape: sizes, radii)
    at ``size`` (QSize, logical px), drawn by ``draw(painter)`` the first
    time only."""
    from PySide6.QtGui import QGuiApplication, QPainter, QPixmap
    app = QGuiApplication.instance()
    dpr = app.devicePixelRatio() if app is not None else 1.0
    full = (key, size.width(), size.height(), round(dpr, 2))
    pm = _cache.get(full)
    if pm is None:
        if len(_cache) > 64:                 # sizes come and go (the box)
            _cache.clear()
        pm = QPixmap(int(size.width() * dpr), int(size.height() * dpr))
        pm.setDevicePixelRatio(dpr)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        draw(p)
        p.end()
        _cache[full] = pm
    return pm
