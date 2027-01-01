"""shot_rice_jar.py - Assembles puppets, props, and smooth camera for "The Rice Jar Bet".

Run on top of rice_jar_world.blend:
    blender -b studio_work/rice_jar_world.blend --python studio/rice_jar/shot_rice_jar.py -- \
        ACCION=rice_jar_acting render=0,60,115 res=540x960 spp=48 device=auto dir=<out_dir>
"""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import studio_paths as sp
import render_recipe
from card_material import mat_tarjeta
from double_shadow import sombra_doble, contacto_pies

P = sp.ARGS
par = sp.par


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def interp_keys(keys, f):
    """Linear-eased lookup over [(frame, value), ...]."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1:
            t = ease((f - f0) / max(1e-6, f1 - f0))
            if isinstance(v0, (tuple, list)):
                return tuple(lerp(a, b, t) for a, b in zip(v0, v1))
            return lerp(v0, v1, t)
    return keys[-1][1]


def parse_frames(spec):
    out = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = [int(v) for v in part.split("-")]
            out.extend(range(a, b + 1))
        else:
            out.append(int(part))
    return out


sc = bpy.context.scene
ACCION = P.get("ACCION", "rice_jar_acting")
AD = sp.WORK + "/cards/%s/" % ACCION
acc = json.load(open(AD + "accion.json", encoding="utf-8"))
pos = json.load(open(sp.WORK + "/rice_jar_world_pos.json", encoding="utf-8"))

NF = int(acc["fotogramas"])
W, H = acc["ancho_px"], acc["alto_px"]
CXP, SYP = acc["centro_x_px"], acc["suelo_y_px"]
MPP = pos["mpp"] / acc["px_por_unidad"]

sc.frame_start = 1
sc.frame_end = NF
sc.render.fps = 30
sc.frame_set(1)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()

C_MUN = bpy.data.collections["MUNECOS"]
SOL = bpy.data.objects["sol"]

# --- 1. Build two-layer puppet image-sequence cards ---
EM, TL, KD = par("em", 0.30), par("tl", 0.27), par("kd", 0.85)
cards_body = []
for i, entry in enumerate(pos["cartas"]):
    name = entry["n"]
    x, y = entry["x"], entry["y"]
    hit = sc.ray_cast(dg, Vector((x, y, 0.5)), Vector((0, 0, -1)))
    zp = (hit[1].z if hit[0] else 0.0) + 0.008
    for capa in ("cuerpo", "manos"):
        img = bpy.data.images.load(AD + "%s_%s_000.png" % (name, capa))
        img.source = "SEQUENCE"
        img.alpha_mode = "STRAIGHT"
        nom = "p2d_" + name + ("" if capa == "cuerpo" else "_manos")
        me = bpy.data.meshes.new(nom)
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        x0, x1 = -CXP * MPP, (W - CXP) * MPP
        z0, z1 = -(H - SYP) * MPP, SYP * MPP
        fc = bm.faces.new([bm.verts.new(v) for v in ((x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1))])
        for l, u in zip(fc.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            l[uv].uv = u
        bm.to_mesh(me)
        bm.free()
        m = mat_tarjeta(nom, img, EM, TL, KD)
        tx = next(q for q in m.node_tree.nodes if q.type == "TEX_IMAGE")
        iu = tx.image_user
        iu.frame_duration = NF
        iu.frame_start = 1
        iu.frame_offset = -1
        iu.use_auto_refresh = True
        iu.use_cyclic = False
        me.materials.append(m)
        ob = bpy.data.objects.new(nom, me)
        C_MUN.objects.link(ob)
        ob.location = (x, y - (0.04 if capa == "manos" else 0.0) - 0.01 * i, zp)
        ob["p2d"] = 1
        ob["clase"] = "personaje"
        ob["personaje"] = name if capa == "cuerpo" else name + "_manos"
        if capa == "cuerpo":
            cards_body.append(ob)
            bpy.context.view_layer.update()
            contacto_pies(sc, ob, [-0.12, 0.12])

bpy.context.view_layer.update()
sombra_doble(sc, SOL, cards_body)

# --- 2. Keyframe 3D props synced to projects/rice-jar-bet/timing.json ---
jar = bpy.data.objects["jarra_arroz"]
spoon = bpy.data.objects["cuchara"]
deed = bpy.data.objects["escritura"]
spear = bpy.data.objects["lanza"]

jx, jy, jz = pos["jar"]["x"], pos["jar"]["y"], pos["jar"]["z"]
dx, dy, dz = pos["deed"]["x"], pos["deed"]["y"], pos["deed"]["z"]
sx0, sy0, sz0 = pos["spear"]["x"], pos["spear"]["y"], pos["spear"]["z"]

# Jar vertical taps (frames 425-438, 455-468, 480-494), then lift 0.35 m into midair (744-819)
jar_z_keys = [
    (0, jz), (410, jz),
    (422, jz + 0.08), (432, jz),
    (446, jz), (456, jz + 0.085), (466, jz),
    (474, jz), (484, jz + 0.095), (494, jz),
    (744, jz), (819, jz + 0.35), (1230, jz + 0.35),
]
jar_tilt_keys = [
    (0, 0.0), (903, 0.0), (945, 0.08), (995, -0.06), (1055, 0.05), (1120, 0.0), (1230, 0.0),
]

# Spoon: shoved down (0-60), yanked out by collector (155-210), shown & plunged back in (588-700), rises locked with jar (744+)
spoon_pos_keys = [
    (0, (jx, jy, jz + 0.34)),
    (28, (jx, jy, jz + 0.14)),
    (145, (jx, jy, jz + 0.14)),
    (175, (jx + 0.04, jy, jz + 0.62)),
    (210, (jx + 0.34, jy, jz + 0.42)),
    (588, (jx + 0.24, jy, jz + 0.56)),
    (640, (jx, jy, jz + 0.56)),
    (695, (jx, jy, jz + 0.14)),
    (744, (jx, jy, jz + 0.14)),
    (819, (jx, jy, jz + 0.14 + 0.35)),
    (1230, (jx, jy, jz + 0.14 + 0.35)),
]
spoon_rot_keys = [
    (0, (0.0, 0.0, 0.0)),
    (175, (0.0, 0.12, 0.0)),
    (210, (0.0, 0.38, 0.0)),
    (588, (0.0, 0.24, 0.0)),
    (640, (0.0, 0.0, 0.0)),
    (1230, (0.0, 0.0, 0.0)),
]

# Deed: slides toward collector (210-255), slides back to merchant (1092-1145)
deed_x_keys = [
    (0, dx), (210, dx), (255, dx + 0.26), (1092, dx + 0.26), (1145, -0.44), (1230, -0.44),
]

# Spear: upright until frame 855, drops & clatters flat onto flagstones (856-876)
spear_rot_keys = [
    (0, (0.0, 0.0, 0.0)),
    (855, (0.0, 0.0, 0.0)),
    (872, (0.0, 1.54, 0.0)),
    (878, (0.0, 1.49, 0.0)),
    (884, (0.0, 1.55, 0.0)),
    (1230, (0.0, 1.55, 0.0)),
]

# Smooth cinematic 82 mm telephoto trajectory (dynamic 3/4 angle, never dead-on mugshot, never still, never shaking)
cam_loc_keys = [
    (0, (-1.15, -11.60, 1.44)),
    (126, (-0.72, -10.80, 1.40)),
    (255, (0.55, -10.35, 1.42)),
    (327, (0.85, -9.85, 1.45)),
    (494, (-0.42, -10.10, 1.38)),
    (588, (-0.28, -9.35, 1.40)),
    (744, (-0.65, -10.55, 1.36)),
    (819, (-0.35, -10.25, 1.48)),
    (903, (0.72, -10.95, 1.46)),
    (1092, (-0.48, -10.35, 1.42)),
    (1230, (-1.10, -11.45, 1.44)),
]
cam_tgt_keys = [
    (0, (0.12, -3.85, 1.12)),
    (126, (0.16, -3.82, 1.14)),
    (255, (0.42, -3.72, 1.20)),
    (327, (0.56, -3.65, 1.24)),
    (494, (-0.02, -4.08, 1.08)),
    (588, (-0.02, -4.12, 1.18)),
    (744, (0.04, -3.98, 1.16)),
    (819, (0.08, -3.88, 1.28)),
    (903, (0.46, -3.55, 1.20)),
    (1092, (0.02, -3.92, 1.20)),
    (1230, (0.12, -3.85, 1.12)),
]

cd = bpy.data.cameras.new("cam_rice")
cd.sensor_fit = "HORIZONTAL"
cd.sensor_width = 36.0
cd.lens = 82.0
cd.clip_start = 0.1
cd.clip_end = 300.0
cam = bpy.data.objects.new("cam_rice", cd)
sc.collection.objects.link(cam)
sc.camera = cam

for f in range(NF):
    bf = f + 1
    jz_cur = interp_keys(jar_z_keys, f)
    sway = 0.012 * math.sin((2.0 * math.pi * f) / 48.0) if f >= 760 else 0.0
    tilt = interp_keys(jar_tilt_keys, f)

    jar.location = (jx + sway, jy, jz_cur)
    jar.rotation_euler = (0.0, tilt, 0.0)
    jar.keyframe_insert("location", frame=bf)
    jar.keyframe_insert("rotation_euler", frame=bf)

    sp_pos = interp_keys(spoon_pos_keys, f)
    sp_rot = interp_keys(spoon_rot_keys, f)
    if f >= 744:
        spoon.location = (sp_pos[0] + sway, sp_pos[1], jz_cur + 0.14)
        spoon.rotation_euler = (0.0, tilt, 0.0)
    else:
        spoon.location = sp_pos
        spoon.rotation_euler = sp_rot
    spoon.keyframe_insert("location", frame=bf)
    spoon.keyframe_insert("rotation_euler", frame=bf)

    deed.location = (interp_keys(deed_x_keys, f), dy, dz)
    deed.keyframe_insert("location", frame=bf)

    spear.location = (sx0, sy0, sz0)
    spear.rotation_euler = interp_keys(spear_rot_keys, f)
    spear.keyframe_insert("rotation_euler", frame=bf)

    cl = Vector(interp_keys(cam_loc_keys, f))
    ct = Vector(interp_keys(cam_tgt_keys, f))
    cam.location = cl
    cam.rotation_euler = (ct - cl).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=bf)
    cam.keyframe_insert("rotation_euler", frame=bf)

shot_blend = sp.work("rice_jar_shot.blend")
bpy.ops.wm.save_as_mainfile(filepath=shot_blend, compress=True)
print("RICE_JAR_SHOT OK ->", shot_blend, f"({NF} frames)")

# --- 3. Render requested frames ---
if "render" in P:
    frames = parse_frames(P["render"])
    Wr, Hr = [int(v) for v in P.get("res", "540x960").split("x")]
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = Wr, Hr, 100
    dev = render_recipe.ajustar(sc, muestras=int(P.get("spp", 48)), dispositivo=P.get("device", "auto"))
    out_dir = os.path.abspath(P.get("dir", sp.work("out")))
    os.makedirs(out_dir, exist_ok=True)
    im = sc.render.image_settings
    if hasattr(im, "media_type"):
        im.media_type = "IMAGE"
    im.file_format = "PNG"
    im.color_mode = "RGB"
    for f in frames:
        sc.frame_set(f + 1)
        sc.render.filepath = os.path.join(out_dir, "f_%04d.png" % f)
        bpy.ops.render.render(write_still=True)
        print("RICE_JAR RENDER f_%04d.png (%s, %dx%d)" % (f, dev, Wr, Hr))
