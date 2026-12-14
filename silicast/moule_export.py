"""Génération du moule + exports (STEP natifs, STL d'aperçu, rapport)."""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

from . import occtools as O
from .io_occ import write_stl
from .pipeline import load_skin, check_skin, orient_up
from .zones import thickness_field, skip_mask
from .moule import build_mold


def run_mold(entree, sortie_dir, params, zones=None, tubes=(), pas=0.5, faces_organiques=40000, stl=True,
             axe="Z", surfaces="nurbs", casings=None, log=print):
    """casings : None ou dict(esquisse=[[x, y], ...], coude=[x, y, z]) (repère de travail) : casings EMG
    placés selon les paramètres casing* (voir casing.py)."""
    t0 = time.time()
    out = Path(sortie_dir)
    out.mkdir(parents=True, exist_ok=True)
    V, F = load_skin(entree, log)
    V = orient_up(V, axe)
    check_skin(V, F)
    base = params.get("liner", 3)
    T, _ = thickness_field(V, F, base, zones or [], log=log)
    placed, sketch, plan = None, None, None
    if casings:
        from . import casing as C
        from .moule import DEFAULTS
        if not casings.get("esquisse") or casings.get("coude") is None:
            raise ValueError("Casings EMG : esquisse ou pli du coude manquant")
        pc = {**DEFAULTS, **params}
        log("Casings EMG : placement…")
        pl = C.Placer(V, F, pc["zCut"], log=log)
        plan = pl.plan(casings["esquisse"], casings["coude"], pc, skip_mask(V, F, zones or []))
        if plan["erreur"]:
            raise ValueError(f"Casings EMG : {plan['erreur']}")
        log(f"  {plan['texte']}")
        placed, sketch = plan["casings"], pl.sk
    res = build_mold(V, F, params, T=T, tubes=tubes, pas=pas, faces_organiques=faces_organiques,
                     surfaces=surfaces, log=log, casings=placed, casing_sketch=sketch)
    st = res["stats"]
    if plan:
        st["casings_placement"] = dict(demandes=plan["demandes"], deplaces=plan["deplaces"],
                                       positions=[C.placement_info(c) for c in placed])
    parts = {"moule_moignon": res["core"], "moule_final_A": res["halfA"], "moule_final_B": res["halfB"],
             "liner": res["liner"]}
    st["pieces"] = {}
    for name, sh in parts.items():
        log(f"Export {name}…")
        O.write_step(out / f"{name}.step", [sh])
        info = dict(valide_occ=O.is_valid(sh), solides=len(O.solids(sh)), volume_cm3=O.volume(sh) / 1000,
                    faces=O.face_types(sh), bbox=O.bbox(sh).round(2).tolist())
        if stl:
            Vm, Fm = O.to_mesh(sh, 0.05)
            write_stl(out / f"{name}.stl", Vm, Fm)
        st["pieces"][name] = info
    st["duree_totale_s"] = round(time.time() - t0, 1)
    Fr = res["frame"]
    st["repere"] = dict(axe=axe, centroide=Fr.c.tolist(), n=Fr.n.tolist(), t=Fr.t.tolist(), zb=Fr.zb, decalage=Fr.off)
    (out / "rapport.json").write_text(json.dumps(st, indent=2, ensure_ascii=False, default=float), encoding="utf-8")
    log("")
    log("=== Moule ===")
    d = st["dimensions_mm"]
    log(f"Dimensions : {d[0]:.1f} × {d[1]:.1f} × {d[2]:.1f} mm ; vis : {st['vis']} ; silicone : {st['silicone_cm3']:.1f} cm³")
    e = st["epaisseur_silicone_ecart"]
    log(f"Silicone réel - consigne : min {e['min']:+.3f} mm, {e['pct_ok']:.2f} % >= consigne ; coque min {st['coque_min_mm']:.3f} mm")
    for k, v in st["pieces"].items():
        log(f"{k} : valide {v['valide_occ']}, {v['solides']} solide(s), {v['volume_cm3']:.1f} cm³, faces {v['faces']}")
    for w in st["avertissements"]:
        log(f"ATTENTION : {w}")
    log(f"Durée : {st['duree_totale_s']} s -> {out}")
    return res
