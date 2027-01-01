"""world_rice_jar.py - Sunlit stone market courtyard for "The Rice Jar Bet".

Built entirely with studio/world/painted.py (zero external downloads needed).
Saves <work>/rice_jar_world.blend and <work>/rice_jar_world_pos.json.

Optional args after "--":
    az, el, sol, cielo, expo   sun/sky lighting overrides for pg.luz_suave
    still=<path.png>           also render a world-only still (no characters) for Step 2-3 check
    res=540x960                resolution for still=
    spp=32                     Cycles samples for still=
    device=auto                Cycles device (auto or cpu)
"""
import bpy, bmesh, math, random, os, sys, json
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import studio_paths as sp
import painted as pg
import render_recipe
from painted import srgb, PAL, T, R

P = sp.ARGS
par = sp.par

pg.LUZ_P = Vector((0.36, -0.44, 0.82)).normalized()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.frame_start, sc.frame_end = 1, 1230
sc.render.fps = 30


def coleccion(n):
    c = bpy.data.collections.new(n)
    sc.collection.children.link(c)
    return c


C_SUELO, C_OBJ, C_MUNDO, C_MUN, C_LUZ = [
    coleccion(n) for n in ("SL_suelo", "SL_objetos", "SL_mundo", "MUNECOS", "SL_luz")
]

# --- Lighting: warm afternoon sun + lilac/cyan-leaning sky fill (neutral view, violet shadows) ---
SOL, AL_SOL = pg.luz_suave(
    sc,
    C_LUZ,
    az=par("az", 24.0),
    el=par("el", 36.0),
    sol=par("sol", 4.5),
    cielo_f=par("cielo", 0.50),
    expo=par("expo", 0.0),
    color_sol=(1.0, 0.88, 0.68),
    color_cielo=(0.56, 0.66, 1.0),
    angulo=par("angulo", 1.8),
)
sc.cycles.blur_glossy = 1.0
sc.cycles.sample_clamp_indirect = 10.0
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False

# --- Sky backdrop ---
pg.cielo_png = pg.cielo_png5
pg.cielo(sc, 0.0, sp.work("tex", "sky_market.png"))

# --- Sunlit flagstone courtyard ---
pg.suelo_losas(
    C_SUELO,
    -7.5,
    -13.0,
    7.5,
    3.2,
    mat=pg.mat_losa(
        nombre="losa_mercado",
        rug=par("rug", 0.16),
        reflejo=(0.18, 0.08),
        onda=0.10,
        mota=0.12,
    ),
    tintes=(
        (1.04, 0.99, 0.90),
        (1.08, 1.01, 0.88),
        (0.96, 0.95, 0.92),
        (1.02, 0.96, 0.89),
    ),
    val=(0.88, 1.08),
)

# --- Closed courtyard backdrop (market stalls & timber walls) ---
YP = 2.65
POSTES = [-6.2, -4.4, -2.6, -0.8, 1.0, 2.8, 4.6, 6.2]
pg.pared_entramado(C_MUNDO, -6.4, 6.4, YP, POSTES, "mercado_fondo", puerta=2, diagonales=(0, 3, 5))
pg.tejado_paja(
    C_MUNDO,
    -6.8,
    6.8,
    YP - 0.85,
    3.32,
    YP + 2.2,
    5.65,
    "mercado_tejado",
    r_rollo=0.30,
    r_palo=0.10,
    trazo=1800,
    trazo_hasta=0.5,
    luz_rollo=0.8,
    canto_rollo=0.75,
)

# Side wing walls so no wall edge ever appears in frame
m_wings = pg.Malla()
rnd_w = random.Random(17)
for sx in (-6.25, 6.25):
    m_wings.caja(T((sx, -1.8, 1.75)), (0.36, 9.2, 3.5), pg.varia(PAL["yeso"], rnd_w, 0.04), bisel=0.02)
    for wy in (-5.0, -2.6, -0.2, 2.1):
        m_wings.caja(T((sx + (0.14 if sx < 0 else -0.14), wy, 1.75)), (0.18, 0.22, 3.55), PAL["viga"], bisel=0.015)
m_wings.objeto("mercado_alas", C_MUNDO, pg.M_("yeso"), "codigo:rice_jar_world", "mundo")

# --- Heavy market stall awning beam & cloth stripe behind the table ---
m_aw = pg.Malla()
for ax in (-2.55, 2.55):
    m_aw.caja(T((ax, -1.55, 1.65)), (0.18, 0.18, 3.3), PAL["viga"], bisel=0.015)
m_aw.caja(T((0.0, -1.55, 3.22)), (5.4, 0.20, 0.20), PAL["viga"], bisel=0.015)
stripe_cols = [srgb(198, 72, 48), srgb(234, 214, 172)]
for i in range(10):
    cx = -2.25 + i * 0.50
    m_aw.caja(T((cx, -2.05, 2.98)) @ R(0.28, "X"), (0.50, 1.55, 0.05), stripe_cols[i % 2], bisel=0.008)
m_aw.objeto("mercado_toldo", C_MUNDO, pg.M_("liso"), "codigo:rice_jar_world", "mundo")

# --- Stacked burlap grain sacks behind-left ---
m_sacks = pg.Malla()
sacks_spec = [
    ((-1.65, -2.55, 0.0), 0.34, 0.62, srgb(186, 152, 102)),
    ((-1.15, -2.42, 0.0), 0.30, 0.54, srgb(172, 138, 92)),
    ((-1.42, -2.48, 0.46), 0.28, 0.48, srgb(198, 164, 114)),
    ((1.95, -2.25, 0.0), 0.33, 0.60, srgb(178, 145, 98)),
]
for pos, rad, h, col in sacks_spec:
    m_sacks.torno(
        T(pos),
        [
            (rad * 0.85, 0.0),
            (rad * 1.05, h * 0.25),
            (rad * 0.98, h * 0.58),
            (rad * 0.55, h * 0.82),
            (rad * 0.30, h * 0.90),
            (rad * 0.46, h),
        ],
        col,
        n=20,
        luz=0.28,
        deg=0.14,
    )
m_sacks.objeto("sacos_grano", C_MUNDO, pg.M_("madera"), "codigo:rice_jar_world", "mundo")

# --- Heavy stone market table (top at z = 0.88 m) ---
TABLE_X, TABLE_Y, TABLE_Z = 0.0, -4.25, 0.88
TABLE_W, TABLE_D = 1.66, 0.74
m_tab = pg.Malla()
stone_top = srgb(182, 170, 152)
stone_leg = srgb(154, 142, 128)
m_tab.caja(T((TABLE_X, TABLE_Y, TABLE_Z - 0.055)), (TABLE_W, TABLE_D, 0.11), stone_top, bisel=0.018, deg=0.08, canto=0.4)
m_tab.caja(T((TABLE_X, TABLE_Y, TABLE_Z - 0.15)), (TABLE_W - 0.16, TABLE_D - 0.14, 0.09), stone_leg, bisel=0.012, deg=0.12)
for lx in (-0.64, 0.64):
    for ly in (-0.23, 0.23):
        m_tab.caja(T((TABLE_X + lx, TABLE_Y + ly, (TABLE_Z - 0.11) * 0.5)), (0.16, 0.16, TABLE_Z - 0.11), stone_leg, bisel=0.016, deg=0.16)
    m_tab.caja(T((TABLE_X + lx, TABLE_Y, 0.08)), (0.22, TABLE_D - 0.18, 0.16), srgb(142, 130, 118), bisel=0.014)
m_tab.objeto("mesa_piedra", C_OBJ, pg.M_("piedra"), "codigo:rice_jar_world", "objeto")

# --- 40-lb terracotta clay rice jar (origin at base z = 0.88 m) ---
JAR_X, JAR_Y, JAR_Z = -0.02, TABLE_Y, TABLE_Z
m_jar = pg.Malla()
clay_main = srgb(188, 96, 56)
m_jar.torno(
    T((0.0, 0.0, 0.0)),
    [
        (0.135, 0.0),
        (0.155, 0.03),
        (0.215, 0.13),
        (0.228, 0.23),
        (0.195, 0.33),
        (0.135, 0.40),
        (0.158, 0.445),
        (0.152, 0.468),
        (0.128, 0.468),
        (0.122, 0.415),
    ],
    clay_main,
    n=36,
    luz=0.32,
    deg=0.14,
    tapas=(True, False),
)
# Decorative clay band around belly
m_jar.torno(
    T((0.0, 0.0, 0.24)),
    [(0.229, 0.0), (0.235, 0.014), (0.235, 0.032), (0.229, 0.044)],
    srgb(122, 56, 34),
    n=36,
    luz=0.28,
    tapas=(False, False),
)
JAR = m_jar.objeto("jarra_arroz", C_OBJ, pg.mat_pintado("arcilla_pintada", rug=0.58, espec=0.26, canto=0.25), "codigo:rice_jar_prop", "objeto")
JAR.location = (JAR_X, JAR_Y, JAR_Z)

# White dry rice mound parented inside the jar rim
m_rice = pg.Malla()
m_rice.torno(
    T((0.0, 0.0, 0.395)),
    [
        (0.125, 0.0),
        (0.128, 0.025),
        (0.098, 0.048),
        (0.052, 0.064),
        (0.008, 0.070),
    ],
    srgb(246, 238, 214),
    n=28,
    luz=0.22,
    tapas=(False, True),
)
RICE = m_rice.objeto("arroz_tapa", C_OBJ, pg.mat_pintado("arroz_pintado", rug=0.88, espec=0.12, punteado=(28.0, 0.14)), "codigo:rice_jar_prop", "objeto")
RICE.parent = JAR

# --- Plain wooden spoon (origin at bottom of bowl; extends +Z to 0.62 m) ---
m_sp = pg.Malla()
wood_sp = srgb(184, 134, 78)
m_sp.torno(
    T((0.0, 0.0, 0.0)),
    [
        (0.010, 0.0),
        (0.036, 0.025),
        (0.044, 0.065),
        (0.030, 0.105),
        (0.016, 0.125),
        (0.014, 0.48),
        (0.019, 0.56),
        (0.021, 0.61),
        (0.012, 0.625),
    ],
    wood_sp,
    n=20,
    luz=0.30,
    deg=0.06,
)
SPOON = m_sp.objeto("cuchara", C_OBJ, pg.mat_pintado("madera_cuchara", rug=0.56, espec=0.24, veta=(2.0, 12.0, 0.14)), "codigo:rice_jar_prop", "mano")
SPOON.location = (JAR_X, JAR_Y, JAR_Z + 0.14)

# --- Parchment shop deed with red wax seal on the stone table ---
DEED_X, DEED_Y, DEED_Z = 0.44, TABLE_Y - 0.10, TABLE_Z + 0.005
m_deed = pg.Malla()
m_deed.caja(T((0.0, 0.0, 0.0)), (0.28, 0.21, 0.008), srgb(242, 224, 182), bisel=0.002, luz=0.18)
# Subtle ink text lines painted onto parchment
for row in range(4):
    ry = 0.065 - row * 0.032
    rw = 0.20 if row < 3 else 0.12
    m_deed.caja(T(((-0.20 + rw) * 0.5, ry, 0.0046)), (rw, 0.009, 0.002), srgb(62, 46, 38), bisel=0.0)
DEED = m_deed.objeto("escritura", C_OBJ, pg.M_("liso"), "codigo:rice_jar_prop", "objeto")
DEED.location = (DEED_X, DEED_Y, DEED_Z)

m_seal = pg.Malla()
m_seal.torno(T((0.085, -0.062, 0.004)), [(0.026, 0.0), (0.028, 0.006), (0.022, 0.010)], srgb(168, 34, 34), n=18, luz=0.28)
SEAL = m_seal.objeto("escritura_sello", C_OBJ, pg.M_("liso"), "codigo:rice_jar_prop", "objeto")
SEAL.parent = DEED

# --- Guard's spear (origin at bottom tip on flagstones z = 0.0) ---
SPEAR_X, SPEAR_Y = 1.62, -3.26
m_spr = pg.Malla()
m_spr.torno(T((0.0, 0.0, 0.0)), [(0.018, 0.0), (0.019, 1.92), (0.026, 1.94), (0.015, 1.96)], srgb(122, 82, 52), n=14, luz=0.25)
m_spr.torno(T((0.0, 0.0, 1.95)), [(0.016, 0.0), (0.044, 0.07), (0.032, 0.15), (0.004, 0.28)], srgb(176, 184, 198), n=12, luz=0.45)
SPEAR = m_spr.objeto("lanza", C_OBJ, pg.M_("metal"), "codigo:rice_jar_prop", "objeto")
SPEAR.location = (SPEAR_X, SPEAR_Y, 0.0)

# --- Save world positions metadata for shot_rice_jar.py ---
pos_data = {
    "mpp": 0.0026817,
    "table": {"x": TABLE_X, "y": TABLE_Y, "z": TABLE_Z, "w": TABLE_W, "d": TABLE_D},
    "jar": {"x": JAR_X, "y": JAR_Y, "z": JAR_Z},
    "spoon": {"x": JAR_X, "y": JAR_Y, "z": JAR_Z + 0.14},
    "deed": {"x": DEED_X, "y": DEED_Y, "z": DEED_Z},
    "spear": {"x": SPEAR_X, "y": SPEAR_Y, "z": 0.0},
    "cartas": [
        {"n": "merchant", "x": -0.74, "y": -3.62},
        {"n": "collector", "x": 0.76, "y": -3.58},
        {"n": "guard", "x": 1.38, "y": -3.18},
    ],
}
pos_path = sp.work("rice_jar_world_pos.json")
with open(pos_path, "w", encoding="utf-8") as fh:
    json.dump(pos_data, fh, indent=2)

# Save world .blend
world_blend = sp.work("rice_jar_world.blend")
bpy.ops.wm.save_as_mainfile(filepath=world_blend, compress=True)
print("RICE_JAR_WORLD OK ->", world_blend)

# Optional world-only preview still (Step 2-3 check without characters)
if "still" in P:
    cd = bpy.data.cameras.new("cam_world")
    cd.sensor_fit = "HORIZONTAL"
    cd.sensor_width = 36
    cd.lens = 58.0
    cam = bpy.data.objects.new("cam_world", cd)
    sc.collection.objects.link(cam)
    cam.location = (0.0, -8.35, 1.52)
    cam.rotation_euler = (Vector((0.0, -3.95, 1.15)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    Wr, Hr = [int(v) for v in P.get("res", "540x960").split("x")]
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = Wr, Hr, 100
    render_recipe.ajustar(sc, muestras=int(P.get("spp", 32)), dispositivo=P.get("device", "auto"))
    out_png = os.path.abspath(P["still"])
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    im = sc.render.image_settings
    if hasattr(im, "media_type"):
        im.media_type = "IMAGE"
    im.file_format = "PNG"
    im.color_mode = "RGB"
    sc.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    print("RICE_JAR_WORLD STILL ->", out_png)
