// Haeuser, Baeume, Himmel, Lichter: alles, was in der Welt steht, schwebt und leuchtet.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as S from './stoffe.js';
import { K, hoehe, pegel } from './gelaende.js';

export function glbLader() {     // Bilder als normale <img> laden, das geht ueberall
  const l = new GLTFLoader(); l.register(p => { p.textureLoader = new THREE.TextureLoader(p.options.manager); return { name: 'bilder' }; }); return l;
}
export function leuchtBild(n, f) { const c = document.createElement('canvas'); c.width = c.height = n; f(c.getContext('2d'), n); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
export const schein = leuchtBild(64, (x, n) => { const g = x.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.12, 'rgba(255,255,255,.62)'); g.addColorStop(.35, 'rgba(255,255,255,.18)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, n, n); });
export const punktHoehe = { value: 800 };   // Bildhoehe mal Brennweite, fuer Punktgroessen

export function lichtKarteMalen(n) {        // alles Lampenlicht von oben in ein Bild
  const c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, n, n); x.globalCompositeOperation = 'lighter'; const m = n / S.WELT;
  for (const [px, pz, f, k, r] of K.licht) { const u = (px / S.WELT + .5) * n, v = (pz / S.WELT + .5) * n, w = r * m * 1.35, g = x.createRadialGradient(u, v, 0, u, v, w), q = new THREE.Color(f).getStyle().slice(4, -1); const a = Math.min(.62 * k, 1); for (const t of [0, .15, .35, .6, .8, 1]) g.addColorStop(t, `rgba(${q},${a * (1 - t) ** 1.7})`); x.fillStyle = g; x.fillRect(u - w, v - w, 2 * w, 2 * w); }
  const t = new THREE.CanvasTexture(c); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; S.lichtkarte.value = t;
}

// Tag: runde Quellwolken mit klarer Kante und eine Sonne
const COMICHIMMEL = `
        { float so=dot(d,uSonne); c+=vec3(1.,.92,.70)*(smoothstep(.9962,.9972,so)*1.2+pow(max(so,0.),60.)*.22); vec2 z=p*.62+vec2(uZeit*.006,uZeit*.002);
          float w1=wolken(z)+.30*wolken(z*3.1+4.)-.12, w2=wolken(z+normalize(uSonne.xz)*-.10)+.30*wolken((z+normalize(uSonne.xz)*-.10)*3.1+4.)-.12; float a=smoothstep(.555,.585,w1)*smoothstep(.02,.12,h); float li=smoothstep(-.03,.05,w1-w2); vec3 wf=mix(vec3(.66,.80,.97),vec3(1.0,1.0,1.0),li); c=mix(c,wf,a*.96);
          gl_FragColor=vec4(c,1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          return; }`;
export function baueHimmel(szene) {
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: { ...S.himmelUniformen },
    vertexShader: 'varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position=p.xyww; }',
    fragmentShader: `varying vec3 vD; ${S.HIMMEL}
      void main(){
        vec3 d=normalize(vD); vec3 c=himmelsfarbe(d); float h=max(d.y,0.); vec2 p=d.xz/(.18+h);${S.TAG ? COMICHIMMEL : ''} float nacht=smoothstep(.05,.55,h)*(1.-.6*pow(max(dot(d,uSonne),0.),4.));
        for(int i=0;i<2;i++){ float k=i==0?95.:190.; vec3 q=d*k; vec3 z=floor(q); float r=hz(z.xy+z.z*17.3); float a=step(i==0?.988:.985,r); vec3 o=fract(q)-.5; float g=exp(-dot(o,o)*(i==0?26.:20.)); float fl=.65+.35*sin(uZeit*(1.+r*40.-39.)*2.+r*900.); c+=mix(vec3(.70,.82,1.),vec3(1.,.86,.66),fract(r*771.))*a*g*fl*nacht*(i==0?2.2:.8); }
        float ms=wolken(d.xz*2.6/(.35+h)+vec2(d.x*3.,1.)); float band=exp(-pow(dot(d,normalize(vec3(.55,.35,.75)))*2.9,2.)); c+=vec3(.20,.17,.42)*band*smoothstep(.38,.75,ms)*nacht*.75;
        vec3 md=normalize(vec3(.52,.42,-.60)); float md_=dot(d,md); float ra=acos(clamp(md_,-1.,1.)); vec3 mx=normalize(cross(vec3(0.,1.,0.),md)),my=cross(md,mx); vec2 mu=vec2(dot(d,mx),dot(d,my))/.052; float sch=smoothstep(1.,.96,length(mu)); 
        float kr=wolken(mu*1.6+4.)*.6+wolken(mu*4.+9.)*.3; vec3 mond=vec3(1.,.95,.84)*(1.05-.55*smoothstep(.35,.62,kr))*(.55+.45*sqrt(max(1.-dot(mu,mu),0.))); c=mix(c,mond*1.9,sch); c+=vec3(.50,.58,.95)*(exp(-ra*9.)*.30+exp(-ra*38.)*.35)*(1.-sch);
        // Polarlicht wird staerker, je mehr Steine wach sind
        float pa=.16+.84*uWach; for(int i=0;i<3;i++){ float fi=float(i); float y=.24+.13*fi; float w=(rauschen(vec2(d.x*2.2/(h+.35)+fi*7.,uZeit*.035+fi))-.5)*.34; float dz=d.z*.32+h*.9-y-w; float vor=smoothstep(-.02,.012,dz)*exp(-max(dz,0.)*(6.5-fi)); float st=.55+.45*rauschen(vec2(d.x*26./(h+.4)+w*9.,uZeit*.35+fi*5.)); vec3 fa=mix(vec3(.12,.95,.62),vec3(.55,.26,1.),clamp(max(dz,0.)*4.2+.18*fi,0.,1.)); c+=fa*vor*st*pa*.50*smoothstep(.04,.24,h)*smoothstep(.1,-.5,dot(normalize(d.xz+1e-4),normalize(uSonne.xz)))*1.2; }
        float wo=wolken(p*.55+vec2(uZeit*.004,0.)); float wd=wolken(p*.55+vec2(uZeit*.004,0.)+normalize(uSonne.xz)*.16); float wa=smoothstep(.50,.78,wo)*smoothstep(.015,.16,h)*.82; vec3 wf=mix(vec3(.10,.085,.20),vec3(.62,.34,.40),clamp((wo-wd)*3.2+.35,0.,1.)); wf+=vec3(1.,.46,.22)*pow(max(dot(d,uSonne),0.),5.)*.75; c=mix(c,wf,wa);
        gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
  const o = new THREE.Mesh(new THREE.SphereGeometry(100, 48, 32), m); o.frustumCulled = false; o.renderOrder = -10; szene.add(o); return o;
}

// ---- alle Bauten: ein Netz je Modell, nur Sichtbares wird gezeichnet
export async function baueWelt(szene, pc) {
  const g = await glbLader().loadAsync('daten/bauten.glb'), netze = {}; g.scene.traverse(o => { if (o.isMesh) netze[o.name] = o.geometry; });
  const stoff = S.weltStoff(), laub = S.laubStoff(), gruppen = [], sicht = new THREE.Frustum(), vp = new THREE.Matrix4(), ku = new THREE.Sphere();
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0);
  for (const [name, liste] of Object.entries(K.inst)) {
    if (name === 'muehlrad') continue; const n = liste.length, mat = new Float32Array(n * 16), ton = new Float32Array(n * 3), kug = new Float32Array(n * 4), teile = [];
    for (const [nn, st] of [[name, stoff], [name + '_laub', laub]]) {
      if (!netze[nn]) continue; const geo = netze[nn]; geo.computeBoundingSphere(); const i = new THREE.InstancedMesh(geo, st, n), t = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); t.setUsage(THREE.DynamicDrawUsage); geo.setAttribute('ton', t); i.instanceMatrix.setUsage(THREE.DynamicDrawUsage); i.frustumCulled = false; i.castShadow = i.receiveShadow = true; szene.add(i); teile.push({ i, t });
    }
    const b = teile.at(-1).i.geometry.boundingSphere, rr = b.radius + (teile.length > 1 ? 2 : 0);
    liste.forEach(([x, y, z, a, s, r, gr, bl], k) => { M.compose(new THREE.Vector3(x, y, z), Q.setFromAxisAngle(Y, a), new THREE.Vector3(s, s, s)); M.toArray(mat, k * 16); ton.set([r, gr, bl], k * 3); const c = b.center.clone().applyMatrix4(M); kug.set([c.x, c.y, c.z, rr * s], k * 4); });
    const fern = rr > 9 ? 900 : rr < 1.6 ? 85 : rr < 2.6 ? 130 : pc ? 430 : 270; gruppen.push({ n, mat, ton, kug, teile, fern });
  }
  const alt = new THREE.Matrix4(); let uhr = 9;
  const zeige = (kam, p, schattenWeite, alles) => {
    vp.multiplyMatrices(kam.projectionMatrix, kam.matrixWorldInverse); uhr++; if (vp.equals(alt) && uhr < 20) return; alt.copy(vp); uhr = 0; sicht.setFromProjectionMatrix(vp);
    for (const q of gruppen) {
      let c = 0; for (let k = 0; k < q.n; k++) {
        const x = q.kug[k * 4], y = q.kug[k * 4 + 1], z = q.kug[k * 4 + 2], r = q.kug[k * 4 + 3], d = Math.hypot(x - p.x, z - p.z); if (!alles && d - r > q.fern) continue;
        if (!(d < schattenWeite + r)) { ku.center.set(x, y, z); ku.radius = r; if (!sicht.intersectsSphere(ku)) continue; }
        for (const t of q.teile) { t.i.instanceMatrix.array.set(q.mat.subarray(k * 16, k * 16 + 16), c * 16); t.t.array.set(q.ton.subarray(k * 3, k * 3 + 3), c * 3); } c++;
      }
      for (const t of q.teile) { t.i.count = c; t.i.visible = c > 0; t.i.instanceMatrix.clearUpdateRanges(); t.i.instanceMatrix.addUpdateRange(0, c * 16); t.i.instanceMatrix.needsUpdate = true; t.t.clearUpdateRanges(); t.t.addUpdateRange(0, c * 3); t.t.needsUpdate = true; }
    }
  };
  // Muehlrad und schwebende Inseln bewegen sich
  const rad = new THREE.Group(), rn = new THREE.Mesh(netze.muehlrad, stoff); rn.castShadow = true; rad.add(rn); rad.position.set(...K.rad); rad.rotation.y = Math.PI / 2; szene.add(rad);
  const inseln = K.inseln.map(([n, x, y, z, a, s], i) => { const o = new THREE.Group(), q = new THREE.Mesh(netze[n], stoff); o.add(q); o.position.set(x, y, z); o.rotation.y = a; o.scale.setScalar(s); szene.add(o); const R = n === 'insel1' ? 16 : n === 'insel2' ? 10 : 6; for (const [bn, bx, bz, bs] of n === 'insel1' ? [['kirsche', 8, 3, 1.1], ['linde', -7, 6, .9], ['tanne2', -5, -8, .9], ['kirsche', 3, -10, .8]] : n === 'insel2' ? [['eiche', 1, 0, 1], ['bluetenbusch', 5, 3, 1.4]] : [['kirsche', 0, 0, .9]]) for (const [nn, st] of [[bn, stoff], [bn + '_laub', laub]]) if (netze[nn]) { const b = new THREE.Mesh(ohneTon(netze[nn]), st); b.position.set(bx, R * .07, bz); b.scale.setScalar(bs); o.add(b); } return { o, y, i }; });
  // Wasserfaelle aus Licht, die von den grossen Inseln fallen
  const fallM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { ...S.himmelUniformen }, vertexShader: 'varying vec2 vU; varying float vL; void main(){ vU=uv; vec4 p=modelViewMatrix*vec4(position,1.); vL=length(p.xyz); gl_Position=projectionMatrix*p; }',
    fragmentShader: `varying vec2 vU; varying float vL; ${S.HIMMEL} void main(){ float y=1.-vU.y; float br=.5+.35*y; float q=abs(vU.x-.5)/br; float s=rauschen(vec2(vU.x*22.,vU.y*5.+uZeit*1.5))*.6+rauschen(vec2(vU.x*50.,vU.y*11.+uZeit*2.6))*.4; float a=smoothstep(1.,.2,q)*smoothstep(.35,.8,s)*smoothstep(1.,.35,y)*smoothstep(0.,.03,y+.02)*exp(-vL*.0035); gl_FragColor=vec4(mix(vec3(.55,.85,1.),vec3(.45,.45,1.),y)*a*.8,1.);
      #include <colorspace_fragment>
      }` });
  for (const [i, h, b, x, z] of [[0, 52, 5, 12, 11], [1, 36, 3.4, 7, 7.5], [6, 60, 4.5, -12, 11]]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(b, h, 1, 1), fallM), w2 = new THREE.Mesh(w.geometry, fallM); w.position.set(x, -h / 2, z); w2.rotation.y = 1.57; w.add(w2); inseln[i].o.add(w); w.renderOrder = 4; }
  // Salzwasser am Gradierwerk
  const [gx, gy, gz, ga] = K.gradierwerk, gr = new THREE.Group(); gr.position.set(gx, gy, gz); gr.rotation.y = ga; szene.add(gr);
  const tm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { ...S.himmelUniformen }, vertexShader: 'varying vec2 vU; varying float vL; void main(){ vU=uv; vec4 p=modelViewMatrix*vec4(position,1.); vL=length(p.xyz); gl_Position=projectionMatrix*p; }', fragmentShader: `varying vec2 vU; varying float vL; ${S.HIMMEL} void main(){ vec2 q=vec2(vU.x*210.,vU.y*3.); float r=hz(vec2(floor(q.x),1.)); float f=fract(q.y+uZeit*(.7+r)+r*9.); float a=step(.45,r)*smoothstep(.0,.12,f)*smoothstep(.55,.1,f)*(1.-smoothstep(.1,.45,abs(fract(q.x)-.5)))*exp(-vL*.016); gl_FragColor=vec4(vec3(.45,.85,.95)*a*.55,1.);\n#include <colorspace_fragment>\n}` });
  for (const s of [1, -1]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(46, 7.6), tm); w.position.set(0, 4.6, s * 2.45); w.rotation.set(-.12 * s, 0, 0); w.renderOrder = 4; gr.add(w); }
  return { netze, stoff, zeige, bewege(t, dt) { rad.children[0].rotation.z = t * .55; for (const q of inseln) q.o.position.y = q.y + Math.sin(t * .22 + q.i * 1.9) * 1.6; }, rad };
}
function ohneTon(g) { const n = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'uv', 'color']) n.setAttribute(k, g.attributes[k]); n.index = g.index; return n; }

// ---- Punkte: Lampenschein, Gluehwuermchen, Rauch, Himmelslaternen
const punktStoff = (vs, fs, uni = {}, add = true, bild = schein) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { ...S.himmelUniformen, uBild: { value: bild }, uPH: punktHoehe, uSp: S.spieler, ...uni }, vertexShader: `uniform float uZeit,uPH; uniform vec3 uSp; varying vec4 vC; attribute vec4 o4; ${vs.replace(/\bposition\b/g, 'o4')}`, fragmentShader: `uniform sampler2D uBild; varying vec4 vC; ${fs || 'void main(){ gl_FragColor=vec4(vC.rgb*texture2D(uBild,gl_PointCoord).a*vC.a,1.);\n#include <colorspace_fragment>\n}'}` });
export function baueLichter(szene, pc) {
  const punkte = (n, f, k) => { const a = new Float32Array(n * 4), b = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const q = f(i); a.set(q[0], i * 4); b.set(q[1], i * 4); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('o4', new THREE.BufferAttribute(a, 4)); g.setAttribute('w', new THREE.BufferAttribute(b, 4)); const o = new THREE.Points(g, k); o.frustumCulled = false; o.renderOrder = 5; szene.add(o); return o; };
  const lat = K.inst.laterne.map(l => [l[0], l[1] + 3.2, l[2]]), [bx, by, bz, bl, bw] = K.bruecke; for (const i of [0, 1, 3, 4]) for (const s of [-1, 1]) { const x = -bl * .42 + bl * .84 / 4 * i; lat.push([bx + x, by + K.bruecke[5] * (1 - (x / (bl / 2)) ** 2) + 3.2, bz + s * (bw / 2 + .23)]); }
  punkte(lat.length, i => [[...lat[i], pc ? 1.7 : 2.3], [1, .62, .28, Math.random()]], punktStoff('attribute vec4 w; void main(){ vec4 p=viewMatrix*vec4(position.xyz,1.); float l=-p.z; p.z+=.35; gl_Position=projectionMatrix*p; float fl=.9+.1*sin(uZeit*(5.+w.a*4.)+w.a*50.); vC=vec4(w.rgb,.62*fl*exp(-l*.0045)); gl_PointSize=clamp(position.w*uPH/l,2.,uPH*.5); }'));
  const nG = pc ? 520 : 240;
  punkte(nG, () => [[Math.random(), Math.random(), Math.random(), Math.random()], [Math.random(), Math.random(), Math.random(), Math.random()]], punktStoff(`attribute vec4 w; uniform sampler2D uHoehe; void main(){ float G=78.; vec2 c=position.xy*G; vec2 p=uSp.xz+mod(c-uSp.xz+G*.5,G)-G*.5; float t=uZeit*.35; p+=vec2(sin(t*(.6+w.x)+w.y*30.),cos(t*(.5+w.y)+w.x*30.))*1.8; float y=uSp.y+.3+position.z*position.z*5.+sin(t*1.7+w.z*20.)*.5;
    vec4 q=viewMatrix*vec4(p.x,y,p.y,1.); float an=pow(max(sin(uZeit*(.5+w.w*.7)+w.z*40.),0.),2.); vec3 f=w.x<.6?vec3(1.,.85,.35):w.x<.85?vec3(.4,1.,.75):vec3(.75,.55,1.); float d=length(p-uSp.xz)/(G*.5); vC=vec4(f,an*smoothstep(1.,.75,d)*smoothstep(1.5,5.,-q.z)); gl_Position=projectionMatrix*q; gl_PointSize=clamp((.16+.12*w.y)*uPH/-q.z,1.5,uPH*.03); }`));
  const ra = K.rauch, nR = ra.length * 7; if (nR) punkte(nR, i => { const r = ra[i / 7 | 0]; return [[...r, (i % 7) / 7], [Math.random(), Math.random(), 0, 0]]; }, punktStoff('attribute vec4 w; void main(){ float t=fract(uZeit*.055+position.w); vec3 p=position.xyz+vec3(t*t*3.2+sin(uZeit*.4+position.x+t*5.)*.35*t,t*6.5,t*1.4); vec4 q=viewMatrix*vec4(p,1.); vC=vec4(mix(vec3(.50,.40,.50),vec3(.34,.30,.46),t),.26*smoothstep(0.,.12,t)*(1.-t)*exp(q.z*.007)); gl_Position=projectionMatrix*q; gl_PointSize=(.7+3.2*t)*uPH/-q.z; }', 'void main(){ float a=texture2D(uBild,gl_PointCoord).a; gl_FragColor=vec4(vC.rgb,sqrt(a)*vC.a*smoothstep(0.,.08,a));\n#include <colorspace_fragment>\n}', {}, false));
  const latB = leuchtBild(128, (x, n) => { const g = x.createRadialGradient(64, 84, 4, 64, 72, 62); g.addColorStop(0, 'rgba(255,214,140,.55)'); g.addColorStop(1, 'rgba(255,120,40,0)'); x.fillStyle = g; x.fillRect(0, 0, n, n); const h = x.createLinearGradient(0, 30, 0, 100); h.addColorStop(0, '#d8601e'); h.addColorStop(.55, '#ffa03c'); h.addColorStop(1, '#fff0b8'); x.fillStyle = h; x.beginPath(); x.moveTo(44, 98); x.bezierCurveTo(28, 62, 34, 32, 64, 31); x.bezierCurveTo(94, 32, 100, 62, 84, 98); x.closePath(); x.fill(); x.strokeStyle = 'rgba(120,40,10,.35)'; x.lineWidth = 1.5; for (const a of [-10, 10]) { x.beginPath(); x.moveTo(64 + a * .8, 98); x.quadraticCurveTo(64 + a * 2.1, 60, 64 + a * .3, 32); x.stroke(); } });
  const zentren = [[-22, 48], [70, 70], [190, 60], [30, 132], [-62, -300]];
  punkte(pc ? 130 : 80, i => { const z = zentren[i % 9 < 5 ? 0 : i % 5]; return [[z[0] + (Math.random() - .5) * 90, 0, z[1] + (Math.random() - .5) * 90, Math.random()], [Math.random(), Math.random(), Math.random(), Math.random()]]; }, punktStoff('attribute vec4 w; void main(){ float t=fract(uZeit*(.0045+.002*w.x)+position.w); vec3 p=position.xyz+vec3(sin(uZeit*.12+w.y*30.)*4.+t*46.,9.+t*92.,cos(uZeit*.1+w.z*30.)*4.-t*22.); vec4 q=viewMatrix*vec4(p,1.); vC=vec4(1.,1.,1.,smoothstep(0.,.06,t)*smoothstep(1.,.8,t)*(.82+.18*sin(uZeit*4.+w.w*60.))*exp(q.z*.0028)); gl_Position=projectionMatrix*q; gl_PointSize=2.6*uPH/-q.z; }', 'void main(){ vec4 t=texture2D(uBild,gl_PointCoord); gl_FragColor=vec4(t.rgb*1.5,t.a*vC.a);\n#include <colorspace_fragment>\n}', {}, false, latB));
}

// ---- Leuchtsteine, Tor und Zeichen am Boden
export function baueSteine(szene, geo) {
  geo = ohneTon(geo); const strahlG = new THREE.CylinderGeometry(.55, .95, 90, 20, 1, true).translate(0, 45, 0);
  return K.orte.map((o, i) => {
    const [x, y, z, f] = o.stein, farbe = new THREE.Color(f), an = { value: 0 };
    const m = S.mitHimmel(new THREE.MeshStandardMaterial({ color: farbe.clone().lerp(new THREE.Color('#6a6880'), .45), roughness: .12, metalness: .0, flatShading: true, emissive: farbe, emissiveIntensity: .12 }), s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <emissivemap_fragment>', 'float fk=1.-abs(dot(normal,normalize(vViewPosition))); float in_=rauschen(vO.xy*5.+vO.z*4.)*.6+rauschen(vO.zy*13.)*.4; totalEmissiveRadiance*=.30+1.7*fk*fk+.9*smoothstep(.45,.8,in_)+.5*(1.-smoothstep(0.,1.1,vO.y)); diffuseColor.rgb*=.45+.55*in_;'); });
    const g = new THREE.Group(), k = new THREE.Mesh(geo, m); k.castShadow = true; g.add(k); g.position.set(x, y, z); szene.add(g);
    const sm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { ...S.himmelUniformen, uF: { value: farbe }, uAn: an }, vertexShader: 'varying vec2 vU; varying vec3 vN,vV; void main(){ vU=uv; vN=normalMatrix*normal; vec4 p=modelViewMatrix*vec4(position,1.); vV=-p.xyz; gl_Position=projectionMatrix*p; }', fragmentShader: `uniform vec3 uF; uniform float uAn; varying vec2 vU; varying vec3 vN,vV; ${S.HIMMEL} void main(){ float r=pow(abs(dot(normalize(vN.xz),normalize(vV.xz))),2.2); float s=.55+.45*rauschen(vec2(vU.x*26.,vU.y*14.-uZeit*1.1)); gl_FragColor=vec4(uF*r*s*pow(1.-vU.y,1.6)*uAn*.55,1.);\n#include <colorspace_fragment>\n}` });
    const strahl = new THREE.Mesh(strahlG, sm); strahl.renderOrder = 6; strahl.visible = false; g.add(strahl);
    const hm = new THREE.SpriteMaterial({ map: schein, color: farbe, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: .25, fog: false }), h = new THREE.Sprite(hm); h.scale.setScalar(3.4); h.position.y = 1; g.add(h);
    return { i, ort: o, x, y, z, farbe, f, wach: false, k, m, an, strahl, h, ziel: 0, bewege(t, dt) { an.value += (this.ziel - an.value) * Math.min(dt * 1.4, 1); const a = an.value; k.position.y = .35 + a * .45 + Math.sin(t * 1.2 + i) * .07 * (1 + a); k.rotation.y = t * (.12 + a * .5); m.emissiveIntensity = .10 + .05 * Math.sin(t * 1.5 + i) + a * 1.25; hm.opacity = .16 + .06 * Math.sin(t * 1.5 + i) + a * .45; h.scale.setScalar(3 + a * 3.5); strahl.visible = a > .02; } };
  });
}
export function baueTor(szene) {
  const [x, y, z] = K.portal, auf = { value: 0 }, m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...S.himmelUniformen, uAuf: auf }, vertexShader: 'varying vec2 vU; void main(){ vU=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `varying vec2 vU; uniform float uAuf; ${S.HIMMEL} void main(){ float r=length(vU); if(r>1.) discard; float a=(1.-r)*5.5+uZeit*.35; vec2 q=mat2(cos(a),sin(a),-sin(a),cos(a))*vU; float w=wolken(q*vec2(2.6,1.7)+9.); float w2=wolken(vU*2.4+vec2(sin(uZeit*.2),uZeit*.12)); vec3 c=mix(vec3(.10,.05,.32),vec3(.42,.30,1.),smoothstep(.25,.75,w)); c=mix(c,vec3(.35,.95,1.),smoothstep(.55,.85,w2)*uAuf); c+=vec3(.75,.60,1.)*pow(r,9.)*.9; float k=.22+.78*uAuf; gl_FragColor=vec4(c*(.35+1.5*uAuf),k*smoothstep(1.,.96,r)*(.45+.55*smoothstep(.2,.7,w)));\n#include <colorspace_fragment>\n}` });
  const o = new THREE.Mesh(new THREE.CircleGeometry(3.85, 48), m); o.position.set(x, y + 2.9, z); o.rotation.y = Math.PI / 2; o.renderOrder = 6; szene.add(o); return auf;
}
export function baueBrunnenStern(szene) {
  const [x, y, z] = K.brunnen, p = []; for (let i = 0; i < 10; i++) { const a = Math.PI * 2 * i / 10 + Math.PI / 2, r = i % 2 ? .24 : .56; p.push([Math.cos(a) * r, Math.sin(a) * r, 0]); }
  const q = []; for (let i = 0; i < 10; i++) { const a = p[i], b = p[(i + 1) % 10]; q.push(0, 0, .19, ...a, ...b, 0, 0, -.19, ...b, ...a); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(q, 3)); g.computeVertexNormals();
  const o = new THREE.Mesh(g, S.mitHimmel(new THREE.MeshStandardMaterial({ color: '#ffd98a', emissive: '#ffc25a', emissiveIntensity: 1.1, roughness: .3, flatShading: true }))), h = new THREE.Sprite(new THREE.SpriteMaterial({ map: schein, color: '#ffcf7a', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: .5, fog: false })); h.scale.setScalar(4); o.add(h); szene.add(o);
  return t => { o.position.set(x, y + 4.5 + Math.sin(t * 1.1) * .16, z); o.rotation.y = t * .6; };
}
