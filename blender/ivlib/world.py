"""World-metre helpers for the HD buildings (Levels 9 on; the melt shop of build 0.58 has its own copy).

A building is written in the game's world metres (x east, y up, z south) and turned into Blender's axes round its own
origin: Blender X = world x - ox, Blender Y = -(world z - oz), Z up. So plans/act3_layout.json's rectangles can be used
as they are, and the game places the model at (ox, oz).
"""
import os

import bpy
import numpy as np

from ivlib import hd as hdlib
from ivlib import render
from ivlib.geo import METAL, PAINT

BRICK, CORR = 3, 4                               # material slots the building shader draws as brick and corrugated sheet
FLAGS = {"IV_Brick": 1.0, "IV_Corr": 0.75}       # the vertex alpha that tells it so


class World:
    def __init__(self, ox, oz):
        self.ox, self.oz = ox, oz

    def W(self, x, z):
        return (x - self.ox, -(z - self.oz))

    def B(self, x, y, z):
        a, b = self.W(x, z)
        return (a, b, y)

    def rel(self, a, b):
        return tuple(p - q for p, q in zip(self.B(*a), self.B(*b)))

    def box(self, p, x0, z0, x1, z1, y0, y1, color, mat=PAINT, **kw):
        x0, x1 = sorted((x0, x1))
        z0, z1 = sorted((z0, z1))
        (a, b), (c, d) = self.W(x0, z1), self.W(x1, z0)
        p.box(((a + c) / 2, (b + d) / 2, (y0 + y1) / 2), (c - a, d - b, y1 - y0), color, mat, **kw)

    def cyl(self, p, x, z, y0, r, h, color, mat=PAINT, **kw):
        a, b = self.W(x, z)
        p.cyl((a, b, y0 + h / 2), r, h, color, mat, **kw)

    def xcyl(self, p, x0, x1, y, z, r, color, mat=METAL, **kw):
        a, b = self.W((x0 + x1) / 2, z)
        p.cyl((a, b, y), r, abs(x1 - x0), color, mat, axis="X", **kw)

    def zcyl(self, p, x, y, z0, z1, r, color, mat=METAL, **kw):
        a, b = self.W(x, (z0 + z1) / 2)
        p.cyl((a, b, y), r, abs(z1 - z0), color, mat, axis="Y", **kw)

    def ring(self, p, x, y, z, r_out, r_in, width, color, mat=METAL, **kw):
        a, b = self.W(x, z)
        p.ring((a, b, y), r_out, r_in, width, color, mat, axis="Z", **kw)

    def tube(self, p, pts, r, color, mat=METAL, **kw):
        p.tube([self.B(*q) for q in pts], r, color, mat, **kw)

    def beam(self, p, a, b, t, color, mat=METAL, **kw):
        p.beam(self.B(*a), self.B(*b), t, color, mat, **kw)

    def seen(self, part, thin=0.09, broad=0.12):
        """leave out what the game's camera can never show. It always looks north and down (46 degrees), so on a building that
        stands still the back, the ends and the underside of a flat piece (a cladding sheet, a window bar, a painted line) are
        never drawn. Only on flat pieces, and undersides on the ground: whatever throws a shadow of its own keeps all its faces."""
        import bmesh
        import numpy as np
        bm = part.bm
        bm.faces.ensure_lookup_table()
        done, out = set(), []
        for f0 in bm.faces:
            if f0 in done:
                continue
            isle, todo = [], [f0]
            done.add(f0)
            while todo:
                f = todo.pop()
                isle.append(f)
                for v in f.verts:
                    for q in v.link_faces:
                        if q not in done:
                            done.add(q)
                            todo.append(q)
            co = np.array([v.co[:] for f in isle for v in f.verts])
            ext = np.sort(co.max(0) - co.min(0))
            flat = ext[0] < thin and ext[1] > broad
            for f in isle:
                f.normal_update()
                n = f.normal
                if (flat and -0.695 * n.y + 0.719 * n.z < 0.002) or (n.z < -0.99 and max(v.co.z for v in f.verts) < 0.16):
                    out.append(f)
        before = len(bm.faces)
        bmesh.ops.delete(bm, geom=out, context="FACES")
        return before, len(bm.faces)

    def under(self, part, mats, empty, piv):
        """the part's mesh under a pivot empty: its geometry is in world metres, the empty stands at piv (an empty's
        origin stays put; the exporter moves a mesh node's to suit its quantisation grid)"""
        o = part.to_object(mats, pivot=self.B(*piv), parent=empty)
        o.location = (0.0, 0.0, 0.0)
        return o


def flag_materials(mats):
    """the three standard materials plus the brick and corrugated-sheet flags"""
    mats = list(mats[:3])
    for n in FLAGS:
        m = bpy.data.materials.get(n) or mats[0].copy()
        m.name = n
        mats.append(m)
    return mats


def flags(root_):
    """before the export: the flagged materials become vertex alpha on the one paint material"""
    for o in root_.children_recursive:
        if o.type != "MESH":
            continue
        me = o.data
        names = [s.material.name if s.material else "" for s in o.material_slots]
        if "IV_Paint" not in names:
            continue
        mi = np.empty(len(me.polygons), dtype=np.int32)
        me.polygons.foreach_get("material_index", mi)
        lt = np.empty(len(me.polygons), dtype=np.int32)
        me.polygons.foreach_get("loop_total", lt)
        col = me.color_attributes["Col"]
        arr = np.empty(len(col.data) * 4, dtype=np.float32)
        col.data.foreach_get("color", arr)
        arr = arr.reshape(-1, 4)
        slot = np.repeat(mi, lt)
        arr[np.isin(slot, [i for i, n in enumerate(names) if n == "IV_Paint"]), 3] = 0.0
        for i, n in enumerate(names):
            if n in FLAGS:
                arr[slot == i, 3] = FLAGS[n]
                mi[mi == i] = names.index("IV_Paint")
        col.data.foreach_set("color", arr.ravel())
        me.polygons.foreach_set("material_index", mi)
        while len(me.materials) > 3:
            me.materials.pop()
        me.update()


def shots(name, mats, meta, views, liv_ref, dust_col="#4a4640", wear=0.05, grime=0.15, dust=0.1):
    """preview renders: views = [(suffix, names of the objects left out)]"""
    def run(root_, rdir):
        meshes = [o for o in root_.children_recursive if o.type == "MESH"]
        saved = {o.name: [s.material for s in o.material_slots] for o in meshes}
        for o in meshes:
            for s in o.material_slots:
                if s.material and s.material.name in FLAGS:
                    s.material = mats[0]
        out = []
        with hdlib.preview(meshes, mats, meta["hd_out"], liv_ref=liv_ref, dust_col=dust_col, wear=wear, grime=grime, dust=dust):
            for suffix, hide in views:
                off = [o for o in meshes if o.name in hide]
                for o in off:
                    o.hide_render = True
                out.append(render.render_preview([o for o in meshes if o not in off], os.path.join(rdir, f"{name}{suffix}.png")))
                for o in off:
                    o.hide_render = False
        for o in meshes:
            for s, m in zip(o.material_slots, saved[o.name]):
                s.material = m
        return out
    return run
