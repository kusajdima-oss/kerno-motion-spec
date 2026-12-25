# Kerno v2 hero objects (toy-glossy 3D, transparent PNG sprite sequences). Run:
# blender -b -P assets.py -- <key|coin_blue|coin_pink|coin_yellow|lock> <out_dir> <size> <samples> <frames "all"|"1,10">
import bpy, sys, math, os
from mathutils import Vector, Euler
argv = sys.argv[sys.argv.index("--") + 1:]
NAME, OUT, SIZE, SAMPLES, FR = argv[0], argv[1], int(argv[2]), int(argv[3]), argv[4]
FONT = "/Users/mac/AI-montage/подкасти/julie-carson/fonts/ArchivoBlack-Regular.ttf"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
try: sc.cycles.device = "GPU"; bpy.context.preferences.addons["cycles"].preferences.compute_device_type = "METAL"; bpy.context.preferences.addons["cycles"].preferences.get_devices()
except Exception as e: print("gpu?", e)
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = SIZE; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = -.25
col = sc.collection
def link(o): col.objects.link(o); return o
def mat(name, c, rough=.28, metal=0, coat=1.0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .06
    return m
def srgb(h): h = h.lstrip("#"); return tuple(((int(h[i:i+2], 16) / 255) ** 2.2) for i in (0, 2, 4))
def bevel(o, w=.05, seg=5):
    m = o.modifiers.new("b", "BEVEL"); m.width = w; m.segments = seg; m.limit_method = "ANGLE"
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
def prim(kind, loc=(0,0,0), rot=(0,0,0), scale=(1,1,1), **kw):
    f = getattr(bpy.ops.mesh, f"primitive_{kind}_add"); f(location=loc, rotation=rot, **kw); o = bpy.context.active_object; o.scale = scale; return o
def text_obj(txt, size, depth):
    bpy.ops.object.text_add(); o = bpy.context.active_object; o.data.body = txt; o.data.size = size; o.data.extrude = depth; o.data.align_x = "CENTER"; o.data.align_y = "CENTER"
    try: o.data.font = bpy.data.fonts.load(FONT)
    except Exception as e: print("font", e)
    return o
# ---- world / light (soft studio) ----
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]
bg.inputs["Color"].default_value = (.9, .92, 1, 1); bg.inputs["Strength"].default_value = .32
def area(loc, energy, size, color=(1,1,1)):
    d = bpy.data.lights.new("a", "AREA"); d.energy = energy; d.size = size; d.color = color; o = bpy.data.objects.new("a", d); link(o); o.location = loc
    o.rotation_euler = (Vector((0,0,0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
area((-3, -4, 4), 420, 4, (1, .96, .9)); area((4, -2, 2.5), 230, 3, (.85, .9, 1)); area((0, 4, 3), 300, 5, (1, 1, 1)); area((0, -3, -2), 70, 4, (1, .9, .95))
cam_d = bpy.data.cameras.new("c"); cam_d.lens = 70; cam = bpy.data.objects.new("c", cam_d); link(cam); sc.camera = cam
root = bpy.data.objects.new("root", None); link(root)
def parent(o): o.parent = root
Y, P, B, C, K = srgb("#FFD23F"), srgb("#FF6FB1"), srgb("#2B3BFF"), srgb("#F6F0E6"), srgb("#14110F")
N = 36
if NAME == "key":
    ym = mat("y", Y, .25); sm = mat("s", C, .2, .9, .6)
    bow = prim("torus", (-.95, 0, 0), (math.pi/2, 0, 0), major_radius=.62, minor_radius=.26, major_segments=48, minor_segments=24); bow.data.materials.append(ym)
    shaft = prim("cylinder", (.35, 0, 0), (0, math.pi/2, 0), radius=.15, depth=1.9, vertices=32); shaft.data.materials.append(ym); bevel(shaft, .04)
    t1 = prim("cube", (1.0, 0, -.26), scale=(.17, .16, .26)); t2 = prim("cube", (.55, 0, -.2), scale=(.14, .16, .2)); t3 = prim("cube", (1.28, 0, .02), scale=(.12, .16, .14))
    for t in (t1, t2, t3): t.data.materials.append(ym); bevel(t, .05)
    hole = prim("cylinder", (-.95, 0, 0), (math.pi/2, 0, 0), radius=.3, depth=.9, vertices=48)
    for o in (bow, shaft, t1, t2, t3): smooth(o); parent(o)
    bpy.data.objects.remove(hole)
    root.rotation_euler = (math.radians(-12), 0, math.radians(-20)); root.scale = (1.0,)*3
    cam.location = (0, -8.5, 0.5); cam.rotation_euler = (math.radians(86), 0, 0)
    def pose(i): root.rotation_euler[2] = math.radians(-20) + 2 * math.pi * i / N
elif NAME.startswith("coin"):
    base = {"coin_blue": (B, "$"), "coin_pink": (P, "€"), "coin_yellow": (Y, "K")}[NAME]
    cm = mat("cm", base[0], .22); wm = mat("wm", C, .45, 0, .3)
    body = prim("cylinder", (0, 0, 0), (math.pi/2, 0, 0), radius=1, depth=.26, vertices=96); body.data.materials.append(cm); bevel(body, .09, 6); smooth(body); parent(body)
    for s in (1, -1):
        ring = prim("torus", (0, .14*s, 0), (math.pi/2, 0, 0), major_radius=.74, minor_radius=.035, major_segments=96, minor_segments=12); ring.data.materials.append(wm); smooth(ring); parent(ring)
        t = text_obj(base[1], .95, .05); t.location = (0, .14*s + (.0 if s == 1 else 0), -.0); t.rotation_euler = (math.pi/2, 0, 0 if s == 1 else math.pi); t.data.materials.append(wm); t.location = (0, .15*s, -.02); parent(t)
    root.rotation_euler = (0, 0, math.radians(14))
    cam.location = (0, -8, 0); cam.rotation_euler = (math.radians(90), 0, 0)
    def pose(i): root.rotation_euler = (math.radians(12), 0, 0); root.rotation_euler[2] = 2 * math.pi * i / N
    N = 36
elif NAME == "lock":
    N = 24
    bm = mat("b", Y, .25); sm = mat("s", C, .18, .95, .5); km = mat("k", K, .5, 0, .2)
    body = prim("cube", (0, 0, -.2), scale=(.95, .55, .75)); body.data.materials.append(bm); bevel(body, .22, 8); smooth(body); parent(body)
    sh = prim("torus", (0, 0, .62), (math.pi/2, 0, 0), major_radius=.55, minor_radius=.17, major_segments=64, minor_segments=24); sh.data.materials.append(sm); smooth(sh)
    l1 = prim("cylinder", (-.55, 0, .45), radius=.17, depth=.5, vertices=24); l2 = prim("cylinder", (.55, 0, .45), radius=.17, depth=.5, vertices=24)
    for l in (l1, l2): l.data.materials.append(sm); smooth(l)
    kh = prim("cylinder", (0, -.56, -.15), (math.pi/2, 0, 0), radius=.12, depth=.1, vertices=32); kh.data.materials.append(km)
    kb = prim("cube", (0, -.56, -.32), scale=(.06, .06, .2)); kb.data.materials.append(km)
    shack = bpy.data.objects.new("shack", None); link(shack); shack.parent = root
    for o in (sh, l1, l2): o.parent = shack
    for o in (kh, kb): o.parent = root
    root.rotation_euler = (math.radians(-8), 0, math.radians(-22))
    cam.location = (0, -8.5, .2); cam.rotation_euler = (math.radians(90), 0, 0)
    def pose(i):
        t = min(1, i / (N - 1)); e = 1 - (1 - t) ** 3; ov = math.sin(min(1, t * 1.15) * math.pi) * .05 * (t > .75)
        shack.location = (0, 0, .62 * (1 - e) - ov); shack.rotation_euler = (0, 0, math.radians(-0) )
frames = range(N) if FR == "all" else [int(x) for x in FR.split(",")]
os.makedirs(OUT, exist_ok=True)
for i in frames:
    pose(i); sc.render.filepath = os.path.join(OUT, f"{NAME}_{i:03d}.png"); bpy.ops.render.render(write_still=True)
print("done", NAME)
