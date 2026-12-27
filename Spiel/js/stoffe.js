// Oberflaechen, Himmel, Nebel und Lampenlicht. Alles Feste in der Welt nutzt einen gemeinsamen Stoff.
import * as THREE from 'three';

export const TAG = !!globalThis.MAGIC_TAG;   // heller Tag im Comic-Look (abenteuer.html), sonst Abend (index.html)
export const zeit = { value: 0 };
export const wach = { value: 0 };            // 0..1: wie viele Leuchtsteine schon wach sind
export const SONNE = (TAG ? new THREE.Vector3(-0.50, 0.74, 0.46) : new THREE.Vector3(-0.62, 0.36, 0.55)).normalize();
export const WELT = 800;                     // Kantenlaenge in Metern
export const lichtkarte = { value: null };   // Lampenlicht am Boden, von oben gesehen
export const spieler = { value: new THREE.Vector3() };

// Himmel: dieselbe Funktion faerbt Himmel, Nebel und Wasser, darum passt alles zusammen.
export const HIMMEL = /* glsl */`
uniform float uZeit; uniform float uWach; uniform vec3 uSonne;
float hz(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float rauschen(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hz(i),hz(i+vec2(1,0)),f.x),mix(hz(i+vec2(0,1)),hz(i+vec2(1,1)),f.x),f.y); }
float wolken(vec2 p){ float a=.5,s=0.; for(int i=0;i<4;i++){ s+=a*rauschen(p); p=p*2.03+vec2(17.3,9.1); a*=.5; } return s; }
vec3 himmelsfarbe(vec3 d){
  float h=max(d.y,0.); float s=max(dot(normalize(vec3(d.x,0.,d.z)+1e-4),normalize(vec3(uSonne.x,0.,uSonne.z))),0.);
  ${TAG ? 'vec3 tief=vec3(.030,.200,.720), mitte=vec3(.110,.440,.950), rand=vec3(.560,.840,1.0), glut=vec3(1.0,.96,.84);' : 'vec3 tief=vec3(.028,.040,.135), mitte=vec3(.115,.105,.300), rand=vec3(.36,.24,.42), glut=vec3(1.0,.47,.25);'}
  vec3 c=mix(rand,mitte,smoothstep(0.,.26,h)); c=mix(c,tief,smoothstep(.16,.75,h));
  c=mix(c,glut,pow(s,2.6)*exp(-h*6.5)*${TAG ? '.35' : '.80'}); c+=vec3(1.,.55,.30)*pow(max(dot(d,uSonne),0.),26.)*.28;
  return c;
}`;
export const NEBEL = /* glsl */`
vec3 nebeln(vec3 col, vec3 weg, float augeY){
  float l=length(weg); vec3 d=weg/max(l,1e-3); float y=augeY+weg.y;
  float n=1.-exp(-pow(l*${TAG ? '.0019,1.9' : '.0027,1.6'})); float dunst=(1.-exp(-l*.013))*exp(-max(y+.5,0.)*.13)*${TAG ? '.05' : '.34'};
  float a=clamp(n+dunst*(1.-n),0.,1.); vec3 f=himmelsfarbe(normalize(vec3(d.x,max(d.y,.015),d.z))); ${TAG ? '' : 'f=mix(f,vec3(.21,.30,.44),dunst*.35*(1.-n));'} return mix(col,f,a);
}`;
export const himmelUniformen = { uZeit: zeit, uWach: wach, uSonne: { value: SONNE } };

// Nebel fuer alle eingebauten Materialien (auch die Figuren) umstellen
THREE.ShaderChunk.fog_pars_vertex = `#ifdef USE_FOG\nvarying vec3 vWeg; varying float vAuge;\n#endif`;
THREE.ShaderChunk.fog_vertex = `#ifdef USE_FOG\nvWeg=transpose(mat3(viewMatrix))*mvPosition.xyz; vAuge=cameraPosition.y;\n#endif`;
THREE.ShaderChunk.fog_pars_fragment = `#ifdef USE_FOG\nvarying vec3 vWeg; varying float vAuge;\n${HIMMEL}${NEBEL}\n#endif`;
THREE.ShaderChunk.fog_fragment = `#ifdef USE_FOG\n#ifdef GLUT\n{ float l_=length(vWeg); gl_FragColor.a*=exp(-pow(l_*.0030,1.6)); }\n#else\ngl_FragColor.rgb=nebeln(gl_FragColor.rgb,vWeg,vAuge);\n#endif\n#endif`;
export function mitHimmel(m, extra) {   // gibt einem Material die gemeinsamen Werte
  const alt = m.onBeforeCompile;
  m.onBeforeCompile = (s, r) => { Object.assign(s.uniforms, himmelUniformen); if (alt) alt.call(m, s, r); if (extra) extra(s); };
  return m;
}

let F, R, E;
async function bild(url) { const i = new Image(); i.src = url; await i.decode(); return i; }
function schichten(img, srgb) {
  const n = img.width, t = img.height / n, c = document.createElement('canvas'); c.width = n; c.height = n;
  const x = c.getContext('2d', { willReadFrequently: true }), d = new Uint8Array(n * n * 4 * t);
  for (let i = 0; i < t; i++) { x.setTransform(1, 0, 0, -1, 0, n); x.drawImage(img, 0, i * n, n, n, 0, 0, n, n); d.set(x.getImageData(0, 0, n, n).data, i * n * n * 4); }
  const a = new THREE.DataArrayTexture(d, n, n, t); a.format = THREE.RGBAFormat; a.wrapS = a.wrapT = THREE.RepeatWrapping; a.minFilter = THREE.LinearMipmapLinearFilter; a.magFilter = THREE.LinearFilter; a.generateMipmaps = true; a.anisotropy = 4;
  if (srgb) a.colorSpace = THREE.SRGBColorSpace; a.needsUpdate = true; return a;
}
export let laubBild;
export async function ladeStoffe() {
  const [f, r, e, l] = await Promise.all(['farbe', 'relief', 'leucht', 'laub'].map(n => bild(`daten/${n}.webp`)));
  F = { value: schichten(f, true) }; R = { value: schichten(r) }; E = { value: schichten(e) };
  laubBild = new THREE.Texture(l); laubBild.colorSpace = THREE.SRGBColorSpace; laubBild.anisotropy = 4; laubBild.needsUpdate = true;
  lichtkarte.value = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); lichtkarte.value.needsUpdate = true;
}
export const stoffUniformen = s => Object.assign(s.uniforms, { uF: F, uR: R, uE: E, uLicht: lichtkarte });
export const RELIEF = /* glsl */`
vec3 relief(vec3 n, vec3 pos, vec2 uv, vec2 xy, float st){
  vec3 q0=dFdx(pos),q1=dFdy(pos); vec2 s0=dFdx(uv),s1=dFdy(uv); vec3 q1p=cross(q1,n),q0p=cross(n,q0); vec3 T=q1p*s0.x+q0p*s1.x,B=q1p*s0.y+q0p*s1.y;
  float det=max(dot(T,T),dot(B,B)); float k=det==0.?0.:inversesqrt(det); vec2 m=(xy*2.-1.)*st; return normalize(T*m.x*k+B*m.y*k+n*sqrt(max(1.-dot(m,m),.05)));
}
vec3 lampen(vec3 p, vec3 n, sampler2D k){ vec2 u=p.xz/${WELT.toFixed(1)}+.5; vec3 c=texture2D(k,u).rgb; c=c*c*3.2; return c/(1.+.95*max(c.r,max(c.g,c.b)))${TAG ? '*.06' : ''}; }`;

// Gemeinsamer Stoff: Farbe am Eckpunkt mal Oberflaeche aus dem Bilderstapel
export function weltStoff({ instanz = true, wind = 0 } = {}) {
  const m = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 });
  m.customProgramCacheKey = () => 'welt' + wind;
  return mitHimmel(m, s => {
    stoffUniformen(s);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      attribute vec4 color; varying vec4 vF; varying vec2 vU; varying vec3 vP; varying float vI; varying vec3 vTon;
      #ifdef USE_INSTANCING
      attribute vec3 ton;
      #endif`).replace('#include <begin_vertex>', `#include <begin_vertex>
      vF=vec4(color.rgb*color.rgb,floor(color.a*255.+.5)); vU=uv; vI=0.; vTon=vec3(1.);
      vec4 w_=vec4(transformed,1.);
      #ifdef USE_INSTANCING
      w_=instanceMatrix*w_; vI=fract(instanceMatrix[3].x*.371+instanceMatrix[3].z*.173); vTon=ton;
      #endif
      vP=(modelMatrix*w_).xyz;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      precision highp sampler2DArray; uniform sampler2DArray uF,uR,uE; uniform sampler2D uLicht; varying vec4 vF; varying vec2 vU; varying vec3 vP; varying float vI; varying vec3 vTon;${RELIEF}`)
      .replace('#include <map_fragment>', `float la=floor(vF.a+.5); vec4 tf=texture(uF,vec3(vU,la)); vec4 tr=texture(uR,vec3(vU,la)); vec3 ton_=la<.5?vTon:mix(vec3(1.),vTon,.25); diffuseColor.rgb=tf.rgb*vF.rgb*ton_;${TAG ? ' { vec3 w=mix(texture(uF,vec3(vU,la),3.2).rgb,tf.rgb,.38); w=w*vF.rgb*ton_; float g_=dot(w,vec3(.3,.5,.2)); w=max(mix(vec3(g_),w,1.28),0.); diffuseColor.rgb=pow(w,vec3(.74))*1.08; }' : ''}
        float moos=smoothstep(.2,1.,normalize(cross(dFdx(vP),dFdy(vP))).y); diffuseColor.rgb*=1.-.10*moos*smoothstep(.45,.8,rauschen(vP.xz*.8+vP.y));`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(tr.b,.08,1.);')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor=la==9.?.55:0.;')
      .replace('#include <normal_fragment_maps>', `normal=relief(normal,-vViewPosition,vU,tr.xy,${TAG ? '.30' : 'la==7.?.35:1.0'});`)
      .replace('#include <emissivemap_fragment>', `float le=texture(uE,vec3(vU,la)).r; float an=smoothstep(.45,.75,vF.r); float fl=.90+.10*sin(uZeit*(1.3+vI*1.7)+vI*40.+floor(vP.y*.4)*2.1)+.05*sin(uZeit*7.3+vI*90.+vP.x);
        ${TAG ? 'if(la==7.) totalEmissiveRadiance+=mix(vec3(.10,.30,.52),vec3(.55,.80,.95),smoothstep(-.3,.6,normalize(vWeg).y+fract(vP.y*.31)*.5))*le*.62;' : 'if(la==7.) totalEmissiveRadiance+=tf.rgb*tf.rgb*le*an*fl*vec3(7.5,4.6,2.4);'} if(la==16.) totalEmissiveRadiance+=tf.rgb*tf.rgb*le*an*fl*1.7;
        vec3 lk=lampen(vP,normal,uLicht); totalEmissiveRadiance+=diffuseColor.rgb*lk*exp(-max(vP.y-2.5,0.)*.34);`);
  });
}
// Laub: Karten mit Durchsicht, weichen Normalen und Wind
export function laubStoff() {
  const m = new THREE.MeshStandardMaterial({ map: laubBild, alphaTest: .42, side: THREE.DoubleSide, roughness: .9 });
  m.customProgramCacheKey = () => 'laub';
  mitHimmel(m, s => {
    stoffUniformen(s);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      attribute vec4 color; varying vec3 vF; varying vec3 vP; varying float vH; uniform float uZeitV;
      #ifdef USE_INSTANCING
      attribute vec3 ton;
      #endif`).replace('#include <begin_vertex>', `#include <begin_vertex>
      vF=color.rgb*color.rgb; vH=color.a; vec4 w_=vec4(transformed,1.);
      #ifdef USE_INSTANCING
      w_=instanceMatrix*w_; vF*=ton;
      #endif
      float t_=uZeitV; float st=.05+.035*sin(t_*.31+w_.x*.02); transformed.x+=sin(t_*1.1+w_.x*.35+w_.y*.5)*st*(.4+transformed.y*.12)+sin(t_*3.7+position.x*4.+position.y*3.)*.018; transformed.z+=cos(t_*.9+w_.z*.4)*st*(.3+transformed.y*.09); vP=(modelMatrix*w_).xyz;`);
    s.uniforms.uZeitV = zeit;
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      uniform sampler2D uLicht; varying vec3 vF; varying vec3 vP; varying float vH;${RELIEF}`)
      .replace('#include <map_fragment>', '#include <map_fragment>\n ' + (TAG ? 'vec3 l_=mix(vec3(dot(diffuseColor.rgb,vec3(.33))),diffuseColor.rgb,.45)*pow(vF,vec3(.62)); diffuseColor.rgb=l_*vec3(1.75,1.95,1.45);' : 'diffuseColor.rgb*=vF*1.35;'))
      .replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal); vec3 nonPerturbedNormal=normal;')
      .replace('#include <emissivemap_fragment>', `vec3 sicht=normalize(vWeg); totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.55,.32)*pow(max(dot(sicht,uSonne),0.),5.)*${TAG ? '.15' : '.55'}; totalEmissiveRadiance+=diffuseColor.rgb*lampen(vP,normal,uLicht)*exp(-max(vP.y-3.,0.)*.25); totalEmissiveRadiance+=vF*vH*(.75+.25*sin(uZeit*.8+vP.x*.4+vP.y*.3))*${TAG ? '.5' : '2.1'};`);
  });
  return m;
}
