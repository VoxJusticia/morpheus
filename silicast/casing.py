"""Casings EMG : esquisse de la face de contact, placement autour du bras, surépaisseur du moule.

Principe
  - Le casing (STEP) est vu depuis sa face de contact (une des 6 vues, ou la face cliquée) :
    l'esquisse est le contour de la partie du casing comprise dans une tranche de `profondeur`
    mm sous la face de contact, projeté sur ce plan. Elle est ensuite modifiable à la main.
    Repère de l'esquisse : y = grand axe du casing (posé le long du bras), x = autour du bras.
  - Placement : anneaux autour de l'axe du moignon, le premier à `casingFirst` mm du pli du
    coude (point cliqué sur la peau), mesuré le long de l'axe ; angle 0° = côté du pli du coude.
    Chaque casing est posé sur la peau, orienté selon la normale moyenne sous son empreinte.
  - Les casings qui tombent dans une zone à éviter sont replacés (même anneau d'abord, puis les
    autres) en respectant l'écart et l'angle minimaux ; erreur seulement si c'est impossible.
  - Moule : l'esquisse est extrudée depuis la coque vers la peau et s'arrête à `casingGap` mm
    du noyau (fond plat) : la coque garde ce plot, le silicone n'y laisse qu'un film à découper.
    Le liner exporté (CAO) est, lui, percé de part en part.
"""
from __future__ import annotations

import numpy as np
import shapely
from shapely.geometry import Polygon
from scipy.spatial import cKDTree

EDGE = 2.0          # marge minimale entre une empreinte et le plan de coupe (mm)
RES = 1.0           # pas angulaire des positions de repli (°)


# =================================================================== lecture du STEP du casing
def read_casing(path, defl=0.05):
    """STEP du casing -> dict(V, F, fid, nf) : triangles avec l'indice de la face CAO d'origine."""
    from OCP.STEPControl import STEPControl_Reader
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
    from OCP.TopoDS import TopoDS
    from OCP.BRep import BRep_Tool
    from OCP.TopLoc import TopLoc_Location
    r = STEPControl_Reader()
    if r.ReadFile(str(path)) != IFSelect_RetDone:
        raise IOError(f"Lecture STEP impossible : {path}")
    r.TransferRoots()
    shape = r.OneShape()
    BRepMesh_IncrementalMesh(shape, defl, False, 0.3, True)
    Vs, Fs, ids, off, k = [], [], [], 0, 0
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        face = TopoDS.Face(ex.Current())
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face, loc)
        if tri is not None:
            tr = loc.Transformation()
            pts = np.array([[*(lambda p: (p.X(), p.Y(), p.Z()))(tri.Node(i).Transformed(tr))]
                            for i in range(1, tri.NbNodes() + 1)])
            t = np.array([tri.Triangle(i).Get() for i in range(1, tri.NbTriangles() + 1)], np.int64) - 1
            if face.Orientation() == TopAbs_REVERSED:
                t = t[:, ::-1]
            Vs.append(pts)
            Fs.append(t + off)
            ids.append(np.full(len(t), k))
            off += len(pts)
        k += 1
        ex.Next()
    if not Vs:
        raise ValueError("Le STEP du casing ne contient aucune face")
    return dict(V=np.vstack(Vs), F=np.vstack(Fs), fid=np.concatenate(ids), nf=k)


def tri_normals(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    return n                    # longueur = 2 × aire


def face_normal(cas, fid):
    """Normale extérieure moyenne (pondérée par l'aire) d'une face CAO du casing."""
    n = tri_normals(cas["V"], cas["F"][cas["fid"] == fid]).sum(0)
    ln = np.linalg.norm(n)
    if ln < 1e-12:
        raise ValueError("face sans normale définie")
    return n / ln


def _frame(c):
    c = np.asarray(c, float) / np.linalg.norm(c)
    a = np.array([1.0, 0, 0]) if abs(c[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = np.cross(a, c)
    e1 /= np.linalg.norm(e1)
    return e1, np.cross(c, e1), c


def sketch_from_casing(cas, normal, depth=3.0, fid=None):
    """Esquisse générique : contour de la tranche de `depth` mm sous la face de contact (normale
    extérieure `normal`), projetée sur son plan, trous bouchés. Si fid est donné, la tranche part
    de cette face, sinon du point le plus saillant dans la direction `normal`.
    Renvoie dict(pts (N, 2) dans le repère esquisse, silhouette (M, 2) du casing entier, rot)."""
    from .moule import clip_above
    e1, e2, c = _frame(normal)
    R = np.stack([e1, e2, c], 1)
    L = cas["V"] @ R                        # coordonnées (e1, e2, hauteur selon la normale)
    F = cas["F"]
    if fid is not None:
        href = float(L[np.unique(F[cas["fid"] == fid]), 2].max())
    else:
        href = float(L[:, 2].max())
    Vc, Fc, _ = clip_above(L, F, href - depth)
    prof = _projection(Vc, Fc)
    if prof.is_empty:
        raise ValueError("tranche vide : face de contact mal choisie")
    sil = _projection(L, F)
    # grand axe (rectangle minimal) -> axe y de l'esquisse ; centre du rectangle à l'origine
    rect = np.array(prof.minimum_rotated_rectangle.exterior.coords)[:4]
    ed = rect[1] - rect[0], rect[2] - rect[1]
    lng = ed[0] if np.linalg.norm(ed[0]) >= np.linalg.norm(ed[1]) else ed[1]
    ang = np.arctan2(lng[0], lng[1])        # rotation qui amène le grand axe sur +y
    ctr = rect.mean(0)
    rot = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
    pts = (np.array(prof.exterior.coords)[:-1] - ctr) @ rot.T
    sil_pts = (np.array(sil.exterior.coords)[:-1] - ctr) @ rot.T
    return dict(pts=clean(pts), silhouette=sil_pts, depth=float(depth), normal=c.tolist())


def _projection(V, F):
    if not len(F):
        return Polygon()
    tri = np.stack([V[F[:, 0], :2], V[F[:, 1], :2], V[F[:, 2], :2]], 1)
    e, f = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    a = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0])
    tri = tri[a > 1e-10]
    u = shapely.union_all(shapely.polygons(tri), grid_size=1e-5).buffer(1e-4).buffer(-1e-4)
    if u.is_empty:
        return Polygon()
    if u.geom_type != "Polygon":
        u = max(shapely.get_parts(u), key=lambda g: g.area)
    return Polygon(u.exterior)


# =================================================================== esquisse : outils d'édition
def clean(pts, tol=0.02):
    """Polygone simple, sens trigonométrique, points inutiles retirés (tolérance mm)."""
    p = Polygon(np.asarray(pts, float))
    if not p.is_valid:
        p = p.buffer(0)
        if p.geom_type != "Polygon":
            p = max(shapely.get_parts(p), key=lambda g: g.area)
    p = shapely.orient_polygons(Polygon(p.exterior).simplify(tol, preserve_topology=True))
    return np.array(p.exterior.coords)[:-1]


def offset(pts, d):
    if abs(d) < 1e-9:
        return np.asarray(pts, float)
    g = Polygon(pts).buffer(d, quad_segs=8, join_style="round")
    if g.is_empty:
        raise ValueError("esquisse vide après décalage")
    if g.geom_type != "Polygon":
        g = max(shapely.get_parts(g), key=lambda q: q.area)
    return clean(np.array(g.exterior.coords)[:-1], 0.01)


def rounded_rect(L, W, r):
    """Rectangle arrondi centré : L le long du bras (y), W autour (x), rayon r."""
    r = max(0.0, min(r, L / 2 - 1e-3, W / 2 - 1e-3))
    b = shapely.box(-W / 2 + r, -L / 2 + r, W / 2 - r, L / 2 - r)
    g = b.buffer(r, quad_segs=8) if r > 0 else shapely.box(-W / 2, -L / 2, W / 2, L / 2)
    return clean(np.array(g.exterior.coords)[:-1], 0.005)


def size(pts):
    p = np.asarray(pts, float)
    return float(np.ptp(p[:, 1])), float(np.ptp(p[:, 0]))      # (le long du bras, autour)


# =================================================================== placement autour du bras
def vertex_normals(V, F):
    n = tri_normals(V, F)
    vn = np.zeros_like(V)
    for k in range(3):
        np.add.at(vn, F[:, k], n)
    ln = np.linalg.norm(vn, axis=1, keepdims=True)
    return vn / np.where(ln > 0, ln, 1)


def _angdiff(a, b):
    d = (np.asarray(a, float) - np.asarray(b, float)) % 360
    return np.minimum(d, 360 - d)


class Placer:
    """Placement des casings sur la peau (repère de travail, Z vers le haut, coupe à zcut)."""

    def __init__(self, V, F, zcut, axis=None, vn=None, log=None):
        from .nurbs import Axis
        self.V, self.F = np.asarray(V, float), np.asarray(F, np.int64)
        self.zcut = float(zcut)
        self.ax = axis or Axis(self.V, self.F, self.zcut, log=log or (lambda *a: None))
        self.vn = vertex_normals(self.V, self.F) if vn is None else vn
        self.kd = cKDTree(self.V)
        z0, zs = self.zcut + 1.0, self.ax.zs
        if zs <= z0 + 5:
            raise ValueError("moignon trop court au-dessus de la coupe pour y poser des casings")
        zz = np.linspace(z0, zs, 1500)
        xy = self.ax.c(zz)
        P = np.c_[xy, zz]
        self.zz, self.axP = zz, P
        self.s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]

    def tangent(self, z):
        h = 0.5
        z = min(max(z, self.zz[0] + h), self.zz[-1] - h)
        a, b = np.r_[self.ax.c(z - h), z - h], np.r_[self.ax.c(z + h), z + h]
        t = b - a
        return t / np.linalg.norm(t)

    # ---------------------------------------------------------------- calcul complet
    def plan(self, sketch, elbow, p, skip=None):
        """Placement. L'anneau est d'abord recalé pour que le bord des casings le plus proche du coude soit
        à casingFirst (le casing suit la normale de la peau : son bord n'est pas à une demi-longueur de
        l'anneau), puis les casings sont placés ; recalage final si un casing replacé descend plus bas."""
        first = float(p.get("casingFirst", 30))
        extra = 0.0
        for _ in range(5):
            res = self._plan(sketch, elbow, p, skip, extra, solve=False)
            if res is not None:
                return res
            cs = [c for c in (self.cand(0, a) for a in self._req) if "P" in c]
            if not cs:
                break
            err = first - self.edge_distance(cs, elbow)
            if abs(err) < 0.05:
                break
            extra += err
        res = self._plan(sketch, elbow, p, skip, extra, solve=True)
        if res["casings"] and not res["erreur"]:
            err = first - self.edge_distance(res["casings"], elbow)
            if err > 0.05:
                res = self._plan(sketch, elbow, p, skip, extra + err, solve=True)
        if res["casings"] and not res["erreur"]:
            res["bord_coude_mm"] = round(self.edge_distance(res["casings"], elbow), 2)
            res["texte"] += f" ; bord côté coude à {res['bord_coude_mm']:.1f} mm du pli du coude"
        return res

    def edge_distance(self, casings, elbow):
        """Plus petite distance, le long de l'axe, entre le pli du coude et le contour des casings du
        premier anneau."""
        ke = int(np.argmin(np.linalg.norm(self.axP - np.asarray(elbow, float), axis=1)))
        B = np.vstack([c["B"] for c in casings if c["ri"] == 0])
        tree = cKDTree(self.axP)
        # station de chaque point du contour : point de l'axe le plus proche dans le plan normal (approché
        # par la projection sur la tangente locale)
        k = tree.query(B)[1]
        t = np.array([self.tangent(z) for z in self.zz[k]])
        sB = self.s[k] + np.einsum("ij,ij->i", B - self.axP[k], t)
        return float(np.min(np.abs(sB - self.s[ke])))

    def _plan(self, sketch, elbow, p, skip, extra, solve=True):
        """sketch : (N, 2) ; elbow : point du pli du coude ; p : paramètres (casing*) ;
        skip : masque des sommets dans les zones à éviter. Renvoie dict(casings, demandes, deplaces,
        erreur, texte)."""
        self.sk = np.asarray(offset(sketch, float(p.get("casingGrow", 0) or 0)), float)
        self.poly = Polygon(self.sk)
        self.rmax = float(np.linalg.norm(self.sk, axis=1).max())
        B = np.array(self.poly.exterior.segmentize(1.0).coords)[:-1]
        self.B2 = B
        self.skip = np.zeros(len(self.V), bool) if skip is None else np.asarray(skip, bool)
        self.min_gap = max(0.0, float(p.get("casingMinGap", 0) or 0))
        self.min_ang = max(0.0, float(p.get("casingMinAngle", 0) or 0))
        N = int(round(p.get("casingN", 0) or 0))
        R = 1 if p.get("casingOneRing", 1) else int(round(p.get("casingRings", 1) or 0))
        if N < 1 or R < 1:
            return dict(casings=[], demandes=0, deplaces=0, erreur=None, texte="aucun casing demandé")
        a0 = float(p.get("casingAngle0", 0) or 0)
        if p.get("casingSpread", "nombre") == "pas":
            req = [a0 + k * float(p.get("casingAngleStep", 0) or 0) for k in range(N)]
        else:
            req = [a0 + k * 360.0 / N for k in range(N)]
        req = [a % 360 for a in req]
        self.mode = p.get("casingSpread", "nombre")
        # station du pli du coude sur l'axe, sens vers le bout le plus éloigné
        e = np.asarray(elbow, float)
        ke = int(np.argmin(np.linalg.norm(self.axP - e, axis=1)))
        se = self.s[ke]
        sg = 1.0 if self.s[-1] - se >= se else -1.0
        self.rings = []
        err = []
        # casingFirst : du pli du coude au BORD du casing côté coude (l'esquisse a son axe y le long du bras,
        # orienté du coude vers le bout) ; le centre de l'anneau est donc plus loin d'une demi-longueur
        half = max(0.0, -float(self.sk[:, 1].min())) + extra
        self._extra = extra
        for r in range(R):
            st = se + sg * (float(p.get("casingFirst", 30)) + half + r * float(p.get("casingRingPitch", 30)))
            if not (self.s[0] <= st <= self.s[-1]):
                err.append(f"anneau {r + 1} (centre à {abs(st - se):.0f} mm du pli du coude) : hors du moignon "
                           f"(entre la coupe et le début du bout arrondi)")
                continue
            z = float(np.interp(st, self.s, self.zz))
            A = np.r_[self.ax.c(z), z]
            t = self.tangent(z) * sg
            u0 = e - A
            u0 -= (u0 @ t) * t
            if np.linalg.norm(u0) < 1e-6:
                u0 = np.array([1.0, 0, 0]) - t[0] * t
            u0 /= np.linalg.norm(u0)
            b = np.cross(t, u0)
            from .nurbs import _plane_segments
            segs = _plane_segments(self.V, self.F, A, t, u0, b)
            self.rings.append(dict(k=r, A=A, t=t, u0=u0, b=b, segs=segs, z=z, dist=abs(st - se)))
        if err:
            return dict(casings=[], demandes=N * R, deplaces=0, erreur=" ; ".join(err), texte="")
        self._cache = {}
        self._dfwd = {}
        self._req = req
        if not solve:
            return None
        placed = {}
        carry = 0
        for ri in range(len(self.rings)):
            sol = self._solve(ri, N + carry, req, placed)
            placed[ri] = sol
            carry = N + carry - len(sol)
        for ri in range(len(self.rings) - 2, -1, -1):       # reste : anneaux précédents
            if carry <= 0:
                break
            others = {k: v for k, v in placed.items() if k != ri}
            sol = self._solve(ri, len(placed[ri]) + carry, req, others)
            if len(sol) > len(placed[ri]):
                carry -= len(sol) - len(placed[ri])
                placed[ri] = sol
        out = [c for ri in sorted(placed) for c in placed[ri]]
        moved = sum(1 for c in out if c["ring"] >= len(self.rings) or
                    min(_angdiff(c["angle"], req)) > 1e-6) if out else 0
        n_req = N * R
        if len(out) < n_req:
            lim = []
            if self.min_gap > 0:
                lim.append(f"écart minimal {self.min_gap:g} mm")
            if self.min_ang > 0:
                lim.append(f"angle minimal {self.min_ang:g}°")
            return dict(casings=out, demandes=n_req, deplaces=moved,
                        erreur=(f"impossible de placer les {n_req} casings : {len(out)} au plus "
                                f"({', '.join(lim) or 'sans chevauchement'}, hors zones à éviter, au moins "
                                f"{EDGE:g} mm au-dessus de la coupe). Réduire le nombre ou les écarts, ou "
                                f"ajouter un anneau."), texte="")
        txt = f"{len(out)} casing(s) placé(s) sur {len(self.rings)} anneau(x)"
        if moved:
            txt += f", dont {moved} replacé(s) (zone à éviter ou écart minimal)"
        return dict(casings=out, demandes=n_req, deplaces=moved, erreur=None, texte=txt)

    # ---------------------------------------------------------------- une position
    def cand(self, ri, th):
        key = (ri, round(float(th) % 360, 6))
        c = self._cache.get(key)
        if c is not None:
            return c
        from .nurbs import _ray_hits
        rg = self.rings[ri]
        a = np.radians(th)
        d = np.cos(a) * rg["u0"] + np.sin(a) * rg["b"]
        r, _ = _ray_hits(rg["segs"], np.array([[np.cos(a), np.sin(a)]]))
        if not np.isfinite(r[0]):
            c = dict(valid=False, raison="pas de peau dans cette direction")
            self._cache[key] = c
            return c
        P = rg["A"] + r[0] * d
        idx = np.array(self.kd.query_ball_point(P, self.rmax + 3.0), np.int64)
        X = self.V[idx]
        near = np.linalg.norm(X - P, axis=1) < self.rmax
        n = self.vn[idx[near]].sum(0) if near.any() else d
        if n @ d < 0:
            n = -n
        n /= np.linalg.norm(n)
        v = rg["t"] - (rg["t"] @ n) * n
        v /= np.linalg.norm(v)
        w = np.cross(v, n)
        loc = (X - P) @ np.stack([w, v, n], 1)
        inside = shapely.contains_xy(self.poly, loc[:, 0], loc[:, 1]) & (np.abs(loc[:, 2]) < 15)
        raison = None
        if inside.sum() < 3:
            raison = "empreinte hors de la peau"
        elif X[inside, 2].min() < self.zcut + EDGE:
            raison = "trop près de la coupe"
        elif self.skip[idx[inside]].any():
            raison = "dans une zone à éviter"
        hmax = float(loc[inside, 2].max()) if inside.any() else 0.0     # point le plus haut sous l'empreinte
        c = dict(ring=rg["k"], ri=ri, angle=float(th) % 360, P=P, n=n, v=v, w=w, valid=raison is None, hmax=hmax,
                 raison=raison, B=P + self.B2[:, :1] * w + self.B2[:, 1:] * v, under=idx[inside])
        self._cache[key] = c
        return c

    def _skin_pts(self, c):
        """Empreinte posée sur la peau : arbre des sommets couverts + contour ramené sur la peau (en cache),
        et ce contour seul."""
        t = c.get("_tree")
        if t is None:
            Bd = self.V[self.kd.query(c["B"])[1]]
            c["_Bd"] = Bd
            t = c["_tree"] = cKDTree(np.vstack([self.V[c["under"]], Bd]))
        return t, c["_Bd"]

    def gap(self, a, b, bound=np.inf):
        """Écart entre deux empreintes (mm), mesuré en 3D sur la peau (0 si elles se recouvrent).
        (Une projection dans le plan tangent confondait deux casings longs placés face à face.)"""
        if np.linalg.norm(a["P"] - b["P"]) > 2 * self.rmax + self.min_gap + 2:
            return np.inf
        # contour de b contre la surface couverte par a : ~0 si les empreintes se recouvrent
        ta, _ = self._skin_pts(a)
        _, Bb = self._skin_pts(b)
        # bound : au-delà, la valeur exacte est inutile (recherche bornée, bien plus rapide)
        return float(ta.query(Bb, k=1, distance_upper_bound=bound)[0].min())

    def ok_pair(self, a, b):
        if a["ri"] == b["ri"] and self.min_ang > 0 and _angdiff(a["angle"], b["angle"]) < self.min_ang - 1e-9:
            return False
        g = self.gap(a, b, bound=self.min_gap + 1e-3)
        return g >= self.min_gap and g > 1e-6

    def dfwd(self, ri, k):
        """Plus petit écart angulaire (pas de RES) vers l'avant pour qu'un voisin soit admissible."""
        key = (ri, k)
        if key in self._dfwd:
            return self._dfwd[key]
        n = int(round(360 / RES))
        a = self.cand(ri, k * RES)

        def good(d):
            b = self.cand(ri, ((k + d) % n) * RES)
            if "P" not in b:
                return True
            return self.ok_pair(a, b)
        lo, hi = 1, n // 2
        if not good(hi):
            res = n                        # un seul casing possible sur cet anneau autour de cette position
        else:
            while lo < hi:
                m = (lo + hi) // 2
                if good(m):
                    hi = m
                else:
                    lo = m + 1
            res = lo
        res = max(res, int(np.ceil(self.min_ang / RES - 1e-9)))
        self._dfwd[key] = res
        return res

    # ---------------------------------------------------------------- un anneau
    def _solve(self, ri, n, req, others):
        fixed = [c for v in others.values() for c in v]
        if n <= 0:
            return []

        def free(c):
            return c["valid"] and all(self.ok_pair(c, f) for f in fixed)
        # 1. disposition demandée, telle quelle
        if n == len(req):
            cs = [self.cand(ri, a) for a in req]
            if all(free(c) for c in cs) and all(self.ok_pair(cs[i], cs[j]) for i in range(n)
                                                 for j in range(i + 1, n)):
                return cs
            # 2. mode « pas » : même pas angulaire, bloc décalé le moins possible
            if self.mode == "pas":
                for o in [s * d for d in np.arange(RES, 180 + RES, RES) for s in (1, -1)]:
                    cs = [self.cand(ri, a + o) for a in req]
                    if all(free(c) for c in cs) and all(self.ok_pair(cs[i], cs[j]) for i in range(n)
                                                         for j in range(i + 1, n)):
                        return cs
        # 3. répartition la plus régulière possible sur l'arc libre (écart angulaire maximal)
        ng = int(round(360 / RES))
        valid = np.array([free(self.cand(ri, k * RES)) for k in range(ng)])
        vk = np.flatnonzero(valid)
        if not len(vk):
            return []
        for m in range(n, 0, -1):
            sols = self._maxmin(ri, m, valid, vk)
            if sols:
                def cost(pos):
                    return float(sum(min(_angdiff(q * RES, req)) for q in pos))
                best = min(sols, key=cost)
                return [self.cand(ri, q * RES) for q in best]
        return []

    def _maxmin(self, ri, m, valid, vk):
        ng = len(valid)

        def place(delta):
            out = []
            for st in vk:
                pos = [int(st)]
                ok = True
                while len(pos) < m:
                    last = pos[-1]
                    need = max(delta, self.dfwd(ri, last))
                    k = last + need
                    while k < st + ng and not valid[k % ng]:
                        k += 1
                    if k >= st + ng:
                        ok = False
                        break
                    pos.append(k)
                if not ok:
                    continue
                if m > 1 and (st + ng - pos[-1]) < max(delta, self.dfwd(ri, pos[-1] % ng)):
                    continue
                out.append([q % ng for q in pos])
            return out
        lo, hi, best = 1, max(1, ng // m), []
        while lo <= hi:
            mid = (lo + hi) // 2
            s = place(mid)
            if s:
                best, lo = s, mid + 1
            else:
                hi = mid - 1
        return best


def placement_info(c):
    """Casing placé -> dict JSON (repère de travail)."""
    return dict(anneau=int(c["ring"]) + 1, angle=round(float(c["angle"]), 2), P=c["P"].tolist(),
                n=c["n"].tolist(), v=c["v"].tolist(), w=c["w"].tolist())


# =================================================================== solides du moule
def _planar_prism(pts3, vec):
    from OCP.gp import gp_Pnt, gp_Vec
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace
    from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
    mp = BRepBuilderAPI_MakePolygon()
    for q in pts3:
        mp.Add(gp_Pnt(*map(float, q)))
    mp.Close()
    f = BRepBuilderAPI_MakeFace(mp.Wire(), True).Face()
    return BRepPrimAPI_MakePrism(f, gp_Vec(*map(float, vec))).Shape()


def _grid_mesh(poly, step=1.0):
    """Triangulation 2D d'un polygone : contour rééchantillonné (~0,7 × step, points trop proches
    fusionnés) + grille intérieure tenue à distance du bord, Delaunay, triangles extérieurs retirés.
    Renvoie (P2 (n, 2), T (m, 3) sens direct, boucle de bord orientée)."""
    from scipy.spatial import Delaunay
    from .moule import boundary_loops
    # contour rééchantillonné ; chaque côté est très légèrement bombé vers l'extérieur (2 µm) : sans
    # points alignés, la triangulation de Delaunay n'a pas de triangles plats sur les côtés droits
    C0 = np.array(shapely.orient_polygons(Polygon(poly.exterior)).exterior.coords)[:-1]
    ring = []
    for k in range(len(C0)):
        a_, b_ = C0[k], C0[(k + 1) % len(C0)]
        ln = float(np.linalg.norm(b_ - a_))
        nseg = max(1, int(np.ceil(ln / (0.7 * step))))
        out = np.array([b_[1] - a_[1], a_[0] - b_[0]]) / max(ln, 1e-12)
        for t in np.arange(nseg) / nseg:
            ring.append(a_ + t * (b_ - a_) + 4 * 0.002 * t * (1 - t) * out)
    ring = np.array(ring)
    keep = [0]
    for k in range(1, len(ring)):
        if np.linalg.norm(ring[k] - ring[keep[-1]]) > 0.25 * step:
            keep.append(k)
    if np.linalg.norm(ring[keep[-1]] - ring[0]) <= 0.25 * step:
        keep.pop()
    ring = ring[keep]
    x0, y0, x1, y1 = poly.bounds
    gx, gy = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(y0 + step / 2, y1, step))
    g = np.c_[gx.ravel(), gy.ravel()]
    inner = poly.buffer(-0.6 * step)
    g = g[shapely.contains_xy(inner, g[:, 0], g[:, 1])] if not inner.is_empty else g[:0]
    P2 = np.vstack([ring, g])
    T = Delaunay(P2).simplices
    c = P2[T].mean(1)
    T = T[shapely.contains_xy(Polygon(ring), c[:, 0], c[:, 1])]
    a = P2[T]
    cr = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0])
    T = np.where((cr < 0)[:, None], T[:, ::-1], T)
    loops = boundary_loops(T)
    if len(loops) != 1 or len(loops[0]) != len(ring):
        raise ValueError("esquisse trop découpée pour être maillée : la simplifier (fenêtre du casing)")
    return P2, T, np.array(loops[0])


def _ray_heights(O2, P, n, w, v, Vs, Fs):
    """Hauteur (selon n) de la peau sous chaque point (x, y) du repère du casing : plus haute
    intersection d'un rayon parallèle à n avec les triangles (Vs, Fs). nan si aucun."""
    A, B, Cc = (np.asarray(Vs[Fs[:, k]], float) - P for k in range(3))
    R = np.stack([w, v, n], 1)
    A, B, Cc = A @ R, B @ R, Cc @ R            # repère local (x, y, h)
    out = np.full(len(O2), np.nan)
    e1, e2 = B - A, Cc - A
    for i0 in range(0, len(O2), 256):
        o = O2[i0:i0 + 256]
        # rayon vertical (direction h) : barycentriques dans le plan (x, y)
        den = e1[None, :, 0] * e2[None, :, 1] - e1[None, :, 1] * e2[None, :, 0]
        ok = np.abs(den) > 1e-14
        den = np.where(ok, den, 1.0)
        dx = o[:, None, 0] - A[None, :, 0]
        dy = o[:, None, 1] - A[None, :, 1]
        u = (dx * e2[None, :, 1] - dy * e2[None, :, 0]) / den
        t = (e1[None, :, 0] * dy - e1[None, :, 1] * dx) / den
        hit = ok & (u >= -1e-9) & (t >= -1e-9) & (u + t <= 1 + 1e-9)
        h = A[None, :, 2] + u * e1[None, :, 2] + t * e2[None, :, 2]
        h = np.where(hit, h, -np.inf).max(1)
        h[~np.isfinite(h)] = np.nan
        out[i0:i0 + 256] = h
    return out


def mold_solids(casings, sketch, skin_V, skin_F, T_of, gap, log=print, step=1.0):
    """casings : liste de dict(P, n, v, w) dans le repère moule ; sketch : (N, 2) (déjà agrandie) ;
    skin_V, skin_F : peau du noyau (maillage) ; T_of(points) : épaisseur de silicone locale.
    Plot = esquisse extrudée depuis la coque vers la peau, arrêtée à `gap` du noyau en tout point
    (fond qui suit la peau). Renvoie (plots, trous, infos) : plots à retirer de la cavité (le moule
    les garde), trous droits à retirer du liner exporté."""
    from .io_occ import mesh_to_solid, signed_volume
    from .offset import point_mesh_distance
    sk = np.asarray(sketch, float)
    poly = Polygon(sk)
    rmax = float(np.linalg.norm(sk, axis=1).max())
    P2, T2, loop = _grid_mesh(poly, step)
    cent = skin_V[skin_F].mean(1)
    ctree = cKDTree(cent)
    plots, holes, infos = [], [], []
    for k, c in enumerate(casings):
        P, n, v, w = (np.asarray(c[q], float) for q in ("P", "n", "v", "w"))
        ti = np.array(ctree.query_ball_point(P, rmax + 6), np.int64)
        ti = ti[np.abs((cent[ti] - P) @ n) < 25]
        hs = _ray_heights(P2, P, n, w, v, skin_V, skin_F[ti])
        if np.isnan(hs).any():
            raise ValueError(f"casing {k + 1} : empreinte en partie hors de la peau")
        zb = hs + gap
        # contrôle en 3D : le fond doit rester à `gap` du noyau partout (pentes comprises)
        for _ in range(6):
            Q = P + P2[:, :1] * w + P2[:, 1:] * v + zb[:, None] * n
            d = point_mesh_distance(Q, skin_V, skin_F)
            low = d < gap - 1e-4
            if not low.any():
                break
            zb[low] += (gap - d[low]) + 1e-3
        X = P + P2[:, :1] * w + P2[:, 1:] * v + hs[:, None] * n
        Tl = float(np.max(T_of(X)))
        top = float(zb.max()) + Tl + 5.0               # au-delà de la cavité sur toute l'empreinte
        m = len(P2)
        Vb = P + P2[:, :1] * w + P2[:, 1:] * v + zb[:, None] * n
        Vt = P + P2[:, :1] * w + P2[:, 1:] * v + top * n
        V3 = np.vstack([Vb, Vt])
        L = loop
        walls = [[int(L[j]), int(L[(j + 1) % len(L)]) , int(L[(j + 1) % len(L)]) + m] for j in range(len(L))] + \
                [[int(L[j]), int(L[(j + 1) % len(L)]) + m, int(L[j]) + m] for j in range(len(L))]
        F3 = np.vstack([T2[:, ::-1], T2 + m, np.array(walls, np.int64)])
        if signed_volume(V3, F3) < 0:
            F3 = F3[:, ::-1]
        plots.append(mesh_to_solid(V3, F3))
        hb = float(hs.min()) - 3.0
        holes.append(_planar_prism(P + hb * n + sk[:, :1] * w + sk[:, 1:] * v, n * (top - hb)))
        info = dict(casing=k + 1, jeu_mesure_mm=round(float(d.min()), 3), film_max_mm=round(float(d.max()), 3))
        x3 = Vb[:, 0]
        if x3.min() < 0 < x3.max():
            info["coupe_par_joint_mm"] = round(float(min(-x3.min(), x3.max())), 2)
        infos.append(info)
        log(f"  casing {k + 1} : film de silicone {d.min():.2f} à {d.max():.2f} mm sous le plot")
    return plots, holes, infos
