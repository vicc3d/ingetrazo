"""Undo of a face added on its own takes the edges it brought along (a
Move-copy of loose faces left its outlines behind, Victor 15-10), and only
those: an edge another face leans on stays."""
from __future__ import annotations

from PySide6.QtGui import QVector3D as V

from core.history import AddFaceCommand, History
from core.scene import Scene


def _square(x0, y0, s=1.0):
    return [V(x0, y0, 0), V(x0 + s, y0, 0), V(x0 + s, y0 + s, 0), V(x0, y0 + s, 0)]


def test_undo_of_a_lone_face_leaves_no_outline():
    scene = Scene()
    h = History(scene)
    h.execute(AddFaceCommand(_square(0, 0), auto=False))
    assert len(scene.mesh.faces) == 1 and len(scene.mesh.edges) == 4
    h.undo()
    assert not scene.mesh.faces and not scene.mesh.edges
    h.redo()
    assert len(scene.mesh.faces) == 1 and len(scene.mesh.edges) == 4
    h.undo()
    assert not scene.mesh.faces and not scene.mesh.edges


def test_undo_keeps_an_edge_shared_with_another_face():
    scene = Scene()
    h = History(scene)
    h.execute(AddFaceCommand(_square(0, 0), auto=False))
    h.execute(AddFaceCommand(_square(1, 0), auto=False))   # shares x = 1
    assert len(scene.mesh.edges) == 7
    h.undo()
    assert len(scene.mesh.faces) == 1 and len(scene.mesh.edges) == 4


def test_an_array_of_copies_undoes_in_one_step():
    """Five copied faces in one command (what «5x» lays): one Ctrl+Z, none
    left, not even their edges."""
    from core.history import CompoundCommand
    scene = Scene()
    h = History(scene)
    h.execute(AddFaceCommand(_square(0, 0), auto=False))
    h.execute(CompoundCommand([AddFaceCommand(_square(2 * k, 0), auto=False)
                               for k in range(1, 6)]))
    assert len(scene.mesh.faces) == 6
    h.undo()
    assert len(scene.mesh.faces) == 1 and len(scene.mesh.edges) == 4
