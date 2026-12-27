// Der Comic-Look: klare Farbflaechen, zwei Lichtstufen, farbige Schatten und Tuschelinien.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

export const zeit = { value: 0 };
export const SONNE = new THREE.Vector3(-.52, .78, .46).normalize();
export const TINTE = '#2a1840';

// ---------------------------------------------------------------- Licht: hart gestuft statt weich
const C = THREE.ShaderChunk;
C.lights_lambert_pars_fragment = C.lights_lambert_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;', `
  float q_ = dot( geometryNormal, directLight.direction ), w_ = fwidth( q_ ) * .7 + .006;
  vec3 irradiance = ( smoothstep( .10 - w_, .10 + w_, q_ ) * .90 + smoothstep( .70 - w_, .70 + w_, q_ ) * .10 ) * directLight.color;`);
C.lights_fragment_begin = C.lights_fragment_begin.replace(/getShadow\( directionalShadowMap\[ i \][^;]*?vDirectionalShadowCoord\[ i \] \)/, 'smoothstep( .32, .68, $& )');
// Schattenkante mit nur vier Abfragen: scharf, glatt und schnell auf dem Handy
C.shadowmap_pars_fragment = C.shadowmap_pars_fragment.replace(/(#else\s+)shadow = texture2DCompare\( shadowMap, shadowCoord\.xy, shadowCoord\.z \);/, `$1
  vec2 g_ = shadowCoord.xy * shadowMapSize - .5, f_ = fract( g_ ), e_ = 1. / shadowMapSize; g_ = ( floor( g_ ) + .5 ) * e_;
  shadow = mix( mix( texture2DCompare( shadowMap, g_, shadowCoord.z ), texture2DCompare( shadowMap, g_ + vec2( e_.x, 0. ), shadowCoord.z ), f_.x ), mix( texture2DCompare( shadowMap, g_ + vec2( 0., e_.y ), shadowCoord.z ), texture2DCompare( shadowMap, g_ + e_, shadowCoord.z ), f_.x ), f_.y );`);

// ---------------------------------------------------------------- Rauschen aus einem kleinen Bild, das ist billiger als Rechnen
export const zufall = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
const NR = 32, gitter = (() => { const r = zufall(4242); return Array.from({ length: 4 }, () => Float32Array.from({ length: NR * NR }, r)); })();
export function rau(x, y, k = 0) { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const g = (a, b) => gitter[k][((b % NR + NR) % NR) * NR + (a % NR + NR) % NR]; return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v; }
const RAU = { value: (() => { const n = 256, d = new Uint8Array(n * n * 4); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) for (let k = 0; k < 4; k++) d[(y * n + x) * 4 + k] = rau(x / 8, y / 8, k) * 255; const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t; })() };
export const WERKZEUG = /* glsl */`
uniform float uZeit; uniform sampler2D uRau;
float rau(vec2 p){ return texture2D(uRau,(p+.5)/32.).r; }
vec4 rau4(vec2 p){ return texture2D(uRau,(p+.5)/32.); }
float hz(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float kante(float d){ float w=fwidth(d)*.75+1e-5; return smoothstep(-w,w,d); }                       // 0 oder 1, mit glatter Kante
float strich(float d,float b){ float w=fwidth(d)*.75+1e-5; return (1.-smoothstep(b-w,b+w,abs(d)))*min(1.,b/w*1.4); }   // Tuschestrich`;
export const mitWerkzeug = s => Object.assign(s.uniforms, { uZeit: zeit, uRau: RAU });

// ---------------------------------------------------------------- Der Stoff fuer alles Feste. Die Zahl im Eckpunkt sagt, welches Muster darauf kommt.
export const L = { glatt: 0, holz: 1, ziegel: 2, quader: 3, dach: 4, putz: 5, bretter: 6, fenster: 7, laub: 8, metall: 9, stroh: 10, bunt: 11, glut: 12, streifen: 13, fels: 14, fliesen: 15, kristall: 16 };
const WIND = /* glsl */`
  if(farbe.a>.0295&&farbe.a<.0333){ vec3 o_=vec3(0.);
  #ifdef USE_INSTANCING
    o_=instanceMatrix[3].xyz;
  #endif
  float k_=transformed.y*transformed.y*.006+.004; transformed.x+=(sin(uZeit*1.25+o_.x*.45+o_.z*.3)*1.4+sin(uZeit*2.9+transformed.y*2.+o_.x))*k_; transformed.z+=cos(uZeit*1.05+o_.z*.5+transformed.x)*k_; }`;
const MUSTER = /* glsl */`
vec3 muster(vec3 c,int a,vec2 u,vec3 p,inout vec3 n,inout vec3 glut){
  vec3 tief=c*vec3(.60,.54,.70);
  if(a==4){ vec2 q=u*vec2(2.1,2.5); float z=floor(q.y); float v=fract(q.x+mod(z,2.)*.5)-.5, y=fract(q.y), b=y-.42*v*v*4.; vec2 i=vec2(floor(q.x+mod(z,2.)*.5),z); if(b<0.) i=vec2(floor(q.x+mod(z-1.,2.)*.5),z-1.); float h=hz(i+7.);
    c*=.90+.18*step(.55,h)+.06*h; c=mix(c,tief,(1.-smoothstep(-.16,-.14,b))*0.+smoothstep(-.20,-.17,b)*(1.-step(0.,b))*.55); c=mix(c,tief*.62,strich(b,.035)*.85); c=mix(c,tief*.75,strich(v+.5-step(0.,v),.018)*step(.42,y)*.55); }
  else if(a==2){ vec2 q=u*vec2(2.4,5.2); float z=floor(q.y); q.x+=mod(z,2.)*.5; vec2 i=floor(q),f=fract(q); float h=hz(i+3.); c*=.95+.13*step(.7,h)-.12*step(h,.18); vec2 e=min(f,1.-f)*vec2(1.,.46); c=mix(c,c*vec3(1.22,1.2,1.16)+.05,(1.-kante(min(e.x,e.y)-.035))*.75); }
  else if(a==3){ vec2 q=u*vec2(1.25,2.); float z=floor(q.y); q.x+=mod(z,2.)*.5+hz(vec2(z,3.))*.3; vec2 i=floor(q),f=fract(q); float h=hz(i+1.); c*=.96+.10*step(.62,h)-.08*step(h,.2); vec2 e=min(f,1.-f)*vec2(1.6,1.); c=mix(c,tief,strich(min(e.x,e.y),.022)*.62*step(.18,hz(i+9.)+rau(u*3.)*.4)); }
  else if(a==5){ float r=rau(u*1.6+4.); c=mix(c,c*vec3(.93,.90,.95),kante(r-.66)); vec2 q=u*vec2(2.2,3.4),i=floor(q),f=fract(q)-.5; float h=hz(i+5.); if(h>.90) c=mix(c,tief,strich(f.y-(h-.95)*3.,.045)*step(abs(f.x),.24)*.5); }
  else if(a==1){ float r=rau(vec2(u.x*1.3,u.y*9.)+3.); c=mix(c,tief,kante(r-.70)*.42); c=mix(c,c*1.14,kante(.24-r)*.7); }
  else if(a==6){ float y=u.y*4.,z=floor(y),h=hz(vec2(z,2.)); c*=.92+.16*h; float r=rau(vec2(u.x*1.4+z*7.,y*2.4)); c=mix(c,tief,kante(r-.72)*.35); c=mix(c,tief*.55,strich(fract(y+.5)-.5,.055)*.9); float x=fract(u.x*.8+h*5.); c=mix(c,tief*.6,strich(x-.5,.012)*.8); }
  else if(a==7){ vec2 q=u; float g=q.x*.8+q.y; c=mix(c,c*vec3(.72,.78,.95),kante(.34-q.y)*.6); c=mix(c,vec3(1.),kante(.07-abs(g-1.06))*.75+kante(.028-abs(g-1.26))*.75); vec2 e=min(q,1.-q); float s=max(strich(q.x-.5,.035),strich(q.y-.55,.035)); c=mix(c,vec3(1.,.95,.84),s); c=mix(c,tief*.5,1.-kante(min(e.x,e.y)-.03)); glut+=c*.16; }
  else if(a==11){ vec2 q=u*vec2(3.,5.),i=floor(q),f=fract(q); vec2 o=vec2(hz(i),hz(i+9.)); float h=hz(i+4.); vec3 k=h<.2?vec3(.95,.20,.25):h<.4?vec3(.12,.40,.95):h<.6?vec3(1.,.70,.10):h<.8?vec3(.15,.70,.45):vec3(.62,.25,.85); float s=min(strich(f.x-.5+(f.y-.5)*.5*(o.x-.5),2.),1.); vec2 e=min(f,1.-f); c=mix(k,vec3(.13,.07,.20),1.-kante(min(e.x,e.y)-.075)); c+=kante(.09-abs(f.x+f.y-.8))*.16; glut+=c*.35; }
  else if(a==8){ vec4 r=rau4(p.xz*2.6+p.y*1.9); n=normalize(n+(r.xyz-.5)*vec3(.85,.65,.85)); float r2=rau(p.xz*4.6-p.y*3.7); c=mix(c,c*vec3(.70,.80,.86),kante(.30-u.y+(r2-.5)*.45)); c=mix(c,c*vec3(1.20,1.12,.88)+.015,kante(u.y-.82+(r2-.5)*.6)); c=mix(c,c*vec3(.34,.40,.52),strich(u.x,.030)*.8); }
  else if(a==9){ float r=n.x*.6+n.y; c=mix(c,vec3(1.),kante(.05-abs(r-.55))*.5); }
  else if(a==10){ float r=rau(vec2(u.x*9.,u.y*1.6)); c=mix(c,tief,kante(r-.62)*.55); c=mix(c,c*1.16,kante(.30-r)*.8); }
  else if(a==12){ glut+=c*(.75+.12*sin(uZeit*2.3+p.x*2.+p.z)); }
  else if(a==13){ c=mix(c,vec3(1.,.95,.86),step(.5,fract(u.x*1.05))*1.); c=mix(c,tief,strich(fract(u.x*2.1+.5)-.5,.03)*.35); }
  else if(a==14){ float r=rau(vec2(u.x*2.+u.y,u.y*2.4)); c=mix(c,c*vec3(.84,.80,.90),kante(r-.60)); c=mix(c,c*1.10,kante(.28-r)); vec2 q=u*2.6,i=floor(q),f=fract(q)-.5; float h=hz(i+2.); if(h>.72) c=mix(c,tief,strich(f.y+f.x*(h*4.-3.4),.05)*step(abs(f.x),.3)*.6); }
  else if(a==15){ vec2 q=u*1.,i=floor(q),f=fract(q); c*=mod(i.x+i.y,2.)<.5?1.:.84; vec2 e=min(f,1.-f); c=mix(c,tief,strich(min(e.x,e.y),.018)*.5); }
  else if(a==16){ float r=dot(n,vec3(.5,.62,.6)); c=mix(c,c*vec3(.62,.60,.80),kante(.12-r)); c=mix(c,vec3(1.),kante(r-.78)*.75); glut+=c*(.22+.08*sin(uZeit*2.+p.x)); }
  return c;
}`;
export function weltStoff() {
  const m = new THREE.MeshLambertMaterial(); m.customProgramCacheKey = () => 'welt';
  m.onBeforeCompile = s => {
    mitWerkzeug(s); s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nuniform float uZeit; attribute vec4 farbe; varying vec4 vF; varying vec2 vU; varying vec3 vP;
      #ifdef USE_INSTANCING
      attribute vec3 ton;
      #endif`).replace('#include <begin_vertex>', `#include <begin_vertex>\n${WIND}
      vF=vec4(farbe.rgb*farbe.rgb,farbe.a*255.); vU=uv; vec4 q_=vec4(transformed,1.);
      #ifdef USE_INSTANCING
      q_=instanceMatrix*q_; if(abs(vF.a-8.)<.5) vF.rgb*=ton;
      #endif
      vP=(modelMatrix*q_).xyz;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${WERKZEUG}\nvarying vec4 vF; varying vec2 vU; varying vec3 vP;${MUSTER}`)
      .replace('#include <map_fragment>', '').replace('#include <normal_fragment_maps>', `{ vec3 n_=inverseTransformDirection(normal,viewMatrix); diffuseColor.rgb=muster(vF.rgb,int(vF.a+.5),vU,vP,n_,totalEmissiveRadiance); normal=normalize((viewMatrix*vec4(n_,0.)).xyz); }`);
  }; return m;
}
// Tuschelinie: die Form noch einmal, etwas dicker, nur die Rueckseiten. Die Dicke steht in "rand".
export function linienStoff(dick = .030) {
  return new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { uZeit: zeit, uD: { value: dick } }, vertexShader: `uniform float uZeit,uD; attribute vec3 aussen; attribute vec4 farbe; varying vec3 vT; void main(){ vec3 transformed=position; ${WIND} vec4 w=vec4(transformed,1.); vec3 n=aussen;
    #ifdef USE_INSTANCING
    w=instanceMatrix*w; n=mat3(instanceMatrix)*n;
    #endif
    w=modelMatrix*w; n=mat3(modelMatrix)*n; float l=length(aussen); w.xyz+=normalize(n+1e-6)*l*uD; vT=mix(vec3(.023,.009,.051),farbe.rgb*farbe.rgb*vec3(.13,.10,.20),.55); gl_Position=projectionMatrix*viewMatrix*w; }`, fragmentShader: 'varying vec3 vT; void main(){ gl_FragColor=vec4(vT,1.);\n#include <colorspace_fragment>\n}' });
}
// Halme und Blumen: wiegen sich im Wind und weichen der Figur aus
export const held = { value: new THREE.Vector3() };
export function halmStoff() {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }); m.customProgramCacheKey = () => 'halm';
  m.onBeforeCompile = s => { Object.assign(s.uniforms, { uZeit: zeit, uHeld: held }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uZeit; uniform vec3 uHeld;\n#ifdef USE_INSTANCING\nattribute vec3 ton;\n#endif').replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef USE_INSTANCING
      { vColor.rgb*=ton; vec3 o=instanceMatrix[3].xyz; float k=transformed.y; transformed.x+=(sin(uZeit*1.5+o.x*.5+o.z*.35)*.13+sin(uZeit*3.3+o.x*2.)*.04)*k; vec2 d=o.xz-uHeld.xz; float n=smoothstep(.9,.15,length(d))*step(abs(o.y-uHeld.y),.8); transformed.xz+=normalize(d+.001)*n*k*.9; transformed.y*=1.-n*.5; }
      #endif`).replace('#include <beginnormal_vertex>', 'vec3 objectNormal=vec3(0.,1.,0.);'); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal); vec3 nonPerturbedNormal=normal;'); }; return m;
}
// Figuren: Bild leicht vereinfacht, kraeftige Farben, heller Rand auf der Sonnenseite
export function figurStoff(alt, hell) {
  const m = new THREE.MeshLambertMaterial({ map: alt.map, emissive: '#ffffff', emissiveMap: alt.emissiveMap || null, side: alt.side }); if (!alt.emissiveMap) m.emissive.set(0); m.color.setScalar(hell); m.customProgramCacheKey = () => 'figur';
  m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', `
      vec3 t=texture2D(map,vMapUv,2.4).rgb*.72+texture2D(map,vMapUv,.6).rgb*.28; t=pow(max(t*diffuseColor.rgb,0.),vec3(.72)); float g=dot(t,vec3(.3,.55,.15)); t=mix(vec3(g),t,1.7); g=max(g,.002); float st=floor(sqrt(g)*7.+.5)/7.; t*=mix(1.,st*st/g,.38); diffuseColor.rgb=clamp(t,0.,1.);`)
    .replace('#include <opaque_fragment>', `{ float r=1.-abs(dot(normal,normalize(vViewPosition))); float k=smoothstep(.62,.68,r)*smoothstep(-.1,.2,dot(normal,directionalLights[0].direction)); outgoingLight+=diffuseColor.rgb*k*.35; }\n#include <opaque_fragment>`); }; return m;
}
export function figurLinie(dick = .014) {   // Umriss fuer Netze mit Knochen
  const m = new THREE.MeshBasicMaterial({ color: TINTE, side: THREE.BackSide }); m.customProgramCacheKey = () => 'figlinie' + dick;
  m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aussen;').replace('#include <beginnormal_vertex>', 'vec3 objectNormal=aussen;').replace('#include <project_vertex>', `transformed+=normalize(objectNormal+1e-6)*${dick.toFixed(4)}/length(modelMatrix[0].xyz);\n#include <project_vertex>`); }; return m;
}
// Steht etwas vor der Figur, sieht man sie als einfarbigen Umriss dahinter
export function schattenriss(farbe = '#4b3a9c') {
  const m = new THREE.MeshBasicMaterial({ color: farbe, depthFunc: THREE.GreaterDepth, depthWrite: false }); m.customProgramCacheKey = () => 'riss';
  m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 v_=projectionMatrix*(mvPosition+vec4(0.,0.,1.1,0.)); gl_Position.z=v_.z/v_.w*gl_Position.w; }'); }; return m;
}

// Modelle laden. Bilder darin als normale <img> laden, das geht ueberall
export function glbLader() { const l = new GLTFLoader(); l.register(p => { p.textureLoader = new THREE.TextureLoader(p.options.manager); return { name: 'bilder' }; }); return l; }
export const schein = (() => { const n = 64, c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.3, 'rgba(255,255,255,.45)'); g.addColorStop(.31, 'rgba(255,255,255,.28)'); g.addColorStop(.65, 'rgba(255,255,255,.20)'); g.addColorStop(.66, 'rgba(255,255,255,.09)'); g.addColorStop(1, 'rgba(255,255,255,.05)'); x.fillStyle = g; x.beginPath(); x.arc(32, 32, 31, 0, 7); x.fill(); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
export const punktHoehe = { value: 800 };   // Bildhoehe mal Brennweite, fuer Punktgroessen
