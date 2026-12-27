// Funken, Zauberkreise und Lichtblitze.
import * as THREE from 'three';
import { punktHoehe } from './stoffe.js';
const N = 1600;
export class Zauber {
  constructor(szene) {
    this.szene = szene; this.P = new Float32Array(N * 3); this.C = new Float32Array(N * 4); this.G = new Float32Array(N); this.t = Array.from({ length: N }, () => ({ l: 0 })); this.n = 0;
    const g = this.g = new THREE.BufferGeometry(); for (const [k, a, n] of [['position', this.P, 3], ['farbe', this.C, 4], ['gr', this.G, 1]]) g.setAttribute(k, new THREE.BufferAttribute(a, n).setUsage(THREE.DynamicDrawUsage));
    const o = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uPH: punktHoehe }, vertexShader: 'attribute vec4 farbe; attribute float gr; uniform float uPH; varying vec4 vC; void main(){ vC=farbe; vec4 p=viewMatrix*vec4(position,1.); gl_Position=projectionMatrix*p; gl_PointSize=farbe.a<=0.?0.:clamp(gr*uPH/-p.z,1.,uPH*.4); }', fragmentShader: 'varying vec4 vC; void main(){ float d=length(gl_PointCoord-.5); float a=smoothstep(.5,.44,d)*min(vC.a*1.6,1.); if(a<.02) discard; gl_FragColor=vec4(mix(vC.rgb,vec3(1.),smoothstep(.36,.12,d)*.65),a);\n#include <colorspace_fragment>\n}' })); o.frustumCulled = false; o.renderOrder = 7; szene.add(o);
    const zg = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2); this.zeichen = Array.from({ length: 6 }, () => { const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8, uniforms: { uF: { value: new THREE.Color() }, uT: { value: 0 }, uArt: { value: 0 } }, vertexShader: 'varying vec2 vU; void main(){ vU=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `varying vec2 vU; uniform vec3 uF; uniform float uT,uArt; float ring(float r,float a,float b){ return smoothstep(b,b*.3,abs(r-a)); } void main(){ float r=length(vU),a=atan(vU.y,vU.x)+uT*1.2; float n=uArt<.5?5.:uArt<1.5?7.:uArt<2.5?8.:6.; float s=ring(r,.93,.022)+ring(r,.74,.014)*.8; float t=abs(fract(a/6.2832*n*4.)-.5); s+=smoothstep(.36,.42,t)*step(.77,r)*step(r,.90)*.7;
        float k=3.14159/n; float b=mod(a,2.*k)-k; float st=uArt<.5?abs(r*cos(b*2.)-.40-.22*cos(b*n)):uArt<1.5?abs(r-.42-.24*cos(b*n+sin(r*9.-uT*3.)*.8)):uArt<2.5?abs(r-.66*abs(cos(b*n*.5))):min(abs(r*sin(b)),abs(abs(r*sin(b))-max(0.,(r-.32)*.75))+step(r,.32)+step(.56,r)); s+=smoothstep(.024,.006,st)*step(r,.70); float an=smoothstep(0.,.25,uT)*smoothstep(3.2,1.6,uT); gl_FragColor=vec4(mix(uF,vec3(1.),.45),clamp(s*1.1+smoothstep(1.,.1,r)*.10,0.,1.)*an*step(r,smoothstep(0.,.45,uT)));\n#include <colorspace_fragment>\n}` }); const o = new THREE.Mesh(zg, m); o.visible = false; o.renderOrder = 6; szene.add(o); return o; }); this.zi = 0;
    this.licht = new THREE.PointLight('#fff', 0, 22, 1.6); szene.add(this.licht); this.lk = 0;
  }
  funke(x, y, z, vx, vy, vz, l, gr, f, ex = {}) { const i = this.n = (this.n + 1) % N, t = this.t[i]; Object.assign(t, { vx, vy, vz, l, l0: l, gr, g: 0, br: .6, dreh: 0 }, ex); this.P.set([x, y, z], i * 3); this.C.set([f.r, f.g, f.b, 1], i * 4); }
  ring(x, y, z, f, art, r = 2.4) { const o = this.zeichen[this.zi = (this.zi + 1) % 6]; o.position.set(x, y + .09, z); o.scale.setScalar(r); o.material.uniforms.uF.value.copy(f); o.material.uniforms.uT.value = 0; o.material.uniforms.uArt.value = ['stern', 'feuer', 'moos', 'eis'].indexOf(art); o.visible = true; }
  blitz(p, f, k) { this.licht.position.copy(p); this.licht.color.copy(f); this.lk = k; }
  bewege(dt) {
    const { P, C, G, t: T } = this;
    for (let i = 0; i < N; i++) { const t = T[i]; if (t.l <= 0) { if (C[i * 4 + 3]) C[i * 4 + 3] = 0; continue; } t.l -= dt; const q = Math.max(t.l / t.l0, 0), br = Math.exp(-t.br * dt); t.vy += t.g * dt; t.vx *= br; t.vy *= br; t.vz *= br; if (t.dreh) { const a = t.dreh * dt, x = t.vx; t.vx = x * Math.cos(a) - t.vz * Math.sin(a); t.vz = x * Math.sin(a) + t.vz * Math.cos(a); } P[i * 3] += t.vx * dt; P[i * 3 + 1] += t.vy * dt; P[i * 3 + 2] += t.vz * dt; C[i * 4 + 3] = Math.min(q * 2, 1) * (t.funkel ? .55 + .45 * Math.sin(t.l * 22 + i) : 1); G[i] = t.gr * (.4 + .6 * q); }
    for (const k of ['position', 'farbe', 'gr']) this.g.attributes[k].needsUpdate = true;
    for (const o of this.zeichen) if (o.visible) { o.material.uniforms.uT.value += dt; if (o.material.uniforms.uT.value > 3.2) o.visible = false; }
    this.lk *= Math.exp(-dt * 4.5); this.licht.intensity = this.lk < .2 ? 0 : this.lk;
  }
}
