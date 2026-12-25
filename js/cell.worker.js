// Turns one 500 m map cell into render geometry, collision data and prop placements.
importScripts('../lib/earcut.min.js');
const triangulate = self.earcut.default || self.earcut;
let E, EW, EH, X0, Z0, C, NX;
const elev = (x, z) => {
  let u = Math.min(Math.max((x - X0) / 50, 0), EW - 1.001), v = Math.min(Math.max((z - Z0) / 50, 0), EH - 1.001);
  const i = u | 0, j = v | 0, k = j * EW + i; u -= i; v -= j;
  return ((E[k] * (1 - u) + E[k + 1] * u) * (1 - v) + (E[k + EW] * (1 - u) + E[k + EW + 1] * u) * v) * .01;
};
const TYPES = [Uint8Array, Uint8Array, Uint8Array, Uint16Array, Uint32Array, Int16Array, Int16Array, Uint8Array, Uint8Array, Uint8Array, Uint8Array, Uint16Array, Uint32Array, Uint32Array, Uint8Array, Uint8Array, Uint16Array, Int16Array, Int16Array, Uint16Array, Int16Array, Int16Array, Uint16Array, Uint16Array, Uint8Array, Int16Array, Uint8Array];
const KEYS = 'splat nv st h shop bx bz cls w sw fl nm a b ta tb np px pz el coast lv ly lt pt pp names'.split(' ');
function parse(buf) {
  const n = new Uint32Array(buf, 0, KEYS.length), o = {}; let p = KEYS.length * 4;
  KEYS.forEach((k, i) => { const T = TYPES[i]; o[k] = new T(buf, p, n[i]); p += (n[i] * T.BYTES_PER_ELEMENT + 3) & ~3; });
  return o;
}
const hash = n => { n = Math.imul(n ^ (n >>> 15), 0x2c1b3c6d); n = Math.imul(n ^ (n >>> 12), 0x297a2d39); return ((n ^ (n >>> 15)) >>> 0) / 4294967296; };
class Buf { // growable vertex buffer
  constructor(extra) { this.n = 0; this.cap = 4096; this.ex = extra; this.p = new Float32Array(this.cap * 3); this.nr = new Int8Array(this.cap * 4); this.u = new Float32Array(this.cap * 4); this.s = new Uint8Array(this.cap * 4); this.i = []; }
  v(x, y, z, nx, ny, nz, a, b, c, d, s0, s1, s2, s3) {
    if (this.n === this.cap) { this.cap *= 2; for (const k of ['p', 'nr', 'u', 's']) { const o = this[k], q = new o.constructor(o.length * 2); q.set(o); this[k] = q; } }
    const n = this.n++, i3 = n * 3, i4 = n * 4; this.p[i3] = x; this.p[i3 + 1] = y; this.p[i3 + 2] = z;
    this.nr[i4] = nx * 127; this.nr[i4 + 1] = ny * 127; this.nr[i4 + 2] = nz * 127;
    this.u[i4] = a; this.u[i4 + 1] = b; this.u[i4 + 2] = c; this.u[i4 + 3] = d; this.s[i4] = s0; this.s[i4 + 1] = s1; this.s[i4 + 2] = s2; this.s[i4 + 3] = s3; return n;
  }
  quad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  out(tr) { const n = this.n; const o = { p: this.p.slice(0, n * 3), n: this.nr.slice(0, n * 4), u: this.u.slice(0, n * 4), s: this.s.slice(0, n * 4), i: n > 65535 ? new Uint32Array(this.i) : new Uint16Array(this.i) }; tr.push(o.p.buffer, o.n.buffer, o.u.buffer, o.s.buffer, o.i.buffer); return o; }
}
// kinds: 0 facade 1 roof 2 concrete 3 sheet metal 4 black plastic 5 awning 6 painted steel 7 projecting bay 8 kerb 9 brick/stone 10 coast stone
function box(B, x, y, z, hx, hy, hz, c, s, kind, seed) { // oriented box, y = base
  const X = [c * hx, s * hx], Z = [-s * hz, c * hz], y1 = y + hy, st = 2;
  const P = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [x + X[0] * a + Z[0] * b, z + X[1] * a + Z[1] * b]);
  for (let i = 0; i < 4; i++) { const p = P[i], q = P[(i + 1) % 4], dx = q[0] - p[0], dz = q[1] - p[1], L = Math.hypot(dx, dz) || 1, nx = dz / L, nz = -dx / L;
    const a = B.v(p[0], y, p[1], nx, 0, nz, 0, 0, L, hy, st, seed, kind, 0), b = B.v(q[0], y, q[1], nx, 0, nz, L, 0, L, hy, st, seed, kind, 0), e = B.v(q[0], y1, q[1], nx, 0, nz, L, hy, L, hy, st, seed, kind, 0), d = B.v(p[0], y1, p[1], nx, 0, nz, 0, hy, L, hy, st, seed, kind, 0); B.quad(a, d, e, b); }
  const t = P.map(p => B.v(p[0], y1, p[1], 0, 1, 0, p[0], p[1], 0, 0, st, seed, kind, 1)); B.quad(t[0], t[3], t[2], t[1]);
}
function cyl(B, x, y, z, r, h, kind, seed, n = 8, r2 = r) {
  const f = B.n; for (let i = 0; i <= n; i++) { const a = i / n * 6.2832, c = Math.cos(a), s = Math.sin(a); B.v(x + c * r, y, z + s * r, c, 0, s, i, 0, 1, h, 2, seed, kind, 0); B.v(x + c * r2, y + h, z + s * r2, c, 0, s, i, h, 1, h, 2, seed, kind, 0); }
  for (let i = 0; i < n; i++) B.quad(f + i * 2, f + i * 2 + 1, f + i * 2 + 3, f + i * 2 + 2);
  const o = B.v(x, y + h, z, 0, 1, 0, 0, 0, 0, 0, 2, seed, kind, 1), g = B.n; for (let i = 0; i <= n; i++) { const a = i / n * 6.2832; B.v(x + Math.cos(a) * r2, y + h, z + Math.sin(a) * r2, 0, 1, 0, 0, 0, 0, 0, 2, seed, kind, 1); }
  for (let i = 0; i < n; i++) B.i.push(o, g + i + 1, g + i);
}
const BAL2 = [0, 1, 0, 0, 0, 1, 0, 0], BAL3 = [1, 0, 0, 1, 0, 1, 0, 0];
// Real relief on street-facing walls: window shades, cages, AC units, drain pipes, floor bands, coping.
// The window positions match the facade pictures (3.2 m x 3.05 m tiles) and layer() in the building shader.
const WIN = { 2: [.95, .75, 2.25, 2.15], 4: [.55, .85, 2.05, 2.15], 6: [.7, 1.35, 1.25, 2.1], 7: [.6, .8, 2.6, 2.2] }, LB2 = [4, 5, 7, 6, 4, 5, 7, 4], LB3 = [8, 9, 6, 8, 9, 8, 9, 6];
function layerOf(st, sd, c, r, sf) { const q = (sd + c * 5) & 7; if (r <= 0) return sf ? 16 : st === 3 || (st === 2 && !(sd & 3)) ? 23 : q === 3 ? 24 : st === 1 ? (q === 1 ? 6 : 2) : q === 5 ? 6 : 7; return st === 1 ? ((sd & 7) < 2 ? 3 : q === 6 ? 6 : 2) : st === 2 ? LB2[q] : LB3[q]; }
function details(pick, walls, near) {
  for (const w of walls) {
    const { p, L, nx, nz, tx, tz, nb, bw, off, s, nf, H, yb, y1, st, sd, sf, seed } = w, fh = H / nf, mx = p[0] + tx * L / 2, mz = p[1] + tz * L / 2; let ok = 0; for (const d of [3, 8, 14, 20]) for (const a of [-.35, 0, .35]) if (near(mx + tx * L * a + nx * d, mz + tz * L * a + nz * d)) ok = 1; if (!ok) continue; const B = pick(mx, mz);
    const P = (m, y, d) => [p[0] + tx * m + nx * d, y, p[1] + tz * m + nz * d];
    const Q = (a, b, c, d, n, u, v, k, e = 0) => { const V = (q, i, j) => B.v(q[0], q[1], q[2], n[0], n[1], n[2], i * u, j * v, u, v, st, sd, k, e); B.quad(V(a, 0, 0), V(b, 1, 0), V(c, 1, 1), V(d, 0, 1)); };
    const N = [nx, 0, nz], T = [tx, 0, tz], M = [-tx, 0, -tz], UP = [0, 1, 0], DN = [0, -1, 0];
    const slab = (m0, m1, ya, yc, d, k, e, front = k, ends = 1) => { Q(P(m0, ya, d), P(m1, ya, d), P(m1, yc, d), P(m0, yc, d), N, m1 - m0, yc - ya, front, e); Q(P(m0, yc, 0), P(m1, yc, 0), P(m1, yc, d), P(m0, yc, d), UP, m1 - m0, d, k, e); Q(P(m0, ya, 0), P(m1, ya, 0), P(m1, ya, d), P(m0, ya, d), DN, m1 - m0, d, k, e); if (ends) { Q(P(m0, ya, 0), P(m0, ya, d), P(m0, yc, d), P(m0, yc, 0), M, d, yc - ya, k, e); Q(P(m1, ya, 0), P(m1, ya, d), P(m1, yc, d), P(m1, yc, 0), T, d, yc - ya, k, e); } };
    slab(-.1, L + .1, y1 - .13, y1 + .07, .13, 0, 1, 0, 0);
    if (st <= 2 && nf < 14) for (let r = 1; r < nf; r++) if (!(st === 1 && (sd & 7) < 2)) slab(0, L, yb + r * fh - .10, yb + r * fh + .02, .09, 0, 1, 0, 0);
    if (st <= 2 && L > 4) for (const m of hash(seed + 3) < .5 ? [.28] : [.28, L - .28]) { const r = .06, a = P(m - r, 0, .05), b = P(m, 0, .17), c = P(m + r, 0, .05), y = q => [[q[0], yb - .2, q[2]], [q[0], y1 - .2, q[2]]], [a0, a1] = y(a), [b0, b1] = y(b), [c0, c1] = y(c), n1 = [nx * .6 - tx * .8, 0, nz * .6 - tz * .8], n2 = [nx * .6 + tx * .8, 0, nz * .6 + tz * .8]; Q(a0, b0, b1, a1, n1, .13, H, 5); Q(b0, c0, c1, b1, n2, .13, H, 5); }
    const top = Math.min(nf, 9);
    for (let j = 0; j < nb; j++) { const c = (s > 0 ? nb - 1 - j : j) + off, bal = nf > 2 && (st === 2 ? BAL2 : st === 3 ? BAL3 : BAL2.map(() => 0))[(sd + c * 5) & 7];
      for (let r = 0; r < top; r++) { if (r && bal) continue; const l = layerOf(st, sd, c, r, sf), W = WIN[l]; const h = hash(seed + c * 131 + r * 977), at = u => (j + (s > 0 ? 1 - u / 3.2 : u / 3.2)) * bw, yv = v => yb + (r + v / 3.05) * fh, seg = (a, b) => { const x = at(a), y = at(b); return x < y ? [x, y] : [y, x]; };
        if (l === 24 && !r) { const [a, b] = seg(.55, 2.65); slab(a, b, yv(2.35), yv(2.46), .75, 0, 1); continue; }
        if (!W) continue; const [a, b] = seg(W[0] - .2, W[2] + .2); slab(a, b, yv(W[3] + .1), yv(W[3] + .19), l === 6 ? .3 : .5, 0, 1);
        if (l !== 6) { const [e, f] = seg(W[0] - .12, W[2] + .12); slab(e, f, yv(W[1] - .13), yv(W[1] - .05), .12, 0, 1); }
        if (l === 4 || (l === 7 && r && h > .82)) { const u = l === 4 ? 2.25 : .7, v = l === 4 ? .55 : .12, [e, f] = seg(u, u + .82); slab(e, f, yv(v), yv(v + .56), .34, 2, 0, 1); }
        if (r && l !== 6 && h < (st === 2 ? .42 : .16)) { const [e, f] = seg(W[0] - .06, W[2] + .06), y0 = yv(W[1] - .1), y2 = yv(W[3] + .04), d = .46, g = y2 - y0; // box grille with washing or pots inside
          Q(P(e, y0, d), P(f, y0, d), P(f, y2, d), P(e, y2, d), N, f - e, g, 3); Q(P(e, y0, 0), P(e, y0, d), P(e, y2, d), P(e, y2, 0), M, d, g, 3); Q(P(f, y0, 0), P(f, y0, d), P(f, y2, d), P(f, y2, 0), T, d, g, 3); Q(P(e, y0, 0), P(f, y0, 0), P(f, y0, d), P(e, y0, d), UP, f - e, d, 2);
          if (h < .16) for (let k = 0; k < 3; k++) { const z = hash(seed + c * 7 + r * 13 + k * 5), a = e + .12 + k * (f - e - .2) / 3, b = a + .28 + z * .12; Q(P(a, y0 + .45 - z * .15, .3), P(b, y0 + .45 - z * .15, .3), P(b, y2 - .28, .3), P(a, y2 - .28, .3), N, 1, z * 255 | 0, 4, z * 255 | 0); } }
      } }
  }
}
function build(id, buf, hi) {
  const o = parse(buf), tr = [], ci = id % NX, cj = (id / NX) | 0, ox = X0 + ci * C, oz = Z0 + cj * C, B = new Buf(), R = new Buf(), DT = Array.from({ length: 16 }, () => null), walls = [], props = [];
  const prop = (t, x, y, z, r, s = 1, seed = 0) => props.push(t, x, y, z, r, s, seed);
  const gs = 20, cs = C / gs; build.gid = -1;
  // ---- buildings
  const segs = [], N = o.nv.length; let k = 0;
  for (let b = 0; b < N; b++) {
    const n = o.nv[b], st = o.st[b], H = o.h[b] / 10, seed = (id * 131 + b * 7919) >>> 0, sd = (hash(seed) * 256) | 0, P = new Array(n); let x = 0, z = 0, gy = 1e9, top = -1e9, A = 0;
    for (let i = 0; i < n; i++, k++) { x += o.bx[k]; z += o.bz[k]; P[i] = [ox + x / 20, oz + z / 20]; const e = elev(P[i][0], P[i][1]); if (e < gy) gy = e; if (e > top) top = e; }
    for (let i = 0; i < n; i++) { const p = P[i], q = P[(i + 1) % n]; A += p[0] * q[1] - q[0] * p[1]; }
    if (Math.abs(A) < 8) continue;
    const s = A > 0 ? 1 : -1, y0 = gy - .6, yb = top, y1 = top + H, nf = st === 5 || st === 8 ? 1 : Math.max(1, Math.round(H / 3.1)), shop = o.shop[b]; let sx = 0, sz = 0, best = 0, bi = 0;
    for (let i = 0; i < n; i++) {
      const p = P[i], q = P[(i + 1) % n], dx = q[0] - p[0], dz = q[1] - p[1], L = Math.hypot(dx, dz); sx += p[0]; sz += p[1]; if (L < .05) continue; if (L > best) { best = L; bi = i; }
      segs.push(p[0], p[1], q[0], q[1]);
      const nx = s * dz / L, nz = -s * dx / L, nb = L < 1.7 ? .001 : Math.max(1, Math.round(L / 3.2)), sf = (shop >>> i) & 1, off = (hash(seed + i * 77) * 8) | 0, bl = L < 1.7 ? 1 : 0;
      const u0 = s > 0 ? nb + off : off, u1 = s > 0 ? off : nb + off, vb = (y0 - yb) / (H / nf);
      const a = B.v(p[0], y0, p[1], nx, 0, nz, u0, vb, nf, H, st, sd, 0, sf + bl * 2), c = B.v(q[0], y0, q[1], nx, 0, nz, u1, vb, nf, H, st, sd, 0, sf + bl * 2), d = B.v(q[0], y1, q[1], nx, 0, nz, u1, nf, nf, H, st, sd, 0, sf + bl * 2), e = B.v(p[0], y1, p[1], nx, 0, nz, u0, nf, nf, H, st, sd, 0, sf + bl * 2);
      s > 0 ? B.quad(a, e, d, c) : B.quad(a, c, d, e);
      if (!hi || bl) continue; if (st >= 1 && st <= 4) walls.push({ p, L, nx, nz, tx: dx / L, tz: dz / L, nb, bw: L / nb, off, s, nf, H, yb, y1, st, sd, sf, seed: seed + i * 77 });
      const bw = L / nb, tx = dx / L, tz = dz / L;
      if ((st === 2 || st === 3) && nf > 2 && nf < 60) for (let j = 0; j < nb; j++) { // projecting balcony stacks
        const cc = (s > 0 ? nb - 1 - j : j) + off, bal = (st === 2 ? BAL2 : BAL3)[(sd + cc * 5) & 7]; if (!bal) continue;
        const D = .75 + (sd & 3) * .12, fh = H / nf, m = j * bw, a0 = m + .12, a1 = m + bw - .12, yA = yb + fh, yB = y1 - .15;
        const q0 = [p[0] + tx * a0, p[1] + tz * a0], q1 = [p[0] + tx * a1, p[1] + tz * a1], f0 = [q0[0] + nx * D, q0[1] + nz * D], f1 = [q1[0] + nx * D, q1[1] + nz * D], U0 = s > 0 ? cc + .96 : cc + .04, U1 = s > 0 ? cc + .04 : cc + .96;
        const F = (g, h, mx, mz, ua, ub, kd) => { const a = B.v(g[0], yA, g[1], mx, 0, mz, ua, 1, nf, H, st, sd, kd, 0), c = B.v(h[0], yA, h[1], mx, 0, mz, ub, 1, nf, H, st, sd, kd, 0), d = B.v(h[0], yB, h[1], mx, 0, mz, ub, nf - .04, nf, H, st, sd, kd, 0), e = B.v(g[0], yB, g[1], mx, 0, mz, ua, nf - .04, nf, H, st, sd, kd, 0); s > 0 ? B.quad(a, e, d, c) : B.quad(a, c, d, e); };
        F(f0, f1, nx, nz, U0, U1, 7); F(q0, f0, -tx, -tz, 0, .25, 11); F(f1, q1, tx, tz, 0, .25, 11);
        for (const [y, ny] of [[yA, -1], [yB, 1]]) { const v = [q0, q1, f1, f0].map(t => B.v(t[0], y, t[1], 0, ny, 0, t[0], t[1], 0, 0, 2, sd, 2, 1)); (s > 0) === (ny > 0) ? B.quad(v[0], v[1], v[2], v[3]) : B.quad(v[0], v[3], v[2], v[1]); }
      }
      if (sf && L > 2.8) for (let j = 0; j < nb; j++) { const h = hash(seed + i * 31 + j * 7); if (h > .42) continue; // shop awnings
        const w = bw * (.9 + h * .2) / 2, m = (j + .5) * bw, D = 1 + h * 1.6, cx = p[0] + tx * m, cz = p[1] + tz * m, ya = yb + 2.42, dr = .35, kd = h < .2 ? 3 : 5, cs = (hash(seed + j) * 255) | 0, g = [];
        for (const [e, f, y] of [[-w, .02, ya], [w, .02, ya], [w, D, ya - dr], [-w, D, ya - dr]]) g.push(B.v(cx + tx * e + nx * f, y, cz + tz * e + nz * f, nx * .3, .95, nz * .3, e, f, 0, 0, 2, cs, kd, 1)); B.quad(g[0], g[1], g[2], g[3]); }
    }
    const flat = []; for (const p of P) flat.push(p[0] - ox, p[1] - oz); const T = triangulate(flat), par = st >= 1 && st <= 4 && H > 4 ? .85 : st === 6 ? .7 : 0, rk = st === 0 || st === 5 ? 3 : 1, f = B.n;
    for (const p of P) B.v(p[0], y1 - par, p[1], 0, 1, 0, p[0], p[1], nf, H, st, sd, rk, 1);
    for (let i = 0; i < T.length; i += 3) { const a = T[i], b_ = T[i + 1], c = T[i + 2], w = (P[b_][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[c][0] - P[a][0]) * (P[b_][1] - P[a][1]); w > 0 ? B.i.push(f + a, f + c, f + b_) : B.i.push(f + a, f + b_, f + c); }
    if (st >= 1 && st <= 4 && Math.abs(A) > 180) { // roof clutter
      const cx = sx / n, cz = sz / n, p = P[bi], q = P[(bi + 1) % n], c = (q[0] - p[0]) / best, d = (q[1] - p[1]) / best, h = hash(seed + 5); let inside = false; for (let i = 0, j = n - 1; i < n; j = i++) if ((P[i][1] > cz) !== (P[j][1] > cz) && cx < (P[j][0] - P[i][0]) * (cz - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) inside = !inside;
      if (inside) { if (nf > 2) box(B, cx, y1 - par, cz, 1.6 + h, 2.7, 1.4, c, d, 2, sd); const m = hi ? 1 + (h * 3 | 0) : 0; for (let i = 0; i < m; i++) { const r = .55 + h * .2, e = 2.6 + i * 1.5; cyl(B, cx + c * e - d * .6, y1 - par + (nf > 2 ? .5 : 0), cz + d * e + c * .6, r, 1.35, h > .25 ? 4 : 3, sd, 9, r * .92); } }
    }
    if (hi && st === 0 && hash(seed + 9) < .3 && Math.abs(A) > 40) { const cx = sx / n, cz = sz / n; cyl(B, cx, y1, cz, .42, .8, 4, sd, 8, .38); }
  }
  // ---- roads & rails
  const n = o.cls.length, edges = { cls: o.cls, w: new Float32Array(n), sw: new Float32Array(n), fl: o.fl, nm: o.nm, a: o.a, b: o.b, off: new Uint32Array(n + 1), len: new Float32Array(n), ta: new Float32Array(n), tb: new Float32Array(n) }, ep = [];
  let q = 0, eq = 0; const LIFT = .06;
  for (let e = 0; e < n; e++) {
    const cl = o.cls[e], W = o.w[e] / 20, sw = o.sw[e] / 10, fl = o.fl[e], up = !!(fl & 8), rail = cl >= 20, raw = []; edges.w[e] = W; edges.sw[e] = sw; edges.off[e] = ep.length / 3; edges.ta[e] = o.ta[e] / 10; edges.tb[e] = o.tb[e] / 10;
    for (let i = 0; i < o.np[e]; i++, q++) { const x = ox + o.px[q] / 20, z = oz + o.pz[q] / 20, h = up ? o.el[eq++] / 100 : 0;
      if (raw.length && !up) { const l = raw[raw.length - 1], d = Math.hypot(x - l[0], z - l[1]), m = Math.ceil(d / 14); for (let j = 1; j < m; j++) { const t = j / m; raw.push([l[0] + (x - l[0]) * t, l[1] + (z - l[1]) * t, 0]); } }
      raw.push([x, z, h]); }
    const m = raw.length, D = [0]; for (const p of raw) p[3] = elev(p[0], p[1]);
    if (up) { const y0 = raw[0][3], y1 = raw[m - 1][3]; let L = 0; const d = [0]; for (let i = 1; i < m; i++) d.push(L += Math.hypot(raw[i][0] - raw[i - 1][0], raw[i][1] - raw[i - 1][1])); for (let i = 0; i < m; i++) { const g = raw[i][3]; raw[i][4] = Math.max(g, y0 + (y1 - y0) * d[i] / (L || 1)) + raw[i][2]; } } else for (const p of raw) p[4] = p[3];
    for (let i = 1; i < m; i++) D.push(D[i - 1] + Math.hypot(raw[i][0] - raw[i - 1][0], raw[i][1] - raw[i - 1][1])); const L = D[m - 1]; edges.len[e] = L;
    for (const p of raw) ep.push(p[0], p[4] + LIFT, p[1]);
    const nrm = raw.map((p, i) => { const a = raw[Math.max(0, i - 1)], b = raw[Math.min(m - 1, i + 1)]; let dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l; let k = 1; if (i > 0 && i < m - 1) { const ax = p[0] - a[0], az = p[1] - a[1], al = Math.hypot(ax, az) || 1; k = Math.min(1.6, 1 / Math.max(.5, (ax * dx + az * dz) / al)); } return [-dz * k, dx * k, dx, dz]; });
    const sd = (hash(id * 17 + e) * 255) | 0, ja = fl & 2 ? edges.ta[e] : -9, jb = fl & 4 ? edges.tb[e] : -9, one = fl & 1, ly = LIFT + (rail ? .02 : .004 * (9 - Math.min(cl, 9)));
    const V = (x, y, z, ac, al) => { // road vertex: across, along, distance from start junction, distance from end junction
      const id = R.v(x, y, z, 0, 1, 0, ac, al, ja < -8 ? 99 : al - ja, jb < -8 ? 99 : L - al - jb, cl, sd, Math.min(255, W * 20), one | (up ? 2 : 0) | (L > 110 && cl === 5 ? 4 : 0)); return id; };
    let pr = null; for (let i = 0; i < m; i++) { const p = raw[i], r = nrm[i], a = V(p[0] - r[0] * W, p[4] + ly, p[1] - r[1] * W, -W, D[i]), b = V(p[0] + r[0] * W, p[4] + ly, p[1] + r[1] * W, W, D[i]); if (pr) R.quad(pr[0], pr[1], b, a); pr = [a, b]; }
    if (!rail) for (const [i, sg] of [[0, -1], [m - 1, 1]]) { const p = raw[i], r = nrm[i], c = V(p[0], p[4] + ly - .003, p[1], 77, 0), f = R.n; for (let j = 0; j <= 6; j++) { const t = -Math.PI / 2 + j / 6 * Math.PI, u = Math.sin(t) * W, v = Math.cos(t) * W * sg; V(p[0] - r[1] * 0 + r[0] * u + r[2] * v, p[4] + ly - .003, p[1] + r[1] * u + r[3] * v, 77, 0); } for (let j = 0; j < 6; j++) sg > 0 ? R.i.push(c, f + j + 1, f + j) : R.i.push(c, f + j, f + j + 1); }
    const strip = (o0, o1, y, kind, h0, h1, s2, step) => { // raised strip between lateral offsets
      let pv = null; for (let i = 0; i < m; i++) { const d = D[i]; let p = raw[i], r = nrm[i], x = p[0], z = p[1], g = p[4], dd = d;
        if (d < h0) { if (i + 1 < m && D[i + 1] > h0) { const t = (h0 - d) / (D[i + 1] - d), w = raw[i + 1]; x += (w[0] - x) * t; z += (w[1] - z) * t; g += (w[4] - g) * t; dd = h0; } else continue; }
        const put = (x, z, g, r, d) => { const a = o0, b = o1, c = [[a, 0], [a, y], [b, y], [b, 0]].map(([u, h]) => [x + r[0] * u, g + LIFT + h, z + r[1] * u]), sg = o1 > o0 ? 1 : -1; const v = [B.v(...c[0], -r[0] * sg, 0, -r[1] * sg, d, 0, 0, 0, 2, s2, kind, 0), B.v(...c[1], -r[0] * sg, 0, -r[1] * sg, d, y, 0, 0, 2, s2, kind, 0), B.v(...c[1], 0, 1, 0, x + r[0] * a, z + r[1] * a, d, 0, 2, s2, kind, 1), B.v(...c[2], 0, 1, 0, x + r[0] * b, z + r[1] * b, d, 1, 2, s2, kind, 1), B.v(...c[2], r[0] * sg, 0, r[1] * sg, d, y, 0, 0, 2, s2, kind, 0), B.v(...c[3], r[0] * sg, 0, r[1] * sg, d, 0, 0, 0, 2, s2, kind, 0)];
          if (pv) for (const j of [0, 2, 4]) o1 > o0 ? B.quad(pv[j], pv[j + 1], v[j + 1], v[j]) : B.quad(pv[j], v[j], v[j + 1], pv[j + 1]); pv = v; };
        if (d > h1) { const a = raw[i - 1]; if (i && D[i - 1] < h1) { const t = (h1 - D[i - 1]) / (d - D[i - 1]); put(a[0] + (p[0] - a[0]) * t, a[1] + (p[1] - a[1]) * t, a[4] + (p[4] - a[4]) * t, r, h1); } break; }
        put(x, z, g, r, dd); } };
    const s0 = (fl & 2 ? edges.ta[e] + 1.2 : 0), s1 = L - (fl & 4 ? edges.tb[e] + 1.2 : 0);
    if (!up && !rail && s1 - s0 > 3) { if (sw > 0) { strip(-W, -W - sw, .17, 8, s0, s1, sd); if (!(one && cl <= 3)) strip(W, W + sw, .17, 8, s0, s1, sd); } if (one && cl >= 1 && cl <= 2) strip(W + .05, W + .5, .32, 12, s0 + 1, s1 - 1, sd); }
    if (up) { const wo = W + .3; // deck: fascia, soffit, parapets, piers
      let pv = null; for (let i = 0; i < m; i++) { const p = raw[i], r = nrm[i], th = Math.min(1.15, Math.max(.02, p[4] - p[3])), v = []; for (const sg of [-1, 1]) { const x0 = p[0] + r[0] * W * sg, z0 = p[1] + r[1] * W * sg, x1 = p[0] + r[0] * wo * sg, z1 = p[1] + r[1] * wo * sg, x2 = p[0] + r[0] * W * .6 * sg, z2 = p[1] + r[1] * W * .6 * sg, yt = p[4] + (rail && cl === 20 ? .3 : .95), yb = p[4] - th, nx = r[0] * sg, nz = r[1] * sg;
            v.push([B.v(x0, p[4], z0, -nx, 0, -nz, D[i], 0, 0, 0, 2, sd, 2, 0), B.v(x0, yt, z0, -nx, 0, -nz, D[i], .95, 0, 0, 2, sd, 2, 0), B.v(x0, yt, z0, 0, 1, 0, x0, z0, 0, 0, 2, sd, 2, 1), B.v(x1, yt, z1, 0, 1, 0, x1, z1, 0, 0, 2, sd, 2, 1), B.v(x1, yt, z1, nx, 0, nz, D[i], 1.6, 0, 0, 2, sd, 2, 0), B.v(x1, yb + th * .5, z1, nx, 0, nz, D[i], 0, 0, 0, 2, sd, 2, 0), B.v(x1, yb + th * .5, z1, nx * .4, -.9, nz * .4, D[i], 0, 0, 0, 2, sd, 2, 0), B.v(x2, yb, z2, 0, -1, 0, D[i], 0, 0, 0, 2, sd, 2, 0)]); }
        if (pv) { for (let g = 0; g < 2; g++) for (const j of [0, 2, 4, 6]) g ? B.quad(pv[g][j], pv[g][j + 1], v[g][j + 1], v[g][j]) : B.quad(pv[g][j], v[g][j], v[g][j + 1], pv[g][j + 1]); B.quad(pv[0][7], pv[1][7], v[1][7], v[0][7]); } pv = v; }
      for (let d = 14; d < L - 6; d += 28) { let i = 1; while (i < m - 1 && D[i] < d) i++; const a = raw[i - 1], b = raw[i], t = (d - D[i - 1]) / (D[i] - D[i - 1] || 1), x = a[0] + (b[0] - a[0]) * t, z = a[1] + (b[1] - a[1]) * t, y = a[4] + (b[4] - a[4]) * t, g = elev(x, z), h = y - g; if (h < 3.4) continue; const r = nrm[i]; cyl(B, x, g - 6, z, Math.min(1.1, W * .32), h + 4.2, 2, sd, 10); box(B, x, y - 1.95, z, .8, .85, W * .85, r[2], r[3], 2, sd); } }
    if (rail && hi) { for (const g of [-.838, .838]) { let pv = null; for (let i = 0; i < m; i++) { const p = raw[i], r = nrm[i], y = p[4] + ly, v = [[g - .035, 0], [g - .035, .16], [g + .035, .16], [g + .035, 0]].map(([u, h], j) => B.v(p[0] + r[0] * u, y + h, p[1] + r[1] * u, j < 2 ? -r[0] : r[0], j == 1 || j == 2 ? 1 : 0, j < 2 ? -r[1] : r[1], 0, 0, 0, 0, 2, 0, 6, 1)); if (pv) { B.quad(pv[0], pv[1], v[1], v[0]); B.quad(pv[1], pv[2], v[2], v[1]); B.quad(pv[2], pv[3], v[3], v[2]); } pv = v; } } }
    // props along streets
    const along = (d, u) => { let i = 1; while (i < m - 1 && D[i] < d) i++; const a = raw[i - 1], b = raw[i], t = (d - D[i - 1]) / (D[i] - D[i - 1] || 1), r = nrm[i]; return [a[0] + (b[0] - a[0]) * t + r[0] * u, a[4] + (b[4] - a[4]) * t + LIFT, a[1] + (b[1] - a[1]) * t + r[1] * u, Math.atan2(r[2], r[3])]; };
    if (cl === 20 && !(fl & 8)) for (let d = 25 * hash(e); d < L; d += 52) { const p = along(d, 2.6); prop(9, p[0], p[1], p[2], p[3], 1, sd); }
    if (!rail && cl <= 6) for (let d = s0 + 6 + sd % 9; d < s1 - 4; d += cl <= 2 ? 30 : 34) { const side = one ? -1 : (((d / 30) | 0) & 1 ? 1 : -1), p = along(d, side * (W + (sw > 0 ? .45 : .35))); prop(5, p[0], p[1] + (sw > 0 && !up ? .17 : 0), p[2], p[3] + (side > 0 ? Math.PI : 0), cl <= 2 ? 1.15 : .9, sd); }
    if (!rail && !up && cl >= 1 && cl <= 6) { const step = 13 + (sd % 11); for (let d = s0 + 3 + sd % 13; d < s1 - 2; d += step) for (const side of [-1, 1]) { const h = hash(id * 7 + e * 991 + (d | 0) * 13 + side); if (side > 0 && one && cl <= 3) continue; if (h > (sw > 1 ? .46 : .13)) continue; const p = along(d + h * 8, side * (W + (sw > 1 ? sw - .7 : .8))); if (blocked(p[0], p[2])) continue; prop(1, p[0], p[1], p[2], h * 40, .7 + hash(h * 1e6) * .55, (h * 1e5) | 0); } }
    if (hi && !rail && !up && cl >= 2 && cl <= 6) for (let d = s0 + 4 + sd % 7; d < s1 - 3; d += 9 + (sd % 9)) for (const side of [-1, 1]) { const h = hash(id * 3 + e * 517 + (d | 0) * 29 + side); if (h > .34 || (side > 0 && one && cl <= 3)) continue; const n = 1 + ((h * 1e4) % 2 | 0); for (let q = 0; q < n; q++) { const p = along(d + q * .75, side * (W + (sw > 0 ? Math.max(.5, sw - .35) : 1.1) + h * .3)); prop(15, p[0], p[1] + (sw > 0 ? .17 : 0), p[2], p[3] + (side > 0 ? Math.PI : 0) - 1.57 + h * .8, 1, (h * 1e6 + q * 3) | 0); } }
    if (!rail && !up && cl >= 3 && cl <= 6 && W > 2.1) { let d = s0 + 5 + (sd % 7); while (d < s1 - 5) { const h = hash(id + e * 37 + (d | 0) * 5), side = h * 1000 % 1 < .7 || one ? -1 : 1; let step = 1.1; if (h < .5) { const t = W > 2.6 && h < .16 ? 12 : W > 2.8 && h < .22 ? 13 : 11, half = t === 11 ? .95 : .85; if (t !== 11) step = 4.6; const p = along(d, side * (W - half)); prop(t, p[0], p[1], p[2], t === 11 ? p[3] + side * (1.2 + h * .4) : p[3] + (side > 0 ? Math.PI : 0), 1, (h * 1e6) | 0); if (h > .44) step = 9 + h * 14; } else step = 6 + h * 16; d += step; } }
  }
  edges.off[n] = ep.length / 3; edges.p = new Float32Array(ep);
  // ---- point grid of walls for collision
  // ---- splat driven greenery
  const sp = o.splat, n65 = 65 * 65, tex = new Uint8Array(n65 * 4); for (let i = 0; i < n65; i++) { tex[i * 4] = sp[i]; tex[i * 4 + 1] = sp[n65 + i]; tex[i * 4 + 2] = sp[n65 * 2 + i]; tex[i * 4 + 3] = sp[n65 * 3 + i]; }
  const at = (c, x, z) => sp[n65 * c + Math.min(64, Math.max(0, Math.round((z - oz) / C * 64))) * 65 + Math.min(64, Math.max(0, Math.round((x - ox) / C * 64)))];
  function wallGrid() { const S = new Float32Array(segs); const cnt = new Uint32Array(gs * gs + 1), put = f => { for (let i = 0; i < S.length; i += 4) { const x0 = clampi((Math.min(S[i], S[i + 2]) - ox) / cs), x1 = clampi((Math.max(S[i], S[i + 2]) - ox) / cs), z0 = clampi((Math.min(S[i + 1], S[i + 3]) - oz) / cs), z1 = clampi((Math.max(S[i + 1], S[i + 3]) - oz) / cs); for (let a = z0; a <= z1; a++) for (let b = x0; b <= x1; b++) f(a * gs + b, i / 4); } }; put(c => cnt[c + 1]++); for (let i = 0; i < gs * gs; i++) cnt[i + 1] += cnt[i]; const idx = new Uint32Array(cnt[gs * gs]), w = cnt.slice(); put((c, i) => idx[w[c]++] = i); return { S, cnt, idx }; }
  function clampi(v) { return v < 0 ? 0 : v > gs - 1 ? gs - 1 : v | 0; }
  function blocked(x, z) { if (!build.g || build.gid !== id) { build.g = wallGrid(); build.gid = id; } const { S, cnt, idx } = build.g, c = clampi((z - oz) / cs) * gs + clampi((x - ox) / cs); for (let k = cnt[c]; k < cnt[c + 1]; k++) { const i = idx[k] * 4, ax = S[i], az = S[i + 1], dx = S[i + 2] - ax, dz = S[i + 3] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz + 1e-6))), ex = ax + dx * t - x, ez = az + dz * t - z; if (ex * ex + ez * ez < 1.2) return true; } return false; }
  build.gid = -1; blocked(ox, oz); const wg = build.g;
  const road = new Uint8Array(125 * 125), mark = (x, z, r) => { const i0 = Math.max(0, ((x - r - ox) / 4) | 0), i1 = Math.min(124, ((x + r - ox) / 4) | 0), j0 = Math.max(0, ((z - r - oz) / 4) | 0), j1 = Math.min(124, ((z + r - oz) / 4) | 0); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) road[j * 125 + i] = 1; };
  for (let e = 0; e < n; e++) for (let i = edges.off[e]; i < edges.off[e + 1]; i++) mark(ep[i * 3], ep[i * 3 + 2], edges.w[e] + 2.2);
  if (hi) details((x, z) => DT[Math.min(3, Math.max(0, ((x - ox) / C * 4) | 0)) + 4 * Math.min(3, Math.max(0, ((z - oz) / C * 4) | 0))] ??= new Buf(), walls, (x, z) => { const i = ((x - ox) / 4) | 0, j = ((z - oz) / 4) | 0; return i >= 0 && j >= 0 && i < 125 && j < 125 && road[j * 125 + i]; });
  for (let j = 0; j < 72; j++) for (let i = 0; i < 72; i++) { const h = hash(id * 5003 + j * 72 + i), h2 = hash(id * 31 + j * 72 + i * 3 + 9), x = ox + (i + h) * C / 72, z = oz + (j + h2) * C / 72; if (at(0, x, z) < 136) continue; const wd = at(2, x, z), gr = at(1, x, z), ur = at(3, x, z), pr = wd > 90 ? .62 : gr > 60 ? .16 : ur < 110 ? .10 : .045; if (hash(h * 1e7) > pr || road[Math.min(124, ((z - oz) / 4) | 0) * 125 + Math.min(124, ((x - ox) / 4) | 0)] || blocked(x, z)) continue; prop(wd > 90 && at(0, x, z) < 200 && elev(x, z) < 4 ? 6 : 1, x, elev(x, z), z, h * 6.28, (wd > 90 ? .75 : .8) + h2 * .6, (h2 * 1e5) | 0); }
  for (let i = 0; i < o.pt.length; i++) { const t = o.pt[i], x = ox + o.pp[i * 2] / 20, z = oz + o.pp[i * 2 + 1] / 20, y = elev(x, z); prop(t === 1 ? 1 : t === 2 ? 2 : t === 3 ? 3 : t === 4 ? 4 : 5, x, y, z, hash(i + id) * 6.28, 1, (hash(i * 3 + id) * 1e5) | 0); }
  // snap bus stops / signals to the nearest road edge
  for (let i = 0; i < props.length; i += 7) if (props[i] === 2 || props[i] === 3) { let bd = 900, bb = null; for (let e = 0; e < n; e++) if (o.cls[e] <= 5 && !(o.fl[e] & 8)) for (let j = edges.off[e]; j < edges.off[e + 1] - 1; j++) { const ax = ep[j * 3], az = ep[j * 3 + 2], dx = ep[j * 3 + 3] - ax, dz = ep[j * 3 + 5] - az, l2 = dx * dx + dz * dz; if (l2 < .1) continue; const t = Math.max(0, Math.min(1, ((props[i + 1] - ax) * dx + (props[i + 3] - az) * dz) / l2)), cx = ax + dx * t, cz = az + dz * t, d = (cx - props[i + 1]) ** 2 + (cz - props[i + 3]) ** 2; if (d < bd) { bd = d; const l = Math.sqrt(l2); bb = [cx, cz, dx / l, dz / l, edges.w[e], edges.sw[e], ep[j * 3 + 1]]; } }
    if (bb) { const [cx, cz, dx, dz, w, s] = bb, u = -(w + (props[i] === 2 ? Math.max(.9, s * .6) : .5)); props[i + 1] = cx - dz * u; props[i + 3] = cz + dx * u; props[i + 2] = bb[6] + (s ? .15 : 0); props[i + 4] = Math.atan2(dx, dz); if (props[i] === 2 && blocked(props[i + 1], props[i + 3])) props[i] = 0; } else props[i] = 0; }
  // ---- coast walls and tetrapods
  for (let i = 0; i < o.coast.length; i += 4) { const x0 = ox + o.coast[i] / 20, z0 = oz + o.coast[i + 1] / 20, x1 = ox + o.coast[i + 2] / 20, z1 = oz + o.coast[i + 3] / 20, dx = x1 - x0, dz = z1 - z0, L = Math.hypot(dx, dz); if (L < .05) continue; const mx = (x0 + x1) / 2, mz = (z0 + z1) / 2, nx = -dz / L, nz = dx / L, sg = at(0, mx + nx * 9, mz + nz * 9) < at(0, mx - nx * 9, mz - nz * 9) ? 1 : -1, wx = nx * sg, wz = nz * sg, soft = at(2, mx, mz) > 70 || at(3, mx, mz) > 215, y0 = elev(x0, z0), y1 = elev(x1, z1);
    const kd = soft ? 13 : 10, o1 = .5, h = soft ? -.06 : .62, sl = soft ? 7 : .5, bt = soft ? -4 : -3.5, pts = [[-.45, -.3], [-.45, h], [o1, h], [o1 + sl, bt]], nn = [[-wx, 0, -wz], [0, 1, 0], soft ? [wx * .45, .89, wz * .45] : [wx, .1, wz]]; for (let j = 0; j < 3; j++) { const [a, ya] = pts[j], [b, yb] = pts[j + 1], P = [[x0, z0, a, y0 + ya], [x1, z1, a, y1 + ya], [x1, z1, b, y1 + yb], [x0, z0, b, y0 + yb]].map(([x, z, u, y]) => B.v(x + wx * u, y, z + wz * u, ...nn[j], x + wx * u, z + wz * u, 0, 0, 2, 0, kd, 1)); sg > 0 ? B.quad(P[0], P[1], P[2], P[3]) : B.quad(P[0], P[3], P[2], P[1]); }
    if (!soft && y0 < 5 && at(3, mx, mz) > 40) for (let d = 1; d < L; d += 2.1) for (const r of [1.9, 3.8]) { const t = d / L, hh = hash((x0 * 7 + d * 13 + r * 100) | 0); prop(7, x0 + dx * t + wx * (r + hh), r < 2 ? .75 : .05, z0 + dz * t + wz * (r + hh), hh * 40, .9 + hh * .35, (hh * 1e5) | 0); } }
  // ---- ground
  const G = 20, gp = new Float32Array((G + 1) * (G + 1) * 3), gn = new Int8Array((G + 1) * (G + 1) * 4), gi = new Uint16Array(G * G * 6); let g = 0;
  for (let j = 0; j <= G; j++) for (let i = 0; i <= G; i++, g++) { const x = ox + i * C / G, z = oz + j * C / G, nx = elev(x - 12, z) - elev(x + 12, z), nz = elev(x, z - 12) - elev(x, z + 12), l = Math.hypot(nx, 24, nz); gp[g * 3] = x; gp[g * 3 + 1] = elev(x, z) - .03; gp[g * 3 + 2] = z; gn[g * 4] = nx / l * 127; gn[g * 4 + 1] = 24 / l * 127; gn[g * 4 + 2] = nz / l * 127; }
  g = 0; for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) { const a = j * (G + 1) + i; gi.set([a, a + G + 1, a + 1, a + 1, a + G + 1, a + G + 2], g); g += 6; }
  const lk = new Float32Array(o.ly.length * 3); for (let i = 0; i < o.ly.length; i++) { lk[i * 3] = ox + o.lv[i * 2] / 20; lk[i * 3 + 1] = o.ly[i] / 50; lk[i * 3 + 2] = oz + o.lv[i * 2 + 1] / 20; }
  const res = { id, hi, B: B.out(tr), R: R.out(tr), D: DT.filter(b => b).map(b => b.out(tr)), ground: { p: gp, n: gn, i: gi }, splat: tex, lake: { p: lk, i: o.lt.slice() }, props: new Float32Array(props), edges, walls: wg, names: new TextDecoder().decode(o.names).split('\n') };
  for (const k of ['cls', 'fl', 'nm', 'a', 'b']) edges[k] = edges[k].slice();
  tr.push(gp.buffer, gn.buffer, gi.buffer, tex.buffer, lk.buffer, res.lake.i.buffer, res.props.buffer, wg.S.buffer, wg.cnt.buffer, wg.idx.buffer, edges.p.buffer);
  postMessage(res, tr); build.g = null;
}
onmessage = e => { const m = e.data; if (m.init) ({ E, EW, EH, X0, Z0, C, NX } = m.init); else try { build(m.id, m.buf, m.hi); } catch (err) { postMessage({ id: m.id, hi: m.hi, err: String(err.stack || err) }); } };
