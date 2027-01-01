"""world_rice_jar.py - Painted, atmospheric sunlit market courtyard for "The Rice Jar Bet".

Built with studio/world/painted.py following the exact look recipe of studio/example_forge/world_forge.py
(zero external model downloads needed). Saves <work>/rice_jar_world.blend and <work>/rice_jar_world_pos.json.

Optional args after "--":
    az, el, sol, cielo, expo   sun/sky lighting overrides for pg.luz_suave
    still=<path.png>           also render a world-only still (no characters)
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


def marca(ob, origen, clase=None):
    ob["origen"] = origen
    if clase:
        ob["clase"] = clase


C_SUELO, C_OBJ, C_MUNDO, C_FX, C_MUN, C_LUZ = [
    coleccion(n) for n in ("SL_suelo", "SL_objetos", "SL_mundo", "SL_fx", "MUNECOS", "SL_luz")
]

# --- Lighting: warm afternoon sun + violet/lilac sky fill (neutral view) ---
SOL, AL_SOL = pg.luz_suave(
    sc,
    C_LUZ,
    az=par("az", 18.0),
    el=par("el", 34.0),
    sol=par("sol", 4.8),
    cielo_f=par("cielo", 0.52),
    expo=par("expo", 0.0),
    color_sol=(1.0, 0.87, 0.68),
    color_cielo=(0.56, 0.60, 1.0),
    angulo=par("angulo", 1.7),
)
sc.cycles.blur_glossy = 1.0
sc.cycles.sample_clamp_indirect = 10.0
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False

CAM_REF = (-1.15, -11.6, 1.44)

# --- Huge seamless painted sky backdrop (never shows card edges!) ---
pg.cielo_png = pg.cielo_png5
pg.cielo(sc, 0.0, sp.work("tex", "sky_market.png"), y=150.0, ancho_m=240.0, alto_m=150.0)

# --- Sunlit flagstone courtyard ---
pg.suelo_losas(
    C_SUELO,
    -9.5,
    -15.0,
    9.5,
    3.4,
    mat=pg.mat_losa(
        nombre="losa_mercado",
        rug=par("rug", 0.12),
        reflejo=(0.22, 0.10),
        onda=0.11,
        mota=0.10,
    ),
    tintes=(
        (1.0, 1.0, 1.0),
        (1.09, 1.0, 0.90),
        (0.94, 0.96, 1.08),
        (0.96, 0.95, 0.96),
        (1.05, 0.97, 0.98),
    ),
    val=(0.86, 1.10),
)

# --- Left low stone courtyard wall opening to distant trees & house ---
pg.tapia(C_MUNDO, -9.2, -0.92, 3.10, alto=1.08, nombre="tapia_mercado")

# --- Right timber-framed market house with stepped tiles, thatch overhang & rafters ---
XI, XD, YP = -0.90, 8.6, 2.95
POSTES = [XI + 0.10, 0.95, 2.60, 4.25, 5.90, 7.55, XD - 0.10]
pg.pared_entramado(C_MUNDO, XI, XD, YP, POSTES, "mercado", puerta=2, diagonales=(0, 2))
pg.tejado_paja(
    C_MUNDO,
    XI - 0.48,
    XD + 0.42,
    YP - 0.78,
    3.38,
    YP + 2.45,
    5.92,
    "mercado_tejado",
    r_rollo=0.34,
    r_palo=0.11,
    trazo=2800,
    trazo_hasta=0.5,
    luz_rollo=0.85,
    canto_rollo=0.82,
)
X0T, X1T, YA, ZA, YC, ZC = XI - 0.48, XD + 0.42, YP - 0.78, 3.38, YP + 2.45, 5.92
LT = math.hypot(YC - YA, ZC - ZA)
ANG = math.atan2(ZC - ZA, YC - YA)
DT = Vector((0, YC - YA, ZC - ZA)) / LT
NT = Vector((0, -(ZC - ZA), YC - YA)) / LT
rt = random.Random(77)
WT = X1T - X0T

mt_ = pg.Malla()
TEJ0 = Vector((X0T - 0.03, YA, ZA)) + DT * (0.50 * LT) + NT * 0.34
pg.tejas_escalon(mt_, T(TEJ0) @ R(ANG, "X"), WT + 0.06, 0.45 * LT, rt, onda=0.04, dv=0.085)
mt_.objeto("mercado_tejas", C_MUNDO, pg.M_("teja"), wn=False, liso=False)

mb2 = pg.Malla()
mb2.caja(
    T(Vector(((X0T + X1T) / 2, YA, ZA)) + DT * (0.74 * LT) + NT * 0.30) @ R(ANG, "X"),
    (WT + 0.04, 0.50 * LT, 0.06),
    tuple(c * 0.5 for c in PAL["teja"][3]),
    bisel=0.0,
    deg=0.0,
    luz=0.0,
)
mb2.objeto("mercado_tejas_base", C_MUNDO, pg.M_("liso"))

mro = pg.Malla()
mro.torno(
    T(Vector((X0T - 0.08, YA, ZA)) + DT * (0.487 * LT) + NT * 0.39) @ R(math.pi / 2, "Y"),
    [(0.0, 0.0), (0.11, 0.02), (0.125, 0.10), (0.125, WT + 0.06), (0.11, WT + 0.14), (0.0, WT + 0.16)],
    pg.varia(PAL["rollo"], rt, 0.05),
    n=14,
    luz=0.85,
    canto=0.82,
)
mro.objeto("mercado_rollo_teja", C_MUNDO, pg.M_("madera"))

mal = pg.Malla()
mal.caja(
    T(Vector(((X0T + X1T) / 2, YA, ZA)) + DT * (-0.035) + NT * 0.12) @ R(ANG, "X"),
    (WT + 0.03, 0.10, 0.42),
    tuple(c * 0.56 for c in PAL["paja"]),
    bisel=0.03,
    seg=2,
    deg=0.0,
    luz=0.0,
    eje=0,
    rnd=rt,
)
mal.objeto("mercado_alero_canto", C_MUNDO, pg.M_("paja"))

# Timber rafters & side gable
ml = pg.Malla()
rb = random.Random(31)
for k_ in range(int((XD - XI) / 0.62) + 1):
    ml.caja(
        T((XI + 0.1 + k_ * 0.62, YP - 0.42, 3.42)) @ R(math.atan2(2.54, 3.2), "X"),
        (0.11, 0.96, 0.13),
        pg.varia(PAL["viga"], rb),
        bisel=0.02,
        canto=0.36,
        rnd=rb,
    )
ml.caja(T((XI + 0.02, YP + 2.45, 1.75)), (0.18, 4.6, 3.5), PAL["yeso"], bisel=0.02, deg=0.2)
n0 = len(ml.V)
ml.V += [Vector((XI - 0.02, YP - 0.1, 3.36)), Vector((XI - 0.02, YP + 4.9, 3.36)), Vector((XI - 0.02, YP + 2.45, 5.88))]
ml.F.append([n0 + 2, n0 + 1, n0])
ml.C += [(*PAL["yeso"], 1.0)] * 3
ml.UV += [(0, 0)] * 3
ml.objeto("mercado_canes", C_MUNDO, pg.M_("madera"))

# Warm roof bounce light so the thatch/tiles glow
rb_l = bpy.data.lights.new("rebote_tejado", "SUN")
rb_l.energy = par("rebote", 1.15)
rb_l.color = (1.0, 0.84, 0.62)
rb_l.use_shadow = False
rbo_ = bpy.data.objects.new("rebote_tejado", rb_l)
C_LUZ.objects.link(rbo_)
rbo_.visible_glossy = False
rbo_.rotation_euler = (-Vector((-AL_SOL.x, -AL_SOL.y, 0.80)).normalized()).to_track_quat("-Z", "Y").to_euler()
c_rb = bpy.data.collections.new("sd_rebote")
rbo_.light_linking.receiver_collection = c_rb
for o in bpy.data.objects:
    if o.name.startswith(("mercado_tejado", "mercado_tejas", "mercado_rollo_teja", "mercado_alero")):
        c_rb.objects.link(o)

# --- Two wrought-iron wall lanterns with glowing warm glass & light pools ---
def emisor(nombre, color, fuerza):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = fuerza
    nt.links.new(e.outputs[0], o.inputs[0])
    return m

M_FAROL = emisor("farol_glow", (1.0, 0.68, 0.28), 5.5)
PARED = ("mercado_yeso", "mercado_vigas", "mercado_zocalo", "valla_baja", "barril_mercado", "caja_mercado", "farol_a", "farol_b")
for tag, lx, lz in (("a", 0.95, 2.05), ("b", 2.60, 2.38)):
    mf = pg.Malla()
    mf.caja(T((lx, YP - 0.24, lz + 0.30)), (0.05, 0.42, 0.05), PAL["hierro"], bisel=0.01, seg=2, canto=0.45)
    mf.caja(T((lx, YP - 0.42, lz + 0.22)), (0.025, 0.025, 0.14), PAL["hierro"], bisel=0.005, seg=2)
    mf.torno(T((lx, YP - 0.42, lz + 0.14)), [(0.11, 0.0), (0.09, 0.04), (0.02, 0.09)], PAL["hierro"], n=6)
    mf.torno(T((lx, YP - 0.42, lz - 0.10)), [(0.08, 0.0), (0.10, 0.03)], PAL["hierro"], n=6)
    mf.objeto("farol_%s" % tag, C_MUNDO, pg.M_("metal"), "codigo:rice_jar_world", "mundo")

    mg = pg.Malla()
    mg.torno(T((lx, YP - 0.42, lz - 0.07)), [(0.068, 0.0), (0.076, 0.20)], (1.0, 0.72, 0.32), n=6, luz=0.0)
    gl = mg.objeto("farol_%s_luz" % tag, C_FX, M_FAROL, "codigo:rice_jar_world", "fx")
    gl.visible_shadow = False

    pg.resplandor(C_LUZ, "charco_farol_%s_pared" % tag, (lx, YP - 0.32, lz), 7.5, PARED, color=(1.0, 0.62, 0.24), radio=0.12)
    pg.resplandor(C_LUZ, "charco_farol_%s_suelo" % tag, (lx, YP - 0.52, 1.15), 26.0, ("patio_losas", "patio_juntas"), color=(1.0, 0.60, 0.22), radio=0.28)

# --- Low wooden fence, hanging spice ristra, barrel & crate ---
mva = pg.Malla()
rv_ = random.Random(15)
for xv in (2.0, 2.85, 3.70, 4.55):
    mva.caja(T((xv, 1.45, 0.44)) @ R(rv_.uniform(-0.03, 0.03), "Y"), (0.11, 0.11, 0.88), pg.varia(PAL["tabla"], rv_), bisel=0.02, canto=0.36, rnd=rv_)
for zv in (0.32, 0.66):
    mva.caja(T((3.28, 1.38, zv)) @ R(rv_.uniform(-0.01, 0.01), "Y"), (2.85, 0.05, 0.10), pg.varia(PAL["tabla"], rv_), bisel=0.018, canto=0.36, rnd=rv_)
mva.objeto("valla_baja", C_MUNDO, pg.M_("madera"))

mri = pg.Malla()
rr_ = random.Random(21)
XR, YR = 0.20, YP - 0.28
mri.torno(T((XR, YR, 2.42)), [(0.0, 0.0), (0.008, 0.005), (0.008, 0.86), (0.0, 0.865)], srgb(150, 118, 78), n=6, luz=0.2)
for k_ in range(10):
    a_ = k_ * 2.4
    c_ = srgb(206, 146, 82) if k_ % 4 else srgb(154, 68, 70)
    mri.torno(
        T((XR + 0.045 * math.cos(a_), YR + 0.045 * math.sin(a_), 2.44 + k_ * 0.078)) @ R(rr_.uniform(-0.3, 0.3), "X"),
        [(0.0, 0.0), (0.030, 0.006), (0.052, 0.040), (0.047, 0.072), (0.020, 0.096), (0.008, 0.125), (0.0, 0.13)],
        pg.varia(c_, rr_, 0.06),
        n=10,
        luz=0.30,
    )
mri.objeto("mercado_ristra", C_MUNDO, pg.M_("liso"))

# 16-stave cooper's barrel with bowed wooden staves, recessed plank lid, hammered-iron hoops & rivets
BX, BY = 2.15, -1.65
mbar = pg.Malla()
mhoop = pg.Malla()
rbar = random.Random(63)
def _barrel_r(z):
    u = z / 0.84
    return 0.235 + 0.072 * math.sin(math.pi * u)

n_staves = 16
tier_z = [0.0, 0.28, 0.56, 0.84]
for i in range(n_staves):
    ang = (2.0 * math.pi * i) / n_staves
    scol = pg.varia(PAL["tabla"], rbar, 0.09, 0.015, 0.08)
    for t0, t1 in zip(tier_z, tier_z[1:]):
        r0, r1 = _barrel_r(t0), _barrel_r(t1)
        rm = 0.5 * (r0 + r1)
        zm = 0.5 * (t0 + t1)
        seg_h = math.hypot(r1 - r0, t1 - t0) + 0.012
        tilt = math.atan2(r0 - r1, t1 - t0)
        stave_w = (2.0 * math.pi * rm / n_staves) - 0.008
        M_st = T((BX + rm * math.cos(ang), BY + rm * math.sin(ang), zm)) @ R(ang, "Z") @ R(tilt, "Y")
        mbar.caja(M_st, (0.042, stave_w, seg_h), scol, bisel=0.006, deg=0.05, canto=0.35, rnd=rbar)
# Recessed wooden plank lid
for pk in range(-2, 3):
    mbar.caja(T((BX + pk * 0.085, BY, 0.78)), (0.080, 0.42, 0.032), pg.varia(PAL["tabla"], rbar, 0.07), bisel=0.005, rnd=rbar)
mbar.objeto("barril_mercado", C_MUNDO, pg.M_("madera"), "codigo:rice_jar_world", "mundo")

# 3 hammered-iron hoops with small rivets
for hz in (0.12, 0.42, 0.72):
    rh = _barrel_r(hz) + 0.022
    mhoop.torno(
        T((BX, BY, hz)),
        [(rh - 0.006, -0.024), (rh + 0.006, -0.018), (rh + 0.006, 0.018), (rh - 0.006, 0.024)],
        srgb(66, 62, 66),
        n=28,
        luz=0.34,
        tapas=(False, False),
    )
    for ri in range(8):
        ra = (2.0 * math.pi * ri) / 8.0 + hz * 2.0
        mhoop.torno(
            T((BX + (rh + 0.008) * math.cos(ra), BY + (rh + 0.008) * math.sin(ra), hz)) @ R(ra, "Z") @ R(math.pi / 2, "Y"),
            [(0.011, 0.0), (0.009, 0.008), (0.0, 0.011)],
            srgb(112, 108, 114),
            n=8,
            luz=0.4,
            tapas=(False, False),
        )
mhoop.objeto("barril_aros", C_MUNDO, pg.M_("metal"), "codigo:rice_jar_world", "mundo")

mcra = pg.Malla()
rcr = random.Random(41)
for cz in (0.08, 0.24, 0.40):
    mcra.caja(T((-1.95, -2.05, cz)), (0.58, 0.44, 0.14), pg.varia(PAL["tabla"], rcr, 0.05), bisel=0.012, canto=0.35, rnd=rcr)
for cx_ in (-0.26, 0.26):
    for cy_ in (-0.19, 0.19):
        mcra.caja(T((-1.95 + cx_, -2.05 + cy_, 0.24)), (0.06, 0.06, 0.48), PAL["viga"], bisel=0.01)
mcra.objeto("caja_mercado", C_MUNDO, pg.M_("madera"))

# --- Distant painted house, autumn maple trees, meadow & distance mist veil ---
pg.casa(C_MUNDO, (-4.2, 14.8, 0), rz=math.radians(-26), nombre="casa_lejana")
for i_, (px, py, at_, ra_, pal_, pz) in enumerate((
    (-4.5, 9.2, 3.6, 3.1, "arce_naranja", 0.0),
    (-0.5, 11.0, 4.8, 2.7, "arce_amarillo", 0.0),
    (4.9, 10.4, 4.3, 2.6, "arce_rojo", 0.0),
    (9.8, 11.2, 3.5, 3.0, "arce_amarillo", 0.0),
    (-9.2, 12.2, 3.8, 3.2, "arce_amarillo", 0.0),
    (-1.4, 19.2, 4.6, 3.6, "arce_rojo", 0.0),
    (3.2, 20.6, 4.4, 3.6, "arce_naranja", 0.0),
)):
    pg.arce5(
        C_MUNDO,
        (px, py, pz),
        at_,
        ra_,
        pal_,
        semilla=40 + i_,
        hojas=850 if py < 14 else 450,
        racimos=int(par("racimos", 2800)) if py < 14 else int(par("racimos", 2800) * 0.45),
        luz=Vector((0.50, -0.25, 0.82)),
        ojo=CAM_REF,
    )

mp_ = pg.Malla()
mp_.caja(T((0, 43.0, -0.07)), (160.0, 78.0, 0.1), srgb(168, 164, 92), bisel=0.0, deg=0.0, luz=0.0)
mp_.objeto("prado", C_MUNDO, pg.M_("liso"), "codigo:mundo_terreno", wn=False, liso=False)

# Distance mist veil separating courtyard from distant hills/trees
mb_, nb_, Nb_, Lb_ = pg._nt("bruma_velo")
ob_ = Nb_("ShaderNodeOutputMaterial")
xb_ = Nb_("ShaderNodeMixShader")
tb_ = Nb_("ShaderNodeBsdfTransparent")
eb_ = Nb_("ShaderNodeEmission")
eb_.inputs["Color"].default_value = (0.82, 0.80, 0.98, 1)
eb_.inputs["Strength"].default_value = 0.85
gb_ = Nb_("ShaderNodeNewGeometry")
sb_ = Nb_("ShaderNodeSeparateXYZ")
Lb_(gb_.outputs["Position"], sb_.inputs[0])
Lb_(pg._rango(nb_, sb_.outputs[2], 0.0, 7.0, par("bruma", 0.22), 0.0, True), xb_.inputs[0])
Lb_(tb_.outputs[0], xb_.inputs[1])
Lb_(eb_.outputs[0], xb_.inputs[2])
Lb_(xb_.outputs[0], ob_.inputs[0])
mb_["sin_bruma"] = 1
me_ = bpy.data.meshes.new("bruma_velo")
bmv = bmesh.new()
bmv.faces.new([bmv.verts.new(v) for v in ((-80, 12.6, -1), (80, 12.6, -1), (80, 12.6, 8), (-80, 12.6, 8))])
bmv.to_mesh(me_)
bmv.free()
me_.materials.append(mb_)
vb_ = bpy.data.objects.new("bruma_velo", me_)
C_FX.objects.link(vb_)
marca(vb_, "codigo:mundo_bruma", "fx")
vb_.visible_shadow = False
vb_.visible_glossy = False
vb_.visible_diffuse = False

# --- Organic slumped burlap grain sacks (bmesh cloth folds + double hemp ropes + 1 open rice sack) ---
from mathutils import noise as _noise

def _make_sack(name, pos, rad, h, col, seed, open_top=False):
    bm = bmesh.new()
    segs, rings = 28, 14
    rnd_s = random.Random(seed)
    lean_x = rnd_s.uniform(-0.045, 0.045)
    lean_y = rnd_s.uniform(-0.035, 0.035)
    n_folds = rnd_s.randint(6, 9)
    phase = rnd_s.uniform(0.0, 6.28)
    grid = []
    for j in range(rings + 1):
        u = j / rings
        z = h * (u if not open_top else u * 0.80)
        if not open_top:
            if u < 0.12:
                br = rad * (0.76 + 0.30 * math.sin((u / 0.12) * math.pi * 0.5))
            elif u < 0.68:
                t = (u - 0.12) / 0.56
                br = rad * (1.06 - 0.24 * t - 0.18 * (t ** 2.2))
            elif u < 0.84:
                t = (u - 0.68) / 0.16
                br = rad * (0.64 - 0.42 * math.sin(t * math.pi * 0.5))
            else:
                t = (u - 0.84) / 0.16
                br = rad * (0.22 + 0.26 * (t ** 0.85))
        else:
            if u < 0.14:
                br = rad * (0.78 + 0.30 * math.sin((u / 0.14) * math.pi * 0.5))
            elif u < 0.84:
                t = (u - 0.14) / 0.70
                br = rad * (1.08 - 0.22 * t)
            else:
                t = (u - 0.84) / 0.16
                br = rad * (0.86 + 0.11 * math.sin(t * math.pi))
        row = []
        for i in range(segs):
            a = (2.0 * math.pi * i) / segs
            # Cloth pleating near neck & gentle heavy slump at belly
            pleat_amt = (0.17 if not open_top else 0.06) * max(0.0, (u - 0.52) / 0.48)
            pleat = 1.0 + pleat_amt * math.sin(n_folds * a + phase)
            slump = 1.0 + 0.09 * math.sin(2.0 * a + phase * 0.7) * (1.0 - u)
            lump = 0.032 * rad * _noise.noise(Vector((math.cos(a) * 1.8 + seed, math.sin(a) * 1.8, u * 3.1)))
            rr = max(0.03, br * pleat * slump + lump)
            sx = pos[0] + rr * math.cos(a) + lean_x * (u ** 1.3)
            sy = pos[1] + rr * math.sin(a) + lean_y * (u ** 1.3)
            sz = pos[2] + z + (0.018 * math.sin(3.0 * a + phase) if u > 0.82 else 0.0)
            row.append(bm.verts.new((sx, sy, max(pos[2], sz))))
        grid.append(row)
    for j in range(rings):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((grid[j][i], grid[j][ni], grid[j + 1][ni], grid[j + 1][i])).smooth = True
    # Cap bottom
    bm.faces.new(grid[0][::-1])
    if not open_top:
        bm.faces.new(grid[-1])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    # Vertex colour attribute with warm-to-dark gravity shading
    at = me.color_attributes.new("col", "FLOAT_COLOR", "CORNER")
    cols = []
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uu = min(1.0, max(0.0, (v.z - pos[2]) / max(0.1, h)))
            g_k = 0.74 + 0.34 * uu
            cols.extend((col[0] * g_k, col[1] * g_k, col[2] * g_k, 1.0))
    at.data.foreach_set("color", cols)
    me.materials.append(pg.mat_pintado("arpillera_v2", rug=0.94, espec=0.06, punteado=(26.0, 0.22), veta=(8.0, 8.0, 0.16)))
    ob = bpy.data.objects.new(name, me)
    C_MUNDO.objects.link(ob)
    marca(ob, "codigo:rice_jar_world", "mundo")
    return ob

sacks_objs = [
    _make_sack("saco_grano_0", (-1.48, -2.56, 0.0), 0.31, 0.60, srgb(188, 148, 94), 101),
    _make_sack("saco_grano_1", (-0.98, -2.42, 0.0), 0.27, 0.50, srgb(174, 136, 86), 202, open_top=True),
    _make_sack("saco_grano_2", (-1.28, -2.46, 0.44), 0.25, 0.46, srgb(198, 160, 108), 303),
    _make_sack("saco_grano_3", (1.90, -2.30, 0.0), 0.30, 0.58, srgb(180, 142, 92), 404),
]

# Double-coil twisted hemp ropes on the tied sacks
m_ropes = pg.Malla()
for pos, rad, h in (
    ((-1.48, -2.56, 0.0), 0.31, 0.60),
    ((-1.28, -2.46, 0.44), 0.25, 0.46),
    ((1.90, -2.30, 0.0), 0.30, 0.58),
):
    for rz_off in (0.0, 0.022):
        m_ropes.torno(
            T((pos[0], pos[1], pos[2] + h * 0.81 + rz_off)),
            [(rad * 0.23, 0.0), (rad * 0.27, 0.012), (rad * 0.27, 0.024), (rad * 0.23, 0.032)],
            srgb(108, 72, 38),
            n=20,
            tapas=(False, False),
        )
m_ropes.objeto("sacos_cuerdas", C_MUNDO, pg.M_("madera"), "codigo:rice_jar_world", "mundo")

# Bright dry rice peeking inside the open front-left grain sack!
m_sack_rice = pg.Malla()
m_sack_rice.torno(
    T((-0.98, -2.42, 0.34)),
    [(0.21, 0.0), (0.20, 0.03), (0.14, 0.068), (0.06, 0.088), (0.008, 0.095)],
    srgb(249, 243, 224),
    n=20,
    luz=0.22,
    tapas=(False, True),
)
m_sack_rice.objeto("saco_arroz_abierto", C_MUNDO, pg.mat_pintado("arroz_saco", rug=0.88, espec=0.12, punteado=(34.0, 0.16)), "codigo:rice_jar_world", "mundo")

# --- Rustic medieval wooden market table (top at z = 0.72 m so aprons & coats show!) ---
TABLE_X, TABLE_Y, TABLE_Z = 0.0, -4.18, 0.72
TABLE_W, TABLE_D = 1.38, 0.62
m_tab = pg.Malla()
rtab = random.Random(55)
# Individual beveled wooden planks on top
n_planks = 4
pw = (TABLE_D - 0.018) / n_planks
for i in range(n_planks):
    py = TABLE_Y - TABLE_D * 0.5 + 0.009 + pw * (i + 0.5)
    m_tab.caja(
        T((TABLE_X, py, TABLE_Z - 0.032)),
        (TABLE_W, pw - 0.006, 0.064),
        pg.varia(PAL["tabla"], rtab, 0.07),
        bisel=0.010,
        deg=0.06,
        canto=0.38,
        rnd=rtab,
    )
# Apron skirt beams
m_tab.caja(T((TABLE_X, TABLE_Y - TABLE_D * 0.36, TABLE_Z - 0.105)), (TABLE_W - 0.18, 0.055, 0.09), PAL["viga"], bisel=0.008, deg=0.10)
m_tab.caja(T((TABLE_X, TABLE_Y + TABLE_D * 0.36, TABLE_Z - 0.105)), (TABLE_W - 0.18, 0.055, 0.09), PAL["viga"], bisel=0.008, deg=0.10)
# Chunky timber legs + side crossbars + diagonal X-brace stretcher
for lx in (-0.54, 0.54):
    for ly in (-0.21, 0.21):
        m_tab.caja(T((TABLE_X + lx, TABLE_Y + ly, (TABLE_Z - 0.064) * 0.5)), (0.10, 0.10, TABLE_Z - 0.064), pg.varia(PAL["viga"], rtab, 0.05), bisel=0.012, deg=0.16, rnd=rtab)
    m_tab.caja(T((TABLE_X + lx, TABLE_Y, 0.16)), (0.075, TABLE_D - 0.14, 0.075), PAL["viga"], bisel=0.008)
m_tab.caja(T((TABLE_X, TABLE_Y, 0.18)), (1.06, 0.065, 0.065), PAL["viga"], bisel=0.008)
for sx in (-1, 1):
    m_tab.caja(T((TABLE_X + sx * 0.26, TABLE_Y, 0.42)) @ R(sx * 0.58, "Y"), (0.58, 0.048, 0.048), PAL["viga"], bisel=0.006)
m_tab.objeto("mesa_madera", C_OBJ, pg.M_("madera"), "codigo:rice_jar_world", "objeto")

# Dark iron corner brackets on table
m_ir = pg.Malla()
for lx in (-TABLE_W * 0.5 + 0.015, TABLE_W * 0.5 - 0.015):
    for ly in (-TABLE_D * 0.5 + 0.015, TABLE_D * 0.5 - 0.015):
        m_ir.caja(T((TABLE_X + lx, TABLE_Y + ly, TABLE_Z - 0.032)), (0.042, 0.042, 0.068), PAL["hierro"], bisel=0.005)
m_ir.objeto("mesa_herrajes", C_OBJ, pg.M_("metal"), "codigo:rice_jar_world", "objeto")

# --- Hero 40-lb wheel-thrown terracotta clay rice jar (ribbed profile, rolled rim, glazed band & 2 ear handles) ---
JAR_X, JAR_Y, JAR_Z = -0.02, TABLE_Y, TABLE_Z
m_jar = pg.Malla()
clay_main = srgb(202, 102, 54)
m_jar.torno(
    T((0.0, 0.0, 0.0)),
    [
        (0.138, 0.0),
        (0.152, 0.018),
        (0.146, 0.032),
        (0.184, 0.080),
        (0.218, 0.140),
        (0.226, 0.156),  # potter's rib
        (0.228, 0.172),
        (0.246, 0.240),
        (0.242, 0.256),  # potter's rib
        (0.238, 0.295),
        (0.204, 0.358),
        (0.166, 0.398),
        (0.140, 0.428),
        (0.148, 0.448),
        (0.176, 0.478),  # thick rolled lip
        (0.178, 0.498),
        (0.158, 0.514),
        (0.136, 0.506),
        (0.128, 0.445),
    ],
    clay_main,
    n=44,
    luz=0.38,
    deg=0.18,
    tapas=(True, False),
)
# Dark chestnut glazed shoulder band + cream decorative slip dots
m_jar.torno(
    T((0.0, 0.0, 0.268)),
    [(0.241, 0.0), (0.249, 0.012), (0.246, 0.032), (0.238, 0.044)],
    srgb(104, 42, 24),
    n=44,
    luz=0.35,
    tapas=(False, False),
)
for di in range(18):
    da = (2.0 * math.pi * di) / 18.0
    m_jar.torno(
        T((0.249 * math.cos(da), 0.249 * math.sin(da), 0.290)) @ R(da, "Z") @ R(math.pi / 2, "Y"),
        [(0.011, 0.0), (0.010, 0.006), (0.0, 0.010)],
        srgb(236, 206, 152),
        n=8,
        luz=0.30,
        tapas=(False, False),
    )
# Two sculpted curved clay ear-handles on left & right shoulders
for side in (-1.0, 1.0):
    pts = [
        (side * 0.175, 0.390),
        (side * 0.252, 0.382),
        (side * 0.280, 0.335),
        (side * 0.268, 0.282),
        (side * 0.228, 0.258),
    ]
    for p0, p1 in zip(pts, pts[1:]):
        mx, mz = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        seg_l = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) + 0.018
        ang_h = math.atan2(p1[0] - p0[0], p1[1] - p0[1])
        m_jar.caja(T((mx, 0.0, mz)) @ R(ang_h, "Y"), (0.036, 0.046, seg_l), srgb(168, 76, 40), bisel=0.012, seg=2, canto=0.4)

JAR = m_jar.objeto(
    "jarra_arroz",
    C_OBJ,
    pg.mat_pintado("arcilla_pintada", rug=0.46, espec=0.38, punteado=(20.0, 0.18), deg_z=0.22, canto=0.38),
    "codigo:rice_jar_prop",
    "objeto",
)
JAR.location = (JAR_X, JAR_Y, JAR_Z)

# Bumpy, organic white dry-rice mound + visible rice grain clusters peaking above the rim
m_rice = pg.Malla()
m_rice.torno(
    T((0.0, 0.0, 0.432)),
    [
        (0.136, 0.0),
        (0.138, 0.046),
        (0.112, 0.088),
        (0.064, 0.118),
        (0.008, 0.130),
    ],
    srgb(250, 244, 224),
    n=32,
    luz=0.26,
    tapas=(False, True),
)
rrg = random.Random(88)
for _ in range(28):
    ang = rrg.uniform(0.0, 6.283)
    rad = rrg.uniform(0.025, 0.125)
    gz = 0.556 - rad * 0.65 + rrg.uniform(-0.004, 0.008)
    m_rice.torno(
        T((rad * math.cos(ang), rad * math.sin(ang), gz)) @ R(rrg.uniform(0, 3.14), "X") @ R(rrg.uniform(0, 3.14), "Z"),
        [(0.0, -0.014), (0.008, -0.006), (0.009, 0.006), (0.0, 0.014)],
        srgb(252, 246, 228),
        n=6,
        luz=0.2,
    )
RICE = m_rice.objeto(
    "arroz_tapa",
    C_OBJ,
    pg.mat_pintado("arroz_pintado", rug=0.86, espec=0.14, punteado=(42.0, 0.18)),
    "codigo:rice_jar_prop",
    "objeto",
)
RICE.parent = JAR

# A few scattered grains of rice resting on the wooden table next to the jar
m_sc = pg.Malla()
rsc = random.Random(99)
for _ in range(14):
    sx = JAR_X + rsc.uniform(-0.28, 0.24)
    sy = JAR_Y + rsc.uniform(-0.24, -0.14)
    m_sc.torno(
        T((sx, sy, TABLE_Z + 0.006)) @ R(math.pi / 2, "X") @ R(rsc.uniform(0, 3.14), "Z"),
        [(0.0, -0.012), (0.006, -0.005), (0.006, 0.005), (0.0, 0.012)],
        srgb(250, 244, 224),
        n=6,
    )
m_sc.objeto("arroz_suelto", C_OBJ, pg.mat_pintado("arroz_suelto_m", rug=0.84, espec=0.14), "codigo:rice_jar_prop", "objeto")

# --- Rustic carved wooden spoon (origin at bottom of bowl; extends +Z to 0.66 m) ---
m_sp = pg.Malla()
m_sp.torno(
    T((0.0, 0.0, 0.0)),
    [
        (0.012, 0.0),
        (0.040, 0.028),
        (0.048, 0.072),
        (0.032, 0.115),
        (0.018, 0.138),
        (0.016, 0.50),
        (0.022, 0.59),
        (0.025, 0.645),
        (0.014, 0.665),
    ],
    srgb(196, 144, 82),
    n=20,
    luz=0.34,
    deg=0.06,
)
SPOON = m_sp.objeto(
    "cuchara",
    C_OBJ,
    pg.mat_pintado("madera_cuchara", rug=0.52, espec=0.28, veta=(2.0, 14.0, 0.18)),
    "codigo:rice_jar_prop",
    "mano",
)
SPOON.location = (JAR_X, JAR_Y, JAR_Z + 0.14)

# --- Parchment shop deed with dark ink border & crimson wax seal ---
DEED_X, DEED_Y, DEED_Z = 0.39, TABLE_Y - 0.09, TABLE_Z + 0.005
m_deed = pg.Malla()
m_deed.caja(T((0.0, 0.0, 0.0)), (0.29, 0.22, 0.008), srgb(245, 226, 182), bisel=0.002, luz=0.18)
for row in range(4):
    ry = 0.068 - row * 0.032
    rw = 0.20 if row < 3 else 0.12
    m_deed.caja(T(((-0.20 + rw) * 0.5, ry, 0.0046)), (rw, 0.010, 0.002), srgb(56, 40, 32), bisel=0.0)
DEED = m_deed.objeto("escritura", C_OBJ, pg.M_("liso"), "codigo:rice_jar_prop", "objeto")
DEED.location = (DEED_X, DEED_Y, DEED_Z)

m_seal = pg.Malla()
m_seal.torno(T((0.088, -0.065, 0.004)), [(0.028, 0.0), (0.030, 0.007), (0.023, 0.012)], srgb(176, 30, 32), n=18, luz=0.30)
SEAL = m_seal.objeto("escritura_sello", C_OBJ, pg.M_("liso"), "codigo:rice_jar_prop", "objeto")
SEAL.parent = DEED

# --- Guard's spear (origin at bottom tip on flagstones z = 0.0) ---
SPEAR_X, SPEAR_Y = 1.56, -3.28
m_spr = pg.Malla()
m_spr.torno(T((0.0, 0.0, 0.0)), [(0.019, 0.0), (0.020, 1.92), (0.028, 1.94), (0.016, 1.96)], srgb(122, 82, 52), n=14, luz=0.25)
m_spr.torno(T((0.0, 0.0, 1.95)), [(0.017, 0.0), (0.048, 0.07), (0.034, 0.16), (0.004, 0.29)], srgb(184, 192, 206), n=12, luz=0.45)
SPEAR = m_spr.objeto("lanza", C_OBJ, pg.M_("metal"), "codigo:rice_jar_prop", "objeto")
SPEAR.location = (SPEAR_X, SPEAR_Y, 0.0)

# --- Finishing pass (exactly like world_forge.py!): partial wall sun, brush variation, sunbeams, 3D ink lines ---
pg.sol_parcial(C_LUZ, "sol_pared", par("paz", 150.0), par("pel", 33.0), par("psol", 1.75), PARED, color=(1.0, 0.80, 0.56), angulo=0.5)
pg.pincel(
    [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(("mercado_yeso", "mercado_vigas", "mercado_zocalo", "mesa_madera", "barril_mercado", "caja_mercado", "valla_baja", "tapia_mercado", "jarra_arroz", "saco_grano_"))],
    mancha=(1.3, 0.13),
    union=(0.14, 0.17),
)
pg.rayos_sol(C_FX, AL_SOL, CAM_REF, (1.1, -2.0, 0.0), n=3, intensidad=par("rayos", 0.13), velo=par("velo", 0.015), ancho=(1.3, 2.2), largo=7.8, sep=1.9, inclina=2.2)

if par("linea", 1.6) > 0:
    kl_ = par("linea", 1.6)
    pg.linea([o for o in bpy.data.objects if o.name in ("mercado_tejado_rollo", "mercado_rollo_teja", "mercado_alero_canto")], grosor=0.011 * kl_, nombre="pg_linea_silueta")
    pg.linea([o for o in bpy.data.objects if o.name in ("mercado_vigas", "casa_lejana_vigas", "mesa_madera", "barril_mercado")], grosor=0.007 * kl_, intensidad=0.82, nombre="pg_linea_dentro")
    pg.linea([JAR, SPOON] + sacks_objs, grosor=0.0046 * kl_, intensidad=0.78, nombre="pg_linea_hero")
    vg_, ye_ = bpy.data.objects["mercado_vigas"], bpy.data.objects["mercado_yeso"]
    bbv_ = [vg_.matrix_world @ Vector(c) for c in vg_.bound_box]
    bby_ = [ye_.matrix_world @ Vector(c) for c in ye_.bound_box]
    tl_ = 0.0075 * kl_
    pg.linea_sobre([vg_], 1, min(v.y for v in bby_), grosor=tl_, intensidad=0.85, nombre="pg_linea_pared", col=C_MUNDO)
    yz_, zz_ = min(v.y for v in bbv_) - 0.004, min(v.z for v in bbv_) - tl_ / 2
    pg.linea_tramo(C_MUNDO, (min(v.x for v in bby_) - 0.2, yz_, zz_), (max(v.x for v in bby_) + 0.2, yz_, zz_), grosor=tl_, nombre="mercado_linea_zocalo")

# --- Save world positions metadata for shot_rice_jar.py ---
pos_data = {
    "mpp": 0.0026817,
    "table": {"x": TABLE_X, "y": TABLE_Y, "z": TABLE_Z, "w": TABLE_W, "d": TABLE_D},
    "jar": {"x": JAR_X, "y": JAR_Y, "z": JAR_Z},
    "spoon": {"x": JAR_X, "y": JAR_Y, "z": JAR_Z + 0.14},
    "deed": {"x": DEED_X, "y": DEED_Y, "z": DEED_Z},
    "spear": {"x": SPEAR_X, "y": SPEAR_Y, "z": 0.0},
    "cartas": [
        {"n": "merchant", "x": -0.58, "y": -3.72},
        {"n": "collector", "x": 0.68, "y": -3.66},
        {"n": "guard", "x": 1.32, "y": -3.22},
    ],
}
pos_path = sp.work("rice_jar_world_pos.json")
with open(pos_path, "w", encoding="utf-8") as fh:
    json.dump(pos_data, fh, indent=2)

world_blend = sp.work("rice_jar_world.blend")
bpy.ops.wm.save_as_mainfile(filepath=world_blend, compress=True)
print("RICE_JAR_WORLD OK ->", world_blend)

if "still" in P:
    cd = bpy.data.cameras.new("cam_world")
    cd.sensor_fit = "HORIZONTAL"
    cd.sensor_width = 36
    cd.lens = 82.0
    cam = bpy.data.objects.new("cam_world", cd)
    sc.collection.objects.link(cam)
    cam.location = CAM_REF
    cam.rotation_euler = (Vector((0.12, -3.85, 1.12)) - cam.location).to_track_quat("-Z", "Y").to_euler()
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
