// rice_jar_acting.ts - Frame-by-frame acting for "The Rice Jar Bet" (synced to projects/rice-jar-bet/timing.json).
// Default NF = 126 (4.2 s hook). Set RICE_NF=1230 for the full 41 s short.
// Run via: node studio/puppets/make.mjs studio/rice_jar/acting/rice_jar_acting.ts --out <dir>
import * as fs from "fs";
import { sale } from "../../puppets/out";
import { g } from "../../puppets/engine";
import { figura, Pose, Cara, sombraGiro } from "../../puppets/figure";
import { TODOS } from "../../puppets/cast";
import { ev, K } from "../../puppets/keys";

export const NF = Math.max(126, Number(process.env.RICE_NF || 126));
const S = true;
const TENSO = 0.975;
const breath = (f: number, amp = 1.0, period = 24, phase = 0) => amp * Math.sin((2 * Math.PI * (f + phase)) / period);
const blinkAt = (f: number, list: number[]) => list.some((a) => f === a || f === a + 1);

// --- Merchant (left) ---
const mG: K[] = [[0, 22, S], [126, 20, S], [372, 16, S], [516, 14, S], [588, 18, S], [744, 16, S], [903, 18, S], [1092, 20, S], [1230, 22, S]];
const mGC: K[] = [[0, 6, S], [60, 12, S], [126, 10, S], [327, 4, S], [372, -2, S], [516, 0, S], [588, 8, S], [744, 10, S], [903, 14, S], [1092, 6, S], [1230, 6, S]];
const mDx: K[] = [[0, 0.04, S], [40, 0.07, S], [126, 0.05, S], [372, 0.08, S], [430, 0.11, S], [490, 0.11, S], [588, 0.06, S], [744, 0.04, S], [1092, 0.08, S], [1230, 0.05, S]];
const mInc: K[] = [[0, 6, S], [45, 9, S], [126, 4, S], [372, 2, S], [420, -4, S], [432, 11, S], [448, -3, S], [462, 11, S], [478, -3, S], [492, 12, S], [516, 2, S], [588, 5, S], [744, -2, S], [819, -4, S], [1092, 4, S], [1230, 5, S]];
const mMx: K[] = [[0, 0.56, S], [25, 0.78, S], [65, 0.76, S], [126, 0.36, S], [372, 0.56, S], [420, 0.72, S], [432, 0.76, S], [448, 0.72, S], [462, 0.76, S], [478, 0.72, S], [492, 0.76, S], [588, 0.62, S], [650, 0.78, S], [744, 0.76, S], [819, 0.72, S], [957, 0.74, S], [1092, 0.88, S], [1230, 0.72, S]];
const mMy: K[] = [[0, -1.68, S], [25, -1.48, S], [65, -1.52, S], [126, -1.46, S], [372, -1.58, S], [420, -1.82, S], [432, -1.48, S], [448, -1.82, S], [462, -1.48, S], [478, -1.82, S], [492, -1.48, S], [588, -1.86, S], [650, -1.54, S], [744, -2.06, S], [819, -2.28, S], [957, -2.24, S], [1092, -2.26, S], [1230, -2.22, S]];
const mLx: K[] = [[0, -0.44, S], [372, -0.34, S], [420, 0.16, S], [432, 0.22, S], [448, 0.16, S], [462, 0.22, S], [478, 0.16, S], [492, 0.22, S], [516, -0.38, S], [744, -0.42, S], [1092, 0.12, S], [1145, -0.26, S], [1230, -0.36, S]];
const mLy: K[] = [[0, -1.44, S], [372, -1.42, S], [420, -1.78, S], [432, -1.48, S], [448, -1.78, S], [462, -1.48, S], [478, -1.78, S], [492, -1.48, S], [516, -1.44, S], [744, -1.42, S], [1092, -1.46, S], [1145, -1.48, S], [1230, -1.44, S]];

const caraMerchant = (f: number): Cara => {
  // Merchant deliberately does not blink during beat 4 (frames 327-372)
  if (blinkAt(f, [84, 210, 560, 710, 880, 1020, 1180])) {
    return { ojos: "cerrado", boca: f >= 1092 ? "sonrisa" : "neutra", cejas: [-4, -4, 0.02, 0.02] };
  }
  if (f < 126) return { ojos: "media", boca: "neutra", cejas: [-4, -8, 0.02, 0.04], mira: f < 30 ? 0 : 1 };
  if (f < 327) return { ojos: "media", boca: "mueca", cejas: [-6, -10, 0.02, 0.04], mira: 1 };
  if (f < 588) return { ojos: "duro", boca: "seria", cejas: [-8, -8, 0.02, 0.02], mira: 1 };
  if (f < 744) return { ojos: "media", boca: "neutra", cejas: [-4, -6, 0.02, 0.03], mira: 1 };
  if (f < 1092) return { ojos: "luna", boca: "sonrisa", cejas: [-4, -8, 0.02, 0.04], mira: 1 };
  return { ojos: "luna", boca: "sonrisa", cejas: [-6, -12, 0.02, 0.06], mira: 0 };
};

const poseMerchant = (f: number, manos?: "sin" | "solo"): Pose => {
  const b = breath(f, 0.012, 28, 0);
  const gVal = ev(mG, f);
  const gc = ev(mGC, f);
  return {
    giro: gVal,
    giroCabeza: gc,
    dx: ev(mDx, f),
    inclina: ev(mInc, f) + breath(f, 0.7, 30, 4),
    dobla: 0.02,
    baja: 0,
    cabeza: { rot: 2 + breath(f, 1.2, 34, 8), dx: 0.01, dy: b },
    cara: caraMerchant(f),
    mI: { en: [ev(mLx, f), ev(mLy, f) + b * 2], codo: 1, delante: true },
    mD: { en: [ev(mMx, f), ev(mMy, f) + b * 1.6], codo: -1, delante: true },
    pI: [-0.15, 0],
    pD: [0.14, 0],
    manos,
    tenso: TENSO,
    piernasRectas: true,
    brazosRectos: true,
    sombraCara: sombraGiro(gc),
  };
};

// --- Tax Collector (right) ---
const cG: K[] = [[0, -24, S], [126, -22, S], [255, -18, S], [327, -20, S], [516, -22, S], [744, -14, S], [819, -8, S], [903, -6, S], [1092, -12, S], [1230, -14, S]];
const cGC: K[] = [[0, -10, S], [126, -8, S], [255, -4, S], [516, -12, S], [744, -6, S], [819, -2, S], [1092, -6, S], [1230, -8, S]];
const cDx: K[] = [[0, -0.05, S], [126, -0.08, S], [255, -0.04, S], [588, -0.02, S], [744, 0.04, S], [819, 0.14, S], [903, 0.18, S], [1092, 0.16, S], [1230, 0.15, S]];
const cInc: K[] = [[0, -6, S], [126, -12, S], [190, 4, S], [255, -8, S], [327, -4, S], [516, 6, S], [744, 12, S], [819, 16, S], [903, 14, S], [1092, 10, S], [1230, 12, S]];
const cLx: K[] = [[0, -0.58, S], [150, -0.78, S], [185, -0.68, S], [220, -0.44, S], [255, -0.52, S], [327, -0.56, S], [588, -0.42, S], [744, -0.56, S], [819, -0.42, S], [1092, -0.34, S], [1230, -0.38, S]];
const cLy: K[] = [[0, -1.52, S], [150, -1.72, S], [185, -2.06, S], [220, -1.48, S], [255, -1.54, S], [327, -1.50, S], [588, -1.42, S], [744, -1.86, S], [819, -2.14, S], [1092, -1.88, S], [1230, -1.82, S]];
const cRx: K[] = [[0, 0.34, S], [126, 0.22, S], [255, 0.30, S], [588, 0.38, S], [744, 0.62, S], [819, 0.72, S], [1092, 0.58, S], [1230, 0.56, S]];
const cRy: K[] = [[0, -1.48, S], [126, -1.62, S], [255, -1.52, S], [588, -1.42, S], [744, -1.92, S], [819, -2.16, S], [1092, -1.90, S], [1230, -1.84, S]];

const caraCollector = (f: number): Cara => {
  const laugh = f >= 35 && f < 255;
  if (laugh) {
    return { ojos: "arco", boca: Math.floor(f / 4) % 2 ? "risa" : "abierta", cejas: [12, 12, 0.05, 0.05] };
  }
  if (blinkAt(f, [280, 460, 660, 990])) {
    return { ojos: "cerrado", boca: f >= 744 ? "o" : "sonrisa", cejas: [-8, -8, 0.04, 0.04] };
  }
  if (f < 35) return { ojos: "media", boca: "sonrisa", cejas: [6, -6, 0.02, 0.04], mira: -1 };
  if (f < 327) return { ojos: "luna", boca: "sonrisa", cejas: [10, 8, 0.04, 0.04], mira: -1 };
  if (f < 516) return { ojos: "punto", boca: "seria", cejas: [-4, -10, 0.02, 0.06], mira: -1 };
  if (f < 744) return { ojos: "punto", boca: "neutra", cejas: [-8, -12, 0.04, 0.07], mira: -1 };
  if (f < 819) return { ojos: "plato", boca: "o", cejas: [-14, -14, 0.09, 0.09], mira: -1 };
  if (f < 1092) return { ojos: "OO", boca: "grito", cejas: [-18, -18, 0.1, 0.1], mira: -1 };
  return { ojos: "plato", boca: "baja", cejas: [-16, -16, 0.07, 0.07], mira: -1 };
};

const poseCollector = (f: number, manos?: "sin" | "solo"): Pose => {
  const laughing = f >= 35 && f < 255;
  const lb = laughing ? 0.024 * Math.sin((2 * Math.PI * f) / 6) : breath(f, 0.011, 26, 7);
  const shock = f >= 819 && f < 1050 ? 0.45 * Math.sin((2 * Math.PI * f) / 5) : 0;
  const gc = ev(cGC, f);
  return {
    giro: ev(cG, f),
    giroCabeza: gc,
    dx: ev(cDx, f),
    inclina: ev(cInc, f) + (laughing ? 2.2 * Math.sin((2 * Math.PI * f) / 6) : shock),
    dobla: f >= 744 ? 0.08 : -0.02,
    baja: 0,
    cabeza: { rot: -4 + (laughing ? 3.5 * Math.sin((2 * Math.PI * f) / 6) : breath(f, 1.0, 30, 5)), dx: -0.01, dy: lb },
    cara: caraCollector(f),
    mI: { en: [ev(cLx, f) + shock * 0.03, ev(cLy, f) + lb * 2.2], codo: 1, delante: true },
    mD: { en: [ev(cRx, f) - shock * 0.03, ev(cRy, f) + lb * 1.8], codo: -1, delante: true },
    pI: [-0.15, 0],
    pD: [0.15, 0],
    manos,
    tenso: TENSO,
    piernasRectas: true,
    brazosRectos: true,
    sombraCara: sombraGiro(gc),
  };
};

// --- Guard (background right) ---
const gG: K[] = [[0, -14, S], [255, -18, S], [516, -12, S], [744, -10, S], [856, -6, S], [1092, -12, S], [1230, -14, S]];
const gGC: K[] = [[0, -6, S], [255, -10, S], [516, -4, S], [744, -8, S], [957, -2, S], [1230, -4, S]];
const gDx: K[] = [[0, -0.01, S], [372, -0.04, S], [516, -0.06, S], [856, 0.04, S], [1230, 0.02, S]];
const gInc: K[] = [[0, 2, S], [372, -4, S], [516, -8, S], [819, 10, S], [856, 12, S], [957, 2, S], [1230, 2, S]];
const gLx: K[] = [[0, -0.34, S], [372, -0.42, S], [819, -0.58, S], [957, -0.38, S], [1230, -0.36, S]];
const gLy: K[] = [[0, -1.36, S], [372, -1.42, S], [819, -1.96, S], [957, -1.52, S], [1230, -1.38, S]];
const gRx: K[] = [[0, 0.48, S], [855, 0.48, S], [868, 0.72, S], [957, 0.56, S], [1230, 0.48, S]];
const gRy: K[] = [[0, -1.56, S], [855, -1.56, S], [868, -1.86, S], [957, -1.62, S], [1230, -1.54, S]];

const caraGuard = (f: number): Cara => {
  if (blinkAt(f, [95, 310, 540, 770, 1040])) {
    return { ojos: "cerrado", boca: "neutra", cejas: [-4, -4, 0.02, 0.02] };
  }
  if (f < 140) return { ojos: "luna", boca: "neutra", cejas: [-4, -4, 0.02, 0.02], mira: -1 };
  if (f < 327) return { ojos: "arco", boca: "sonrisa", cejas: [4, 4, 0.02, 0.02], mira: -1 };
  if (f < 588) return { ojos: "punto", boca: "neutra", cejas: [-6, -10, 0.03, 0.05], mira: -1 };
  if (f < 819) return { ojos: "punto", boca: "o", cejas: [-10, -10, 0.05, 0.05], mira: -1 };
  if (f < 957) return { ojos: "OO", boca: "grito", cejas: [-16, -16, 0.09, 0.09], mira: -1 };
  return { ojos: "plato", boca: "sonrisa", cejas: [-8, -8, 0.04, 0.04], mira: -1 };
};

const poseGuard = (f: number, manos?: "sin" | "solo"): Pose => {
  const b = breath(f, 0.01, 32, 13);
  const gc = ev(gGC, f);
  return {
    giro: ev(gG, f),
    giroCabeza: gc,
    dx: ev(gDx, f),
    inclina: ev(gInc, f) + breath(f, 0.8, 34, 11),
    dobla: 0,
    baja: 0,
    cabeza: { rot: 1 + breath(f, 1.1, 36, 9), dy: b },
    cara: caraGuard(f),
    mI: { en: [ev(gLx, f), ev(gLy, f) + b * 1.6], codo: 1, delante: true },
    mD: { en: [ev(gRx, f), ev(gRy, f) + b * 1.4], codo: -1, delante: true },
    pI: [-0.1, 0],
    pD: [0.12, 0],
    manos,
    tenso: TENSO,
    piernasRectas: true,
    brazosRectos: true,
    sombraCara: sombraGiro(gc),
  };
};

export const poseDe = (n: string, f: number, manos?: "sin" | "solo"): Pose =>
  n === "merchant" ? poseMerchant(f, manos) : n === "collector" ? poseCollector(f, manos) : poseGuard(f, manos);

const fig = (n: string, f: number, manos?: "sin" | "solo") => figura(TODOS[n], poseDe(n, f, manos));
const z = (f: number) => String(f).padStart(3, "0");

const W = 760;
const H = 930;
const X0 = 380;
const Y0 = 900;
const AL = 1024;
const Kp = AL / H;
const w = Math.round(W * Kp);
const U = 0.0025;
const r1 = (v: number) => Math.round(v * 10) / 10;
const CAST = ["merchant", "collector", "guard"];

const out: any = {
  fps: 30,
  fotogramas: NF,
  ancho_px: w,
  alto_px: AL,
  px_por_unidad: Kp,
  m_por_unidad: U,
  suelo_y_px: Math.round(Y0 * Kp),
  centro_x_px: Math.round(X0 * Kp),
  personajes: {},
};

const RG = (process.env.RANGO ?? `0,${NF - 1}`).split(",").map(Number);
for (const n of CAST) {
  const cu: any[] = [];
  for (let f = 0; f < NF; f++) {
    const d = fig(n, f);
    const m = (q: string) => {
      const p = d.piezas.find((e) => e.n === q)!;
      const v = p.c ?? [(p.caja[0] + p.caja[2]) / 2, (p.caja[1] + p.caja[3]) / 2];
      return {
        unidades: [r1(v[0]), r1(-v[1])],
        tarjeta_m: [Math.round(v[0] * U * 1e4) / 1e4, Math.round(-v[1] * U * 1e4) / 1e4],
        px: [Math.round((v[0] + X0) * Kp), Math.round((v[1] + Y0) * Kp)],
        capa: p.capa,
        ...(p.ang !== undefined ? { giro_grados: r1(p.ang) } : {}),
      };
    };
    cu.push({
      f,
      giro_cuerpo: r1(poseDe(n, f).giro ?? 0),
      mano_i: m("mano_i"),
      mano_d: m("mano_d"),
      pie_i: m("pie_i"),
      pie_d: m("pie_d"),
    });
    if (f >= RG[0] && f <= RG[1]) {
      sale(`${n}_cuerpo_${z(f)}`, w, AL, g(fig(n, f, "sin").svg, `transform="scale(${Kp}) translate(${X0} ${Y0})"`));
      sale(`${n}_manos_${z(f)}`, w, AL, g(fig(n, f, "solo").svg, `transform="scale(${Kp}) translate(${X0} ${Y0})"`));
    }
  }
  out.personajes[n] = cu;
}
fs.writeFileSync("accion.json", JSON.stringify(out, null, 1));
