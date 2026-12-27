// Kamera, Licht, runde Blende und der alte gruene Bildschirm.
import * as THREE from 'three';
import * as S from './stoffe.js';
const LICHT = { titel: [[.66, .61, .78], [.36, .39, .22]], draussen: [[.46, .43, .70], [.56, .57, .32]], drinnen: [[.66, .57, .70], [.38, .42, .26]], hoehle: [[.36, .33, .62], [.30, .28, .26]] };   // Schattenfarbe, Sonne
export class Bild {
  constructor(canvas, pc, fest) {
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: fest }); this.pc = pc; r.toneMapping = THREE.NoToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.BasicShadowMap; r.autoClear = false;
    this.sz = new THREE.Scene(); this.kam = new THREE.PerspectiveCamera(28, 1, 1, 90); this.blick = new THREE.Vector3(); this.nah = 1; this.wackel = 0; this.kipp = .80; this.vor = new THREE.Vector2();
    const s = this.sonne = new THREE.DirectionalLight('#fff', Math.PI); s.castShadow = true; s.shadow.mapSize.setScalar(pc ? 2048 : 1536); Object.assign(s.shadow.camera, { near: 1, far: 80 }); s.shadow.bias = -.0012; s.shadow.normalBias = .05; this.himmel = new THREE.AmbientLight('#fff', Math.PI); this.sz.add(s, s.target, this.himmel); this.licht('draussen');
    const u = this.u = { t: { value: null }, uB: { value: new THREE.Vector2() }, uIris: { value: new THREE.Vector4(.5, .5, 2, 0) }, uDunkel: { value: 0 }, uPix: { value: new THREE.Vector2(160, 144) } }, vs = 'varying vec2 vU; void main(){ vU=uv; gl_Position=vec4(position.xy,0.,1.); }', kopf = 'varying vec2 vU; uniform sampler2D t; uniform vec2 uB,uPix; uniform float uDunkel; uniform vec4 uIris;';
    this.pm = new THREE.ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false, vertexShader: vs, fragmentShader: `${kopf} void main(){ vec2 a=vec2(uB.x/uB.y,1.),z=(floor(vU*uPix)+.5)/uPix; vec3 c=texture2D(t,z).rgb; float d=length((z-uIris.xy)*a); float l=pow(max(dot(c,vec3(.42,.52,.06)),0.),.60)*1.02; vec2 k=mod(floor(vU*uPix),2.); float m=(k.x+k.y*2.-k.x*k.y*2.)/4.-.25; if(uDunkel>.01) l*=smoothstep(.55*(1.4-uDunkel),.12,d)*.9+.1*(1.-uDunkel); l+=m*.055; float n=floor(clamp(l,0.,.999)*4.); if(d>uIris.z) n=0.; vec3 g=n<.5?vec3(.018,.060,.020):n<1.5?vec3(.055,.155,.050):n<2.5?vec3(.265,.420,.040):vec3(.480,.600,.050); vec2 f=fract(vU*uPix); float gi=min(uB.y/uPix.y,8.); g*=gi>2.9?1.-.09*(1.-step(1./gi,f.x)*step(1./gi,f.y)):1.; gl_FragColor=vec4(g,1.);\n#include <colorspace_fragment>\n}` });
    this.bm = new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false, vertexShader: vs, fragmentShader: `${kopf} void main(){ vec2 a=vec2(uB.x/uB.y,1.); float d=length((vU-uIris.xy)*a),w=1.5/uB.y; float s=uDunkel*(smoothstep(.30,.304,d)*.22+smoothstep(.40,.404,d)*.26+smoothstep(.52,.524,d)*.26); float z=smoothstep(uIris.z-w,uIris.z+w,d); gl_FragColor=vec4(mix(vec3(.05,.02,.13),vec3(.095,.045,.19),z),max(s,z)); }` });
    const voll = m => { const q = new THREE.Scene(); q.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m)); return q; }; this.ps = voll(this.pm); this.bs = voll(this.bm); this.pk = new THREE.Camera(); this.alt = false; this.pr = Math.min(devicePixelRatio, pc ? 2 : 2.2);
  }
  licht(n) { const [a, b] = LICHT[n]; this.himmel.color.setRGB(...a); this.sonne.color.setRGB(...b); }
  masse(w, h) { this.w = w; this.h = h; this.r.setPixelRatio(this.pr); this.r.setSize(w, h, false); this.neuesZiel(); this.kam.aspect = w / h; this.kam.updateProjectionMatrix(); }
  neuesZiel() { const k = 144 / Math.min(this.w / 1.11, this.h), pw = Math.round(this.w * k), ph = Math.round(this.h * k), B = this.u.uB.value.set(Math.round(this.w * this.pr), Math.round(this.h * this.pr)); this.u.uPix.value.set(pw, ph); this.rt?.dispose(); this.rt = this.alt ? new THREE.WebGLRenderTarget(pw * 2, ph * 2, { type: THREE.HalfFloatType }) : null; this.u.t.value = this.rt?.texture || null; S.punktHoehe.value = (this.rt?.height || B.y) / (2 * Math.tan(this.kam.fov * Math.PI / 360)); }
  retro(v) { this.alt = v; this.neuesZiel(); }
  // Wie viele Meter sieht man? Hochkant schmaler, quer breiter
  get felder() { return Math.min(20, 10.4 * this.w / this.h); }
  // p = Ziel. Die Kamera schaut ein wenig voraus und zieht weich nach.
  richte(p, dt, vx = 0, vz = 0) {
    const f = this.felder * this.nah, a = this.w / this.h, d = f / (2 * Math.tan(this.kam.fov * Math.PI / 360) * a), k = dt ? 1 - Math.exp(-dt * 7) : 1, k2 = dt ? 1 - Math.exp(-dt * 2.2) : 1, b = this.blick; this.vor.x += (vx - this.vor.x) * k2; this.vor.y += (vz - this.vor.y) * k2; V.set(p.x + this.vor.x, p.y, p.z + this.vor.y); b.lerp(V, k); if (dt) this.wackel *= Math.exp(-dt * 6); const s = this.wackel > .01 ? Math.sin(S.zeit.value * 55) * this.wackel * .07 : 0;
    this.kam.position.set(b.x + s, b.y + .6 + Math.sin(this.kipp) * d, b.z + Math.cos(this.kipp) * d); this.kam.lookAt(b.x + s, b.y + .6, b.z - .1); this.kam.far = d + 60; this.kam.near = Math.max(.5, d - 20); this.kam.updateProjectionMatrix(); this.kam.updateMatrixWorld();
    const g = Math.ceil(Math.max(9, f * .66)), c = this.sonne.shadow.camera; if (c.right !== g) { c.left = -g; c.right = g; c.top = g; c.bottom = -g; c.updateProjectionMatrix(); } const e = 2 * g / this.sonne.shadow.mapSize.x * 8, X = Math.round(b.x / e) * e, Z = Math.round(b.z / e) * e; this.sonne.target.position.set(X, 0, Z - 1); this.sonne.position.set(X, 0, Z - 1).addScaledVector(S.SONNE, 40); return { b: f / 2, t: f / a / 2 / Math.sin(this.kipp) * 1.15 };
  }
  mitte(p) { V.set(p.x, p.y + .75, p.z).project(this.kam); this.u.uIris.value.x = V.x * .5 + .5; this.u.uIris.value.y = V.y * .5 + .5; }
  male() { const r = this.r; if (this.alt) { r.setRenderTarget(this.rt); r.clear(); r.render(this.sz, this.kam); r.setRenderTarget(null); r.clear(); r.render(this.ps, this.pk); return; } r.setRenderTarget(null); r.clear(); r.render(this.sz, this.kam); if (this.u.uIris.value.z < 3 || this.u.uDunkel.value > 0) r.render(this.bs, this.pk); }
}
const V = new THREE.Vector3();
