"""HD owner (build 0.53): the character the player walks, at real proportions on the HD people rig.

A portly works owner of 1973: flat cap, a brown waistcoat with a lining back, brass buttons and an Albert
watch chain over a white shirt buttoned to the throat, a wide red kipper tie, grey trousers, brown welted
boots, sleeves turned back below the elbow, a handlebar moustache. The cap, hair and moustache are part of
the body mesh (the owner never takes them off); the clipboard is the one optional part, as before.
Same bones and clips as worker_hd, so the game drives both the same way.
"""
from assets import character as C
from assets import people_hd as P
from assets.owner import OWNER
from ivlib import render


def body(F):
    F.torso(rows=P.TORSO_OWNER, slot_fn=lambda z: "pants" if z < 1.04 else "shirt")
    F.neck()
    F.legs("pants")
    F.boots()
    F.arms("shirt", "skin", roll=0.37)
    F.head()
    F.shirt_top(open_neck=False)
    P.tie(F)
    off = P.waistcoat(F)
    P.watch_chain(F, off)
    F.hair(part=35)
    P.hat_cap(F)
    P.handlebar(F)


BODIES = [("owner_body", "m", body)]
VARIANTS = [("clipboard", "owner_body", P.clipboard)]


def sheet(rig, objs, mats, clips, rdir):
    for o in objs.values():
        o.hide_render = True
    made, shown = [], []
    frames = {"idle": 30, "walk": 6, "carry": 4, "work": 5, "fix": 4, "sit": 22, "cheer": 14, "inspect": 8, "point": 9, "phone": 36, "drive": 36, "brisk": 5, "carry2": 4, "hold": 20}
    for i, c in enumerate(clips):
        parts = ["owner_body", "clipboard"] if c.name in ("inspect", "point") else ["owner_body"]
        shown += P.clone_posed(rig, objs, parts, ((i - (len(frames) - 1) / 2) * 0.8, 0, 0), c, frames[c.name], None, made)
    out = [render.render_preview(shown, f"{rdir}/owner_hd.png", size=1400, margin=1.02)]
    for o in made:
        import bpy
        bpy.data.objects.remove(o, do_unlink=True)
    for o in objs.values():
        o.hide_render = False
    return out


def palette_image():
    return C.palette_image(OWNER, "owner_hd_palette")


def build(mats):
    rep = {}
    r = P.build(mats, "owner_hd", BODIES, VARIANTS, sheet=sheet, budget=400, report=rep)
    print("[iv] owner_hd triangles:", rep, flush=True)
    return r
