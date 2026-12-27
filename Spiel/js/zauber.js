// Funken und Zauber. Jede Figur zaubert mit ihrem Element.
import * as THREE from 'three';
import * as S from './stoffe.js';
import { hoehe, fest, stand } from './gelaende.js';
import { schein, punktHoehe } from './welt.js';
const TAG = S.TAG, N = 1600, zuf = (a = 1) => (Math.random() - .5) * 2 * a;
export class Zauber {
  constructor(szene) {
    this.szene = szene; this.P = new Float32Array(N * 3); this.C = new Float32Array(N * 4); this.G = new Float32Array(N); this.t = Array.from({ length: N }, () => ({ l: 0 })); this.n = 0; this.flug = [];
    const g = this.g = new THREE.BufferGeometry(); for (const [k, a, n] of [['position', this.P, 3], ['farbe', this.C, 4], ['gr', this.G, 1]]) g.setAttribute(k, new THREE.BufferAttribute(a, n).setUsage(THREE.DynamicDrawUsage));
    const o = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: TAG ? THREE.NormalBlending : THREE.AdditiveBlending, uniforms: { uBild: { value: schein }, uPH: punktHoehe }, vertexShader: 'attribute vec4 farbe; attribute float gr; uniform float uPH; varying vec4 vC; void main(){ vC=farbe; vec4 p=viewMatrix*vec4(position,1.); gl_Position=projectionMatrix*p; gl_PointSize=farbe.a<=0.?0.:clamp(gr*uPH/-p.z,1.,uPH*.4); }', fragmentShader: TAG ? 'varying vec4 vC; void main(){ float d=length(gl_PointCoord-.5); float a=smoothstep(.5,.44,d)*min(vC.a*1.6,1.); if(a<.02) discard; gl_FragColor=vec4(mix(vC.rgb,vec3(1.),smoothstep(.36,.12,d)*.65),a);\n#include <colorspace_fragment>\n}' : 'uniform sampler2D uBild; varying vec4 vC; void main(){ gl_FragColor=vec4(vC.rgb*vC.a*texture2D(uBild,gl_PointCoord).a*1.6,1.);\n#include <colorspace_fragment>\n}' })); o.frustumCulled = false; o.renderOrder = 7; szene.add(o);
    const zg = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2); this.zeichen = Array.from({ length: 6 }, () => { const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: TAG ? THREE.NormalBlending : THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8, uniforms: { uF: { value: new THREE.Color() }, uT: { value: 0 }, uArt: { value: 0 } }, vertexShader: 'varying vec2 vU; void main(){ vU=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `varying vec2 vU; uniform vec3 uF; uniform float uT,uArt; float ring(float r,float a,float b){ return smoothstep(b,b*.3,abs(r-a)); } void main(){ float r=length(vU),a=atan(vU.y,vU.x)+uT*1.2; float n=uArt<.5?5.:uArt<1.5?7.:uArt<2.5?8.:6.; float s=ring(r,.93,.022)+ring(r,.74,.014)*.8; float t=abs(fract(a/6.2832*n*4.)-.5); s+=smoothstep(.36,.42,t)*step(.77,r)*step(r,.90)*.7;
        float k=3.14159/n; float b=mod(a,2.*k)-k; float st=uArt<.5?abs(r*cos(b*2.)-.40-.22*cos(b*n)):uArt<1.5?abs(r-.42-.24*cos(b*n+sin(r*9.-uT*3.)*.8)):uArt<2.5?abs(r-.66*abs(cos(b*n*.5))):min(abs(r*sin(b)),abs(abs(r*sin(b))-max(0.,(r-.32)*.75))+step(r,.32)+step(.56,r)); s+=smoothstep(.024,.006,st)*step(r,.70); float an=smoothstep(0.,.25,uT)*smoothstep(3.2,1.6,uT); ${TAG ? 'gl_FragColor=vec4(mix(uF,vec3(1.),.45),clamp(s*1.1+smoothstep(1.,.1,r)*.10,0.,1.)*an*step(r,smoothstep(0.,.45,uT)));' : 'gl_FragColor=vec4(uF*(s*1.2+smoothstep(1.,.1,r)*.12)*an*step(r,smoothstep(0.,.45,uT)),1.);'}\n#include <colorspace_fragment>\n}` }); const o = new THREE.Mesh(zg, m); o.visible = false; o.renderOrder = 6; szene.add(o); return o; }); this.zi = 0;
    this.licht = new THREE.PointLight('#fff', 0, 22, 1.6); szene.add(this.licht); this.lk = 0;
  }
  funke(x, y, z, vx, vy, vz, l, gr, f, ex = {}) { const i = this.n = (this.n + 1) % N, t = this.t[i]; Object.assign(t, { vx, vy, vz, l, l0: l, gr, g: 0, br: .6, dreh: 0 }, ex); this.P.set([x, y, z], i * 3); this.C.set([f.r, f.g, f.b, 1], i * 4); }
  ring(x, y, z, f, art, r = 2.4) { const o = this.zeichen[this.zi = (this.zi + 1) % 6]; o.position.set(x, y + .09, z); o.scale.setScalar(r); o.material.uniforms.uF.value.copy(f); o.material.uniforms.uT.value = 0; o.material.uniforms.uArt.value = ['stern', 'feuer', 'moos', 'eis'].indexOf(art); o.visible = true; }
  wirf(von, ziel, fig, treffer) { this.flug.push({ p: von.clone(), v: ziel.clone().sub(von).normalize().multiplyScalar(26), t: 0, fig, treffer, weit: von.distanceTo(ziel) }); this.blitz(von, fig.f1, 12); }
  blitz(p, f, k) { this.licht.position.copy(p); this.licht.color.copy(f); this.lk = k; }
  knall(p, fig, gross = 1) {
    const { art, f1, f2 } = fig, b = Math.max(hoehe(p.x, p.z), stand(p.x, p.z, p.y).h); this.blitz(p.clone().setY(p.y + .6), f1, 34); this.ring(p.x, b, p.z, f1, art, 2.6 * gross); const y = Math.max(p.y, b + .15);
    for (let i = 0; i < 130 * gross; i++) { const a = Math.random() * 6.28, e = Math.random(), f = Math.random() < .6 ? f1 : f2, c = Math.cos(a), s = Math.sin(a);
      if (art === 'feuer') this.funke(p.x + zuf(.3), y, p.z + zuf(.3), c * e * 4, 1 + Math.random() * 6, s * e * 4, .6 + Math.random() * 1.3, .22 + Math.random() * .5, f, { g: 1.4, br: 1.5 });
      else if (art === 'eis') this.funke(p.x, y, p.z, c * (2 + e * 6), Math.random() * 6, s * (2 + e * 6), 1 + Math.random() * 1.6, .08 + Math.random() * .22, f, { g: -5, br: 1.1 });
      else if (art === 'moos') this.funke(p.x + c * e * 2.4, b + .1, p.z + s * e * 2.4, zuf(.4), .6 + Math.random() * 1.8, zuf(.4), 1.4 + Math.random() * 2.2, .10 + Math.random() * .22, f, { br: .4, dreh: 1.6 });
      else this.funke(p.x, y, p.z, c * (1 + e * 5), Math.random() * 5 - .5, s * (1 + e * 5), 1 + Math.random() * 1.8, .10 + Math.random() * .30, f, { g: -.8, br: 1.6, funkel: 1 }); }
  }
  bewege(dt) {
    const { P, C, G, t: T } = this;
    for (let i = 0; i < N; i++) { const t = T[i]; if (t.l <= 0) { if (C[i * 4 + 3]) C[i * 4 + 3] = 0; continue; } t.l -= dt; const q = Math.max(t.l / t.l0, 0), br = Math.exp(-t.br * dt); t.vy += t.g * dt; t.vx *= br; t.vy *= br; t.vz *= br; if (t.dreh) { const a = t.dreh * dt, x = t.vx; t.vx = x * Math.cos(a) - t.vz * Math.sin(a); t.vz = x * Math.sin(a) + t.vz * Math.cos(a); } P[i * 3] += t.vx * dt; P[i * 3 + 1] += t.vy * dt; P[i * 3 + 2] += t.vz * dt; C[i * 4 + 3] = Math.min(q * 2, 1) * (t.funkel ? .55 + .45 * Math.sin(t.l * 22 + i) : 1); G[i] = t.gr * (.4 + .6 * q); }
    for (const k of ['position', 'farbe', 'gr']) this.g.attributes[k].needsUpdate = true;
    for (let i = this.flug.length; i--;) { const f = this.flug[i], n = Math.max(1, Math.ceil(dt * 60)); let aus = false; for (let k = 0; k < n && !aus; k++) { const d = dt / n; f.t += d; f.p.addScaledVector(f.v, d); f.weit -= 26 * d; const a = f.t * 16; for (let j = 0; j < 3; j++) this.funke(f.p.x + Math.cos(a + j * 2.1) * .16 + zuf(.05), f.p.y + Math.sin(a + j * 2.1) * .16 + zuf(.05), f.p.z + zuf(.08), zuf(.5), zuf(.5) + (f.fig.art === 'feuer' ? .8 : 0), zuf(.5), .35 + Math.random() * .5, .16 + Math.random() * .28, j ? f.fig.f1 : f.fig.f2, { br: 2 }); if (f.weit <= 0 || f.t > 2.2 || (f.t > .08 && fest(f.p.x, f.p.y, f.p.z, .1))) aus = true; } this.blitz(f.p, f.fig.f1, 14); if (aus) { this.flug.splice(i, 1); this.knall(f.p, f.fig); f.treffer?.(f.p); } }
    for (const o of this.zeichen) if (o.visible) { o.material.uniforms.uT.value += dt; if (o.material.uniforms.uT.value > 3.2) o.visible = false; }
    this.lk *= Math.exp(-dt * 4.5); this.licht.intensity = this.lk < .2 ? 0 : this.lk;
  }
}
