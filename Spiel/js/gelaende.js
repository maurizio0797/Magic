// Gelaende, Ems, Gras und alles, worauf man stehen oder wogegen man laufen kann.
import * as THREE from 'three';
import * as S from './stoffe.js';

export let K;                    // Kartendaten aus welt.json
let H, N, OFF, SC, W, hoehenBild, boden1, boden2;
const zellen = new Map(), ZG = 12;
const lade = async (u, art) => { const r = await fetch(u); if (!r.ok) throw new Error(u + ' fehlt'); return r[art](); };

export async function ladeKarte() {
  const [k, b] = await Promise.all([lade('daten/welt.json', 'json'), lade('daten/hoehe.bin', 'arrayBuffer')]);
  K = k; W = k.groesse; [N, OFF, SC] = k.hoehe;
  const q = new Uint16Array(b); H = new Float32Array(q.length); const h16 = new Uint16Array(q.length);
  for (let i = 0; i < q.length; i++) { H[i] = q[i] / 65535 * SC + OFF; h16[i] = THREE.DataUtils.toHalfFloat(H[i]); }
  hoehenBild = new THREE.DataTexture(h16, N, N, THREE.RedFormat, THREE.HalfFloatType); hoehenBild.minFilter = hoehenBild.magFilter = THREE.LinearFilter; hoehenBild.needsUpdate = true;
  const tl = new THREE.TextureLoader(); [boden1, boden2] = await Promise.all(['boden1', 'boden2'].map(n => tl.loadAsync(`daten/${n}.webp`)));
  for (const t of [boden1, boden2]) { t.flipY = false; t.anisotropy = 4; }
  for (const o of k.box) {
    const r = Math.hypot(o[2], o[3]) + 1;
    for (let i = Math.floor((o[0] - r) / ZG); i <= Math.floor((o[0] + r) / ZG); i++) for (let j = Math.floor((o[1] - r) / ZG); j <= Math.floor((o[1] + r) / ZG); j++) { const s = i + '_' + j; zellen.has(s) || zellen.set(s, []); zellen.get(s).push(o); }
    o.c = Math.cos(o[4]); o.s = Math.sin(o[4]); o.klein = o[5] - hoehe(o[0], o[1]) < 2;
  }
}
export const bodenBilder = () => [boden1.image, boden2.image];
export function hoehe(x, z) {
  const u = Math.min(Math.max((x / W + .5) * (N - 1), 0), N - 1.001), v = Math.min(Math.max((z / W + .5) * (N - 1), 0), N - 1.001), a = u | 0, b = v | 0, p = u - a, q = v - b, i = b * N + a;
  return (H[i] * (1 - p) + H[i + 1] * p) * (1 - q) + (H[i + N] * (1 - p) + H[i + N + 1] * p) * q;
}
export const pegel = z => z > K.wehr[1] ? K.pegel[0] : K.pegel[1];
export function deck(x, z) {     // Fahrbahn der Bruecke oder null
  const [bx, by, bz, l, w, st] = K.bruecke, d = (x - bx) / (l / 2); return Math.abs(d) < 1 && Math.abs(z - bz) < w / 2 ? by + st * (1 - d * d) : null;
}
const innen = (o, x, z, r) => { const dx = x - o[0], dz = z - o[1], u = o.c * dx - o.s * dz, v = o.s * dx + o.c * dz; return Math.abs(u) < o[2] + r && Math.abs(v) < o[3] + r ? [u, v] : null; };
const nahe = (x, z) => zellen.get(Math.floor(x / ZG) + '_' + Math.floor(z / ZG)) || [];
export function stand(x, z, y) { // Hoehe, auf der eine Figur steht; art: boden, wasser, bruecke
  let h = hoehe(x, z), art = 'boden'; const p = pegel(z); if (h < p) { h = p; art = 'wasser'; }
  const d = deck(x, z); if (d !== null && y > d - 1.3 && d > h) { h = d; art = 'bruecke'; }
  for (const o of nahe(x, z)) if (o.klein && y > o[5] - .35 && o[5] > h && innen(o, x, z, .1)) { h = o[5]; art = 'boden'; }
  return { h, art };
}
export function schiebe(p, r) {  // drueckt eine Figur aus Mauern heraus
  for (let k = 0; k < 2; k++) for (const o of nahe(p.x, p.z)) {
    if (p.y > o[5] - .3) continue; const q = innen(o, p.x, p.z, r); if (!q) continue;
    let [u, v] = q; const a = o[2] + r - Math.abs(u), b = o[3] + r - Math.abs(v); if (a < b) u += Math.sign(u || 1) * a; else v += Math.sign(v || 1) * b;
    p.x = o[0] + o.c * u + o.s * v; p.z = o[1] - o.s * u + o.c * v;
  }
  const d = deck(p.x, p.z); if (d !== null && p.y > d - 1.3 && p.y < d + .9) { const m = K.bruecke[4] / 2 - .35, dz = p.z - K.bruecke[2]; if (Math.abs(dz) > m) p.z = K.bruecke[2] + Math.sign(dz) * m; }
  const g = W / 2 - 14; p.x = Math.min(Math.max(p.x, -g), g); p.z = Math.min(Math.max(p.z, -g), g);
}
export function fest(x, y, z, r = .2) { if (y < hoehe(x, z) + r * .6) return true; for (const o of nahe(x, z)) if (y < o[5] + r && !o.klein && innen(o, x, z, r)) return true; return false; }

// ---- Boden
const COMICBODEN = `{ float m1=smoothstep(.47,.53,rauschen(q*.16)*.7+rauschen(q*.55)*.3); vec3 g_=mix(vec3(.150,.430,.055),vec3(.235,.560,.080),m1); g_=mix(g_,vec3(.44,.66,.10),smoothstep(.45,.85,b2.b)*.45); g_*=.94+.12*smoothstep(.35,.65,gf); g_=mix(g_,vec3(.075,.300,.085),wald*.62);
        vec3 s_=mix(vec3(.78,.55,.28),vec3(.88,.67,.38),smoothstep(.4,.6,gf)); float fu=smoothstep(.10,.30,lp); vec3 p_=mix(vec3(.50,.40,.34),mix(vec3(.80,.70,.56),vec3(.90,.80,.64),smoothstep(.45,.55,rauschen(q*.35))),fu); vec3 f_=mix(vec3(.52,.47,.46),vec3(.66,.60,.56),smoothstep(.4,.6,gf));
        float kw_=smoothstep(.42,.52,b1.g+(gf-.5)*.12),kp_=smoothstep(.44,.54,b1.r+(gf-.5)*.10); vec3 z=mix(g_,s_,kw_); z=mix(z,f_,kf); z=mix(z,p_,kp_); diffuseColor.rgb=z*(.62+.38*b2.r); }`;
export function baueBoden(szene, pc) {
  const m = new THREE.MeshStandardMaterial({ roughness: 1 }); m.customProgramCacheKey = () => 'boden';
  S.mitHimmel(m, s => {
    S.stoffUniformen(s); s.uniforms.uB1 = { value: boden1 }; s.uniforms.uB2 = { value: boden2 };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      precision highp sampler2DArray; uniform sampler2DArray uF,uR; uniform sampler2D uB1,uB2,uLicht; varying vec3 vP;${S.RELIEF}`)
      .replace('#include <map_fragment>', `vec2 bu=vP.xz/${W.toFixed(1)}+.5; vec3 b1=texture2D(uB1,bu).rgb,b2=texture2D(uB2,bu).rgb; vec2 q=vP.xz;
        float gn=rauschen(q*.11),gf=rauschen(q*1.7); vec2 ug=q/3.1,uw=q/3.4,up=q/2.6,uf=q/4.3;
        vec4 tg=texture(uF,vec3(ug,10.)),tw=texture(uF,vec3(uw,11.)),tp=texture(uF,vec3(up,6.)),tf=texture(uF,vec3(uf,12.));
        tg.rgb=mix(tg.rgb,texture(uF,vec3(q.yx/7.7,10.)).rgb,.45);
        float lw=dot(tw.rgb,vec3(.4)),lp=dot(tp.rgb,vec3(.4)); float kp=smoothstep(.38,.62,b1.r+(lp-.25)*.35),kw=smoothstep(.35,.7,b1.g+(gf-.5)*.35+(lw-.2)*.3),wald=b1.b;
        float steil=1.-smoothstep(.72,.90,normalize(cross(dFdx(vP),dFdy(vP))).y); float kf=smoothstep(.35,.65,steil+(gf-.5)*.3)*(1.-kp);
        vec3 gras=tg.rgb*mix(vec3(.62,.86,.60),vec3(1.05,1.02,.62),smoothstep(.3,.8,b2.b+(gn-.5)*.6)); gras=mix(gras,tw.rgb*vec3(.50,.52,.42)+tg.rgb*.25,wald*smoothstep(.25,.7,gf*.5+gn*.6));
        vec3 c=mix(gras,tw.rgb*vec3(.95,.88,.80),kw); c=mix(c,tf.rgb*vec3(.85,.83,.90),kf); vec3 pf_=tp.rgb*mix(vec3(.82,.80,.86),vec3(1.08,1.0,.92),gn); pf_=mix(pf_,tg.rgb*.8,smoothstep(.62,.86,gf)*.45*(1.-smoothstep(.6,1.,b1.r)+.25)*smoothstep(.30,.12,lp)); c=mix(c,pf_,kp);
        diffuseColor.rgb=c*(.30+.70*b2.r);${S.TAG ? COMICBODEN : ''}`)
      .replace('#include <roughnessmap_fragment>', `vec4 rg=texture(uR,vec3(ug,10.)),rw=texture(uR,vec3(uw,11.)),rp=texture(uR,vec3(up,6.)),rf=texture(uR,vec3(uf,12.)); vec3 rr=mix(mix(mix(rg.rgb,rw.rgb,kw),rf.rgb,kf),rp.rgb,kp);
        float pfu=kp*smoothstep(.56,.74,rauschen(q*.23+7.))*smoothstep(.34,.18,lp)${S.TAG ? '*0.' : ''}; float roughnessFactor=mix(clamp(rr.b,.34,1.),.30,pfu); diffuseColor.rgb*=1.-.45*pfu;`)
      .replace('#include <normal_fragment_maps>', 'normal=relief(normal,-vViewPosition,q,rr.xy,' + (S.TAG ? '.22' : '.9') + '*(1.-pfu)*exp(-length(vViewPosition)*.012));')
      .replace('#include <emissivemap_fragment>', `totalEmissiveRadiance+=diffuseColor.rgb*lampen(vP,normal,uLicht); vec3 spg=reflect(normalize(vWeg),vec3(0.,1.,0.)); totalEmissiveRadiance+=pfu*(himmelsfarbe(spg)*.35+lampen(vP+vec3(spg.x,0.,spg.z)*2.5,normal,uLicht)*.10);`);
  });
  const C = 8, G = W / C, teile = [];
  const netz = (cx, cz, n) => {
    const P = [], Q = [], I = [], st = G / n, e = W / (N - 1);
    const punkt = (x, z, dy) => { const y = hoehe(x, z); P.push(x, y - dy, z); const nx = hoehe(x - e, z) - hoehe(x + e, z), nz = hoehe(x, z - e) - hoehe(x, z + e), l = Math.hypot(nx, 2 * e, nz); Q.push(nx / l, 2 * e / l, nz / l); };
    for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) punkt(cx + i * st, cz + j * st, 0);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i; I.push(a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2); }
    const rand = (f, um) => { const b = P.length / 3; for (let i = 0; i <= n; i++) { const [x, z] = f(i * st); punkt(x, z, 0); punkt(x, z, 1.4); } for (let i = 0; i < n; i++) { const a = b + i * 2; um ? I.push(a, a + 2, a + 1, a + 1, a + 2, a + 3) : I.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); } };
    rand(t => [cx + t, cz], true); rand(t => [cx + t, cz + G], false); rand(t => [cx, cz + t], false); rand(t => [cx + G, cz + t], true);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(Q, 3)); g.setIndex(I); g.computeBoundingSphere(); return g;
  };
  const sch = pc ? 1 : 2;
  for (let i = 0; i < C; i++) for (let j = 0; j < C; j++) {
    const cx = -W / 2 + i * G, cz = -W / 2 + j * G, st = [64, 32, 16].map(n => { const o = new THREE.Mesh(netz(cx, cz, n), m); o.receiveShadow = true; o.visible = false; szene.add(o); return o; });
    teile.push({ x: cx + G / 2, z: cz + G / 2, st });
  }
  return k => { for (const t of teile) { const d = Math.max(Math.abs(k.x - t.x), Math.abs(k.z - t.z)), l = d < 95 / sch + 25 ? 0 : d < 200 / sch + 25 ? 1 : 2; t.st.forEach((o, i) => { o.visible = i === l; }); } };
}

// ---- Ems
export function baueEms(szene) {
  const f = K.fluss, wz = K.wehr[1], reihen = [];
  for (let i = 0; i < f.length - 1; i++) for (let k = 0; k < 2; k++) { const t = k / 2; reihen.push([f[i][0] + (f[i + 1][0] - f[i][0]) * t, f[i][1] + (f[i + 1][1] - f[i][1]) * t, f[i][2]]); }
  const P = [], U = [], A = [], I = []; let s = 0; const M = 14; let r0 = null;
  const zeile = (x, z, b, y, fall, nx, nz) => { const w = z > wz + 60 ? 78 : b + 11; for (let i = 0; i <= M; i++) { const q = (i / M * 2 - 1); P.push(x + nx * q * w, y, z + nz * q * w); U.push(q * w, s); A.push(fall); } };
  const linien = [];
  for (let i = 0; i < reihen.length; i++) {
    const a = reihen[Math.max(i - 1, 0)], c = reihen[Math.min(i + 1, reihen.length - 1)], l = Math.hypot(c[0] - a[0], c[1] - a[1]), nx = -(c[1] - a[1]) / l, nz = (c[0] - a[0]) / l; const [x, z, b] = reihen[i];
    if (r0) s += Math.hypot(x - r0[0], z - r0[1]);
    if (r0 && r0[1] > wz && z <= wz) { const cx = K.wehr[0]; for (const [dz, y, fa] of [[1.2, K.pegel[0], 0], [.2, K.pegel[0] - .05, .6], [-1.6, K.pegel[1] + .1, 1], [-2.4, K.pegel[1], 1], [-6, K.pegel[1], .6]]) { zeile(cx, wz + dz, 17, y, fa, 1, 0); linien.push(1); s += .8; } }
    if (Math.abs(z - wz) > 6.5) { zeile(x, z, b, z > wz ? K.pegel[0] : K.pegel[1], z < wz && z > wz - 14 ? .35 : 0, Math.abs(nx), nz * (nx > 0 ? 1 : -1)); linien.push(0); }
    r0 = [x, z];
  }
  for (let j = 0; j < linien.length - 1; j++) for (let i = 0; i < M; i++) { const a = j * (M + 1) + i; I.push(a, a + M + 1, a + 1, a + 1, a + M + 1, a + M + 2); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('fall', new THREE.Float32BufferAttribute(A, 1)); g.setIndex(I);
  const m = new THREE.ShaderMaterial({
    transparent: true, side: THREE.DoubleSide, uniforms: { ...S.himmelUniformen, uLicht: S.lichtkarte, uHoehe: { value: hoehenBild }, uSp: S.spieler },
    vertexShader: `attribute float fall; varying vec3 vP; varying vec2 vU; varying float vFa; void main(){ vP=position; vU=uv; vFa=fall; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec3 vP; varying vec2 vU; varying float vFa; uniform sampler2D uLicht,uHoehe; ${S.HIMMEL}${S.NEBEL}
      float wl(vec2 p){ return rauschen(p*vec2(.55,.34)-vec2(0.,uZeit*.55))*.6+rauschen(p*vec2(1.5,1.1)+vec2(uZeit*.2,-uZeit*1.15))*.28+rauschen(p*3.7-vec2(uZeit*.5,uZeit*1.9))*.12; }
      vec3 lm(vec2 p){ vec3 c=texture2D(uLicht,p/${W.toFixed(1)}+.5).rgb; c=c*c*3.2; return c/(1.+.95*max(c.r,max(c.g,c.b))); }
      void main(){
        vec3 weg=vP-cameraPosition; float l=length(weg); vec3 d=weg/l; float fern=exp(-l*.012);
        float e=.14; float w0=wl(vU),wx=wl(vU+vec2(e,0.)),wy=wl(vU+vec2(0.,e)); vec3 n=normalize(vec3((w0-wx)*(.5+vFa),e*3.4/(.18+.82*fern),(w0-wy)*(.5+vFa)));
        float tiefe=vP.y-texture2D(uHoehe,(vP.xz/${W.toFixed(1)}+.5)*${((N - 1) / N).toFixed(6)}+${(.5 / N).toFixed(6)}).r; if(tiefe<-.05) discard;
        vec3 r=reflect(d,n); r.y=abs(r.y); float fr=.04+.96*pow(1.-max(dot(-d,n),0.),5.);
        vec3 grund=${S.TAG ? 'mix(vec3(.16,.66,.72),vec3(.030,.330,.640),smoothstep(.1,2.2,tiefe))' : 'mix(vec3(.055,.120,.120),vec3(.012,.045,.085),smoothstep(.2,2.4,tiefe))'};
        vec3 sp=himmelsfarbe(r); vec2 rr=normalize(r.xz+1e-4); vec3 la=vec3(0.); for(int i=1;i<6;i++){ float k=float(i)*float(i)*1.5; la+=lm(vP.xz+rr*k+n.xz*k*1.6)/(1.+float(i)*.35); }
        vec3 c=mix(grund,sp,clamp(fr*1.1+.10,0.,1.)${S.TAG ? '*.55' : ''})+la*(.05+.35*fr)${S.TAG ? '*0.+vec3(.55,.85,.9)*smoothstep(.60,.66,rauschen(vU*vec2(.8,.42)+vec2(w0*1.4,-uZeit*.45)))*smoothstep(.45,.62,rauschen(vU*vec2(.25,.12)+9.))*.42' : ''};
        float ad=abs(rauschen(vU*vec2(.16,.045)+vec2(w0*.5,-uZeit*.10))-.5); float ader=smoothstep(.045,.0,ad)*smoothstep(.35,.75,rauschen(vU*vec2(.05,.03)+vec2(3.,-uZeit*.05)));
        c+=vec3(.10,.62,.72)*ader*${S.TAG ? '.0' : '(.35+.9*uWach)'}*smoothstep(.3,1.3,tiefe); float gl=pow(max(dot(r,uSonne),0.),180.); c+=vec3(1.,.62,.36)*gl*2.2;
        float s=smoothstep(.55,.0,tiefe+(w0-.5)*.7)*.35; float gi=rauschen(vU*vec2(2.6,1.0)-vec2(0.,uZeit*3.2))*.65+rauschen(vU*vec2(6.,2.4)-vec2(0.,uZeit*5.))*.35; s=max(s,vFa*smoothstep(.62-.42*vFa,.85,gi)); 
        c=mix(c,${S.TAG ? 'vec3(.92,.98,1.)' : 'vec3(.55,.66,.82)+lm(vP.xz)*.3'},clamp(s${S.TAG ? '*1.6' : ''},0.,1.));
        gl_FragColor=vec4(nebeln(c,weg,cameraPosition.y),max(smoothstep(-.02,.75,tiefe)*.96,s));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
  const o = new THREE.Mesh(g, m); o.renderOrder = 1; o.frustumCulled = false; szene.add(o); return o;
}

// ---- Gras: wandert mit dem Spieler mit, die Karte sagt wo es waechst
export function baueGras(szene, anzahl, weite, schatten) {
  const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, -.72, .55, 0, .72, .55, 0, 0, 1, 0], 3)); b.setIndex([0, 1, 2, 2, 1, 3, 2, 3, 4]);
  const g = new THREE.InstancedBufferGeometry(); g.index = b.index; g.setAttribute('position', b.attributes.position); g.setAttribute('normal', new THREE.Float32BufferAttribute(new Array(5).fill([0, 1, 0]).flat(), 3));
  const o_ = new Float32Array(anzahl * 4); for (let i = 0; i < anzahl; i++) { if (i % 4 === 0) { o_[i * 4] = Math.random(); o_[i * 4 + 1] = Math.random(); } else { const a = i - i % 4; o_[i * 4] = o_[a * 4] + (Math.random() - .5) * .32 / weite; o_[i * 4 + 1] = o_[a * 4 + 1] + (Math.random() - .5) * .32 / weite; } o_[i * 4 + 2] = Math.random(); o_[i * 4 + 3] = Math.random(); }
  g.setAttribute('ort', new THREE.InstancedBufferAttribute(o_, 4)); g.instanceCount = anzahl;
  const mitte = { value: new THREE.Vector3() }, m = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }); m.customProgramCacheKey = () => 'gras';
  S.mitHimmel(m, s => {
    Object.assign(s.uniforms, { uB1: { value: boden1 }, uB2: { value: boden2 }, uHoehe: { value: hoehenBild }, uMitte: mitte, uSp: S.spieler, uLicht: S.lichtkarte, uZeitV: S.zeit });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      attribute vec4 ort; uniform sampler2D uB1,uB2,uHoehe; uniform vec3 uMitte,uSp; uniform float uZeitV; varying vec3 vG; varying vec3 vP; varying float vL;
      float gh(vec2 p){ return texture2D(uHoehe,(p/${W.toFixed(1)}+.5)*${((N - 1) / N).toFixed(6)}+${(.5 / N).toFixed(6)}).r; }`)
      .replace('#include <begin_vertex>', `float G=${weite.toFixed(1)}; vec2 c_=(ort.xy-.5)*G; vec2 p_=uMitte.xz+mod(c_-uMitte.xz+G*.5,G)-G*.5; vec2 u_=p_/${W.toFixed(1)}+.5; vec3 k1=texture2D(uB1,u_).rgb,k2=texture2D(uB2,u_).rgb;
        float da=length(p_-uMitte.xz)/(G*.5); float dicht=smoothstep(.25+.45*ort.z,.45+.45*ort.z,k2.g)*(1.-smoothstep(.72,1.,da)); float bl=step(.965,ort.w)*(1.-k1.b);
        float hh=(.20+.26*fract(ort.w*7.3)+.30*smoothstep(.4,.8,k2.b)*fract(ort.z*5.1))*dicht*(1.-.35*k1.b)*(1.+bl*.35); float a_=ort.z*6.283; vec2 r_=vec2(cos(a_),sin(a_)); float y_=position.y;
        vec3 transformed=vec3(p_.x,gh(p_)-.03,p_.y); float br=(.016+.012*ort.w)*(1.+da*1.6)*mix(1.,(y_>.9?2.6:.55),bl); transformed.xz+=r_*position.x*br*(hh>.03?1.:0.);
        float wi=sin(uZeitV*1.5+p_.x*.22+p_.y*.17)*.5+sin(uZeitV*3.1+p_.x*.9+ort.w*6.)*.2; vec2 bi=vec2(-r_.y,r_.x)*(ort.w-.5)*.55+vec2(.8,.35)*(.18+wi*.22); vec2 we=p_-uSp.xz; float wd=length(we); bi+=we/max(wd,.05)*smoothstep(1.0,.15,wd)*1.4*step(abs(uSp.y-transformed.y),1.2);
        transformed.xz+=bi*hh*y_*y_; transformed.y+=hh*y_*(1.-.25*dot(bi,bi)); 
        vG=mix(mix(vec3(.045,.105,.040),vec3(.20,.30,.075),y_*y_),mix(vec3(.06,.10,.035),vec3(.36,.34,.12),y_*y_),smoothstep(.35,.8,k2.b+(ort.w-.5)*.3)); vG=mix(vG,vG*vec3(.55,.80,.85),k1.b); vG*=.45+.55*k2.r;${S.TAG ? ' { vec2 q=p_; vG=mix(vec3(.150,.430,.055),mix(vec3(.36,.70,.10),vec3(.62,.80,.16),smoothstep(.35,.85,k2.b+(ort.w-.5)*.3)),y_*y_); vG=mix(vG,vG*vec3(.45,.68,.80),k1.b*.8); vG*=.72+.28*k2.r; }' : ''}
        vL=bl*smoothstep(.8,1.,y_); vec3 bf=ort.z<.33?vec3(.95,.55,.85):ort.z<.66?vec3(.55,.75,1.):vec3(1.,.86,.45); vG=mix(vG,bf*.75,vL); vP=transformed;`)
      .replace('#include <project_vertex>', 'vec4 mvPosition=viewMatrix*vec4(transformed,1.); gl_Position=projectionMatrix*mvPosition;')
      .replace('#include <worldpos_vertex>', '#if defined(USE_SHADOWMAP)\nvec4 worldPosition=vec4(transformed,1.);\n#endif')
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal=vec3(0.,1.,0.);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform sampler2D uLicht; varying vec3 vG; varying vec3 vP; varying float vL;${S.RELIEF}`)
      .replace('#include <map_fragment>', 'diffuseColor.rgb=vG;').replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal); vec3 nonPerturbedNormal=normal;')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=diffuseColor.rgb*(lampen(vP,normal,uLicht)+vL*.9+vec3(1.,.55,.3)*pow(max(dot(normalize(vWeg),uSonne),0.),4.)*' + (S.TAG ? '.1' : '.9') + ');');
  });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.receiveShadow = schatten; szene.add(o);
  return { mitte: mitte.value, anteil: a => { g.instanceCount = Math.floor(anzahl * a); } };
}
