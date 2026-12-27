// Der gemalte Boden: Wiese, Wege, Pflaster, Wasser und Klippen. Alle Raender sind weiche Linien, keine Kaestchen.
import * as THREE from 'three';
import { WERKZEUG, mitWerkzeug } from './stoffe.js';
import { STUFE, gegend } from './karte.js';
const f3 = h => { const c = new THREE.Color(h); return `vec3(${[c.r, c.g, c.b].map(v => v.toFixed(4))})`; }, weich = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
function felderBild(l) { const [a] = l, n = a.b * a.h, d = new Uint16Array(n * 4), H = THREE.DataUtils.toHalfFloat; for (let i = 0; i < n; i++) for (let k = 0; k < 4; k++) d[i * 4 + k] = H(l[k] ? l[k].d[i] : 0); const t = new THREE.DataTexture(d, a.b, a.h, THREE.RGBAFormat, THREE.HalfFloatType); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t; }
export function baueBoden(K) {
  const gruppe = new THREE.Group(), { b: W, h: H } = K, br = { b: K.weg.b, h: K.weg.h, d: Float32Array.from(K.weg.d, (_, i) => K.breite(i % K.weg.b / 4, Math.floor(i / K.weg.b) / 4)) };
  // Wiesenton je Meter: rosa, herbstlich, magisch oder tiefgruen, je nach Gegend
  const tb = W * 2, th = H * 2, td = new Uint8Array(tb * th * 4), c = new THREE.Color(), T = { basis: '#86d65a', rosa: '#a4df72', herbst: '#c9d455', magie: '#6fd9a0', tief: '#5fc46a' }; for (const k in T) T[k] = new THREE.Color(T[k]);
  for (let j = 0; j < th; j++) for (let i = 0; i < tb; i++) { const x = (i + .5) / 2, z = (j + .5) / 2, g = gegend(x, z); c.copy(T.basis); for (const k in g) c.lerp(T[k], g[k] * .9); const w = weich(-.6, 2.2, K.licht.an(x, z)); c.lerp(T.tief, w * .55).multiplyScalar(1 - w * .10); td.set([Math.sqrt(c.r) * 255, Math.sqrt(c.g) * 255, Math.sqrt(c.b) * 255, Math.max(0, Math.min(1, .5 + K.hoch.an(x, z) * .4)) * 255], (j * tb + i) * 4); }
  const tt = new THREE.DataTexture(td, tb, th); tt.magFilter = tt.minFilter = THREE.LinearFilter; tt.needsUpdate = true;
  const u = { uA: { value: felderBild([K.weg, K.platz, K.wasser, K.salz]) }, uB: { value: felderBild([...K.stufen, br]) }, uC: { value: tt }, uG: { value: new THREE.Vector2(K.weg.b, K.weg.h) }, uW: { value: new THREE.Vector2(W, H) } };
  const m = new THREE.MeshLambertMaterial(); m.customProgramCacheKey = () => 'boden';
  m.onBeforeCompile = s => {
    mitWerkzeug(s); Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${WERKZEUG}
      uniform sampler2D uA,uB,uC; uniform vec2 uG,uW; varying vec3 vP; vec2 zu(vec2 p){ return (p*4.+.5)/uG; }
      float strecke(vec2 p,vec2 a,vec2 b){ vec2 q=p-a,r=b-a; return length(q-r*clamp(dot(q,r)/dot(r,r),0.,1.)); }`)
      .replace('#include <map_fragment>', `
      vec2 p=vP.xz; vec4 A=texture2D(uA,zu(p)),B=texture2D(uB,zu(p)),C=texture2D(uC,p/uW); vec4 r1=rau4(p*.34),r2=rau4(p*1.45+5.); float r3=rau(p*4.7+2.)-.5;
      // Wiese: drei ruhige Toene, dazu kleine gezeichnete Halme
      vec3 ton=C.rgb*C.rgb, c=ton; float f1=r1.r*.72+r2.g*.28, f2=r1.b*.72+r2.r*.28; c=mix(c,ton*vec3(.80,.90,.78),kante(.41-f1)); c=mix(c,ton*vec3(1.20,1.09,.86),kante(f2-.61)); c=mix(c,ton*vec3(.62,.80,.66),kante(.5-C.a));
      { vec2 z=p*1.25,i=floor(z),f=fract(z)-.5; float h=hz(i); if(h>.58){ f-=(vec2(hz(i+3.),hz(i+8.))-.5)*.55; f.y=-f.y; float d=min(strecke(f,vec2(0.,-.07),vec2(.01,.11)),min(strecke(f,vec2(-.04,-.07),vec2(-.11,.06)),strecke(f,vec2(.04,-.07),vec2(.12,.05)))); c=mix(c,h>.8?ton*vec3(1.32,1.16,.86):ton*vec3(.62,.78,.62),1.-kante(d-.022)); } }
      // Weg
      float d=A.x+r3*.10, dn=texture2D(uA,zu(p-vec2(0.,.13))).x+r3*.10; vec3 w=${f3('#f3d596')}; w=mix(w,${f3('#e9c37e')},kante(.40-f2)); w=mix(w,${f3('#fbe6b4')},kante(f1-.62)); w=mix(w,${f3('#dcae6a')},kante(d+.20+r3*.12)*.55);
      { vec2 z=p*1.7,i=floor(z),f=fract(z)-.5; float h=hz(i+11.); if(h>.72){ f-=(vec2(hz(i+4.),hz(i+6.))-.5)*.5; float q=length(f*vec2(1.,1.35))-.05-.06*hz(i+2.); w=mix(w,${f3('#b98a55')},1.-kante(q-.022)); w=mix(w,h>.86?${f3('#fff3d2')}:${f3('#d8c2b0')},1.-kante(q)); } }
      w=mix(w,${f3('#a8743f')},kante(dn)); float wm=1.-kante(d); c=mix(c,w,wm); c=mix(c,${f3('#8a5b34')},strich(d,.022)*(.35+.65*kante(r2.b-.36)));
      // Marktplatz: runde Steine in Kreisen um den Brunnen
      { float e=A.y+r3*.05; if(e<.3){ vec2 q=p-vec2(40.5,52.4); float R=length(q)/.60,z=floor(R),n=max(6.,floor(6.2832*(z+.5)*.60/.80)),a=(atan(q.y,q.x)/6.2832+.5)*n; a=mod(a+hz(vec2(z,1.)),n); vec2 k=vec2(floor(a),z); float bl=6.2832*(z+.5)*.60/n; vec2 s=abs(vec2((fract(a)-.5)*bl,(fract(R)-.5)*.60))-(vec2(bl,.60)*.5-.155); float g=length(max(s,0.))+min(max(s.x,s.y),0.)-.115; float h=hz(k+2.);
        vec3 st=h<.30?${f3('#f2e4d2')}:h<.55?${f3('#e8d3c2')}:h<.8?${f3('#dccbcf')}:${f3('#f8eedd')}; if(z==5.||z==10.) st=mod(k.x,2.)<.5?${f3('#f0a58c')}:${f3('#8fb8e8')}; if(z==15.) st=${f3('#cdb6e0')}; st=mix(st,st*vec3(.86,.82,.92),kante(g+.055)); vec3 pf=mix(st,${f3('#b39a9c')},kante(g)); float en=texture2D(uA,zu(p-vec2(0.,.13))).y+r3*.05; pf=mix(pf,${f3('#8f7480')},kante(en)); c=mix(c,pf,1.-kante(e)); c=mix(c,${f3('#6a4a58')},strich(e,.024)*.9*step(.0,d)); } }
      // Salz
      if(A.w<.4){ float e=A.w+r3*.16; vec3 s=mix(${f3('#ffffff')},${f3('#d8f0ff')},kante(f1-.52)); s=mix(s,${f3('#b8dcf6')},kante(e+.22+r3*.2)*.8); vec2 z=p*vec2(1.1,2.2),i=floor(z),f=fract(z)-.5; float h=hz(i+21.); if(h>.7) s=mix(s,${f3('#a4c8ec')},strich(f.y+sin(f.x*6.)*.08,.05)*step(abs(f.x),.34)); c=mix(c,s,1.-kante(e)); c=mix(c,${f3('#7a94b8')},strich(e,.022)*.8); }
      // Klippen: Fels mit Tuschestrichen, oben haengt Gras darueber
      float kl=0.; if(B.w<1.){ float x=p.x+p.y*.35; for(int i=0;i<3;i++){ float L=i==0?B.x:i==1?B.y:B.z, t=-L/B.w; if(L>.2||t>1.5) continue; float hg=.70-.13*abs(sin(x*3.1+sin(x*1.3)*1.2))-.05*r3-.85*smoothstep(.34,.95,B.w); if(hg<.02) continue; vec3 k=mix(${f3('#d9a27a')},${f3('#c58a68')},kante(rau(vec2(x*1.1,t*1.6+float(i)*5.))-.5)); k=mix(k,${f3('#a96f5c')},kante(.26-t+r3*.12)); float r5=rau(vec2(x*2.6,t*2.+9.)); k=mix(k,${f3('#7a4650')},strich(r5-.5,.030)*step(.12,t)); k=mix(k,${f3('#f0c49a')},kante(.055-abs(t-hg+.16))*.0);
          float in_=kante(t)*(1.-kante(t-hg)); c=mix(c,k,in_); kl=max(kl,in_); c=mix(c,ton*vec3(.60,.76,.60),in_*kante(t-hg+.10)); c=mix(c,${f3('#3a2046')},max(strich(L,.028),strich(t-hg,.035)*kante(t))*.92); } }
      // Wasser: Farbbaender, Schaumlinien, Uferkante
      if(A.z<.5){ float t=uZeit; vec2 wo=vec2(rau(p*.8+vec2(t*.16,t*.10)),rau(p*.8+vec2(17.-t*.13,t*.12)))-.5; float e=A.z+r3*.05, ew=A.z+(wo.x+wo.y)*.22; float ufer=texture2D(uA,zu(p-vec2(0.,.42))).z+r3*.06; bool fluss=p.x>54.&&p.x<68.;
        vec3 s=${f3('#5cc6f6')}; s=mix(s,${f3('#3fb0f0')},kante(-.62-ew)); s=mix(s,${f3('#2f97e4')},kante(-1.55-ew-wo.x*.5)); vec2 fl=fluss?vec2(0.,-t*.85):vec2(t*.10,0.); vec2 q=(p+fl)*vec2(fluss?1.5:.95,fluss?.55:1.5)+wo*.7; float n=rau(q*1.0+3.); s=mix(s,${f3('#8adcff')},kante(.035-abs(n-.5))*.75); s=mix(s,vec3(1.),kante(rau(q*vec2(1.25,1.0)+11.)-.86)*.9);
        float ufe=min(-ew,-ufer+(wo.x)*.1); s=mix(s,${f3('#b8ecff')},kante(.30+.05*sin(t*1.3+p.x)-ufe)*.8); s=mix(s,vec3(1.),kante(.105+.03*sin(t*1.7+p.y*1.4+p.x)-ufe)); float ri=fract(ufe*1.15-t*.16); s=mix(s,vec3(1.),kante(.045-abs(ri-.5))*kante(ufe-.38)*(1.-kante(ufe-.95))*kante(r2.a-.45)*.9);
        vec3 bank=mix(${f3('#c08a5e')},${f3('#9a6448')},kante(ufer-.16)*1.); s=mix(s,bank,kante(ufer)); s=mix(s,${f3('#4a2c4a')},strich(ufer,.022)*.85); c=mix(c,${f3('#f7e2a8')},(1.-kante(A.z-.20+r3*.16))*(1.-kl)*step(.02,d)); c=mix(c,s,1.-kante(e)); c=mix(c,${f3('#3a2046')},strich(e,.026)); }
      // Wolkenschatten ziehen vorbei
      float wk=rau(p*.075+uZeit*vec2(.030,.012))*.8+rau(p*.22+uZeit*vec2(.05,.02))*.2; c*=mix(vec3(1.),vec3(.80,.82,.95),smoothstep(.595,.62,wk)); diffuseColor.rgb=c;`).replace('#include <normal_fragment_maps>', `{ vec3 n_=inverseTransformDirection(normal,viewMatrix); normal=normalize((viewMatrix*vec4(mix(vec3(0.,1.,0.),n_,kl),0.)).xyz); }`);
  };
  const N = 16, e = .06; for (let cz = 0; cz < H; cz += N) for (let cx = 0; cx < W; cx += N) {
    const P = [], R = [], I = []; for (let z = cz; z < Math.min(cz + N, H); z++) for (let x = cx; x < Math.min(cx + N, W); x++) {
      const w = K.breite(x + .5, z + .5), eben = K.stufen.every(s => { const d = s.an(x + .5, z + .5); return d > .8 || d < -(w > .32 ? 3.6 : w) - .8; }), n = eben ? 1 : 6, q = P.length / 3, h0 = eben ? K.hoehe(x + .5, z + .5) : 0;
      for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const X = x + i / n, Z = z + j / n; P.push(X, eben ? h0 : K.hoehe(X, Z), Z); if (eben) R.push(0, 1, 0); else { const a = (K.hoehe(X - e, Z) - K.hoehe(X + e, Z)) / (2 * e), b = (K.hoehe(X, Z - e) - K.hoehe(X, Z + e)) / (2 * e), l = Math.hypot(a, 1, b); R.push(a / l, 1 / l, b / l); } }
      for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = q + j * (n + 1) + i; I.push(a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(R, 3)); g.setIndex(I); const o = new THREE.Mesh(g, m); o.receiveShadow = true; gruppe.add(o); }
  // Rand der Welt: dunkler Wald
  const rand = new THREE.Mesh(new THREE.PlaneGeometry(260, 260).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#3c9a5c' })); rand.position.set(W / 2, -.05, H / 2); gruppe.add(rand); return gruppe;
}
export { STUFE };
