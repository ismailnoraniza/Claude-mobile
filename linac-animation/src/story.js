import * as THREE from 'three';
import * as A from './art.js';

export const PARTS = [
  ['The linac', A.machine], ['Our hero: electron', (g, t) => A.electron(g, 0, 0, 110, t)], ['Modulator + magnetron', A.modulator],
  ['Electron gun', A.gun], ['Accelerating waveguide', A.waveguide], ['Bending magnet', A.magnet],
  ['Target makes X-rays', A.target], ['Flattening filter', A.flattener, 0.8, -75], ['Scattering foil', A.foil, 0.8, -75],
  ['Jaws and MLC', A.collimator], ['Applicator', A.applicator], ['Ion chamber', A.ionchamber],
];

export function designSheet() {
  const c = document.createElement('canvas'); c.width = 2400; c.height = 1750;
  const g = c.getContext('2d');
  g.fillStyle = A.C.paper; g.fillRect(0, 0, 2400, 1750);
  A.text(g, 'How a Medical Linac Works: design sheet', 1200, 75, 60);
  PARTS.forEach(([name, draw, s = 1, dx = 0], i) => {
    const x = 30 + (i % 4) * 590, y = 150 + Math.floor(i / 4) * 530;
    A.box(g, x, y, 565, 505, A.C.panel, 30, 4);
    A.text(g, name, x + 282, y + 45, 34);
    g.save(); g.translate(x + 282 + dx, y + 285); g.scale(s, s); draw(g, 0.9); g.restore();
  });
  return c;
}

const W = 1920, H = 1080;
const clamp = v => Math.max(0, Math.min(1, v));
const ramp = (t, a, d = 0.6) => { const x = clamp((t - a) / d); return x * x * (3 - 2 * x); };
const pop = (t, a) => { const x = clamp((t - a) / 0.5) - 1; return 1 + 2.7 * x * x * x + 1.7 * x * x; };

function part(g, draw, x, y, s, t, ...rest) { g.save(); g.translate(x, y); g.scale(s, s); draw(g, t, ...rest); g.restore(); }
// rounded label that pops in at time a
function label(g, t, a, s, x, y, color = A.C.ink, size = 46) {
  if (t < a) return;
  g.save(); g.translate(x, y); const k = pop(t, a); g.scale(k, k);
  g.font = `600 ${size}px Title, sans-serif`; const w = g.measureText(s).width + 60;
  A.box(g, -w / 2, -size * 0.85, w, size * 1.7, color, size, 0); A.text(g, s, 0, 2, size, A.C.white); g.restore();
}

// [start, heading, step index, draw]
const SCENES = [
  [0, 'How does a medical linac work?', 0, (g, t) => {
    part(g, A.machine, 960, 580, 2.2 + t * 0.012, t);
    label(g, t, 2.6, 'Speeds up electrons', 380, 430, A.C.blue);
    label(g, t, 4.4, 'Treats cancer', 380, 550, A.C.red);
    if (t > 6.4) { const k = ramp(t, 6.4, 1.6); A.electron(g, 150 + k * 420, 750 - Math.sin(k * 3.14) * 120, 60, t); label(g, t, 6.5, "Let's follow one beam", 560, 880, A.C.teal); }
  }],
  [8.0, 'Press "Beam On"', 1, (g, t) => {
    const down = ramp(t, 8.75, 0.2);
    A.box(g, 660, 380, 600, 440, A.C.dark, 50);
    g.beginPath(); g.arc(960, 600, 165, 0, 7); g.fillStyle = A.C.ink; g.fill();
    g.beginPath(); g.arc(960, 600 - 18 + down * 18, 150, 0, 7); g.fillStyle = down > 0.5 ? A.C.yellow : A.C.red; g.fill(); g.lineWidth = 8; g.strokeStyle = A.C.ink; g.stroke();
    A.text(g, 'BEAM ON', 960, 600 - 18 + down * 18, 52, down > 0.5 ? A.C.ink : A.C.white);
  }],
  [9.7, 'Safety interlocks', 1, (g, t) => {
    ['Door closed', 'Correct mode', 'Correct energy', 'Machine settings'].forEach((s, i) => {
      const a = [11.4, 12.4, 13.3, 14.3][i], y = 300 + i * 140;
      A.box(g, 560, y - 55, 800, 110, A.C.panel, 28, 5); A.text(g, s, 690, y, 48, A.C.ink, 'left');
      g.beginPath(); g.arc(625, y, 34, 0, 7); g.fillStyle = t > a ? A.C.teal : A.C.grey; g.fill();
      if (t > a) A.line(g, [[610, y], [621, y + 13], [642, y - 13]], A.C.white, 9);
    });
    label(g, t, 16.0, 'Anything wrong = no beam', 960, 900, A.C.red);
  }],
  [18.5, 'Power: modulator and microwaves', 2, (g, t) => {
    part(g, A.modulator, 960, 540, 2.5, t);
    label(g, t, 19.5, 'Modulator: high-voltage pulses', 640, 850, A.C.teal, 38);
    label(g, t, 23.8, 'Magnetron or klystron: microwaves', 1330, 850, A.C.copper, 38);
  }],
  [27.5, 'Electron gun', 2, (g, t) => {
    part(g, A.gun, 900, 560, 2.8, t);
    label(g, t, 28.9, 'Hot filament releases electrons', 960, 900, A.C.blue);
  }],
  [31.3, 'Accelerating waveguide', 3, (g, t) => {
    part(g, A.waveguide, 960, 540, 2.9, t);
    label(g, t, 33.2, 'Electrons surf on microwaves', 960, 860, A.C.blue);
    label(g, t, 36.0, 'Close to the speed of light', 960, 960, A.C.red);
  }],
  [38.3, 'Bending magnet', 3, (g, t) => {
    part(g, A.magnet, 1060, 540, 2.3, t);
    label(g, t, 40.0, 'Turns the beam towards the patient', 960, 1000, A.C.blue);
  }],
  [42.4, 'Photon or electron?', 4, (g, t) => {
    [['PHOTON', 'X-rays', A.C.photon, 560], ['ELECTRON', 'electrons', A.C.copper, 1360]].forEach(([n, sub, c, x], i) => {
      g.save(); g.translate(x, 600); const k = pop(t, 43.0 + i * 0.4); g.scale(Math.max(0, k), Math.max(0, k));
      A.box(g, -320, -220, 640, 440, c, 60, 8); A.text(g, n, 0, -40, 90, A.C.white); A.text(g, 'treats with ' + sub, 0, 80, 44, A.C.white); g.restore();
    });
  }],
  [44.75, 'Photon mode: the target', 4, (g, t) => {
    part(g, A.target, 960, 640, 2.1, t);
    label(g, t, 46.3, 'Metal target', 520, 620, A.C.dark);
    label(g, t, 47.8, 'X-rays', 1440, 800, A.C.photon);
  }],
  [49.3, 'Flattening filter', 4, (g, t) => {
    part(g, A.flattener, 720, 610, 1.95, t, ramp(t, 50.0, 1.4));
    label(g, t, 52.3, 'Used for deep tumours', 960, 1025, A.C.red, 40);
  }],
  [54.25, 'Electron mode: target moves away', 4, (g, t) => {
    const k = ramp(t, 55.2, 1.4);
    A.line(g, [[960, 240], [960, 240 + 300 + k * 480]], A.C.yellow, 20);
    A.electron(g, 960, 240 + ((t * 1.2) % 1) * (300 + k * 480), 44, t);
    g.save(); g.translate(k * 560, 0); A.box(g, 760, 540, 400, 90, A.C.dark, 16); A.text(g, 'TARGET', 960, 587, 44, A.C.white); g.restore();
    label(g, t, 56.2, 'Out of the way', 1520, 730, A.C.dark);
  }],
  [57.45, 'Scattering foil', 4, (g, t) => {
    part(g, A.foil, 720, 600, 1.9, t, ramp(t, 58.0, 1.4));
    label(g, t, 59.0, 'Spreads the thin beam', 960, 1025, A.C.blue, 40);
  }],
  [60.6, 'Applicator', 4, (g, t) => {
    part(g, A.applicator, 960, 590, 2.1, t);
    label(g, t, 61.2, 'Guides electrons to the skin', 400, 520, A.C.blue, 40);
    label(g, t, 63.3, 'Used for shallow tumours', 1520, 780, A.C.red, 40);
  }],
  [65.25, 'Shaping the photon beam', 5, (g, t) => {
    part(g, A.collimator, 960, 580, 2.3, t, ramp(t, 66.8, 2.6));
    label(g, t, 66.4, 'Jaws (top and bottom)', 400, 350, A.C.dark);
    label(g, t, 67.4, 'Metal leaves (MLC)', 340, 600, A.C.dark, 40);
    label(g, t, 69.2, 'Matches the tumour', 1580, 600, A.C.red, 40);
  }],
  [70.85, 'Counting the dose', 6, (g, t) => {
    const mu = Math.round(200 * clamp((t - 71.6) / (77.2 - 71.6))), off = t >= 77.3;
    part(g, A.ionchamber, 960, 570, 2.3, t, mu);
    label(g, t, 72.0, 'Ion chamber', 380, 250, A.C.blue);
    if (!off) { A.line(g, [[960, 170], [960, 1040]], A.C.yellow, 8, [30, 24]); }
    label(g, t, 77.3, 'BEAM OFF', 960, 975, A.C.red, 70);
  }],
];
const STEPS = ['Safety', 'Power', 'Accelerate', 'Photon / electron', 'Shape', 'Dose'];

function frame(g, t) {
  g.fillStyle = A.C.paper; g.fillRect(0, 0, W, H);
  let i = 0; while (i + 1 < SCENES.length && t >= SCENES[i + 1][0]) i++;
  const [at, heading, step, draw] = SCENES[i];
  const k = i ? ramp(t, at, 0.45) : 1;
  g.save(); g.globalAlpha = k; g.translate(0, (1 - k) * 30); draw(g, t);
  A.text(g, heading, 960, 110, 68); g.restore();
  if (step) STEPS.forEach((s, j) => {
    const x = 60 + j * 305, on = j + 1 === step;
    A.box(g, x, 20, 280, 34, on ? A.C.teal : A.C.panel, 17, on ? 0 : 3); A.text(g, s, x + 140, 38, 22, on ? A.C.white : A.C.dark);
  });
}

export function buildStory(stage, B) {
  const scene = new THREE.Scene();
  return { sets: { s: { scene } }, shots: [{ set: 's', dur: B.duration, cam: () => ({ pos: [0, 0, 10], look: [0, 0, 0] }) }], overlay: frame, finish: { fadeIn: 0.4, fadeOut: 0.6 } };
}
