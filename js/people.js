// Skinned crowd: Microsoft Rocketbox avatars (MIT) posed on the GPU from a shared bone texture.
import * as T from 'three';
import { U, patch } from './core.js';
import { gunzip } from './mesher.js';
const BW = 240;
export let P;
const SKIN = `attribute vec4 aJ; attribute vec4 aWt; attribute vec4 aK; attribute float aL; attribute vec4 aI; uniform highp sampler2D tBone; varying vec2 vU2; varying vec2 vK; flat varying ivec2 vL; varying vec4 vI;
mat4 bone(float j,int row){int x=int(j+.5)*3;vec4 a=texelFetch(tBone,ivec2(x,row),0),b=texelFetch(tBone,ivec2(x+1,row),0),c=texelFetch(tBone,ivec2(x+2,row),0);return mat4(a.x,b.x,c.x,0.,a.y,b.y,c.y,0.,a.z,b.z,c.z,0.,a.w,b.w,c.w,1.);}`;
const POSE = `{int row=int(aI.x+.5); mat4 S=bone(aJ.x,row)*aWt.x; if(aWt.y>0.)S+=bone(aJ.y,row)*aWt.y; if(aWt.z>0.)S+=bone(aJ.z,row)*aWt.z; if(aWt.w>0.)S+=bone(aJ.w,row)*aWt.w; if(aWt.x+aWt.y<.01)S=mat4(1.); transformed=(S*vec4(transformed,1.)).xyz; NRM
 if(aI.w!=0.){vec3 o=vec3(0.,.9,.395),ax=vec3(0.,.946,-.324);float an=aI.w*aK.x,c=cos(an),s=sin(an);vec3 q=transformed-o;transformed=o+q*c+cross(ax,q)*s+ax*dot(ax,q)*(1.-c);}}`;
export async function loadPeople(ren) {
  const img = async u => createImageBitmap(await (await fetch(u)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
  const [ab, pb, ph, pm] = await Promise.all([fetch('models/people.bin').then(r => r.arrayBuffer()).then(gunzip), img('tex/pb.webp'), img('tex/ph.webp'), img('tex/pm.webp')]);
  const n = new DataView(ab).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(ab, 4, n))), B = 4 + n, N = J.list.length, FR = J.list[0].frames;
  const arr = (b, s) => { const c = document.createElement('canvas'); c.width = s; c.height = s; const g = c.getContext('2d', { willReadFrequently: true }), k = b.height / b.width, d = new Uint8Array(s * s * 4 * k); for (let i = 0; i < k; i++) { g.drawImage(b, 0, -i * s, s, s * k); d.set(g.getImageData(0, 0, s, s).data, i * s * s * 4); } const t = new T.DataArrayTexture(d, s, s, k); t.format = T.RGBAFormat; t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t; };
  const bt = new Float32Array(BW * N * FR * 4); J.list.forEach((a, i) => { const s = new Float32Array(ab, B + a.bm, FR * a.bones * 12); for (let f = 0; f < FR; f++) bt.set(s.subarray(f * a.bones * 12, (f + 1) * a.bones * 12), (i * FR + f) * BW * 4); });
  const tb = new T.DataTexture(bt, BW, N * FR, T.RGBAFormat, T.FloatType); tb.minFilter = tb.magFilter = T.NearestFilter; tb.needsUpdate = true;
  Object.assign(U, { tBone: { value: tb }, tPb: { value: arr(pb, 1024) }, tPh: { value: arr(ph, 512) }, tPm: { value: arr(pm, 256) } });
  const geo = J.list.map(a => { const at = (T_, o, l) => new T_(ab, B + o, l), g = { position: new T.BufferAttribute(at(Float32Array, a.pos, a.n * 3), 3), aU: new T.BufferAttribute(at(Uint16Array, a.uv, a.n * 2), 2, true), aJ: new T.BufferAttribute(at(Uint8Array, a.ji, a.n * 4), 4), aWt: new T.BufferAttribute(at(Uint8Array, a.jw, a.n * 4), 4, true), aK: new T.BufferAttribute(at(Uint8Array, a.ak, a.n * 4), 4, true) }, nb = new T.InterleavedBuffer(at(Int8Array, a.nor, a.n * 4), 4); g.normal = new T.InterleavedBufferAttribute(nb, 3, 0, true); g.aL = new T.InterleavedBufferAttribute(nb, 1, 3, false); return a.lods.map(([o, l]) => { const q = new T.BufferGeometry(); for (const k in g) q.setAttribute(k, g[k]); q.setIndex(new T.BufferAttribute(at(Uint16Array, o, l), 1)); return q; }); });
  const mat = patch(new T.MeshStandardMaterial({ side: T.DoubleSide }), { vp: SKIN + 'attribute vec2 aU;', v: POSE.replace('NRM', 'objectNormal=normalize(mat3(S)*objectNormal);') + ' vU2=vec2(aU.x,1.-aU.y); vL=ivec2(int(aL+.5),int(aI.y+.5)); vI=aI; vK=aK.xy;',
    fp: 'uniform highp sampler2DArray tPb,tPh,tPm; varying vec2 vU2; varying vec2 vK; flat varying ivec2 vL; varying vec4 vI;',
    f: `vec3 tint=vec3(1.);
#ifdef USE_COLOR
 tint=vColor.rgb;
#endif
 float ly=float(vL.y),hd=ly>11.5?1.:ly;if(ly>11.5)tint=vec3(1.);vec3 sk_=vI.z>1.9?vec3(.70,.585,.50):vec3(vI.z); roT=.82;
 if(vL.x==0){vec4 c=texture(tPb,vec3(vU2,ly));float m=texture(tPm,vec3(vU2,ly)).r;alb=lin(c.rgb);alb*=mix(sk_,tint,m);roT=mix(.58,.88,m);if(vI.z>1.9&&m<.5){float q=texture2D(tNoise,vU2*22.).g;alb*=.90+.2*q;roT=.56;}}
 else if(vL.x==1){alb=lin(texture(tPh,vec3(vU2,hd)).rgb)*sk_;if(vL.y==7&&alb.g>.35)alb*=tint;roT=.62;}
 else{if(vI.z>1.9||texture(tPh,vec3(vU2,hd+${N}.)).r<.42)discard;alb=vL.y==7?vec3(.6)*tint:vec3(.020,.016,.014);roT=.6;}
 if(!gl_FrontFacing)Nw=-Nw; aoT=smoothstep(-.1,1.1,1.-.35*step(Nw.y,-.2)); alb*=1.-.2*uWet;` }, 'person');
  const dep = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking, side: T.DoubleSide }); dep.onBeforeCompile = s => { s.uniforms.tBone = U.tBone; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + SKIN).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + POSE.replace('NRM', '')); };
  return P = { J, N, FR, geo, mat, dep, WALK: J.NW, IDLE: J.NW, NI: J.NI, RIDE: J.NW + J.NI, CYCLE: J.NW + J.NI + 1, CY: J.CY, FALL: J.NW + J.NI + 1 + J.CY, NF: J.NF, WAVE: J.NW + J.NI + 1 + J.CY + J.NF, NT: J.NT, dur: J.list.map(a => a.dur), male: J.list.map(a => a.male) };
}
export function personMesh(k, lod, cap, shadow = true) { const g = P.geo[k][lod].clone(); for (const n in P.geo[k][lod].attributes) g.setAttribute(n, P.geo[k][lod].attributes[n]); g.setAttribute('aI', new T.InstancedBufferAttribute(new Float32Array(cap * 4), 4)); const m = new T.InstancedMesh(g, P.mat, cap); m.instanceColor = new T.InstancedBufferAttribute(new Float32Array(cap * 3).fill(1), 3); m.instanceMatrix.setUsage(T.DynamicDrawUsage); m.customDepthMaterial = P.dep; m.frustumCulled = false; m.castShadow = shadow; m.receiveShadow = true; m.count = 0; return m; }
export class Crowd {
  constructor(scene) { this.m = P.geo.map((_, k) => [[0, 46, 1], [1, 90, 1], [2, 150, 0]].map(([l, c, s]) => { const m = personMesh(k, l, c, !!s); scene.add(m); return m; })); this.n = P.geo.map(() => [0, 0, 0]); }
  begin() { for (const n of this.n) n[0] = n[1] = n[2] = 0; }
  put(M, k, frame, col, sk, d) { let l = d < 13 ? 0 : d < 38 ? 1 : 2; const m = this.m[k][l], n = this.n[k][l]; if (n >= m.instanceMatrix.count) return; this.n[k][l]++; m.instanceMatrix.array.set(M.elements, n * 16); m.instanceColor.array.set(col, n * 3); const a = m.geometry.attributes.aI.array; a[n * 4] = k * P.FR + frame; a[n * 4 + 1] = k; a[n * 4 + 2] = sk; a[n * 4 + 3] = 0; }
  end() { this.m.forEach((r, k) => r.forEach((m, l) => { const n = this.n[k][l]; m.visible = n > 0; m.count = n; if (!n) return; for (const a of [m.instanceMatrix, m.instanceColor, m.geometry.attributes.aI]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; } })); }
}
// who walks the pavement: index, weight, may be dyed
const DYE = [[.80, .78, .74], [.42, .52, .66], [.66, .40, .36], [.72, .60, .34], [.38, .52, .46], [.62, .46, .58], [.86, .84, .80], [.50, .50, .52], [.30, .38, .52], [.74, .50, .30]], SAL = [[.72, .20, .26], [.16, .42, .48], [.80, .52, .16], [.44, .18, .42], [.20, .44, .28], [.86, .62, .60], [.22, .28, .56], [.84, .78, .62], [.62, .14, .18], [.30, .52, .66]];
const W = [[0, 9, 0], [1, 15, 1], [2, 12, 1], [3, 9, 0], [4, 9, 0], [5, 6, 0], [6, 13, 1], [7, 18, 2], [8, 1.5, 0], [9, 4, 0], [10, 3.5, 0], [11, 4, 0]], WT = W.reduce((a, w) => a + w[1], 0);
export function cast(rider) { let k = 0, r = Math.random() * WT, d = 0; for (const w of W) { r -= w[1]; if (r <= 0) { k = w[0]; d = w[2]; break; } } if (rider && !P.male[k]) { k = 1; d = 1; } const s = .85 + Math.random() * .25, D = d === 2 ? SAL : d ? DYE : null, c = D ? D[(Math.random() * D.length) | 0].map(v => v * s) : [s, s, s]; return { k, c, sk: .72 + Math.random() * .42 }; }
