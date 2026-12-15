"""HD worker (build 0.53): the crew, the customers and the town's people at real proportions.

One file, like worker.py: the man's body in bib-and-brace overalls over a work shirt, a woman's body in a
wrap-over work coat (shown instead when the look has 'hair_pony'; the game scales her to 1.64 m), and the
optional parts the game switches on per person, under the same names:
  hat_hard (fibreglass helmet with a peak), hat_cap (cloth flat cap), hair_short, hair_pony, beard, stache,
  vest (Day-Glo nylon waistcoat), toolbelt, clipboard, wrench, earmuffs; and body_f.
Colours come from the 32x1 palette texture as before (suit = overalls or coat, shirt, pants = the woman's
trousers, skin, hair, hat, vest, ...), occlusion is baked into the vertex colour.
"""
import bpy

from assets import character as C
from assets import people_hd as P
from ivlib import render
from ivlib.palette import ROLES


def body_m(F):
    F.torso(slot_fn=lambda z: "suit" if z < 1.06 else "shirt")
    F.neck()
    F.legs("suit")
    F.boots()
    F.arms("shirt", "skin", hand_k=1.0)
    F.head()
    F.overalls()
    F.shirt_top()


def body_f(F):
    F.torso(rows=P.TORSO_F, slot_fn=lambda z: "suit")
    F.neck(k=0.88)
    F.legs("pants", k=0.93)
    F.boots(k=0.88, shaft=0.75)
    F.arms("suit", "skin", roll=0.2, k=0.86, cuff=False, hand_k=0.9)
    F.head()
    P.coat_f(F)


BODIES = [("worker_body", "m", body_m), ("body_f", "f", body_f)]
VARIANTS = [("hat_hard", "worker_body", P.hat_hard), ("hat_cap", "worker_body", P.hat_cap),
            ("hair_short", "worker_body", lambda F: F.hair(part=35)), ("hair_pony", "body_f", P.hair_pony),
            ("beard", "worker_body", P.beard), ("stache", "worker_body", P.moustache),
            ("vest", "worker_body", P.vest), ("toolbelt", "worker_body", P.toolbelt),
            ("clipboard", "worker_body", P.clipboard), ("wrench", "worker_body", P.wrench),
            ("earmuffs", "worker_body", P.earmuffs)]

LOOKS = [
    ("operator", ["worker_body", "hat_hard", "earmuffs", "hair_short", "stache"], {}),
    ("loader", ["worker_body", "hat_cap", "hair_short", "beard", "vest"], {"skin": "#9b6a43", "hair": "#1a1a1a", "stache": "#1a1a1a"}),
    ("electrician", ["body_f", "hat_hard", "hair_pony", "toolbelt"], {"skin": "#f1c9a5", "hair": "#a8522a", "pants": "#2f3b52"}),
    ("mechanic", ["worker_body", "hat_cap", "hair_short", "toolbelt", "wrench"], {"skin": "#c68c5f", "hair": "#2a1f19"}),
    ("supervisor", ["worker_body", "hat_hard", "hair_short", "vest", "clipboard"], {"skin": "#e0ac85", "hair": "#b8b2a6", "stache": "#b8b2a6"}),
]


def sheet(rig, objs, mats, clips, rdir):
    out = []
    for o in objs.values():
        o.hide_render = True
    made, shown = [], []
    idle = next(c for c in clips if c.name == "idle")
    for i, (role, parts, cols) in enumerate(LOOKS):
        m = mats[3].copy()
        m.node_tree.nodes["Image Texture"].image = C.palette_image(dict(ROLES[role], **cols), f"pal_{role}")
        shown += P.clone_posed(rig, objs, parts, ((i - 2) * 0.75, 0, 0), idle, 30, m, made, scale=0.93 if "body_f" in parts else 1.0)
    out.append(render.render_preview(shown, f"{rdir}/worker_hd_roles.png", size=1100, margin=1.05))
    for o in made:
        bpy.data.objects.remove(o, do_unlink=True)
    made, shown = [], []
    frames = {"idle": 30, "walk": 6, "carry": 4, "work": 5, "fix": 4, "sit": 22, "cheer": 14, "inspect": 8, "point": 9, "phone": 36, "drive": 36, "brisk": 5, "carry2": 4, "hold": 20}
    for i, c in enumerate(clips):
        shown += P.clone_posed(rig, objs, ["worker_body", "hat_hard", "hair_short", "clipboard"], ((i - (len(frames) - 1) / 2) * 0.8, 0, 0), c, frames[c.name], None, made)
    out.append(render.render_preview(shown, f"{rdir}/worker_hd_clips.png", size=1400, margin=1.02))
    for o in made:
        bpy.data.objects.remove(o, do_unlink=True)
    for o in objs.values():
        o.hide_render = False
    return out


def palette_image():
    return C.palette_image(None, "worker_palette")


def build(mats):
    rep = {}
    r = P.build(mats, "worker_hd", BODIES, VARIANTS, sheet=sheet, budget=400, report=rep)
    print("[iv] worker_hd triangles:", rep, flush=True)
    return r
