// 2D cartoon-infographic parts. Every part draws around (0,0) and depends only on t.
export const C = { ink: '#1f2b47', paper: '#f4f1e8', panel: '#fffdf7', teal: '#2a9d8f', blue: '#3d6fd1', yellow: '#ffd23f',
  red: '#e4572e', grey: '#b9c0cc', dark: '#68728a', copper: '#d98c4a', photon: '#8a5cf6', white: '#ffffff' };

export function box(g, x, y, w, h, fill, r = 18, lw = 6) {
  g.beginPath(); g.roundRect(x, y, w, h, r); g.fillStyle = fill; g.fill();
  if (lw) { g.lineWidth = lw; g.strokeStyle = C.ink; g.stroke(); }
}
export function poly(g, pts, fill, lw = 6) {
  g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath();
  if (fill) { g.fillStyle = fill; g.fill(); }
  if (lw) { g.lineWidth = lw; g.strokeStyle = C.ink; g.lineJoin = 'round'; g.stroke(); }
}
export function line(g, pts, color = C.ink, lw = 6, dash) {
  g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
  g.setLineDash(dash || []); g.lineWidth = lw; g.strokeStyle = color; g.lineCap = g.lineJoin = 'round'; g.stroke(); g.setLineDash([]);
}
export function text(g, s, x, y, size = 30, color = C.ink, align = 'center') {
  g.font = `600 ${size}px Title, sans-serif`; g.fillStyle = color; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);
}

// the hero: an electron
export function electron(g, x, y, r = 28, t = 0) {
  g.save(); g.translate(x, y);
  g.beginPath(); g.arc(0, 0, r, 0, 7); g.fillStyle = C.yellow; g.fill(); g.lineWidth = r * 0.16; g.strokeStyle = C.ink; g.stroke();
  if (r >= 12) { text(g, 'e', -r * 0.15, 0, r * 1.15); line(g, [[r * 0.22, -r * 0.34], [r * 0.6, -r * 0.34]], C.ink, r * 0.12); }
  g.restore();
}

export function machine(g, t) {
  box(g, 90, -170, 120, 330, C.grey, 30);                                   // stand
  poly(g, [[100, -175], [-120, -175], [-150, -110], [-150, -60], [-30, -60], [-30, -100], [100, -100]], C.white); // gantry arm
  box(g, -140, -60, 100, 45, C.teal, 10);                                   // head
  poly(g, [[-120, -10], [-60, -10], [-20, 80], [-160, 80]], 'rgba(138,92,246,.28)', 0);
  g.beginPath(); g.arc(-180, 82, 24, 0, 7); g.fillStyle = '#f2c9a5'; g.fill(); g.lineWidth = 6; g.strokeStyle = C.ink; g.stroke();
  box(g, -155, 66, 160, 38, C.blue, 19);                                    // patient
  box(g, -230, 104, 290, 20, C.dark, 8); box(g, -30, 124, 50, 60, C.grey, 8);
  line(g, [[-250, 186], [230, 186]]);
}
export function modulator(g, t) {
  box(g, -190, -80, 170, 170, C.teal);
  const p = (t * 1.5) % 1;
  line(g, [[-165, 35], [-135, 35], [-135, -30], [-100, -30], [-100, 35], [-75, 35], [-75, -30], [-45, -30]], C.yellow, 10);
  box(g, 40, -60, 150, 130, C.copper, 60);                                  // magnetron
  for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(190, 5, 25 + ((i + p) % 3) * 22, -0.8, 0.8); g.lineWidth = 7; g.strokeStyle = C.red; g.stroke(); }
}
export function gun(g, t) {
  box(g, -180, -90, 120, 180, C.dark);
  line(g, [[-135, -40], [-100, -20], [-135, 0], [-100, 20], [-135, 40]], C.red, 10);
  poly(g, [[-60, -70], [0, -30], [0, 30], [-60, 70]], C.grey);
  for (let i = 0; i < 3; i++) { const p = (t * 0.7 + i / 3) % 1; electron(g, 20 + p * 180, Math.sin(i * 2) * 14, 24, t + i); }
}
export function waveguide(g, t) {
  box(g, -250, -75, 500, 150, C.copper, 24);
  for (let i = -3; i <= 3; i++) { line(g, [[i * 66, -75], [i * 66, -32]], C.ink, 10); line(g, [[i * 66, 32], [i * 66, 75]], C.ink, 10); }
  const wave = [], x = -210 + ((t * 170) % 420);
  const wy = u => Math.sin(u / 33 - t * 5.15) * 26;
  for (let u = -245; u <= 245; u += 5) wave.push([u, wy(u)]);
  line(g, wave, C.white, 8);
  for (let i = 1; i < 4; i++) line(g, [[x - 30 - i * 30, -16 + i * 9], [x - 55 - i * 30, -16 + i * 9]], C.yellow, 6);
  electron(g, x, wy(x) - 24, 28, t);
}
export function magnet(g, t) {
  const R = 100;
  g.beginPath(); g.arc(0, 0, R + 45, Math.PI, Math.PI * 2.5); g.arc(0, 0, R - 45, Math.PI * 2.5, Math.PI, true); g.closePath();
  g.fillStyle = C.blue; g.fill(); g.lineWidth = 6; g.strokeStyle = C.ink; g.stroke();
  // 270 degrees: in from the left, loop, out downwards
  const pts = []; for (let x = -230; x < 0; x += 6) pts.push([x, R]);
  for (let i = 0; i <= 90; i++) { const a = Math.PI * 0.5 - (i / 90) * Math.PI * 1.5; pts.push([Math.cos(a) * R, Math.sin(a) * R]); }
  for (let y = 6; y <= 200; y += 6) pts.push([-R, y]);
  line(g, pts, C.yellow, 12);
  poly(g, [[-R - 14, 188], [-R + 14, 188], [-R, 214]], C.yellow, 0);
  const k = Math.floor(((t * 0.45) % 1) * pts.length);
  electron(g, pts[k][0], pts[k][1], 25, t);
}
export function target(g, t) {
  line(g, [[0, -180], [0, -40]], C.yellow, 14);
  electron(g, 0, -180 + ((t * 1.4) % 1) * 125, 24, t);
  box(g, -100, -35, 200, 45, C.dark, 8);
  for (let i = -3; i <= 3; i++) {
    const pts = []; for (let s = 20; s < 170; s += 4) { const a = i * 0.16, w = Math.sin(s / 9 - t * 9) * 7; pts.push([Math.sin(a) * s + Math.cos(a) * w, 10 + Math.cos(a) * s - Math.sin(a) * w]); }
    line(g, pts, C.photon, 6);
  }
}

// dose graph; shape(u) gives 0..1 for u in -1..1
export function profile(g, x, y, w, h, shape, color, label) {
  box(g, x - w / 2, y - h / 2, w, h, C.panel, 14, 4);
  const pts = []; for (let i = 0; i <= 60; i++) { const u = i / 30 - 1; pts.push([x + u * (w / 2 - 18), y + h / 2 - 18 - shape(u) * (h - 62)]); }
  line(g, pts, color, 8); text(g, label, x, y - h / 2 + 22, 24);
}
const edge = u => 1 / (1 + Math.exp((Math.abs(u) - 0.72) * 22));
export const shapes = {
  peaked: u => edge(u) * (0.45 + 0.55 * Math.exp(-u * u * 4)),
  flat: u => edge(u) * 0.62,
  pencil: u => Math.exp(-u * u * 70),
  broad: u => edge(u) * 0.55,
};
// beam drawn as arrows whose length follows the profile, so the change is visible on the beam itself
function rays(g, y0, len, spread0, spread1, shape, color) {
  for (let i = -6; i <= 6; i++) {
    const u = i / 7, v = shape(u); if (v < 0.04) continue;
    const L = len * v, x0 = i * spread0, x1 = i * spread1;
    line(g, [[x0, y0], [x0 + (x1 - x0) * v, y0 + L]], color, 7);
    poly(g, [[x0 + (x1 - x0) * v - 9, y0 + L - 4], [x0 + (x1 - x0) * v + 9, y0 + L - 4], [x0 + (x1 - x0) * v, y0 + L + 14]], color, 0);
  }
}
export function flattener(g, t, k = 1) {
  rays(g, -205, 135, 20, 25, shapes.peaked, C.photon);
  g.save(); g.translate((1 - k) * -420, 0); g.globalAlpha *= Math.min(1, k * 3); poly(g, [[-135, 20], [0, -50], [135, 20]], C.grey); g.restore();
  rays(g, 38, 130, 24, 30, u => shapes.peaked(u) + (shapes.flat(u) - shapes.peaked(u)) * k, C.photon);
  profile(g, 300, -125, 260, 160, shapes.peaked, C.red, 'Before: peaked');
  if (k > 0) profile(g, 300, 110, 260, 160, u => shapes.peaked(u) + (shapes.flat(u) - shapes.peaked(u)) * k, C.teal, 'After: flat');
}
export function foil(g, t, k = 1) {
  line(g, [[0, -200], [0, -55]], C.yellow, 12);
  electron(g, 0, -190 + ((t * 1.3) % 1) * 120, 22, t);
  g.save(); g.translate((1 - k) * -420, 0); g.globalAlpha *= Math.min(1, k * 3); box(g, -75, -45, 150, 14, C.grey, 6, 4); box(g, -95, 5, 190, 18, C.grey, 6, 4); g.restore();
  if (k < 1) { line(g, [[0, -55], [0, 150]], C.yellow, 12); electron(g, 0, 162, 14, t); }
  g.save(); g.globalAlpha *= k;
  for (let i = -6; i <= 6; i++) { line(g, [[0, -34], [i * 9 * k, 5]], C.yellow, 4); const x = i * 23 * k; line(g, [[i * 9 * k, 26], [x, 150]], C.yellow, 6); electron(g, x, 162, 10, t); }
  g.restore();
  profile(g, 300, -125, 260, 160, shapes.pencil, C.red, 'Before: pencil');
  if (k > 0.5) profile(g, 300, 110, 260, 160, shapes.broad, C.teal, 'After: spread');
}
export function collimator(g, t, k = 1) {
  box(g, -190, -150, 380, 300, C.dark, 24);
  const tum = y => 70 * Math.sqrt(Math.max(0, 1 - (y / 105) ** 2)) * (1 + 0.22 * Math.sin(y / 28));
  g.save(); g.beginPath(); g.rect(-170, -130, 340, 260); g.fillStyle = '#d9ccff'; g.fill(); g.clip();
  g.beginPath(); for (let y = -105; y <= 105; y += 6) g.lineTo(tum(y), y); for (let y = 105; y >= -105; y -= 6) g.lineTo(-tum(y) * 0.9, y); g.fillStyle = C.red; g.fill();
  for (let i = 0; i < 12; i++) {
    const y = -121 + i * 22, w = tum(y);
    box(g, -185, y - 10, 185 - (w * 0.9 + 6), 20, C.grey, 4, 3); box(g, w + 6, y - 10, 180 - w, 20, C.grey, 4, 3);
  }
  box(g, -172, -162 + 38 * k, 344, 34, C.copper, 4, 4); box(g, -172, 128 - 38 * k, 344, 34, C.copper, 4, 4);
  g.restore(); box(g, -170, -130, 340, 260, 'rgba(0,0,0,0)', 4, 5);
}
export function applicator(g, t) {
  box(g, -75, -190, 150, 50, C.teal, 10);
  for (const [y, w] of [[-90, 90], [0, 115], [90, 140]]) box(g, -w, y, w * 2, 22, C.grey, 6);
  line(g, [[-70, -140], [-132, 100]]); line(g, [[70, -140], [132, 100]]);
  for (let i = -2; i <= 2; i++) electron(g, i * 40, -110 + ((t * 0.6 + i * 0.23 + 1) % 1) * 240, 13, t);
  box(g, -190, 140, 380, 55, '#f2c9a5', 26); g.beginPath(); g.ellipse(0, 150, 55, 13, 0, 0, 7); g.fillStyle = C.red; g.fill();
}
export function ionchamber(g, t, mu = 160) {
  for (const y of [-165, -125]) box(g, -130, y, 260, 22, C.blue, 8);
  box(g, -180, -60, 360, 200, C.ink, 22);
  text(g, 'MONITOR UNITS', 0, -25, 28, C.white);
  text(g, `${mu} / 200`, 0, 38, 64, C.yellow);
  box(g, -140, 92, 280, 22, C.dark, 11, 0); box(g, -140, 92, 280 * mu / 200, 22, C.teal, 11, 0);
}
