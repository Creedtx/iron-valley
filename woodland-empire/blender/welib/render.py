"""Preview renders (Cycles, CPU) so every asset build leaves a picture a person can check."""
import math
import os

import bpy
from mathutils import Vector


def setup(resolution=(640, 640), samples=32):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    try:
        s.cycles.denoiser = 'OPENIMAGEDENOISE'
    except TypeError:
        pass
    s.render.resolution_x, s.render.resolution_y = resolution
    s.render.film_transparent = False
    s.view_settings.view_transform = 'AgX'
    world = bpy.data.worlds.new('preview_sky')
    world.use_nodes = True
    nt = world.node_tree
    sky = nt.nodes.new('ShaderNodeTexSky')
    sky.sky_type = 'NISHITA'
    sky.sun_elevation = math.radians(35)
    sky.sun_rotation = math.radians(140)
    sky.sun_disc = False
    nt.links.new(sky.outputs['Color'], nt.nodes['Background'].inputs['Color'])
    nt.nodes['Background'].inputs['Strength'].default_value = 0.25
    s.world = world
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy = 2.2
    sun.angle = math.radians(3)
    so = bpy.data.objects.new('sun', sun)
    so.rotation_euler = (math.radians(50), 0, math.radians(140))
    s.collection.objects.link(so)
    # ground
    me = bpy.data.meshes.new('ground')
    me.from_pydata([(-50, -50, 0), (50, -50, 0), (50, 50, 0), (-50, 50, 0)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new('preview_ground', me)
    m = bpy.data.materials.new('preview_ground')
    m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.18, 0.26, 0.1, 1)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1
    me.materials.append(m)
    s.collection.objects.link(g)
    return [so, g]


def shoot(path, target=(0, 0, 1), distance=6.0, height=2.0, angle=35, lens=50):
    s = bpy.context.scene
    cam = bpy.data.cameras.new('cam')
    cam.lens = lens
    co = bpy.data.objects.new('cam', cam)
    s.collection.objects.link(co)
    a = math.radians(angle)
    co.location = (target[0] + math.sin(a) * distance, target[1] - math.cos(a) * distance, target[2] + height)
    d = Vector(target) - co.location
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    s.camera = co
    s.render.filepath = path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co)
