// Kamera, Licht und Nachbearbeitung: Miniatur-Look, Farbwelle, Blende und der alte gruene Bildschirm.
import * as THREE from 'three';
import * as S from '../stoffe.js';
import { loch } from './boden.js';
import { punktHoehe } from '../welt.js';
export class Bild {
  constructor(canvas, pc, fest) {
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: fest }); this.pc = pc; r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.02; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
    this.sz = new THREE.Scene(); this.sz.fog = new THREE.Fog(0, 1, 2); this.kam = new THREE.PerspectiveCamera(26, 1, 1, 90); this.ziel = new THREE.Vector3(); this.blick = new THREE.Vector3(); this.nah = 1; this.wackel = 0; this.kipp = .84;
    const s = this.sonne = new THREE.DirectionalLight('#fff0d0', 3.0); s.castShadow = true; s.shadow.mapSize.setScalar(pc ? 2048 : 1024); Object.assign(s.shadow.camera, { left: -15, right: 15, top: 15, bottom: -15, near: 1, far: 70 }); s.shadow.bias = -.0006; s.shadow.normalBias = .04; this.himmel = new THREE.HemisphereLight('#dcecff', '#b0c890', 1.7); this.sz.add(s, s.target, this.himmel);
    this.lampe = new THREE.PointLight('#ffe2a8', 0, 9, 1.2); this.sz.add(this.lampe);
    const u = this.u = { t: { value: null }, uB: { value: new THREE.Vector2() }, uRetro: { value: 0 }, uFarbe: { value: 1 }, uWelle: { value: new THREE.Vector4(0, 0, 0, 1) }, uIris: { value: new THREE.Vector4(.5, .5, 2, 0) }, uBlitz: { value: 0 }, uDunkel: { value: 0 }, uZeit: S.zeit, uPix: { value: new THREE.Vector2(160, 144) } };
    this.pm = new THREE.ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 vU; void main(){ vU=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: `varying vec2 vU; uniform sampler2D t; uniform vec2 uB,uPix; uniform float uRetro,uFarbe,uBlitz,uDunkel,uZeit; uniform vec4 uWelle,uIris;
      void main(){ vec2 a=vec2(uB.x/uB.y,1.); vec3 c;
        if(uRetro>.5){ vec2 z=(floor(vU*uPix)+.5)/uPix; c=texture2D(t,z).rgb; float d=length((z-uIris.xy)*a); float l=pow(max(dot(c,vec3(.50,.60,-.12)),0.),.66)*1.06; vec2 k=mod(floor(vU*uPix),2.); float m=(k.x+k.y*2.-k.x*k.y*2.)/4.-.25; if(uDunkel>.01) l*=smoothstep(.55*(1.4-uDunkel),.12,d)*.9+.1*(1.-uDunkel); l+=m*.055; float n=floor(clamp(l,0.,.999)*4.); if(d>uIris.z) n=0.; if(uBlitz>.4) n=3.; vec3 g=n<.5?vec3(.018,.060,.020):n<1.5?vec3(.055,.155,.050):n<2.5?vec3(.265,.420,.040):vec3(.480,.600,.050); vec2 f=fract(vU*uPix); float gi=min(uB.y/uPix.y,8.); g*=gi>2.9?1.-.09*(1.-step(1./gi,f.x)*step(1./gi,f.y)):1.; gl_FragColor=vec4(g,1.);
          #include <colorspace_fragment>
          return; }
        float y=abs(vU.y-.47); float w=smoothstep(.27,.54,y)*.0062; c=texture2D(t,vU).rgb; if(w>.0004){ vec3 s=c; float n=1.; for(int i=0;i<8;i++){ float q=float(i)*2.4; vec2 o=vec2(cos(q),sin(q))*sqrt((float(i)+.7)/8.)*w/a; s+=min(texture2D(t,vU+o).rgb,vec3(2.)); n+=1.; } c=s/n; }
        float g=dot(c,vec3(.27,.60,.13)); float r=length((vU-uWelle.xy)*a); float in_=smoothstep(uWelle.z,uWelle.z-.10,r); float f=mix(uFarbe,1.,in_*step(.001,uWelle.z)); vec3 matt=mix(vec3(g),c,.45)*vec3(.90,.94,1.04)*.90; c=mix(matt,mix(vec3(g),c,1.04),f); c+=uWelle.w*vec3(1.,.85,.45)*smoothstep(.09,0.,abs(r-uWelle.z))*step(.001,uWelle.z);
        float v=length((vU-.5)*vec2(1.,.92)); c*=1.-.28*smoothstep(.42,.80,v); if(uDunkel>.01){ float d=length((vU-uIris.xy)*a); c*=mix(1.,.025+smoothstep(.42,.06,d),uDunkel); }
        float d=length((vU-uIris.xy)*a); c=mix(c,vec3(.010,.006,.020),smoothstep(uIris.z-.004,uIris.z+.004,d)); c=mix(c,vec3(1.,.97,.88),uBlitz); gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
    this.ps = new THREE.Scene(); this.ps.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.pm)); this.pk = new THREE.Camera(); this.rt = null; this.pr = Math.min(devicePixelRatio, pc ? 1.75 : 2);
    const pm = new THREE.PMREMGenerator(r), hs = new THREE.Scene(); hs.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 vD; void main(){ vD=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec3 vD; void main(){ vec3 d=normalize(vD); vec3 c=mix(vec3(.62,.80,.95),vec3(.30,.58,.95),clamp(d.y*1.4,0.,1.)); c=mix(vec3(.32,.42,.22),c,smoothstep(-.12,.10,d.y)); gl_FragColor=vec4(c,1.); }' }))); this.umg = pm.fromScene(hs, .03).texture;
  }
  masse(w, h) { this.w = w; this.h = h; const r = this.r; r.setPixelRatio(this.pr); r.setSize(w, h, false); this.neuesZiel(); this.kam.aspect = w / h; this.kam.updateProjectionMatrix(); }
  neuesZiel() { const W = Math.round(this.w * this.pr), H = Math.round(this.h * this.pr), re = this.u.uRetro.value > .5, k = 144 / Math.min(this.w / 1.11, this.h), pw = Math.round(this.w * k), ph = Math.round(this.h * k); this.u.uPix.value.set(pw, ph); this.u.uB.value.set(W, H); this.rt?.dispose(); this.rt = new THREE.WebGLRenderTarget(re ? pw * 2 : W, re ? ph * 2 : H, { type: THREE.HalfFloatType, samples: re ? 0 : 4, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); this.u.t.value = this.rt.texture; punktHoehe.value = this.rt.height / (2 * Math.tan(this.kam.fov * Math.PI / 360)); }
  retro(v) { this.u.uRetro.value = v ? 1 : 0; this.neuesZiel(); }
  // Wie viele Felder sieht man? Hochkant schmaler, quer breiter
  get felder() { const a = this.w / this.h; return a < 1.25 ? 10.5 : Math.min(19, 9.6 * a); }
  richte(p, dt, innen) {
    const f = this.felder * this.nah, a = this.w / this.h, t = Math.tan(this.kam.fov * Math.PI / 360), d = f / (2 * t * a), k = dt ? 1 - Math.exp(-dt * 9) : 1; this.blick.lerp(p, k); const b = this.blick, s = this.wackel > .01 ? Math.sin(S.zeit.value * 60) * this.wackel * .06 : 0; if (dt) this.wackel *= Math.exp(-dt * 5);
    this.kam.position.set(b.x + s, b.y + .5 + Math.sin(this.kipp) * d, b.z + Math.cos(this.kipp) * d); this.kam.lookAt(b.x + s, b.y + .5, b.z - .15); this.kam.far = d + 40; this.kam.near = Math.max(.5, d - 24); this.kam.updateProjectionMatrix(); this.kam.updateMatrixWorld(); this.dist = d;
    const g = Math.max(8, f * .72); const c = this.sonne.shadow.camera; if (c.right !== g) { c.left = -g; c.right = g; c.top = g; c.bottom = -g; c.updateProjectionMatrix(); } const e = 2 * g / this.sonne.shadow.mapSize.x * 4, X = Math.round(b.x / e) * e, Z = Math.round(b.z / e) * e; this.sonne.target.position.set(X, b.y, Z - 1); this.sonne.position.set(X, b.y, Z - 1).addScaledVector(S.SONNE, 32);
    return { b: f / 2, t: f / a / 2 / Math.sin(this.kipp) * 1.1 };
  }
  durchblick(p, an) { const v = V.set(p.x, p.y + .75, p.z).project(this.kam); loch.uHeld.value.copy(p); const re = this.u.uRetro.value > .5, W = this.rt.width, H = this.rt.height; loch.uLoch.value.set((v.x * .5 + .5) * W, (v.y * .5 + .5) * H, 1.7 / (this.felder * this.nah) * W, an ? 1 : 0); this.u.uIris.value.x = v.x * .5 + .5; this.u.uIris.value.y = v.y * .5 + .5; }
  male() { const r = this.r; r.setRenderTarget(this.rt); r.render(this.sz, this.kam); r.setRenderTarget(null); r.render(this.ps, this.pk); }
}
const V = new THREE.Vector3();
