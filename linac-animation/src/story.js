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

export function buildStory(stage, B) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color(A.C.paper);
  return { sets: { s: { scene } }, shots: [{ set: 's', dur: B.duration, cam: () => ({ pos: [0, 0, 10], look: [0, 0, 0] }) }], overlay: () => {} };
}
