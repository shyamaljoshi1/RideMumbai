// Shared uniforms, texture loading, materials, sky and post-processing.
import * as T from 'three';
export const SKY = {};
export const U = {
  tSky: { value: null }, tSkyR: { value: null }, uSkyA: { value: new T.Vector3(0, 0, 1) }, uSkyD: { value: new T.Vector2(1, 0) },
  uTime: { value: 0 }, uWet: { value: 0 }, uRain: { value: 0 }, uNight: { value: 0 }, uSun: { value: new T.Vector3(.5, .6, .4).normalize() }, uSunCol: { value: new T.Color(1, .9, .75) },
  uHazeA: { value: new T.Color(.6, .68, .76) }, uHazeB: { value: new T.Color(.5, .38, .2) }, uZen: { value: new T.Color(.18, .34, .62) }, uHaze: { value: 1 / 6000 }, uCloud: { value: .5 }, uCam: { value: new T.Vector3() },
  tFa: { value: null }, tFn: { value: null }, tGa: { value: null }, tGn: { value: null }, tNoise: { value: null }, tSign: { value: null }, tAer: { value: null }, tMask: { value: null }, tLoaded: { value: null }, tRm: { value: null }, tFh: { value: null }, uHQ: { value: 1 }, uFr: { value: Array.from({ length: 9 }, () => new T.Vector4()) }, tLn: { value: null }, tBark: { value: null }, uLP: { value: Array.from({ length: 12 }, () => new T.Vector4()) }, uLampC: { value: new T.Vector3(1, .76, .47) }, uAer: { value: new T.Vector4() }, uGrid: { value: new T.Vector4() }
};
const img = async u => createImageBitmap(await (await fetch(u)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
const px = b => { const c = document.createElement('canvas'); c.width = b.width; c.height = b.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(b, 0, 0); return g.getImageData(0, 0, b.width, b.height).data; };
export async function loadTextures(ren, tick) {
  const u = n => { const p = img('tex/' + n); p.then(tick); return p; };
  const [fa, fm, fn, ga, gn, leaf, noise, sign, aer, mask] = await Promise.all(['fa.webp', 'fm.webp', 'fn.webp', 'ga.webp', 'gn.webp', 'leaf.webp', 'noise.png', 'signs.webp', 'aerial.jpg', 'mask.png'].map(u)), [ln, bk, cr, rd, rm] = await Promise.all(['leafn.webp', 'bark.webp', 'cars.webp', 'rides.webp', 'ridem.webp'].map(n => img('tex/' + n))), fh = px(await img('tex/fh.png'));
  const arr = (d, n, S = 512) => { const t = new T.DataArrayTexture(d, S, S, n); t.format = T.RGBAFormat; t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = Math.min(8, ren.capabilities.getMaxAnisotropy()); t.needsUpdate = true; return t; };
  const A = px(fa), M = px(fm), N = px(fn), n = fa.height / 512, a1 = new Uint8Array(A.length), a2 = new Uint8Array(A.length);
  for (let i = 0; i < A.length; i += 4) { a1[i] = A[i]; a1[i + 1] = A[i + 1]; a1[i + 2] = A[i + 2]; a1[i + 3] = M[i]; a2[i] = N[i]; a2[i + 1] = N[i + 1]; a2[i + 2] = M[i + 2]; a2[i + 3] = M[i + 1]; }
  { const h = new Uint8Array(fh.length / 4); for (let i = 0; i < h.length; i++) h[i] = fh[i * 4]; const t = new T.DataArrayTexture(h, 128, 128, h.length / 16384); t.format = T.RedFormat; t.minFilter = t.magFilter = T.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; U.tFh.value = t; }
  U.tFa.value = arr(a1, n); U.tFn.value = arr(a2, n);
  const G = px(ga), H = px(gn), m = ga.height / ga.width, b1 = new Uint8Array(G.length), b2 = new Uint8Array(G.length);
  for (let i = 0; i < G.length; i += 4) { b1[i] = G[i]; b1[i + 1] = G[i + 1]; b1[i + 2] = G[i + 2]; b1[i + 3] = H[i + 2]; b2[i] = H[i]; b2[i + 1] = H[i + 1]; b2[i + 2] = 0; b2[i + 3] = 255; }
  U.tGa.value = arr(b1, m, ga.width); U.tGn.value = arr(b2, m, ga.width);
  const tx = (b, srgb, wrap = 1) => { const t = new T.Texture(b); t.flipY = false; if (srgb) t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = wrap ? T.RepeatWrapping : T.ClampToEdgeWrapping; t.anisotropy = 8; t.needsUpdate = true; return t; };
  U.tNoise.value = tx(noise); U.tLn.value = tx(ln, 0, 0); U.tBark.value = tx(bk, 1); U.tSign.value = tx(sign, 1); U.tAer.value = tx(aer, 1, 0); U.tMask.value = tx(mask, 0, 0);
  await Promise.all(['morning', 'noon', 'golden', 'rain'].map(async k => { const t = new T.Texture(await img(`tex/sky_${k}.webp`)); t.flipY = false; t.wrapS = T.RepeatWrapping; t.minFilter = T.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; SKY[k] = t; })); U.tSky.value = SKY.morning; U.tSkyR.value = SKY.rain;
  return { leaf: tx(leaf, 1, 0), cars: tx(cr, 1, 0), rides: tx(rd, 1, 0), ridem: tx(rm, 0, 0), aer };
}
const COMMON = `
uniform float uTime,uWet,uRain,uNight,uHaze,uCloud; uniform vec3 uSun,uSunCol,uHazeA,uHazeB,uZen,uCam,uLampC; uniform vec4 uLP[12];
uniform highp sampler2DArray tFa,tFn,tGa,tGn; uniform sampler2D tNoise,tSign;
float h1(float n){return fract(sin(n*12.9898)*43758.5453);} float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
vec3 lin(vec3 c){return c*c*(c*.305306+.682171)+c*.012523;}
vec3 hazeCol(vec3 d){float s=max(dot(d,uSun),0.);return uHazeA+uHazeB*(.55*pow(s,3.)+.9*pow(s,18.));}
vec3 applyHaze(vec3 c,vec3 w){vec3 v=w-uCam;float d=length(v);v/=max(d,.001);float hy=max(uCam.y,0.);float k=uHaze*exp(-hy/900.);float od=k*d*(abs(v.y)<.001?1.:(1.-exp(-v.y*d/900.))/(v.y*d/900.));float f=1.-exp(-max(od,0.));return mix(c,hazeCol(normalize(vec3(v.x,max(v.y,.0),v.z))),f);}
`;
// light the sun and sky maps leave out: warm bounce off the street, the lacquer on car paint, and street lamps after dark
const LIT = `{ float up=.5-.5*Nw.y; reflectedLight.indirectDiffuse+=material.diffuseColor*uSunCol*max(uSun.y,.12)*up*aoT*.17*(1.-uNight);
 vec3 Vw=normalize(uCam-vW);
 #if defined(USE_ENVMAP) && defined(STANDARD)
 if(coat>0.){ float fr=.035+.80*pow(1.-max(dot(Nw,Vw),0.),5.); reflectedLight.indirectSpecular+=getIBLRadiance(geometryViewDir,normal,.03)*fr*coat*aoT; vec3 H=normalize(Vw+uSun); reflectedLight.directSpecular+=directLight.color*pow(max(dot(Nw,H),0.),900.)*12.*coat*fr*step(0.,dot(Nw,uSun)); }
 #endif
 if(uNight>.3){ vec3 di=vec3(0.),sp=vec3(0.); float a2=max(roT*roT,.02);a2*=a2; for(int i=0;i<12;i++){ vec3 v=uLP[i].xyz-vW; float d2=dot(v,v); if(uLP[i].w<=0.||d2>900.)continue; vec3 l=v/sqrt(d2); float k=uLP[i].w*smoothstep(.12,.62,l.y)*smoothstep(900.,300.,d2)/(d2+4.); float nl=max(dot(Nw,l),0.); di+=vec3(k*(nl*.92+.08)); vec3 H=normalize(l+Vw); float nh=max(dot(Nw,H),0.),q=nh*nh*(a2-1.)+1.; sp+=vec3(k*nl*min(a2/(3.14*q*q),40.)*.012*(1.+meT*14.+coat*2.)); } reflectedLight.directDiffuse+=di*uLampC*material.diffuseColor*mix(1.,aoT,.6); reflectedLight.directSpecular+=sp*uLampC; }
}
`;
export function patch(m, { vp = '', v = '', fp = '', f = '', em = '', after = '' }, key) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, m.userData.uniforms || {});
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; varying vec3 vNw; uniform vec3 uCam; uniform float uTime;\n${vp}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n${v}`)
      .replace('#include <project_vertex>', `#include <project_vertex>\n{vec4 q=vec4(transformed,1.);vec3 nn=objectNormal;
#ifdef USE_INSTANCING
q=instanceMatrix*q; nn=mat3(instanceMatrix)*nn;
#endif
vW=(modelMatrix*q).xyz; vNw=normalize(mat3(modelMatrix)*nn);}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; varying vec3 vNw;\n${COMMON}\n${fp}`)
      .replace('#include <map_fragment>', `#include <map_fragment>\nvec3 Nw=normalize(vNw); float aoT=1.,roT=roughnessFor(),meT=0.; vec3 emT=vec3(0.); float coat=0.,rfl=0.; vec3 alb=diffuseColor.rgb;\n${f}\ndiffuseColor.rgb=alb;`)
      .replace('#include <color_fragment>', '').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(roT,.03,1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=meT;')
      .replace('#include <normal_fragment_maps>', 'normal=normalize((viewMatrix*vec4(Nw,0.)).xyz);').replace('#include <emissivemap_fragment>', `totalEmissiveRadiance+=emT;\n${em}`)
      .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse*=aoT; reflectedLight.indirectSpecular*=aoT*aoT; reflectedLight.directDiffuse*=mix(1.,aoT,.45);\n' + LIT + after)
      .replace('#include <fog_fragment>', 'gl_FragColor.rgb=applyHaze(gl_FragColor.rgb,vW); if(rfl>0.)gl_FragColor.a=1.+rfl;')
      .replace('void main() {', 'float roughnessFor(){return .85;}\nvoid main() {');
  }; m.customProgramCacheKey = () => key; return m;
}
// one light, two shadow cascades
const chunk = T.ShaderChunk.lights_fragment_begin, i0 = chunk.indexOf('#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )'), i1 = chunk.indexOf('#if ( NUM_RECT_AREA_LIGHTS');
T.ShaderChunk.lights_fragment_begin = chunk.slice(0, i0) + `
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
 DirectionalLight directionalLight=directionalLights[0]; getDirectionalLightInfo(directionalLight,directLight);
 #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 1
 if(receiveShadow){ vec3 c0=vDirectionalShadowCoord[0].xyz/vDirectionalShadowCoord[0].w, c1=vDirectionalShadowCoord[1].xyz/vDirectionalShadowCoord[1].w; vec2 e0=abs(c0.xy-.5), e1=abs(c1.xy-.5); float k0=smoothstep(.49,.42,max(e0.x,e0.y)), k1=smoothstep(.49,.40,max(e1.x,e1.y)); float s=1.;
  if(k0<1.&&k1>0.) s=mix(1.,getShadow(directionalShadowMap[1],directionalLightShadows[1].shadowMapSize,1.,directionalLightShadows[1].shadowBias,directionalLightShadows[1].shadowRadius,vDirectionalShadowCoord[1]),k1);
  if(k0>0.) s=mix(s,getShadow(directionalShadowMap[0],directionalLightShadows[0].shadowMapSize,1.,directionalLightShadows[0].shadowBias,directionalLightShadows[0].shadowRadius,vDirectionalShadowCoord[0]),k0);
  directLight.color*=s; }
 #endif
 RE_Direct(directLight,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight);
#endif
` + chunk.slice(i1);
const TRI = `vec4 gt(float l,vec2 uv){return texture(tGa,vec3(uv,l));} vec2 gn(float l,vec2 uv){return texture(tGn,vec3(uv,l)).xy*2.-1.;}
void flatN(vec2 n,float k){Nw_=normalize(Nw_+vec3(n.x,0.,-n.y)*k);}`;
const PAL = `const vec3 PAL[14]=vec3[14](vec3(.93,.87,.70),vec3(.91,.70,.58),vec3(.66,.83,.72),vec3(.62,.76,.89),vec3(.93,.68,.42),vec3(.95,.93,.89),vec3(.80,.50,.42),vec3(.86,.84,.79),vec3(.64,.70,.72),vec3(.95,.80,.44),vec3(.88,.66,.70),vec3(.96,.95,.92),vec3(.72,.66,.58),vec3(.74,.80,.66)); vec3 paint(int s){ vec3 c=lin(PAL[(s*5+s/14)%14]); float h=h1(float(s)*1.71+.5),l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l)*vec3(1.05,1.,.88),c,h<.20?.80:h<.55?.42:.20); return c*(.84+.26*h1(float(s)+.5)); } float n3_(vec2 p){return texture2D(tNoise,p*3.7).b;}`;
const GP = `vec3 Nw_; float rfl_=0.; ${TRI}
float puddle(vec2 p){return smoothstep(.50,.60,texture2D(tNoise,p*.013).r*.6+texture2D(tNoise,p*.06).g*.4);}
void wetten(inout vec3 a,inout float r,vec2 p,float flatk){float pd=puddle(p)*flatk;float w=uWet;a*=mix(1.,.52,w);r=mix(r,mix(.50,.11,pd),w);Nw_=normalize(mix(Nw_,vec3(0.,1.,0.),w*pd)); rfl_=w*(.18+.82*pd);
 if(uRain>.01&&pd*w>.2){vec2 q=p*3.;vec2 i=floor(q);float t=fract(uTime*1.7+h2(i));vec2 o=fract(q)-.5-(vec2(h2(i+3.),h2(i+7.))-.5)*.5;float d=length(o);float rg=sin((d-t*.45)*60.)*exp(-abs(d-t*.45)*28.)*(1.-t);Nw_=normalize(Nw_+vec3(o.x,0.,o.y)/max(d,.02)*rg*.35*uRain);}}`;
export const mats = {};
export function makeMaterials(leafTex, carTex, rideTex, rideM) { U.tRm.value = rideM;
  const std = o => new T.MeshStandardMaterial({ envMapIntensity: 1, ...o });
  // ------------------------------------------------ buildings
  mats.build = patch(std({ side: T.DoubleSide }), {
    vp: 'attribute vec4 aU; attribute vec4 aS; varying vec4 vU; flat varying ivec4 vS;', v: 'vU=aU; vS=ivec4(aS*255.+.5);',
    fp: `varying vec4 vU; flat varying ivec4 vS; ${GP} ${PAL}
uniform highp sampler2DArray tFh; uniform float uHQ; float pSh=1.; float dep(vec2 p,int L){return texture(tFh,vec3(clamp(p.x,.004,.996),clamp(1.-p.y,.004,.996),float(L))).r*.6;}
int layer(int st,int sd,int c,int r,int sf,int nf,out float forced){int q=(sd+c*5)&7;float h=h2(vec2(float(c)+.5,float(sd)));forced=0.;
 if(st==5)return 14; if(st==8)return 15;
 if(r<=0&&st!=0&&st!=4){ if(sf==1){int k=int(h*7.99);return 16+(k>6?0:k);} if(st==6)return 13; if(st==3)return 23; if(st==2&&(sd&3)==0)return 23; if(q==3)return 24; if(st==1)return q==1?6:2; return q==5?6:7;}
 if(st==0)return h<.42?1:0; if(st==1)return (sd&7)<2?3:(q==6?6:2);
 if(st==2){int B[8]=int[8](4,5,7,6,4,5,7,4);return B[q];} if(st==3){int B[8]=int[8](8,9,6,8,9,8,9,6);return B[q];}
 if(st==4)return (sd&3)==0?11:10; if(st==6)return 12; return 7;}`,
    f: `
 int st=vS.x,sd=vS.y,kd=vS.z; float fsd=float(sd); vec2 P=vW.xz; vec3 G0=vNw; if(!gl_FrontFacing)Nw=-Nw; Nw_=Nw; float dist=length(vW-uCam);
 if(kd==0||kd==7||kd==11){
  vec2 uv=vU.xy; vec2 dx=dFdx(uv),dy=dFdy(uv); int c=int(floor(uv.x)),r=int(floor(uv.y)); int nf=int(vU.z+.5); int sf=vS.w&1; bool blank=(vS.w&2)!=0; float fc; vec2 f=fract(uv);
  int L=layer(st,sd,c,r,sf,nf,fc); if(kd==7)L=st==2?5:8; if(blank||kd==11||(!gl_FrontFacing))L=15; if(st==5||L==15){f=fract(vec2(uv.x,vU.y*(st==5?vU.w/3.:1.)));dx*=1.;}
  vec3 TT=vec3(Nw.z,0.,-Nw.x), vd=normalize(vW-uCam); float vz=max(-dot(vd,Nw),.12); vec2 vt=vec2(dot(vd,TT),vd.y), f0=f; float pt_=0.,rev=0.; const vec2 TS=vec2(1./3.2,1./3.05);
  if(dist<55.*uHQ&&kd!=11&&gl_FrontFacing&&L!=15&&L!=14&&st!=0){ float fk=smoothstep(55.,30.,dist); vec2 sl=vt/vz*TS; float t=0.; float sp=(L==3||L==8||L==5||L==13||(L>=16&&L<=21)||L==23)?.040:.017; for(int i=0;i<16;i++){ if(dep(f0+sl*t,L)*fk<=t)break; t+=sp; } if(t>0.){ float a=t-sp,b=t; for(int i=0;i<4;i++){ float m=.5*(a+b); if(dep(f0+sl*m,L)*fk<=m)b=m; else a=m; } t=b; } pt_=t; f=clamp(f0+sl*t,.003,.997); if(dep(f0+sl*max(t-.03,0.),L)*fk>t+.035||dep(f0+sl*max(t-.07,0.),L)*fk>t+.06){ rev=1.; f=clamp(f+normalize(sl+1e-5)*vec2(.045),.003,.997); }
   float sn=dot(uSun,Nw); if(sn>.05&&t>.03){ vec2 s2=vec2(dot(uSun,TT),uSun.y)/sn*TS; for(int i=1;i<7;i++){ float q=t*float(i)/7.; if(dep(f+s2*q,L)*fk<t-q-.035)pSh-=.28; } pSh=max(pSh,0.); } }
  vec4 a=textureGrad(tFa,vec3(f.x,1.-f.y,float(L)),dx,dy); vec4 n=textureGrad(tFn,vec3(f.x,1.-f.y,float(L)),dx,dy);
  vec3 col=lin(a.rgb); if(L==3)col=col*1.7+.02; float pt=a.a; if(L==5&&pt<.1&&max(col.r,max(col.g,col.b))-min(col.r,min(col.g,col.b))>.08){ float z=h2(vec2(float(c)+floor(f.x*7.)*.37,float(r)+fsd)); col=(z<.3?col.gbr:z<.55?col.brg:z<.8?col:vec3(dot(col,vec3(.33))))*.62; if(z>.7&&f.y>.33)col=vec3(.05,.045,.04); } vec3 tint=paint(sd); col/=vec3(1.0,.955,.875); if(st==3&&(c&3)==1)tint=lin(PAL[(sd*3+5)%14]); if(st==4)tint=mix(vec3(1.),paint(sd),.35); if(st==0)tint=lin(vec3(.95,.8,.7)+vec3(h1(fsd),h1(fsd+3.),h1(fsd+7.))*.7-.35); if(st==5)tint=mix(vec3(.9),lin(PAL[sd%14]),.6);
  col*=mix(vec3(1.),tint*1.12,pt); vec2 nm=n.xy*2.-1.; Nw_=normalize(Nw+(TT*nm.x+vec3(0.,1.,0.)*nm.y)*1.15*smoothstep(420.,60.,dist)); aoT=n.z*(1.-.35*rev); roT=n.w; if(rev>.5){ Nw_=Nw; roT=max(roT,.8); if(n.w<.09)col=vec3(.12); }
  float hz=dot(P,TT.xz); bool isGl=roT<.09; float yb=vU.y/max(vU.z,1.)*vU.w;
  float s1=texture2D(tNoise,vec2(hz*.11,yb*.008+fsd*.13)).r, s2=texture2D(tNoise,vec2(hz*.023+fsd*.31,yb*.02)).g; float age=(st==4?.12:st==3?.45:st==6?.7:1.)*(.22+.88*h1(fsd*1.37+2.));
  float streak=smoothstep(.52,.80,s1)*(.45+.55*smoothstep(vU.w-7.,vU.w,yb)); float blot=smoothstep(.50,.78,s2); float under=pow(1.-f.y,6.)*.0+pow(f.y,10.)*.35;
  if(!isGl&&pt>.25){ vec2 wu=vec2(hz,yb)*.19+fsd*.37; int wk=sd%7; float wl=wk<2?11.:wk==2?16.:wk<5?18.:wk==5?19.:16.; vec3 wm=wk<2?vec3(.225,.21,.17):wk==2||wk==6?vec3(.50,.47,.42):wk<5?vec3(.44,.42,.38):vec3(.23,.205,.17); vec3 mo=lin(gt(wl,wu*.8).rgb)/wm; mo=mix(vec3(dot(mo,vec3(.33))),mo,.55); vec4 pg=gt(12.,wu*2.); vec3 fine=lin(pg.rgb)/vec3(.41,.37,.355); float wx=age*(.30+.70*smoothstep(.40,.72,s2))*(.55+.45*smoothstep(vU.w-9.,vU.w,yb)); col*=mix(vec3(1.),min(mo,vec3(1.35)),wx*.85)*mix(vec3(1.),fine,.8); vec2 wn=(gn(11.,wu*.8)*wx+gn(12.,wu*2.)*.6)*smoothstep(60.,10.,dist);
   vec4 bk=gt(17.,wu*1.05); float ex=(st<=1?.62:.72)-.16*smoothstep(3.,.3,yb); ex=smoothstep(ex,ex+.05,s2*.75+.25*s1+.10*(bk.r-bk.b))*(st<=2?1.:0.); col=mix(col,lin(bk.rgb)*.95,ex*.9); wn=mix(wn,gn(17.,wu*1.05)*1.8,ex);
   float al=texture2D(tNoise,vec2(hz*.33+fsd,yb*.022)).b*.6+texture2D(tNoise,vec2(hz*1.3,yb*.05+fsd)).r*.4; float hang=max(smoothstep(vU.w-5.,vU.w,yb),max(pow(1.-abs(f.y-.5)*2.,3.)*.0,smoothstep(.45,.0,f.y)*.55)); al=smoothstep(.54,.78,al+hang*.16)*age*(st<=2?1.:.5); col*=mix(vec3(1.),vec3(.33,.325,.30),al*.55);
   Nw_=normalize(Nw_+(TT*wn.x+vec3(0.,1.,0.)*wn.y)*.62); }
  if(!isGl){col*=1.-age*(.42*streak+.22*blot+.18*under); col=mix(col,vec3(dot(col,vec3(.33)))*vec3(.82,.80,.72),age*.35*(streak+blot)*.6); float base=smoothstep(1.4,0.,yb+s2*.8); col*=1.-.42*base; col=mix(col,vec3(.17,.12,.08),base*.18);}
  else{ float w=h2(vec2(float(c)*1.7+fsd,float(r)*3.1)); if(st!=4){ if(w<.30)col=mix(col,lin(PAL[int(w*46.)%14])*.32,step(f.y*1.,.78)); else if(w>.86)col=vec3(.05,.045,.04); else col=vec3(.012,.018,.022); } else col=mix(vec3(.012,.022,.028),vec3(.03,.05,.055),w); roT=.06; aoT=max(aoT,.75);
   float lit=step(st==4?.55:.58,h2(vec2(float(c)*5.3+fsd,float(r)*1.9+2.))); vec3 wc=mix(vec3(1.,.62,.28),vec3(.80,.90,1.),step(.62,w)); vec3 ic=vec3(1.);
   if(st!=4&&dist<70.*uHQ&&(L<15||L==22)){ // a furnished room behind the glass
    vec3 o=vec3(f.x*3.2,f.y*3.05,0.),dr=vec3(vt,vz); vec3 tq=(vec3(dr.x>0.?3.2:0.,dr.y>0.?2.9:0.,3.4)-o)/(dr+vec3(1e-4)); float th=min(tq.x,min(tq.y,tq.z)); vec3 h=o+dr*th; vec3 wl_=mix(vec3(.62,.58,.48),lin(PAL[int(w*97.)%14]),.6); ic=th==tq.y?(dr.y>0.?vec3(.7):vec3(.30,.22,.16)):wl_; if(th==tq.z){ ic*=1.-.6*step(abs(h.x-1.+w),.55)*step(h.y,2.); ic=mix(ic,vec3(.35,.2,.1),step(abs(h.x-2.4+w*.5),.3)*step(abs(h.y-1.7),.22)); ic*=1.-.55*step(h.y,.75)*step(abs(h.x-1.6),1.1); } ic*=mix(1.,.35,h.z/3.4);
    float cu=h2(vec2(w*91.,3.)); float gap=abs(f.x-.5)-.10-.16*cu; if(cu>.35){ float k=step(0.,gap+.012*sin(f.y*9.)); float fo=.62+.38*sin(f.x*95.+sin(f.y*6.)*1.3); ic=mix(ic,lin(PAL[int(cu*83.)%14])*vec3(.95,.9,.85)*fo*1.35,k); }
    col=ic*(.055+.05*w)*(1.+2.*(1.-uNight)*exp(-(o.y>0.?1.:0.)*2.)); coat=.55; roT=.05; ic*=1.5; }
   emT+=wc*ic*lit*uNight*(.35+.8*w)*.9; }
  if(L>=16&&L<=22&&r<=0){ float fy=f.y; if(fy>.755){ int id=int(h2(vec2(float(c)*3.7+1.,fsd*2.3))*63.99); vec2 su=(vec2(float(id&3),float(id>>2))+vec2(.012+f.x*.976,(1.-(fy-.755)/.245)*.96+.02))*vec2(.25,.0625); vec3 sg=textureGrad(tSign,su,dx*vec2(.25,.06),dy*vec2(.25,.06)*4.).rgb; sg*=.80+.2*s2; col=sg*.85; roT=.42; Nw_=Nw; aoT=1.; emT+=sg*uNight*1.5; } else { float g_=dot(col,vec3(.3,.59,.11)); float nz=texture2D(tNoise,vec2(hz,yb)*.9).r; col=mix(vec3(g_),col,.42)*(.42+.75*nz)*mix(vec3(1.),vec3(1.05,.95,.82),.6); aoT*=.8; } if(L>=16&&L<=22&&r<=0&&f.y<=.755) emT+=col*uNight*3.2*(L>=18?1.:0.)*vec3(1.,.88,.7)+(L>=18?col*.16:vec3(0.)); }
  if(!isGl)roT=mix(roT,.5,uWet*.7); if(!isGl)col*=1.-.30*uWet; alb=col;
 } else if(kd==1){ vec4 g=gt(4.,P*.22); float s=texture2D(tNoise,P*.03+fsd).r; alb=lin(g.rgb)*mix(vec3(.62,.60,.56),vec3(1.),h1(fsd))*(.45+.8*s); if((sd%9)==1)alb*=vec3(.75,.42,.33); Nw_=normalize(Nw+vec3(gn(4.,P*.22)*.5,0.).xzy); roT=.92; wetten(alb,roT,P,.8);
 } else if(kd==3){ vec2 q=vS.w==1&&vU.z>0.?P:vU.xy; float a=h1(fsd)*3.1; vec2 rq=mat2(cos(a),-sin(a),sin(a),cos(a))*P; vec4 g=gt(7.,rq*.42); float h=h1(fsd*1.7),ru=smoothstep(.45,.75,texture2D(tNoise,P*.05+fsd).g); vec3 t=h<.16?vec3(.05,.17,.42):h<.24?vec3(.10,.26,.24):h<.55?vec3(.42,.43,.44):h<.75?vec3(.30,.20,.15):vec3(.33,.34,.33); alb=t*(.6+.8*g.r); alb=mix(alb,vec3(.20,.10,.055),ru*(h<.24?.1:.75)); vec2 nn=gn(7.,rq*.42)*smoothstep(130.,20.,dist); Nw_=normalize(Nw+vec3(cos(a)*nn.x,0.,-sin(a)*nn.x)*.9); roT=mix(.55,.9,ru); wetten(alb,roT,P,.0);
 } else if(kd==4){ alb=vec3(.018); roT=.42; Nw_=normalize(Nw+vec3(0.,sin(vW.y*28.)*.22,0.)); if((sd&7)==1)alb=vec3(.5,.5,.48);
 } else if(kd==5){ int k=sd%5; vec3 t=k==0?vec3(.05,.16,.40):k==1?vec3(.42,.06,.04):k==2?vec3(.09,.30,.14):k==3?vec3(.60,.42,.10):vec3(.35,.34,.30); alb=t*(k==2||k==1?mix(1.,step(.5,fract(vU.x*1.6))+.35,.7):1.)*(.75+.5*texture2D(tNoise,P*.2).r); roT=.8; emT+=alb*max(dot(-Nw,uSun),0.)*.25*uSunCol; roT=mix(roT,.3,uWet);
 } else if(kd==6){ alb=vec3(.24,.21,.19); roT=.35; meT=.75; if(vNw.y<.5){alb=vec3(.16,.08,.05);roT=.8;meT=.2;}
 } else if(kd==8||kd==12){ if(Nw.y>.7){ float pl=kd==8?((sd%5)<3?1.:13.):4.; vec4 g=gt(pl,P*.55); alb=lin(g.rgb)*1.05; alb=mix(vec3(dot(alb,vec3(.3,.59,.11))),alb,.62)*1.4; { vec2 bp=floor(P/2.6); float bh=h2(bp+fsd); vec2 bf=abs(fract(P/2.6)-.5); float bk=step(bh,.10)*smoothstep(.47,.45,max(bf.x,bf.y)+.02*texture2D(tNoise,P*.4).r); vec4 cg=gt(4.,P*.33); alb=mix(alb,lin(cg.rgb)*.8,bk); float gr=smoothstep(.22,.52,gt(15.,P*.21).g); alb*=mix(.62,1.05,gr); alb*=mix(1.,.55,smoothstep(.10,.0,1.-vU.w)*.8); float sp_=smoothstep(.80,.9,texture2D(tNoise,P*.9).g+.12*n3_(P)); alb=mix(alb,vec3(.06,.055,.05),sp_*.55); } float s=texture2D(tNoise,P*.04).r; alb=mix(alb,vec3(.23,.18,.13),smoothstep(.45,.85,s)*.55)*(.65+.5*texture2D(tNoise,P*.15).b); float e=min(vU.w,1.-vU.w); if(kd==8&&vU.w<.09)alb=vec3(.36,.35,.32); if(kd==12)alb=vec3(.30,.29,.27); Nw_=normalize(Nw+vec3(gn(pl,P*.55)*.8*smoothstep(50.,8.,dist),0.).xzy); roT=.88; wetten(alb,roT,P,.7);} else { float k=step(.5,fract(vU.x/1.3)); float w=smoothstep(.35,.75,texture2D(tNoise,vec2(vU.x*.2,vU.y)).r); bool pa=kd==12||(sd%3)!=0; vec3 y=(sd&1)==0?vec3(.72,.46,.03):vec3(.68,.67,.62); alb=pa?mix(mix(vec3(.028),y,k),vec3(.25,.23,.20),w*.55):vec3(.30,.29,.27); roT=.75; } alb*=1.-.3*uWet;
 } else if(kd==10||kd==13||kd==9){ vec2 q=abs(Nw.y)>.5?P*.25:vec2(P.x+P.y,vW.y)*.25; float l=kd==13?2.:kd==10?4.:9.; vec4 g=gt(l,q); alb=lin(g.rgb)*(kd==13?.55:.85); roT=.9; float t=smoothstep(1.6,.1,vW.y+texture2D(tNoise,P*.1).r*.8); alb=mix(alb,vec3(.028,.030,.018),t*.85); roT=mix(roT,.35,t);
 } else { vec2 q=abs(Nw.y)>.5?P*.25:vec2(abs(Nw.x)>.5?P.y:P.x,vW.y)*.25; alb=lin(gt(4.,q).rgb)*.86; float s=texture2D(tNoise,vec2((P.x+P.y)*.09,vW.y*.012)).r; alb*=1.-.45*smoothstep(.5,.8,s); Nw_=normalize(Nw+vec3(gn(4.,q)*.3,0.)); roT=.9; alb*=1.-.3*uWet; }
 Nw=Nw_; if(Nw.y>.7)rfl=rfl_;`, after: 'reflectedLight.directDiffuse*=pSh; reflectedLight.directSpecular*=pSh;' }, 'build');
  // relief on walls: 0 cement or painted trim, 1 AC front, 2 sheet metal, 3 window cage, 4 washing, 5 drain pipe
  mats.trim = patch(std({ side: T.DoubleSide }), {
    vp: 'attribute vec4 aU; attribute vec4 aS; varying vec4 vU; flat varying ivec4 vS;', v: 'vU=aU; vS=ivec4(aS*255.+.5);', fp: `varying vec4 vU; flat varying ivec4 vS; uniform vec4 uFr[9]; ${GP} ${PAL}`,
    f: `for(int i=0;i<9;i++)if(uFr[i].z>0.&&vW.y<uFr[i].w+3.35&&distance(vW.xz,uFr[i].xy)<uFr[i].z)discard; // shopfronts replace what was on the wall
 int sd=vS.y,k=vS.z; float fsd=float(sd),dist=length(vW-uCam); Nw_=Nw; vec2 q=abs(Nw.y)>.5?vW.xz:vec2(vW.x+vW.z,vW.y); float n=texture2D(tNoise,q*.21+fsd*.1).r,n2=texture2D(tNoise,q*.9).g;
 if(k==0){ vec3 t=(sd%3)==0?paint(sd):(sd%3)==1?vec3(.62,.60,.55):paint(sd+5)*.8; vec4 g=gt(4.,q*.45); alb=t*.62*(lin(g.rgb)/vec3(.30))*(.75+.4*n); float st_=smoothstep(.35,.7,n*.6+n2*.4); alb*=Nw.y>.5?.55:mix(1.,.42,st_*.75); if(Nw.y<-.5)alb*=.8; vec2 b=gn(4.,q*.45); Nw_=normalize(Nw+vec3(b.x,b.y,-b.x)*.35); roT=.9; alb*=1.-.25*uWet; }
 else if(k==1){ vec2 u=vU.xy/vU.zw; alb=vec3(.60,.59,.55); vec2 c=(u-vec2(.40,.5))*vU.zw; float r=length(c); if(r<.235){ float fan=step(.0,sin(atan(c.y,c.x)*3.+r*9.)); alb=mix(vec3(.02),vec3(.07),fan); float ring=smoothstep(.35,.6,abs(fract(r*34.)-.5)*2.)*smoothstep(.12,.05,fwidth(r*34.)*.12); alb=mix(alb,vec3(.40),ring*.8); } else if(u.x>.76&&abs(u.y-.5)<.38)alb*=.55+.45*step(.35,fract(u.y*13.)); vec2 e=min(u,1.-u)*vU.zw; alb*=smoothstep(0.,.02,min(e.x,e.y))*.5+.5; alb=mix(alb,vec3(.20,.12,.06),smoothstep(.55,.8,n2+.3*(1.-u.y))*.6)*(.7+.4*n); roT=.5; }
 else if(k==2){ alb=vec3(.42,.41,.38)*(.65+.6*n); alb=mix(alb,vec3(.17,.09,.045),smoothstep(.45,.7,n2)*.7); roT=.6; }
 else if(k==3){ vec2 g=vec2(vU.x/.115,vU.y/.34), w=fwidth(vU.xy); float bx=abs(fract(g.x)-.5)*.115, by=abs(fract(g.y)-.5)*.34; float hw=max(.008,.0), px=max(w.x,w.y); vec2 e=min(vU.xy,vU.zw-vU.xy); float edge=min(e.x,e.y); float cov=max(max(smoothstep(hw+px*.6,hw-px*.1,bx),smoothstep(hw+px*.6,hw-px*.1,by)),smoothstep(.022+px*.5,.018,edge)); float far=smoothstep(.02,.07,px); cov=mix(cov,.22,far); if(cov<h2(floor(gl_FragCoord.xy))*.8+.1)discard; vec3 t=(sd&3)==0?vec3(.50,.50,.47):(sd&3)==1?vec3(.045,.05,.05):(sd&3)==2?vec3(.10,.17,.15):vec3(.30,.29,.27); alb=mix(t,vec3(.19,.085,.035),smoothstep(.42,.7,n2)*.75); roT=.55; meT=.2; }
 else if(k==4){ float z=float(vS.w)/255.; vec3 t=z<.18?vec3(.62,.60,.55):z<.34?vec3(.05,.09,.22):z<.48?vec3(.36,.04,.05):z<.62?vec3(.50,.29,.05):z<.78?vec3(.07,.20,.16):vec3(.36,.16,.22); alb=t*(.7+.3*sin(vU.x*21.+n*8.)); roT=.95; Nw_=normalize(Nw+vec3(cos(vU.x*21.))*.18); }
 else { alb=(sd&1)==0?vec3(.34,.33,.31):paint(sd)*.7; alb*=.6+.6*n; alb*=1.-.55*smoothstep(.05,.0,abs(fract(vW.y/3.)-.5)); alb=mix(alb,vec3(.12,.07,.04),smoothstep(.5,.75,n2)*.6); roT=.6; }
 Nw=Nw_;` }, 'trim');
  // ------------------------------------------------ roads
  mats.road = patch(std({ side: T.DoubleSide }), {
    vp: 'attribute vec4 aU; attribute vec4 aS; varying vec4 vU; flat varying ivec4 vS;', v: 'vU=aU; vS=ivec4(aS*255.+.5); transformed.y+=min(length(position.xz-uCam.xz)*.0006,2.5);',
    fp: `varying vec4 vU; flat varying ivec4 vS; ${GP} float ln_(float x,float w,float aa){return smoothstep(w+aa,w-aa*.2,abs(x));}`,
    f: ` Nw=vec3(0.,1.,0.); Nw_=Nw; vec2 P=vW.xz; float dist=length(vW-uCam); int cl=vS.x; float sd=float(vS.y),W=float(vS.z)/20.,ac=vU.x,al=vU.y; bool one=(vS.w&1)==1;
 float n1=texture2D(tNoise,P*.009).r,n2=texture2D(tNoise,P*.045).g,n3=texture2D(tNoise,P*.31).b; float nk=smoothstep(70.,8.,dist);
 if(cl>=20){ vec4 g=gt(5.,P*.55); alb=lin(g.rgb)*vec3(.95,.82,.72)*(.7+.5*n2); Nw_=normalize(Nw+vec3(gn(5.,P*.55)*1.2*nk,0.).xzy); roT=.95; float s=abs(fract(al/.62)-.5); if(abs(ac)<1.32&&s<.10+.02){alb=vec3(.27,.26,.245)*(.7+.5*n3);Nw_=Nw;} if(cl==21){alb=vec3(.26,.255,.24)*(.8+.4*n2);Nw_=Nw;} float e=smoothstep(W*.72,W,abs(ac)); alb=mix(alb,vec3(.19,.15,.11)*(.7+.6*n2),cl==20?e:0.); alb*=mix(1.,.6,uWet); }
 else { vec4 g=gt(0.,P*.36); vec4 g2=gt(10.,P*.23+.3); vec4 g3=gt(0.,P.yx*.061); float ck=smoothstep(.40,.60,n2*.6+n1*.5); alb=mix(lin(g.rgb),lin(g2.rgb)*1.05,ck)*.72+lin(g3.rgb)*.28; float tone=.78+.5*n1; alb*=tone; roT=g.a; vec2 nn=mix(gn(0.,P*.36),gn(10.,P*.23+.3),ck)*.75;
  bool ccr=cl>=5&&cl<=8&&(int(sd)%3)==0; if(ccr){ vec4 c=gt(4.,P*.17); alb=lin(c.rgb)*.62*(.75+.4*n2); float j=abs(fract(al/4.5)-.5); alb*=1.-.45*smoothstep(.494,.499,j+.0); nn=gn(4.,P*.17)*.4; }
  if(cl==7&&!ccr){ alb=mix(alb,lin(gt(2.,P*.2).rgb)*.7,smoothstep(.40,.62,n2)*.6);} if(cl==8){alb=lin(gt(1.,P*.4).rgb)*.85;nn=gn(1.,P*.4);} if(cl==9){alb=lin(gt(2.,P*.2).rgb)*.8;nn=gn(2.,P*.2);}
  float body=ac>50.?0.:1.;
  vec3 ma=lin(gt(14.,P*.052).rgb)/.162; alb*=mix(vec3(1.),ma,.7);
  float gut=0.,ds=min(vU.z,vU.w); // scanned broken surface, tar-sealed cracks, potholes, oil
  vec4 dg=gt(15.,P*.17); if(cl<=8&&!ccr){ float dz=smoothstep(cl<=2?.62:.53,cl<=2?.76:.68,n1*.45+n2*.35+.2*n3); alb=mix(alb,lin(dg.rgb)*1.25,dz*.85); nn=mix(nn,gn(15.,P*.17)*1.3,dz); roT=mix(roT,dg.a,dz*.7);
   vec2 wp=P*.041+(vec2(n2,n3)-.5)*.022; float tr=abs(texture2D(tNoise,wp).b-.5); float sl=smoothstep(.011,.007,tr)*smoothstep(.46,.56,n1); if(body>.5){ alb=mix(alb,vec3(.018,.018,.020)*(1.+n3),sl*.85); roT=mix(roT,.42,sl); nn*=1.-sl*.8; }
   if(body>.5){ vec2 oc=vec2(al/1.9+sd,ac/1.7); vec2 oi=floor(oc); float oh=h2(oi+7.); if(oh<.16){ float od=length((fract(oc)-.5+.3*(vec2(h2(oi),h2(oi+2.))-.5))*vec2(1.,.8))+.10*(n3-.5); float os=smoothstep(.30,.06,od); alb*=1.-.55*os; roT=mix(roT,.45,os*.6); }
    vec2 hc=vec2(al/8.3+sd*1.3,(ac+W)/2.6); vec2 hi_=floor(hc); float hh=h2(hi_+3.); if(cl>=3&&hh<.11){ vec2 hq=(fract(hc)-.5+(vec2(h2(hi_+1.),h2(hi_+5.))-.5)*.4)*vec2(8.3,2.6); float ho=length(hq*vec2(.8,1.))+(n3-.5)*.34+(n2-.5)*.2; float R0=.26+.32*h2(hi_+9.); float in_=smoothstep(R0,R0-.07,ho), rim=smoothstep(.13,.0,abs(ho-R0)); vec4 gv=gt(5.,P*.8); alb=mix(alb,lin(gv.rgb)*.55*vec3(1.,.9,.78),in_); alb*=1.-.45*rim; nn=mix(nn,gn(5.,P*.8)*1.3+normalize(hq+.001)*vec2(1.,1.)*rim*.9,in_*.9); roT=mix(roT,.95,in_); if(uWet>.3&&in_>.5){alb=vec3(.05,.042,.032);roT=.08;nn*=0.;} } } }
  // repair patches, trench cuts, cracks
  vec2 pc=floor(vec2(al/7.3+sd,ac/2.9+sd*.3)); float ph=h2(pc); vec2 pf=fract(vec2(al/7.3+sd,ac/2.9+sd*.3)); if(cl<=7&&body>.5&&ph<.13){ vec2 b=smoothstep(vec2(.08),vec2(.10),pf)*smoothstep(vec2(.92),vec2(.90),pf); float k=b.x*b.y; alb=mix(alb,alb*(ph<.07?.58:1.35),k); alb*=1.-.35*k*(1.-smoothstep(.0,.05,min(min(pf.x-.08,.92-pf.x)*7.3,min(pf.y-.08,.92-pf.y)*2.9))); }
  float W2=W; float e=smoothstep(W2-1.3,W2-.05,abs(ac))*body; float dust=e*(.35+.65*n2)+smoothstep(.62,.80,n2)*.25; alb=mix(alb,vec3(.235,.19,.14)*(.7+.5*n3),clamp(dust,0.,1.)*(cl<=1?.4:cl<=4?.62:.75)); 
  if(cl<=4&&body>.5){ float lw=one?3.2:W; float lp=abs(fract((ac+W)/lw)-.5)*lw; alb*=1.-.13*smoothstep(1.3,.6,abs(lp-.78)); alb*=1.-.12*smoothstep(.55,.0,lp); }
  if(cl>=1&&cl<=6&&body>.5&&W>2.4&&ds>1.5&&(vS.w&2)==0){ gut=smoothstep(W-.44,W-.42,abs(ac)); vec4 cg=gt(4.,P*.37); vec3 gc=lin(cg.rgb)*.72*(.55+.7*n2); gc=mix(gc,vec3(.10,.08,.06),smoothstep(W-.12,W,abs(ac))*.75); gc*=1.-.6*smoothstep(.492,.498,abs(fract(al/1.5)-.5)); float gx=mod(al+sd*2.,19.)-9.; if(abs(gx)<.34){ gc=vec3(.05,.045,.04)*(.35+1.3*step(.45,fract(gx*11.))); } alb=mix(alb,gc,gut); alb*=1.-.5*smoothstep(.03,.0,abs(abs(ac)-W+.43)); nn*=1.-gut*.6;
   vec2 lc=mat2(.83,.56,-.56,.83)*P*6.5; vec2 li=floor(lc); float lh=h2(li); if(lh<.075*smoothstep(W-1.0,W-.05,abs(ac))*smoothstep(.40,.65,n2)&&dist<45.){ vec2 lf=fract(lc)-.5+(vec2(h2(li+4.),h2(li+8.))-.5)*.5; float an=lh*400.; lf=mat2(cos(an),-sin(an),sin(an),cos(an))*lf; if(length(lf*vec2(1.,2.4))<.17)alb=lh<.035?vec3(.10,.065,.028):lh<.065?vec3(.06,.065,.025):vec3(.34,.33,.30); } }
  // markings
  float wear=smoothstep(.62,.30,n3*.55+n2*.45); float aa=.02+dist*.0011; float m=0.; vec3 mc=vec3(.66,.655,.62);
  if(cl<=4&&body>.5&&W>2.6){ float ok=step(1.6,ds); 
   if(cl<=2){float s=step(.0,ac); m=max(m,ln_(abs(ac)-(W-.62),.065,aa)*ok); }
   if(one){ float L=floor(2.*W/3.1); if(L>1.5){ float lw=2.*W/L; float x=(ac+W)/lw; float d=abs(x-floor(x+.5))*lw; float inn=step(.5,floor(x+.5))*step(floor(x+.5),L-.5); m=max(m,ln_(d,.055,aa)*inn*step(fract(al/9.),.36)*step(6.5,ds)); } }
   else { if(cl<=2){ float d=abs(abs(ac)-.13); float q=ln_(d,.05,aa)*ok; m=max(m,q); mc=mix(mc,vec3(.62,.40,.05),step(abs(ac),.5)); } else m=max(m,ln_(ac,.06,aa)*step(fract(al/6.),.45)*step(5.,ds)); if(W>5.2)m=max(m,ln_(abs(ac)-W*.5,.055,aa)*step(fract(al/9.),.36)*step(6.5,ds)); }
   if(cl>=1&&ds>1.9&&ds<4.9&&ds<90.){ float z=step(.5,fract((ac+.25)/1.0)); m=max(m,z*step(abs(ac),W-.35)); mc=vec3(.66,.655,.62);} if(cl>=1&&ds>5.7&&ds<6.05&&(one?vU.w<90.&&vU.w<vU.z:true)){m=max(m,step(abs(ac),W-.35)*.9); mc=vec3(.66,.655,.62);} }
  float md=(vU.z+vU.w)>190.?0.:0.; if((vS.w&4)!=0&&body>.5){ float x=abs(fract(al/62.)-.5)*62.; if(x<.62){ m=step(.5,fract(ac/.9))*.9; mc=vec3(.62,.44,.05); alb*=.7; Nw_=normalize(Nw_+vec3(0.)); } }
  { float ch=smoothstep(.30,.52,dg.g+.25*(n3-.5)+.12*(g.g-.4)); m*=(.52+.46*wear)*mix(.38,1.,ch)*(1.-gut); } alb=mix(alb,mc*.82,m); roT=mix(roT,.62,m);
  // manholes
  if(cl<=6&&body>.5){ vec2 mh=vec2(mod(al+sd*3.,37.)-18.,ac+W*.35); float d=length(mh); if(d<.36){ alb=vec3(.07,.062,.055)*(.7+.6*step(.5,fract(mh.x*9.))*step(.5,fract(mh.y*9.))); roT=.55; } else if(d<.52)alb*=.75; }
  Nw_=normalize(Nw_+vec3(nn*.75*nk*(1.-m*.6),0.).xzy); wetten(alb,roT,P,(vS.w&2)!=0?.25:.95-.4*step(5.,float(cl))*0.); }
 Nw=Nw_; if(Nw.y>.7)rfl=rfl_;` }, 'road');
  // ------------------------------------------------ ground (cloned per cell for its splat map)
  mats.ground = std({});
  // ------------------------------------------------ far terrain
  mats.far = patch(std({}), { vp: 'varying vec2 vA; uniform vec4 uAer;', v: 'vA=(position.xz-uAer.xy)*uAer.zw;', fp: 'varying vec2 vA; uniform sampler2D tAer,tMask,tLoaded; uniform vec4 uGrid;',
    f: `vec2 c=(vW.xz-uGrid.xy)/uGrid.zw; if(texture2D(tLoaded,c).r>.5||texture2D(tMask,vA).r<.5)discard; alb=texture2D(tAer,vA).rgb; alb=mix(vec3(dot(alb,vec3(.33))),alb,1.35)*.92; float n=texture2D(tNoise,vW.xz*.02).r; alb*=.82+.36*n; roT=.95; emT=uNight*vec3(1.,.58,.25)*smoothstep(.13,.24,dot(alb,vec3(.4)))*step(.62,texture2D(tNoise,vW.xz*.021).b)*.35;` }, 'far');
  mats.tower = patch(std({}), { vp: 'attribute vec4 aT; varying vec4 vT; varying vec3 vL; uniform sampler2D tLoaded; uniform vec4 uGrid;', v: `vT=aT; vL=vec3(position.x*aT.y,position.y*aT.z,position.z*aT.w); {vec3 ip=instanceMatrix[3].xyz; if(texture2D(tLoaded,(ip.xz-uGrid.xy)/uGrid.zw).r>.5)transformed*=0.;}`, fp: 'varying vec4 vT; varying vec3 vL;',
    f: `float s=fract(vT.x*.01);float st=floor(vT.x*.01); vec3 t=mix(vec3(.62,.58,.52),vec3(.76,.74,.70),h1(s*91.)); if(st==4.)t=vec3(.10,.14,.17); if(st==6.)t=vec3(.40,.31,.22); alb=t*.8; if(abs(Nw.y)<.5){ float u=abs(Nw.x)>.0?vL.x+vL.z:0.; vec2 w=vec2(u/3.2,vL.y/3.1); vec2 fw=fwidth(w); float k=smoothstep(.5,.2,max(fw.x,fw.y)); vec2 f=abs(fract(w)-.5); float win=step(f.x,.32)*step(f.y,.30); alb=mix(alb,vec3(.05,.06,.07),mix(.38,win,k)*.9); vec2 id=floor(w); emT=uNight*vec3(1.,.72,.42)*mix(.12,win*step(.55,h2(id+s*50.)),k)*.8; alb*=.8+.4*texture2D(tNoise,vec2(u*.02,vL.y*.006)).r; roT=st==4.?.12:.8; } else alb=vec3(.36,.35,.33);` }, 'tower');
  // ------------------------------------------------ water
  mats.water = patch(std({}), { vp: 'uniform vec4 uAer; varying vec2 vA;', v: 'vA=((modelMatrix*vec4(position,1.)).xz-uAer.xy)*uAer.zw;', fp: `varying vec2 vA; uniform sampler2D tMask; vec2 wv(vec2 p,float t){return (texture2D(tNoise,p+t*vec2(.011,.007)).rg+texture2D(tNoise,p*1.7-t*vec2(.009,-.012)).gb-1.);}`,
    f: `vec2 P=vW.xz; float d=length(vW-uCam); vec2 n=wv(P*.045,uTime)*1.1*smoothstep(500.,30.,d)+wv(P*.012,uTime*.6)*.85*smoothstep(4000.,150.,d)+wv(P*.0016,uTime*.25)*.38; Nw=normalize(vec3(n.x*.30,1.,n.y*.30)); float sh=(vA.x<0.||vA.y<0.||vA.x>1.||vA.y>1.)?0.:texture2D(tMask,vA).r; if(sh>.80&&vW.y<1.)discard; float shore=smoothstep(.12,.5,sh); vec3 deep=vec3(.030,.052,.052),mud=vec3(.115,.105,.072); alb=mix(deep,mud,.25+.75*shore)*(.85+.4*texture2D(tNoise,P*.0011).r); roT=mix(.10,.22,smoothstep(100.,3000.,d)); rfl=.9; float f=smoothstep(.44,.50,sh)*smoothstep(.50,.72,texture2D(tNoise,P*.11+uTime*.03).r+.18*sin(uTime*.8+sh*90.)); alb=mix(alb,vec3(.62),f*.55); roT=mix(roT,.8,f);` }, 'water');
  // ------------------------------------------------ models (vehicles, people, props)
  const MODEL = { vp: 'attribute vec4 aC; attribute float aO; varying vec4 vC; varying float vO;\n#ifdef USE_INSTANCING\nattribute vec4 aI; varying vec4 vI;\n#endif\n',
    v: `vC=aC; vO=aO;
#ifdef USE_INSTANCING
 vI=aI; if(aI.w>.0){ float ph=aI.x*6.2832; float s=sign(position.x); if(position.y<.93){ float k=smoothstep(.93,.75,position.y)*smoothstep(.0,.05,abs(position.x)); float an=sin(ph)*s*.46*aI.w*k; vec3 q=transformed; float y=q.y-.93; q.y=.93+y*cos(an)+0.*q.z; q.z+=-y*sin(an)*1.; float kn=max(0.,-cos(ph)*s)*.5*aI.w*smoothstep(.5,.1,position.y); q.z-=kn*.30; q.y+=kn*.13; transformed=q; } else if(abs(position.x)>.185&&position.y<1.42){ float k=smoothstep(1.42,1.0,position.y); transformed.z+=sin(ph)*s*.17*k*aI.w; } transformed.y+=abs(cos(ph))*.022*aI.w; }
#endif`,
    fp: `varying vec4 vC; varying float vO;
#ifdef USE_INSTANCING
varying vec4 vI;
#endif`,
    f: `int mt=int(vC.a*255.+.5); alb=lin(vC.rgb); aoT=vO; vec3 t1=vec3(1.),t2=vec3(1.);
#ifdef USE_COLOR
 t1=vColor.rgb; float hh=.5;
#ifdef USE_INSTANCING
 hh=vI.z;
#endif
 t2=hh<.2?vec3(.02,.025,.05):hh<.4?vec3(.06,.05,.045):hh<.55?vec3(.20,.17,.12):hh<.7?vec3(.09,.12,.22):hh<.85?vec3(.5,.47,.42):t1*.5; alb=lin(vC.rgb);
#endif
 roT=.8; if(mt==1){roT=.42;coat=.9;}  else if(mt==2){roT=.04;alb*=.5;coat=1.;aoT=max(vO,.6);} else if(mt==3){roT=.28;meT=.85;} else if(mt==4){roT=.9;} else if(mt==5){roT=.12;emT=vec3(1.,.92,.75)*uNight*3.;} else if(mt==6){roT=.22;emT=vec3(1.,.04,.02)*(uNight*1.4+.05);} else if(mt==7){roT=.58;emT=vec3(.012,.004,.002)*uSunCol;} else if(mt==8){roT=.92;} else if(mt==9||mt==10){alb*=mt==9?t1:t2;roT=.42;coat=1.;
#ifdef USE_INSTANCING
 if(vI.y>.5){roT=.9;coat=0.;}
#endif
 }
 if(mt!=5&&mt!=6&&mt!=2){ vec2 q=vec2(vW.x+vW.z,vW.y); } roT=mix(roT,roT*.55,uWet*step(.3,Nw.y)); if(mt==11){emT=alb*(1.5+uNight*4.);} if(mt==12){emT=vec3(1.,.72,.38)*uNight*7.;}` };
  mats.model = patch(std({}), MODEL, 'model'); mats.modelI = patch(std({}), MODEL, 'modelI');
  // textured vehicles: alpha of the picture says where the paint is, the rest is glass, lamps and trim
  mats.car = patch(std({ map: carTex }), { vp: 'attribute vec4 aI; varying vec4 vI; attribute float aK; varying float vK; varying vec3 vL;', v: 'vI=aI; vK=aK; vL=position;', fp: 'varying vec4 vI; varying float vK; varying vec3 vL;',
    f: `int k=int(vK+.5); vec4 px=texture2D(map,vMapUv); vec3 c=px.rgb; float lu=dot(c,vec3(.3,.59,.11)),sat=max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b)); alb=c; roT=.82; float zf=k==2?4.7:1.25, yl=k==2?1.35:.98;
 if(k==5){ alb=vec3(.012,.016,.018); roT=.05; coat=1.25; } else if(k<=2){ float pa=smoothstep(.35,.65,px.a); vec3 t=vColor.rgb; if(vI.y>1.5){ t=vL.y>1.17?vec3(.80,.42,.01):vec3(.012); } if(k==2){ t=vL.y>2.62?vec3(.55,.52,.46):t; if(abs(vL.y-1.08)<.05)t=vec3(.62,.58,.48); }
  vec3 body=t*(.42+.62*c); float dirt=texture2D(tNoise,vL.zy*.35+vI.x).r; body=mix(body,vec3(.21,.17,.13),smoothstep(.75,.15,vL.y)*(.18+.42*dirt)*(vI.y>1.5?.35:1.)); body*=mix(.92,1.,dirt);
  vec3 tr; float ro=.05,ct=1.; bool fr=vL.z>zf&&vL.y<yl,bk=vL.z<-zf&&sat>.12; if(bk){ tr=c*vec3(.75,.5,.5); ro=.12; emT=c*vec3(1.,.08,.05)*(uNight*2.6+.02); } else if(fr){ tr=c*.9; ro=.1; emT=vec3(1.,.93,.78)*smoothstep(.22,.6,lu)*uNight*1.3; if(lu<.05)ct=.15; } else { tr=vec3(.012,.016,.018)+c*.035; ct=1.25; }
  alb=mix(tr,body,pa); roT=mix(ro,.40,pa); coat=mix(ct,1.,pa); aoT=smoothstep(.05,.5,vL.y)*.55+.45;
  if(k<2){ float hy=vI.y>1.5?.70:.66, zz=abs(vL.z); if(Nw.y<.8&&zz>zf+.25&&abs(vL.x)<.25){ float y0=vL.z>0.?.40:.71; vec2 q=vec2(vL.x/.25,(vL.y-y0)/.055); if(abs(q.y)<1.){ alb=vI.y>1.5?vec3(.75,.48,.02):vec3(.72); vec2 g=vec2(q.x*5.,0.); float ch=step(.35,h2(vec2(floor(g.x)+vI.z*31.,floor(q.y*2.5)))); if(abs(q.y)<.62&&abs(q.x)<.86&&abs(fract(g.x)-.5)<.36)alb=mix(alb,vec3(.09),ch*.85); roT=.6; coat=.1; emT=vec3(0.); } } }
 } else if(k==4){ roT=lu>.16?.38:.9; meT=lu>.16?.55:0.; aoT=.75; alb*=.9; } else { aoT=smoothstep(-.05,.35,vL.y)*.5+.5; }
 alb*=1.-.12*uWet; roT=mix(roT,roT*.6,uWet);` }, 'car');
  // autos, trucks and two-wheelers: tRm holds repaintable area, roughness, metal
  mats.ride = patch(std({ map: rideTex, side: T.DoubleSide }), { vp: 'attribute vec4 aI; varying vec4 vI; attribute float aK; varying float vK; varying vec3 vL;', v: 'vI=aI; vK=aK; vL=position;', fp: 'uniform sampler2D tRm; varying vec4 vI; varying float vK; varying vec3 vL; float lp(vec3 c,float r){ return smoothstep(r,r*.72,length(vec3(abs(vL.x)-c.x,vL.y-c.y,(vL.z-c.z)*.35))); }',
    f: `int k=int(vK+.5); vec4 px=texture2D(map,vMapUv); if(px.a<.5)discard; vec3 c=px.rgb, m=texture2D(tRm,vMapUv).rgb; float lu=dot(c,vec3(.3,.59,.11));
 float bs=k==2?.155:k==4?.26:k==5?.24:.065; vec3 t=vColor.rgb; float ti=k==0||k==1||k==3?0.:smoothstep(.2,.6,m.r); alb=mix(c,t*clamp(lu/bs,.25,1.7),ti); roT=mix(clamp(m.g,.12,1.),.32,ti); meT=m.b*(1.-ti)*.8; coat=ti*.9+(k==0&&vL.y<.95?.5:0.)+((k==1||k==2||k==3)&&lu<.02&&vL.y>1.1?.9:0.);
 float big=k==1||k==3?1.:0., hi=mix(.62,1.5,big), dn=texture2D(tNoise,vL.zy*.4+vI.x*3.).r; alb=mix(alb,vec3(.20,.165,.125),smoothstep(hi,.08,vL.y)*(.10+.55*dn)*(k>=4?.5:1.)); alb*=mix(.86,1.04,dn); aoT=smoothstep(.02,.5,vL.y)*.45+.55;
 float h=0.,r=0.; if(k==0){ h=lp(vec3(.39,.86,1.0),.11); r=lp(vec3(.50,.66,-1.28),.055); } else if(k==1){ h=max(lp(vec3(.76,1.30,3.3),.17),lp(vec3(.76,.98,3.3),.12)); r=lp(vec3(.98,1.12,-3.3),.09); } else if(k==2){ h=lp(vec3(.55,.76,1.85),.12); r=lp(vec3(.62,.72,-1.9),.07); } else if(k==3){ h=lp(vec3(.70,1.19,3.3),.13); r=lp(vec3(.95,1.0,-3.3),.09); } else if(k==4){ h=lp(vec3(0.,1.045,.40),.085); r=lp(vec3(0.,.66,-.80),.08); } else if(k==5){ h=lp(vec3(0.,.925,.60),.10); r=lp(vec3(0.,.775,-.86),.075); } else { h=lp(vec3(0.,.91,.62),.09); r=lp(vec3(0.,.885,-.72),.08); }
 h*=step(.15,Nw.y*0.+abs(dot(Nw,Nw)))*step(.2,lu+.12); alb=mix(alb,vec3(.62,.64,.64),h*.75); roT=mix(roT,.08,h); alb=mix(alb,vec3(.34,.012,.01),r); roT=mix(roT,.15,r); emT=vec3(1.,.93,.78)*h*uNight*1.5+vec3(1.,.015,.008)*r*(uNight*.75+.03);
 alb*=1.-.12*uWet; roT=mix(roT,roT*.6,uWet);` }, 'ride');
  // ------------------------------------------------ foliage
  mats.leaf = patch(std({ map: leafTex, alphaTest: .42, side: T.DoubleSide }), { vp: 'attribute vec4 aI; varying vec4 vI; attribute vec3 aCN; varying vec3 vCN; varying float vD;', v: 'vI=aI; vCN=mat3(instanceMatrix)*aCN; vD=length(aCN); {float w=sin(uTime*1.6+instanceMatrix[3].x+position.y*.6)*.03+sin(uTime*3.7+position.x*2.+instanceMatrix[3].z)*.012; transformed.x+=w*max(position.y-1.5,0.)*.35;}', fp: 'varying vec4 vI; varying vec3 vCN; varying float vD; uniform sampler2D tLn;',
    f: `{ vec2 q=fwidth(vMapUv)*2048.; diffuseColor.a*=1.+max(0.,.5*log2(dot(q,q)))*.24; } vec3 Nl; { vec3 p1=dFdx(vW),p2=dFdy(vW); vec2 u1=dFdx(vMapUv),u2=dFdy(vMapUv); float dt=u1.x*u2.y-u2.x*u1.y; dt=dt<0.?-1.:1.; vec3 Tx=normalize((p1*u2.y-p2*u1.y)*dt+1e-9),Ty=-normalize((p2*u1.x-p1*u2.x)*dt+1e-9),Tz=cross(Tx,Ty); if(dot(Tz,uCam-vW)<0.)Tz=-Tz; vec3 q=texture2D(tLn,vMapUv).xyz*2.-1.; Nl=normalize(Tx*q.x+Ty*q.y+Tz*max(q.z,.1)); }
 vec3 C0=normalize(vCN+vec3(0.,.001,0.)); Nw=normalize(C0*.8+vec3(0.,.25,0.)+Nl*.75); vec3 tn=mix(vec3(.82,.92,.74),vec3(1.14,1.06,.82),vI.y); alb*=tn; aoT=mix(.42,1.,smoothstep(.25,1.,vD)); roT=.72; float bk=pow(max(dot(normalize(vW-uCam),uSun),0.),4.),thr=max(dot(-Nl,uSun),0.); emT=alb*vec3(1.05,1.15,.55)*uSunCol*(.10+.55*bk+.35*thr)*aoT*(1.-uNight)*.55; alb*=1.-.25*uWet; roT=mix(roT,.3,uWet);` }, 'leaf');
  mats.bark = patch(std({}), { vp: 'attribute vec4 aI; varying vec2 vB;', v: 'vB=uv;', fp: 'varying vec2 vB; uniform sampler2D tBark;', f: `vec2 bu=vB.x<0.?vec2(.5+.5*abs(fract(atan(Nw.x,Nw.z)*.318)*2.-1.),vW.y*.45):vB; alb=texture2D(tBark,bu).rgb*1.25; if(vB.x<0.)alb=mix(alb,vec3(dot(alb,vec3(.33)))*vec3(1.5,1.4,1.25)+.07,.8); roT=.92; aoT=mix(.55,1.,smoothstep(0.,1.2,vW.y-uCam.y+2.)); alb*=1.-.35*uWet;` }, 'bark');
  return mats;
}
export function groundMaterial(splat, ox, oz, C) {
  const t = new T.DataTexture(splat, 65, 65); t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true;
  const m = new T.MeshStandardMaterial({}); m.userData.uniforms = { tSp: { value: t }, uO: { value: new T.Vector3(ox, oz, C) } }; m.userData.tex = t;
  return patch(m, { v: 'transformed.y-=min(length(position.xz-uCam.xz)*.0006,2.5);', fp: `uniform sampler2D tSp; uniform vec3 uO; ${GP}`,
    f: ` Nw_=Nw; vec2 P=vW.xz; float dist=length(vW-uCam); vec2 su=((P-uO.xy)/uO.z*64.+.5)/65.; vec4 s=texture2D(tSp,su); if(s.r<.50)discard; float n=texture2D(tNoise,P*.021).r,n2=texture2D(tNoise,P*.11).g; float nk=smoothstep(60.,8.,dist); float slope=1.-Nw.y;
 float gr=smoothstep(.30,.62,s.g+(n-.5)*.35), wo=smoothstep(.25,.6,s.b+(n-.5)*.3), pv=smoothstep(.06,.24,s.a*step(s.a,.82)+(n-.5)*.3), sa=smoothstep(.84,.90,s.a);
 vec4 d=gt(2.,P*.17),c=gt(4.,P*.16),g=gt(3.,P*.33),f=gt(8.,P*.25); vec3 dirt=lin(d.rgb)*.72; float weeds=smoothstep(.50,.68,n2*.5+n*.5)*(1.-pv*.8); alb=mix(dirt,lin(g.rgb)*.66,weeds*.75); alb=mix(alb,lin(c.rgb)*.60*vec3(1.,.96,.88),pv*.86); alb=mix(alb,lin(g.rgb)*.74*(.72+.55*n),gr); alb=mix(alb,lin(f.rgb)*.8,wo); alb=mix(alb,lin(gt(6.,P*.2).rgb)*.78,sa); alb=mix(alb,lin(gt(9.,P*.06).rgb)*.6,smoothstep(.10,.28,slope)*.7*(1.-gr));
 float wet=smoothstep(.56,.50,s.r); if(sa>.1||s.b>.3)alb*=1.-.45*wet; Nw_=normalize(Nw+vec3(mix(gn(2.,P*.17),gn(3.,P*.33),gr)*.7*nk,0.).xzy); roT=mix(.95,.4,wet*max(sa,wo)); wetten(alb,roT,P,.7*(1.-gr)*(1.-wo)); Nw=Nw_; if(Nw.y>.7)rfl=rfl_;` }, 'ground');
}
// ------------------------------------------------ sky
const SKYF = `varying vec3 vD; ${COMMON.replace(/uniform highp sampler2DArray[^;]+;/, '')}
float cl(vec2 p){float t=uTime*.0012;return texture2D(tNoise,p*.09+t).r*.55+texture2D(tNoise,p*.23+t*1.6).g*.28+texture2D(tNoise,p*.61-t).b*.17;}
uniform sampler2D tSky,tSkyR; uniform vec3 uSkyA; uniform vec2 uSkyD;
vec3 pano(sampler2D t,vec3 d,float r){float u=atan(d.x,-d.z)/6.28318+r;float v=(1.5708-asin(clamp(d.y,-1.,1.)))/3.14159/.52;vec3 c=textureLod(t,vec2(u,min(v,.96)),0.).rgb;return c*c*9.;}
void main(){vec3 d=normalize(vD);float y=max(d.y,0.);vec3 c=mix(uHazeA,uZen,1.-exp(-y*3.4));float s=max(dot(d,uSun),0.);c+=uHazeB*(.55*pow(s,3.)+.9*pow(s,18.))*exp(-y*2.2);
 vec3 ph=mix(pano(tSky,vec3(d.x,y,d.z),uSkyA.x),pano(tSkyR,vec3(d.x,y,d.z),uSkyA.y),uSkyD.y);float g=dot(ph,vec3(.3,.59,.11));ph=mix(vec3(g),ph,.74)*uSkyA.z;vec3 hz=uHazeA+uHazeB*(.55*pow(s,3.)+.9*pow(s,18.));ph=mix(ph,hz,exp(-y*9.)*.92+.10*exp(-y*2.));c=mix(c,ph,uSkyD.x);
 c+=uSunCol*pow(s,900.)*1.3*(1.-uCloud)*(1.-uNight*.7);
 if(uNight>.3&&d.y>.05){float st=step(.9985,h2(floor(d.xz/(d.y+.3)*240.)));c+=st*.12*uNight*(1.-uCloud);}
 if(d.y<0.)c=mix(c,vec3(.13,.125,.115)*(dot(uHazeA,vec3(.33))*1.4),smoothstep(0.,-.12,d.y)*uGnd);gl_FragColor=vec4(c,1.);}`;
export function makeSky() {
  const mk = g => new T.Mesh(new T.SphereGeometry(1, 48, 24), new T.ShaderMaterial({ uniforms: { ...U, uGnd: { value: g } }, side: T.BackSide, depthWrite: false, depthTest: false, vertexShader: 'varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*100.,1.);gl_Position=p.xyww;}', fragmentShader: 'uniform float uGnd;\n' + SKYF }));
  const sky = mk(0); sky.frustumCulled = false; sky.renderOrder = -10; const env = new T.Scene(), e = mk(1); e.frustumCulled = false; env.add(e); return { sky, env };
}
// ------------------------------------------------ post
export class Post {
  constructor(r) {
    this.r = r; this.q = new T.Mesh(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3))); this.q.frustumCulled = false; this.s = new T.Scene(); this.s.add(this.q); this.c = new T.Camera();
    const V = 'varying vec2 v;void main(){v=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}', M = (f, u) => new T.ShaderMaterial({ vertexShader: V, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false });
    this.ao = M(`varying vec2 v;uniform sampler2D tD;uniform vec2 uR;uniform mat4 uIP;uniform mat4 uP;
vec3 vp(vec2 u){vec4 p=uIP*vec4(u*2.-1.,texture2D(tD,u).r*2.-1.,1.);return p.xyz/p.w;}
void main(){vec3 p=vp(v);if(-p.z>420.){gl_FragColor=vec4(1.,1.,0.,1.);return;}vec2 e=1./uR;vec3 r=vp(v+vec2(e.x,0.))-p,l=p-vp(v-vec2(e.x,0.)),u=vp(v+vec2(0.,e.y))-p,d=p-vp(v-vec2(0.,e.y));vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(u.z)<abs(d.z)?u:d));
float a=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832;float R=clamp(-p.z*.10,.28,3.2);float rs=R*uP[1][1]*.5/-p.z;float o=0.;
for(int i=0;i<12;i++){float t=(float(i)+.5)/12.;float an=a+float(i)*2.3999;vec2 s=v+vec2(cos(an)*uR.y/uR.x,sin(an))*rs*sqrt(t);vec3 q=vp(s)-p;float L=length(q);o+=max(dot(q/max(L,1e-4),n)-.07,0.)*smoothstep(R*1.5,R*.3,L);}
gl_FragColor=vec4(clamp(1.-o/12.*2.7,0.,1.),1.,0.,1.);}`, { tD: { value: null }, uR: { value: new T.Vector2() }, uIP: { value: new T.Matrix4() }, uP: { value: new T.Matrix4() } });
    this.dn = M(`varying vec2 v;uniform sampler2D t;uniform vec2 e;uniform float k;void main(){vec3 c=vec3(0.);for(int i=-1;i<=1;i+=2)for(int j=-1;j<=1;j+=2)c+=min(texture2D(t,v+e*vec2(i,j)).rgb,vec3(24.));c*=.25;float l=max(c.r,max(c.g,c.b));c*=mix(1.,smoothstep(.95,2.6,l),k);gl_FragColor=vec4(c,1.);}`, { t: { value: null }, e: { value: new T.Vector2() }, k: { value: 0 } });
    this.up = M(`varying vec2 v;uniform sampler2D t;uniform vec2 e;void main(){vec3 c=texture2D(t,v).rgb*4.;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){if(i==0&&j==0)continue;c+=texture2D(t,v+e*vec2(i,j)*1.2).rgb*(i==0||j==0?2.:1.);}gl_FragColor=vec4(c/16.,1.);}`, { t: { value: null }, e: { value: new T.Vector2() } }); this.up.blending = T.AdditiveBlending; this.up.transparent = true;
    this.fin = M(`varying vec2 v;uniform sampler2D tC,tA,tB,tD,tS;uniform float uRf;uniform vec2 uR;uniform float uE,uBl,uT,uFade,uN,uSp,uNr,uFr;
float ld(vec2 u){float z=texture2D(tD,u).r*2.-1.;return 2.*uNr*uFr/(uFr+uNr-z*(uFr-uNr));}
vec3 tm(vec3 x){x=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*x;vec3 a=x*(x+.0245786)-.000090537,b=x*(.983729*x+.4329510)+.238081;return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b),0.,1.);}
void main(){float z=ld(v);vec3 c=texture2D(tC,v).rgb;vec2 dv=v-vec2(.5,.56);float k=uBl*smoothstep(4.,30.,z)*dot(dv,dv);if(k>.0004){float s=1.;float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))));for(int i=1;i<7;i++){vec2 u=v-dv*k*(float(i)+j-.5)/6.;c+=texture2D(tC,u).rgb;s+=1.;}c/=s;}
 vec2 e=1.6/uR;vec2 sh=e*.55;vec3 b4=(texture2D(tC,v+vec2(sh.x,0.)).rgb+texture2D(tC,v-vec2(sh.x,0.)).rgb+texture2D(tC,v+vec2(0.,sh.y)).rgb+texture2D(tC,v-vec2(0.,sh.y)).rgb)*.25;if(k<=.0004)c=max(c+(min(c,4.)-min(b4,4.))*.35,0.);
 float a=0.,w=0.;for(int i=-1;i<=2;i++)for(int j=-1;j<=2;j++){vec2 u=v+(vec2(i,j)-.5)*e*1.25;float q=exp(-abs(ld(u)-z)*6./max(z*.12,.15));a+=texture2D(tA,u).r*q;w+=q;}a=w>0.?a/w:1.;c*=mix(vec3(1.),vec3(a)*mix(vec3(1.08,1.,.94),vec3(1.),a),uN);
 if(uRf>.5&&texture2D(tC,v).a>1.02){vec2 q=1.5/uR;vec4 s=texture2D(tS,v)*.4+(texture2D(tS,v+vec2(q.x,q.y))+texture2D(tS,v+vec2(-q.x,q.y*2.))+texture2D(tS,v+vec2(q.x,-q.y*2.))+texture2D(tS,v-q))*.15;c=c*(1.-s.a)+s.rgb*s.a;}
 c+=texture2D(tB,v).rgb*.075;c*=uE;c*=1.-.38*dot(v-.5,v-.5)*1.6;c=tm(c);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,1.10);c=mix(c,c*c*(3.-2.*c),.24);c=pow(c,vec3(1./2.2));float g=fract(sin(dot(gl_FragCoord.xy+uT*61.,vec2(12.9898,78.233)))*43758.5453)-.5;c+=g*.018;gl_FragColor=vec4(c*uFade,1.);}`, { tS: { value: null }, uRf: { value: 0 }, tC: { value: null }, tA: { value: null }, tB: { value: null }, tD: { value: null }, uR: { value: new T.Vector2() }, uE: { value: 1 }, uBl: { value: 0 }, uT: { value: 0 }, uFade: { value: 1 }, uN: { value: 1 }, uSp: { value: 0 }, uNr: { value: .1 }, uFr: { value: 1000 } });
    this.ssr = M(`varying vec2 v;uniform sampler2D tC,tD,tN;uniform mat4 uP,uIP,uV,uIV;uniform float uT;
vec3 vp(vec2 u){vec4 p=uIP*vec4(u*2.-1.,texture2D(tD,u).r*2.-1.,1.);return p.xyz/p.w;}
void main(){float m=texture2D(tC,v).a-1.;if(m<.02){gl_FragColor=vec4(0.);return;}vec3 p=vp(v),w=(uIV*vec4(p,1.)).xyz;float sea=step(w.y,.9)*step(.85,m);vec2 q=texture2D(tN,w.xz*mix(1.9,.09,sea)+uT*.03*sea).rg-.5;vec3 n=normalize(vec3(q.x*mix(.016,.10,sea),1.,q.y*mix(.016,.10,sea)));vec3 N=mat3(uV)*n,V=normalize(p),R=reflect(V,N);float F=.03+.97*pow(1.-max(dot(-V,N),0.),4.);
float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));float t=.15,st=.22;vec3 c=vec3(0.);float a=0.;p+=N*(.02-p.z*.0008);
for(int i=0;i<34;i++){st*=1.17;float t1=t+st*(i==0?j+.2:1.);vec3 s=p+R*t1;if(s.z>-.1)break;vec4 h=uP*vec4(s,1.);vec2 u=h.xy/h.w*.5+.5;if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)break;float d=vp(u).z-s.z;if(d>0.&&d<st*2.2+.4){float lo=t,hi=t1;for(int k=0;k<5;k++){float md=(lo+hi)*.5;vec3 y=p+R*md;vec4 g=uP*vec4(y,1.);vec2 e=g.xy/g.w*.5+.5;if(vp(e).z>y.z){hi=md;u=e;}else lo=md;}vec2 e=smoothstep(vec2(0.),vec2(.1),u)*smoothstep(vec2(1.),vec2(.9),u);c=min(texture2D(tC,u).rgb,vec3(12.));a=e.x*e.y;break;}t=t1;}
gl_FragColor=vec4(c,a*clamp(F*1.25,0.,1.)*min(m,1.));}`, { tC: { value: null }, tD: { value: null }, tN: U.tNoise, uP: { value: new T.Matrix4() }, uIP: { value: new T.Matrix4() }, uV: { value: new T.Matrix4() }, uIV: { value: new T.Matrix4() }, uT: { value: 0 } });
    this.aoOn = true; this.ssrOn = true; this.samples = 4;
  }
  size(w, h) {
    if (this.w === w && this.h === h && this.sm === this.samples) return; this.w = w; this.h = h; this.sm = this.samples; this.rt?.dispose(); this.rt?.depthTexture.dispose(); this.art?.dispose(); this.srt?.dispose(); this.b?.forEach(b => b.dispose());
    const o = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false }; this.rt = new T.WebGLRenderTarget(w, h, { ...o, depthBuffer: true, samples: this.samples }); this.rt.depthTexture = new T.DepthTexture(w, h, T.FloatType);
    this.art = new T.WebGLRenderTarget(w >> 1, h >> 1, { depthBuffer: false }); this.srt = new T.WebGLRenderTarget(w >> 1, h >> 1, o); this.b = [1, 2, 3, 4, 5, 6].map(i => new T.WebGLRenderTarget(Math.max(2, w >> i), Math.max(2, h >> i), o));
  }
  pass(m, t, clear = true) { this.q.material = m; this.r.setRenderTarget(t); const a = this.r.autoClear; this.r.autoClear = clear; this.r.render(this.s, this.c); this.r.autoClear = a; }
  render(scene, cam, p) {
    const r = this.r; r.setRenderTarget(this.rt); r.clear(); r.render(scene, cam);
    const sh = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; const D = this.rt.depthTexture;
    if (this.aoOn) { const u = this.ao.uniforms; u.tD.value = D; u.uR.value.set(this.w, this.h); u.uIP.value.copy(cam.projectionMatrixInverse); u.uP.value.copy(cam.projectionMatrix); this.pass(this.ao, this.art); }
    const rf = this.ssrOn && p.refl; if (rf) { const u = this.ssr.uniforms; u.tC.value = this.rt.texture; u.tD.value = D; u.uP.value.copy(cam.projectionMatrix); u.uIP.value.copy(cam.projectionMatrixInverse); u.uV.value.copy(cam.matrixWorldInverse); u.uIV.value.copy(cam.matrixWorld); u.uT.value = p.t; this.pass(this.ssr, this.srt); }
    let src = this.rt.texture, W = this.w, H = this.h; this.b.forEach((b, i) => { const u = this.dn.uniforms; u.t.value = src; u.e.value.set(.5 / W, .5 / H); u.k.value = i ? 0 : 1; this.pass(this.dn, b); src = b.texture; W = b.width; H = b.height; });
    for (let i = 5; i > 0; i--) { const u = this.up.uniforms, b = this.b[i]; u.t.value = b.texture; u.e.value.set(1 / b.width, 1 / b.height); this.pass(this.up, this.b[i - 1], false); }
    const u = this.fin.uniforms; u.tC.value = this.rt.texture; u.tA.value = this.art.texture; u.tB.value = this.b[0].texture; u.tS.value = this.srt.texture; u.uRf.value = +!!rf; u.tD.value = D; u.uR.value.set(this.w, this.h); u.uE.value = p.exposure; u.uBl.value = p.blur; u.uT.value = p.t % 10; u.uFade.value = p.fade; u.uN.value = this.aoOn ? .9 : 0; u.uNr.value = cam.near; u.uFr.value = cam.far; this.pass(this.fin, null); r.shadowMap.autoUpdate = sh;
  }
}
