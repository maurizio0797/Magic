// Gelaende aus Feldern: weiche Kanten, Klippen, Wasser. Alles wird aus der Karte berechnet.
import * as THREE from 'three';
import * as S from './stoffe.js';
export const STUFE = 1.05;
export const loch = { uLoch: { value: new THREE.Vector4(0, 0, 1, 0) }, uHeld: { value: new THREE.Vector3() } };   // Durchblick zum Spieler
export const LOCH = 'uniform vec4 uLoch; uniform vec3 uHeld;';
export const LOCHT = p => `if(uLoch.w>0.&&${p}.y>uHeld.y+.35&&${p}.z>uHeld.z+(${p}.y>uHeld.y+.95?.1:.62)){ float q_=distance(gl_FragCoord.xy,uLoch.xy)/uLoch.z; vec2 b_=mod(floor(gl_FragCoord.xy),4.); float d_=mod(b_.x*5.+b_.y*7.+floor(b_.x/2.)*3.,16.)/16.; if(q_<.55+d_*.45) discard; }`;
const st = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };

export function hoehen(K) {          // liefert h(x, z) und fuss(x, z)
  const e = (x, y) => { x = Math.max(0, Math.min(K.b - 1, x)); y = Math.max(0, Math.min(K.h - 1, y)); const g = K.g[y * K.b + x]; return g === '~' ? -.95 : g === 'o' || g === 'B' ? -.62 : g === 'b' ? -.95 : K.e[y * K.b + x] * STUFE; };
  const h = (x, z) => { const u = x - .5, v = z - .5, i = Math.floor(u), j = Math.floor(v), a = st(.34, .66, u - i), b = st(.34, .66, v - j); return (e(i, j) * (1 - a) + e(i + 1, j) * a) * (1 - b) + (e(i, j + 1) * (1 - a) + e(i + 1, j + 1) * a) * b; };
  const fuss = (x, z) => { const i = Math.floor(x), j = Math.floor(z), g = K.boden(i, j); if (g === 'b') { const [q] = K.bruecken.find(([a, c]) => i >= a && i < a + 8 && j >= c && j < c + 2); return .06 + .55 * Math.sin(Math.PI * Math.min(1, Math.max(0, (x - q) / 8))); } if (g === 'B') return .05; if (g === 's') return (K.ebene(i, j) + Math.min(1, Math.max(0, j + 1 - z))) * STUFE; if (g === 'o' || g === '~') return -.08; return K.ebene(i, j) * STUFE; };
  return { h, fuss };
}
const texMap = (K, f) => { const d = new Uint8Array(K.b * K.h * 4); for (let i = 0; i < K.b * K.h; i++) d.set(f(K.g[i], i), i * 4); const t = new THREE.DataTexture(d, K.b, K.h); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };

export function baueBoden(K) {
  const gruppe = new THREE.Group(), { h } = hoehen(K), v = b => b ? 255 : 0;
  const t1 = texMap(K, g => [v(g === 'p'), v(g === 'P'), v('~obB'.includes(g)), v(g === 'S')]), t2 = texMap(K, (g, i) => [g === 'w' ? 112 : v(g === '#'), v(g === 'f' || g === 's'), v(g === '"'), K.e[i] * 60]);
  const m = new THREE.MeshStandardMaterial({ roughness: 1 }); m.customProgramCacheKey = () => 'feld';
  S.mitHimmel(m, s => {
    S.stoffUniformen(s); Object.assign(s.uniforms, { uK1: { value: t1 }, uK2: { value: t2 }, uG: { value: new THREE.Vector2(K.b, K.h) } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nprecision highp sampler2DArray; uniform sampler2DArray uF; uniform sampler2D uK1,uK2; uniform vec2 uG; varying vec3 vP; float hell(float l,vec2 p,float b){ return dot(texture(uF,vec3(p,l),b).rgb,vec3(.33)); }')
      .replace('#include <map_fragment>', `
        vec2 p=vP.xz; vec2 w=vec2(rauschen(p*1.7),rauschen(p*1.7+31.))-.5; vec2 w2=vec2(rauschen(p*5.),rauschen(p*5.+17.))-.5; vec2 q=(p+w*.30+w2*.12)/uG; vec4 a=texture2D(uK1,q), b=texture2D(uK2,q);
        vec3 N_=normalize(cross(dFdx(vP),dFdy(vP))); if(N_.y<0.) N_=-N_;
        float ka=mod(floor(p.x)+floor(p.y),2.); float gr=hell(10.,p*.33,1.5); vec3 gras=mix(vec3(.150,.420,.105),vec3(.200,.500,.125),ka*.55+.2*rauschen(p*.35)); gras*=.72+gr*2.3; gras=mix(gras,vec3(.36,.56,.11),smoothstep(.60,.85,rauschen(p*.22+7.))*.4);
        gras=mix(gras,vec3(.060,.235,.085),smoothstep(.25,.75,b.r)*.85); gras=mix(gras,vec3(.110,.400,.095),smoothstep(.3,.7,b.b)*.8);
        float dk=hell(11.,p*.42,1.); vec3 weg=mix(vec3(.56,.385,.20),vec3(.73,.56,.33),smoothstep(.10,.34,dk)); weg*=.94+.10*rauschen(p*3.);
        float pk=hell(6.,p*.42,0.); vec3 pf=mix(vec3(.30,.255,.26),vec3(.64,.58,.52),smoothstep(.06,.42,pk)); pf*=mix(vec3(.94,.95,1.03),vec3(1.05,1.,.92),rauschen(floor(p*2.)*3.1));
        vec3 salz=mix(vec3(.66,.80,.95),vec3(1.,1.,1.),smoothstep(.30,.62,rauschen(p*vec2(1.2,2.4))))*(.92+.12*step(.86,rauschen(p*9.))); float fk=hell(12.,p*.36,0.); vec3 fel=mix(vec3(.30,.27,.29),vec3(.60,.56,.52),smoothstep(.10,.48,fk));
        vec3 c=gras; float fw=max(fwidth(a.r)*1.2,.02);
        float ra=smoothstep(.42,.5,a.r)*(1.-smoothstep(.5,.62,a.r)); c=mix(c,weg,smoothstep(.5-fw,.5+fw,a.r)); c*=1.-.30*ra*(1.-step(.5,a.g)); c=mix(c,fel,smoothstep(.46,.54,b.g)); 
        float rg=smoothstep(.36,.5,a.g)*(1.-smoothstep(.5,.66,a.g)); c=mix(c,pf,smoothstep(.49,.51,a.g)); c*=1.-.34*rg; c=mix(c,salz,smoothstep(.47,.53,a.a));
        float ufer=smoothstep(.30,.46,a.b); c=mix(c,vec3(.86,.74,.47),ufer*(1.-smoothstep(.47,.53,a.g))*step(vP.y,.4)); 
        float hang=1.-smoothstep(.62,.80,N_.y); float oben=fract(vP.y/${STUFE.toFixed(2)}-.001); float lippe=step(oben,.80+.12*sin(p.x*5.+p.y*5.)*.6+.10*(rauschen(p*4.)-.5));
        float sk=hell(12.,vec2((p.x+p.y)*.50,vP.y*.55),.0); vec3 klip=mix(vec3(.21,.125,.10),vec3(.60,.41,.27),smoothstep(.10,.46,sk)); klip*=.55+.55*oben; klip*=.92+.16*step(.5,fract(oben*3.+.4*rauschen(p*3.))); float lv=b.a*4.25, ld=lv-vP.y/${STUFE.toFixed(2)}; if(hang<.5&&vP.y>-.02){ c*=1.-.42*smoothstep(.05,.5,ld); c*=1.+.35*smoothstep(-.28,-.42,ld)*(1.-smoothstep(-.47,-.5,ld)); } if(vP.y>-.02) c=mix(c,klip,hang*lippe); else c=mix(c,vec3(.55,.47,.33),hang*.6);
        c=mix(c,vec3(.10,.36,.52),smoothstep(-.10,-.75,vP.y)*.85); diffuseColor.rgb=c;`);
  });
  const N = 16, tiles = []; for (let cy = 0; cy < K.h; cy += N) for (let cx = 0; cx < K.b; cx += N) tiles.push([cx, cy]);
  for (const [cx, cy] of tiles) {
    const P = [], I = []; const pt = (x, z) => { P.push(x, h(x, z), z); return P.length / 3 - 1; };
    for (let y = cy; y < Math.min(cy + N, K.h); y++) for (let x = cx; x < Math.min(cx + N, K.b); x++) {
      const k = (a, b) => { const g = K.boden(a, b); return g === '~' || g === 'b' ? -9 : g === 'o' || g === 'B' ? -8 : K.ebene(a, b); }; let flach = true; const e = k(x, y); for (let b = -1; b <= 1 && flach; b++) for (let a = -1; a <= 1; a++) if (k(x + a, y + b) !== e) { flach = false; break; }
      const n = flach ? 1 : 6, z = P.length / 3; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) pt(x + i / n, y + j / n);
      for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = z + j * (n + 1) + i, b = a + 1, c = a + n + 1, d = c + 1; I.push(a, c, b, b, c, d); }
    }
    const nr = new Float32Array(P.length), E = .04; for (let i = 0; i < P.length; i += 3) { const x = P[i], z = P[i + 2], dx = (h(x - E, z) - h(x + E, z)) / (2 * E), dz = (h(x, z - E) - h(x, z + E)) / (2 * E), l = Math.hypot(dx, 1, dz); nr[i] = dx / l; nr[i + 1] = 1 / l; nr[i + 2] = dz / l; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nr, 3)); g.setIndex(I); const o = new THREE.Mesh(g, m); o.receiveShadow = true; o.castShadow = false; gruppe.add(o);
  }
  // Wasser
  const wm = new THREE.ShaderMaterial({ transparent: true, uniforms: { ...S.himmelUniformen, uK1: { value: t1 }, uG: { value: new THREE.Vector2(K.b, K.h) } }, vertexShader: 'varying vec3 vP; void main(){ vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 vP; uniform sampler2D uK1; uniform vec2 uG; ${S.HIMMEL} void main(){ vec2 p=vP.xz; float a=texture2D(uK1,p/uG+(vec2(rauschen(p*1.7),rauschen(p*1.7+31.))-.5)*.3/uG).b; if(a<.28) discard; float fl=smoothstep(56.,57.5,p.x)*(1.-smoothstep(66.,68.,p.x)); vec2 s=vec2(0.,uZeit*mix(.10,.75,fl));
      vec2 u=p*vec2(1.5,.8)+s; float n=rauschen(u*1.1+rauschen(u*2.+uZeit*.2)*1.2); float n2=rauschen(p*vec2(2.6,1.5)+s*1.7+9.); vec3 c=mix(vec3(.050,.330,.760),vec3(.130,.560,.930),smoothstep(.25,.75,n)); c=mix(c,vec3(.36,.78,1.),smoothstep(.62,.66,n2)*.55); c=mix(c,vec3(.95,1.,1.),smoothstep(.835,.86,n2*.6+n*.45)*.8); 
      float w=.5+.5*sin(uZeit*1.6+rauschen(p*1.4)*6.); float rand=smoothstep(.53+.06*w,.49+.06*w,a); c=mix(c,vec3(.62,.92,1.),smoothstep(.86,.6,a)*.45); c=mix(c,vec3(1.),rand); gl_FragColor=vec4(c,mix(.86,.95,rand));
      #include <colorspace_fragment>
      }`.replace('#include <colorspace_fragment>', '') });
  if (K.g.some(g => g === '~' || g === 'o')) { const P = [], I = []; for (let y = 0; y < K.h; y++) for (let x = 0; x < K.b; x++) { let nah = false; for (let b = -1; b <= 1 && !nah; b++) for (let a = -1; a <= 1; a++) if ('~obB'.includes(K.boden(x + a, y + b))) { nah = true; break; } if (!nah || K.ebene(x, y) > 0) continue; const z = P.length / 3; P.push(x, -.2, y, x + 1, -.2, y, x, -.2, y + 1, x + 1, -.2, y + 1); I.push(z, z + 2, z + 1, z + 1, z + 2, z + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); const o = new THREE.Mesh(g, wm); o.renderOrder = 1; gruppe.add(o); }
  return gruppe;
}
