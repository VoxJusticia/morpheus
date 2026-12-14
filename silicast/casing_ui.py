"""Fenêtre « Casing EMG » : STEP du casing en 3D, choix de la face de contact (6 vues ou clic sur
une face), esquisse générée puis modifiable à la main."""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
from PySide6 import QtCore, QtGui, QtWidgets
import pyvista as pv
from pyvistaqt import QtInteractor
import vtk

from . import casing as C

VIEWS = [("+X", (1, 0, 0)), ("−X", (-1, 0, 0)), ("+Y", (0, 1, 0)), ("−Y", (0, -1, 0)), ("+Z", (0, 0, 1)),
         ("−Z", (0, 0, -1))]


class SketchEditor(QtWidgets.QWidget):
    """Esquisse 2D (mm) : y vers le haut = axe du bras. Glisser un point pour le déplacer, double-clic
    sur un côté pour ajouter un point, clic droit sur un point pour le retirer, molette : zoom."""
    changed = QtCore.Signal()

    def __init__(self):
        super().__init__()
        self.setMinimumSize(380, 380)
        self.setMouseTracking(True)
        self.pts = None
        self.sil = None
        self.scale = 8.0
        self.c = np.zeros(2)
        self.drag = None
        self.hover = None

    def set_data(self, pts, sil=None, fit=True):
        self.pts = None if pts is None else np.array(pts, float)
        if sil is not None:
            self.sil = np.array(sil, float)
        if fit:
            self.fit()
        self.update()

    def fit(self):
        P = [q for q in (self.pts, self.sil) if q is not None and len(q)]
        if not P:
            return
        A = np.vstack(P)
        lo, hi = A.min(0), A.max(0)
        self.c = (lo + hi) / 2
        span = max(float(np.max(hi - lo)), 5.0)
        self.scale = 0.75 * min(self.width(), self.height()) / span
        self.update()

    def to_px(self, p):
        p = np.atleast_2d(p)
        return np.c_[self.width() / 2 + (p[:, 0] - self.c[0]) * self.scale,
                     self.height() / 2 - (p[:, 1] - self.c[1]) * self.scale]

    def to_mm(self, x, y):
        return np.array([self.c[0] + (x - self.width() / 2) / self.scale,
                         self.c[1] - (y - self.height() / 2) / self.scale])

    def _near_vertex(self, x, y, tol=8):
        if self.pts is None:
            return None
        d = np.hypot(*(self.to_px(self.pts) - [x, y]).T)
        k = int(np.argmin(d))
        return k if d[k] < tol else None

    def _near_edge(self, x, y, tol=7):
        if self.pts is None:
            return None, None
        Q = self.to_px(self.pts)
        best = (None, None, tol)
        for k in range(len(Q)):
            a, b = Q[k], Q[(k + 1) % len(Q)]
            ab = b - a
            t = float(np.clip(((x, y) - a) @ ab / max(ab @ ab, 1e-9), 0, 1))
            d = float(np.hypot(*(a + t * ab - (x, y))))
            if d < best[2]:
                best = (k, t, d)
        return best[0], best[1]

    # ---------------------------------------------------------------- dessin
    def paintEvent(self, _e):
        qp = QtGui.QPainter(self)
        qp.setRenderHint(QtGui.QPainter.Antialiasing)
        qp.fillRect(self.rect(), QtGui.QColor("#ffffff"))
        # grille 1 / 5 / 10 mm
        lo = self.to_mm(0, self.height())
        hi = self.to_mm(self.width(), 0)
        step = 1 if self.scale > 12 else 5
        for k in np.arange(np.floor(lo[0] / step) * step, hi[0] + step, step):
            x = self.to_px([[k, 0]])[0, 0]
            qp.setPen(QtGui.QPen(QtGui.QColor("#d7dde4" if k % 10 == 0 else "#eef1f4"), 1))
            qp.drawLine(QtCore.QPointF(x, 0), QtCore.QPointF(x, self.height()))
        for k in np.arange(np.floor(lo[1] / step) * step, hi[1] + step, step):
            y = self.to_px([[0, k]])[0, 1]
            qp.setPen(QtGui.QPen(QtGui.QColor("#d7dde4" if k % 10 == 0 else "#eef1f4"), 1))
            qp.drawLine(QtCore.QPointF(0, y), QtCore.QPointF(self.width(), y))
        o = self.to_px([[0, 0]])[0]
        qp.setPen(QtGui.QPen(QtGui.QColor("#9aa7b5"), 1, QtCore.Qt.DashLine))
        qp.drawLine(QtCore.QPointF(o[0], 0), QtCore.QPointF(o[0], self.height()))
        qp.drawLine(QtCore.QPointF(0, o[1]), QtCore.QPointF(self.width(), o[1]))
        # axe du bras
        qp.setPen(QtGui.QPen(QtGui.QColor("#2e86de"), 2))
        qp.drawLine(QtCore.QPointF(18, self.height() - 20), QtCore.QPointF(18, self.height() - 80))
        qp.drawPolygon(QtGui.QPolygonF([QtCore.QPointF(18, self.height() - 88), QtCore.QPointF(13, self.height() - 76),
                                        QtCore.QPointF(23, self.height() - 76)]))
        qp.drawText(QtCore.QPointF(28, self.height() - 60), "axe du bras")
        if self.sil is not None and len(self.sil):
            qp.setPen(QtGui.QPen(QtGui.QColor("#b4bcc6"), 1, QtCore.Qt.DashLine))
            qp.setBrush(QtGui.QColor(200, 205, 212, 60))
            qp.drawPolygon(QtGui.QPolygonF([QtCore.QPointF(*q) for q in self.to_px(self.sil)]))
        if self.pts is None or not len(self.pts):
            qp.setPen(QtGui.QColor("#7a8794"))
            qp.drawText(self.rect(), QtCore.Qt.AlignCenter, "Ouvrir le STEP du casing,\npuis choisir sa face de contact.")
            return
        Q = self.to_px(self.pts)
        qp.setPen(QtGui.QPen(QtGui.QColor("#1f5fa8"), 2))
        qp.setBrush(QtGui.QColor(46, 134, 222, 70))
        qp.drawPolygon(QtGui.QPolygonF([QtCore.QPointF(*q) for q in Q]))
        for k, q in enumerate(Q):
            on = k in (self.drag, self.hover)
            qp.setPen(QtGui.QPen(QtGui.QColor("#c0392b" if on else "#1f5fa8"), 1))
            qp.setBrush(QtGui.QColor("#ffffff"))
            r = 4.5 if on else 3
            qp.drawRect(QtCore.QRectF(q[0] - r, q[1] - r, 2 * r, 2 * r))
        L, W = C.size(self.pts)
        qp.setPen(QtGui.QColor("#3d4b5c"))
        qp.drawText(QtCore.QPointF(10, 18), f"{L:.1f} mm le long du bras × {W:.1f} mm autour — {len(self.pts)} points")
        qp.setPen(QtGui.QColor("#7a8794"))
        qp.drawText(QtCore.QPointF(10, 34), "glisser : déplacer un point ; double-clic sur un côté : ajouter ; "
                                            "clic droit : retirer")

    # ---------------------------------------------------------------- souris
    def mousePressEvent(self, e):
        x, y = e.position().x(), e.position().y()
        k = self._near_vertex(x, y)
        if e.button() == QtCore.Qt.LeftButton and k is not None:
            self.drag = k
        elif e.button() == QtCore.Qt.RightButton and k is not None and len(self.pts) > 3:
            self.pts = np.delete(self.pts, k, axis=0)
            self.hover = None
            self.changed.emit()
            self.update()

    def mouseMoveEvent(self, e):
        x, y = e.position().x(), e.position().y()
        if self.drag is not None:
            self.pts[self.drag] = np.round(self.to_mm(x, y), 2)
            self.update()
        else:
            h = self._near_vertex(x, y)
            if h != self.hover:
                self.hover = h
                self.update()

    def mouseReleaseEvent(self, _e):
        if self.drag is not None:
            self.drag = None
            if not C.Polygon(self.pts).is_valid:
                QtWidgets.QToolTip.showText(QtGui.QCursor.pos(), "Le contour se croise : il sera corrigé.")
                self.pts = C.clean(self.pts, 0.0)
            self.changed.emit()
            self.update()

    def mouseDoubleClickEvent(self, e):
        k, t = self._near_edge(e.position().x(), e.position().y())
        if k is not None:
            a, b = self.pts[k], self.pts[(k + 1) % len(self.pts)]
            self.pts = np.insert(self.pts, k + 1, np.round(a + t * (b - a), 2), axis=0)
            self.changed.emit()
            self.update()

    def wheelEvent(self, e):
        x, y = e.position().x(), e.position().y()
        before = self.to_mm(x, y)
        self.scale *= 1.15 if e.angleDelta().y() > 0 else 1 / 1.15
        self.c += before - self.to_mm(x, y)
        self.update()


class CasingDialog(QtWidgets.QDialog):
    """Fenêtre séparée. Signal `applied(dict)` : step, normale, profondeur, face, esquisse."""
    applied = QtCore.Signal(object)

    def __init__(self, parent=None, state=None):
        super().__init__(parent)
        self.setWindowTitle("Casing EMG : face de contact et esquisse")
        self.setWindowFlag(QtCore.Qt.WindowContextHelpButtonHint, False)
        self.setWindowFlag(QtCore.Qt.WindowMaximizeButtonHint, True)
        self.resize(1250, 720)
        self.cas = None
        self.path = None
        self.normal = None
        self.fid = None
        self.base = None          # esquisse générée (pour « Réinitialiser »)
        h = QtWidgets.QHBoxLayout(self)
        # ---- gauche : vue 3D du casing
        left = QtWidgets.QVBoxLayout()
        row = QtWidgets.QHBoxLayout()
        b = QtWidgets.QPushButton("Ouvrir le STEP du casing…")
        b.clicked.connect(self.open_step)
        row.addWidget(b)
        self.file_lab = QtWidgets.QLabel("—")
        row.addWidget(self.file_lab, 1)
        left.addLayout(row)
        row = QtWidgets.QHBoxLayout()
        row.addWidget(QtWidgets.QLabel("Face de contact tournée vers :"))
        for lab, vec in VIEWS:
            bv = QtWidgets.QPushButton(lab)
            bv.setFixedWidth(42)
            bv.setToolTip(f"Vue depuis {lab} : la face de contact est celle que l'on voit")
            bv.clicked.connect(lambda _=False, v=vec: self.choose(np.array(v, float), None))
            row.addWidget(bv)
        self.btn_pick = QtWidgets.QPushButton("ou cliquer la face")
        self.btn_pick.setCheckable(True)
        self.btn_pick.setToolTip("Puis clic gauche (sans glisser) sur la face de contact du casing")
        row.addWidget(self.btn_pick)
        row.addStretch(1)
        left.addLayout(row)
        self.plot = QtInteractor(self)
        self.plot.set_background("#f4f5f7")
        self.plot.add_axes()
        left.addWidget(self.plot.interactor, 1)
        self.hint = QtWidgets.QLabel("Clic gauche + glisser : tourner ; molette : zoom.")
        left.addWidget(self.hint)
        h.addLayout(left, 3)
        self.picker = vtk.vtkCellPicker()
        self.picker.SetTolerance(0.0005)
        self._press = None
        self.plot.iren.add_observer("LeftButtonPressEvent", self._on_press)
        self.plot.iren.add_observer("LeftButtonReleaseEvent", self._on_release)
        # ---- droite : esquisse et outils
        right = QtWidgets.QVBoxLayout()
        form = QtWidgets.QFormLayout()
        self.depth = QtWidgets.QDoubleSpinBox(decimals=1, minimum=0.2, maximum=50, singleStep=0.5, value=3.0)
        self.depth.setToolTip("Épaisseur du casing prise sous la face de contact pour tracer le contour "
                              "(en général l'épaisseur du liner)")
        self.depth.valueChanged.connect(lambda: self.regenerate())
        form.addRow("Tranche prise sous la face (mm)", self.depth)
        right.addLayout(form)
        self.editor = SketchEditor()
        self.editor.changed.connect(self._edited)
        right.addWidget(self.editor, 1)
        tools = QtWidgets.QGridLayout()
        b = QtWidgets.QPushButton("Tourner de 90°")
        b.clicked.connect(self.rotate)
        tools.addWidget(b, 0, 0)
        b = QtWidgets.QPushButton("Simplifier")
        b.setToolTip("Retire les points inutiles (écart 0,2 mm)")
        b.clicked.connect(lambda: self._set(C.clean(self.editor.pts, 0.2)))
        tools.addWidget(b, 0, 1)
        b = QtWidgets.QPushButton("Réinitialiser")
        b.setToolTip("Revenir à l'esquisse générée depuis le STEP")
        b.clicked.connect(lambda: self._set(self.base) if self.base is not None else None)
        tools.addWidget(b, 0, 2)
        b = QtWidgets.QPushButton("Recentrer la vue")
        b.clicked.connect(self.editor.fit)
        tools.addWidget(b, 0, 3)
        self.grow = QtWidgets.QDoubleSpinBox(decimals=2, minimum=-10, maximum=10, singleStep=0.1)
        tools.addWidget(QtWidgets.QLabel("Agrandir de (mm)"), 1, 0)
        tools.addWidget(self.grow, 1, 1)
        b = QtWidgets.QPushButton("Appliquer")
        b.clicked.connect(self.apply_grow)
        tools.addWidget(b, 1, 2)
        self.rL = QtWidgets.QDoubleSpinBox(decimals=1, minimum=1, maximum=200, value=27)
        self.rW = QtWidgets.QDoubleSpinBox(decimals=1, minimum=1, maximum=200, value=18)
        self.rR = QtWidgets.QDoubleSpinBox(decimals=1, minimum=0, maximum=100, value=3)
        rr = QtWidgets.QHBoxLayout()
        for lab, w in (("long.", self.rL), ("larg.", self.rW), ("rayon", self.rR)):
            rr.addWidget(QtWidgets.QLabel(lab))
            rr.addWidget(w)
        tools.addWidget(QtWidgets.QLabel("Rectangle arrondi"), 2, 0)
        tools.addLayout(rr, 2, 1, 1, 2)
        b = QtWidgets.QPushButton("Remplacer")
        b.setToolTip("Remplace l'esquisse par un rectangle arrondi (longueur le long du bras)")
        b.clicked.connect(lambda: self._set(C.rounded_rect(self.rL.value(), self.rW.value(), self.rR.value())))
        tools.addWidget(b, 2, 3)
        right.addLayout(tools)
        row = QtWidgets.QHBoxLayout()
        row.addStretch(1)
        self.btn_ok = QtWidgets.QPushButton("Utiliser cette esquisse")
        self.btn_ok.setStyleSheet("font-weight:bold;padding:5px")
        self.btn_ok.clicked.connect(self.use)
        self.btn_ok.setEnabled(False)
        row.addWidget(self.btn_ok)
        b = QtWidgets.QPushButton("Fermer")
        b.clicked.connect(self.close)
        row.addWidget(b)
        right.addLayout(row)
        h.addLayout(right, 2)
        if state:
            self.restore(state)

    # ---------------------------------------------------------------- STEP
    def open_step(self):
        p, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Casing EMG", "", "STEP (*.step *.stp)")
        if p:
            self.load(p)

    def load(self, path, keep=False):
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
        try:
            self.cas = C.read_casing(path)
        except Exception as e:      # noqa: BLE001
            QtWidgets.QApplication.restoreOverrideCursor()
            QtWidgets.QMessageBox.critical(self, "Casing", f"Lecture impossible : {e}")
            return
        QtWidgets.QApplication.restoreOverrideCursor()
        self.path = str(path)
        V, F = self.cas["V"], self.cas["F"]
        self.file_lab.setText(f"{Path(path).name} — {np.ptp(V[:, 0]):.1f} × {np.ptp(V[:, 1]):.1f} × "
                              f"{np.ptp(V[:, 2]):.1f} mm")
        self.mesh = pv.PolyData(V, np.hstack([np.full((len(F), 1), 3), F]).ravel())
        self.plot.clear()
        self.plot.add_axes()
        self._draw()
        self.plot.reset_camera()
        if not keep:
            self.normal, self.fid = None, None
            self.editor.set_data(None, None)
            self.btn_ok.setEnabled(False)
            self.hint.setText("Choisir la vue qui montre la face de contact (+X … −Z), ou « cliquer la face ».")

    def _draw(self):
        if self.cas is None:
            return
        col = np.tile(np.array([[175, 185, 198]], np.uint8), (len(self.cas["F"]), 1))
        if self.normal is not None:
            e1, e2, c = C._frame(self.normal)
            L = self.cas["V"] @ np.stack([e1, e2, c], 1)
            href = (L[np.unique(self.cas["F"][self.cas["fid"] == self.fid]), 2].max() if self.fid is not None
                    else L[:, 2].max())
            tri_h = L[self.cas["F"], 2].min(1)
            col[tri_h >= href - self.depth.value() - 1e-6] = [240, 140, 50]
            if self.fid is not None:
                col[self.cas["fid"] == self.fid] = [214, 40, 40]
        self.mesh.cell_data["c"] = col
        self.plot.add_mesh(self.mesh, name="casing", scalars="c", rgb=True, show_edges=False, smooth_shading=False)
        self.picker.InitializePickList()
        self.picker.AddPickList(self.plot.renderer.actors["casing"])
        self.picker.PickFromListOn()
        self.plot.render()

    def choose(self, normal, fid):
        if self.cas is None:
            self.hint.setText("Ouvrir d'abord le STEP du casing.")
            return
        self.normal, self.fid = np.asarray(normal, float), fid
        if fid is None:
            self.plot.view_vector(self.normal)
            self.plot.reset_camera()
        self.regenerate(first=True)

    def regenerate(self, first=False):
        if self.cas is None or self.normal is None:
            return
        try:
            sk = C.sketch_from_casing(self.cas, self.normal, self.depth.value(), self.fid)
        except ValueError as e:
            self.hint.setText(str(e))
            return
        self.base = sk["pts"]
        self.editor.set_data(sk["pts"], sk["silhouette"], fit=True)
        L, W = C.size(sk["pts"])
        self.rL.setValue(round(L, 1))
        self.rW.setValue(round(W, 1))
        self.btn_ok.setEnabled(True)
        self.hint.setText("En orange : tranche du casing prise pour l'esquisse" +
                          (" (en rouge : la face cliquée)." if self.fid is not None else ".") +
                          " L'esquisse est modifiable à droite.")
        self._draw()

    # ---------------------------------------------------------------- clic sur une face
    def _on_press(self, *_):
        self._press = (self.plot.iren.get_event_position(), time.time()) if self.btn_pick.isChecked() else None

    def _on_release(self, *_):
        if not self._press:
            return
        (x0, y0), t0 = self._press
        x, y = self.plot.iren.get_event_position()
        self._press = None
        if abs(x - x0) + abs(y - y0) > 5 or time.time() - t0 > 0.6:
            return
        if not self.picker.Pick(x, y, 0, self.plot.renderer) or self.picker.GetCellId() < 0:
            return
        fid = int(self.cas["fid"][self.picker.GetCellId()])
        self.btn_pick.setChecked(False)
        try:
            self.choose(C.face_normal(self.cas, fid), fid)
        except ValueError as e:
            self.hint.setText(str(e))

    # ---------------------------------------------------------------- édition
    def _set(self, pts):
        if pts is None:
            return
        self.editor.set_data(C.clean(pts, 0.0), fit=False)
        self._edited()

    def _edited(self):
        self.btn_ok.setEnabled(self.editor.pts is not None and len(self.editor.pts) >= 3)

    def rotate(self):
        if self.editor.pts is not None:
            self._set(self.editor.pts @ np.array([[0, 1], [-1, 0]], float))     # 90° (sens horaire)
            self.editor.fit()

    def apply_grow(self):
        if self.editor.pts is not None and abs(self.grow.value()) > 1e-9:
            try:
                self._set(C.offset(self.editor.pts, self.grow.value()))
            except ValueError as e:
                self.hint.setText(str(e))

    def use(self):
        pts = C.clean(self.editor.pts, 0.0)
        self.applied.emit(dict(step=self.path, normale=None if self.normal is None else self.normal.tolist(),
                               profondeur=self.depth.value(), face=self.fid, esquisse=pts.tolist()))
        self.hint.setText("Esquisse transmise à la fenêtre principale.")

    def restore(self, st):
        if st.get("step") and Path(st["step"]).exists():
            self.load(st["step"], keep=True)
            if st.get("normale") is not None:
                self.normal = np.asarray(st["normale"], float)
                self.fid = st.get("face")
                self.depth.blockSignals(True)
                self.depth.setValue(st.get("profondeur", 3.0))
                self.depth.blockSignals(False)
                try:
                    self.base = C.sketch_from_casing(self.cas, self.normal, self.depth.value(), self.fid)["pts"]
                    sil = C.sketch_from_casing(self.cas, self.normal, self.depth.value(), self.fid)["silhouette"]
                except ValueError:
                    sil = None
                self.editor.set_data(st.get("esquisse"), sil)
                self._draw()
        elif st.get("esquisse"):
            self.editor.set_data(st["esquisse"], None)
        self._edited()
