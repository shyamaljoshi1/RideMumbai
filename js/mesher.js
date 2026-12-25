// Small mesh builder: emits the same vertex format as the baked models.
import * as T from 'three';
export const MT = { matte: 0, paint: 1, glass: 2, metal: 3, rubber: 4, head: 5, tail: 6, cloth: 8, tint: 9, bright: 11, lamp: 12 };
export class Mesher {
  constructor() { this.p = []; this.n = []; this.c = []; this.o = []; this.i = []; this.m = new T.Matrix4(); this.col = [200, 200, 200]; this.mt = 0; }
  set(col, mt = 'matte') { this.col = col; this.mt = MT[mt]; return this; }
  at(x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0) { this.m.makeRotationFromEuler(new T.Euler(rx, ry, rz, 'YXZ')).setPosition(x, y, z); return this; }
  geo(g, ao = 1) { const b = this.p.length / 3, P = g.attributes.position, N = g.attributes.normal, v = new T.Vector3(), nm = new T.Matrix3().getNormalMatrix(this.m); for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(this.m); this.p.push(v.x, v.y, v.z); v.fromBufferAttribute(N, i).applyMatrix3(nm).normalize(); this.n.push(v.x, v.y, v.z); this.c.push(...this.col, this.mt); this.o.push(ao); } if (g.index) for (const k of g.index.array) this.i.push(k + b); else for (let i = 0; i < P.count; i++) this.i.push(i + b); return this; }
  box(w, h, d, y = 0) { const g = new T.BoxGeometry(w, h, d); g.translate(0, h / 2 + y, 0); return this.geo(g); }
  cyl(r0, r1, h, s = 12, y = 0) { const g = new T.CylinderGeometry(r1, r0, h, s, 1); g.translate(0, h / 2 + y, 0); return this.geo(g); }
  dome(r, h = r, s = 20, y = 0) { const g = new T.SphereGeometry(1, s, 10, 0, 6.2832, 0, 1.5708); g.scale(r, h, r); g.translate(0, y, 0); return this.geo(g); }
  onion(r, h, y = 0, s = 20) { const p = []; for (let i = 0; i <= 14; i++) { const t = i / 14, k = Math.sin(Math.PI * Math.min(1, t * .78 + .22)) * (1 - t * .15) * (t > .8 ? 1 - (t - .8) * 2.2 : 1) + (t === 1 ? 0 : .02); p.push(new T.Vector2(Math.max(.001, r * 1.08 * k), y + h * t)); } return this.geo(new T.LatheGeometry(p, s)); }
  cone(r, h, s = 12, y = 0) { return this.cyl(r, .02, h, s, y); }
  arch(w, h, d, t, y = 0) { // wall slab with an arched opening: w x h, opening inset t
    const s = new T.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, h); s.lineTo(-w / 2, h); const o = new T.Path(), r = w / 2 - t, sp = h - t * 1.1 - r * 1.15; o.moveTo(-r, .01); o.lineTo(-r, sp); o.bezierCurveTo(-r, sp + r * .75, -r * .4, sp + r * .95, 0, sp + r * 1.15); o.bezierCurveTo(r * .4, sp + r * .95, r, sp + r * .75, r, sp); o.lineTo(r, .01); s.holes.push(o); const g = new T.ExtrudeGeometry(s, { depth: d, bevelEnabled: false, curveSegments: 10 }); g.translate(0, y, -d / 2); return this.geo(g); }
  tube(a, b, r, s = 6) { const A = new T.Vector3(...a), B = new T.Vector3(...b), d = B.clone().sub(A), L = d.length(); const g = new T.CylinderGeometry(r, r, L, s, 1); g.translate(0, L / 2, 0); const m = new T.Matrix4().makeRotationFromQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize())).setPosition(A); g.applyMatrix4(m); return this.geo(g); }
  build() { const g = new T.BufferGeometry(), c = new Uint8Array(this.c); g.setAttribute('position', new T.BufferAttribute(new Float32Array(this.p), 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(this.n), 3)); g.setAttribute('aC', new T.BufferAttribute(c, 4, true)); g.setAttribute('aO', new T.BufferAttribute(new Float32Array(this.o), 1)); g.setIndex(this.i); return g; }
}
export async function loadModels() {
  const b = await gunzip(await (await fetch('models/models.bin')).arrayBuffer()), n = new DataView(b).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), B = 4 + n, out = {};
  for (const k in J) out[k] = J[k].map(([v, f, o]) => { const g = new T.BufferGeometry(), N = new Int8Array(b, B + o + v * 12, v * 4), ao = new Float32Array(v); for (let i = 0; i < v; i++) ao[i] = N[i * 4 + 3] / 127; g.setAttribute('position', new T.BufferAttribute(new Float32Array(b, B + o, v * 3), 3)); const ib = new T.InterleavedBuffer(N, 4); g.setAttribute('normal', new T.InterleavedBufferAttribute(ib, 3, 0, true)); g.setAttribute('aC', new T.BufferAttribute(new Uint8Array(b, B + o + v * 16, v * 4), 4, true)); g.setAttribute('aO', new T.BufferAttribute(ao, 1)); g.setIndex(new T.BufferAttribute(new Uint16Array(b, B + o + v * 20, f), 1)); return g; });
  return out;
}
async function pack(out, file, tex) {
  const b = await gunzip(await (await fetch('models/' + file)).arrayBuffer()), n = new DataView(b).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), B = 4 + n;
  for (const k in J) { const [v, f, o] = J[k], g = new T.BufferGeometry(), N = new Int8Array(b, B + o + v * 20, v * 4), K = new Float32Array(v); for (let i = 0; i < v; i++) K[i] = N[i * 4 + 3]; g.setAttribute('position', new T.BufferAttribute(new Float32Array(b, B + o, v * 3), 3)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(b, B + o + v * 12, v * 2), 2)); g.setAttribute('normal', new T.InterleavedBufferAttribute(new T.InterleavedBuffer(N, 4), 3, 0, true)); g.setAttribute('aK', new T.BufferAttribute(K, 1)); g.setIndex(new T.BufferAttribute(new Uint16Array(b, B + o + v * 24, f), 1)); g.userData.tex = tex; g.computeBoundingBox(); if (k.endsWith('~')) out[k.slice(0, -1)][1] = g; else out[k] = [g]; }
}
export async function loadCars(out) { // cars and buses (Gazebo, CC BY), street clutter (Poly Haven, CC0), autos, two-wheelers and trucks (Mint, CC0)
  await Promise.all([pack(out, 'cars.bin', 1), pack(out, 'rides.bin', 2)]);
  out.taxi = [out.hatch[0].clone()]; out.taxi[0].userData = { tex: 1, taxi: 1 }; return out;
}
export async function gunzip(ab) { const h = new Uint8Array(ab, 0, 2); if (h[0] !== 0x1f || h[1] !== 0x8b) return ab; return new Response(new Blob([ab]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); }
