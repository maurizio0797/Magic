// Comic-Licht: Licht und Schatten in weichen Stufen, dazu dunkle Umrisslinien.
import * as THREE from 'three';
const C = THREE.ShaderChunk;
C.lights_physical_pars_fragment = C.lights_physical_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;', 'vec3 irradiance = ( smoothstep( .02, .15, dotNL ) * .74 + smoothstep( .48, .62, dotNL ) * .26 ) * directLight.color;');
const dick = { value: 1 };
export const linienStaerke = dick;
const ausbeulen = 'transformed += normalize( objectNormal ) * min( length( ( modelViewMatrix * vec4( transformed, 1. ) ).xyz ), 16. ) * DICK * uDick / length( modelMatrix[ 0 ].xyz );';
export function linie(farbe = '#2b1b3d', mal = 1) {
  const m = new THREE.MeshBasicMaterial({ color: farbe, side: THREE.BackSide, fog: false });
  m.customProgramCacheKey = () => 'linie' + mal; m.onBeforeCompile = s => { s.uniforms.uDick = dick; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uDick;').replace('#include <project_vertex>', ausbeulen.replace('DICK', (.0021 * mal).toFixed(5)) + '\n#include <project_vertex>'); };
  return m;
}
const LINIE = linie();
export const FEIN = linie('#2b1b3d', .5);   // fuer Figuren mit vielen kleinen Teilen
export function umriss(o, m = LINIE) {      // haengt an ein Netz mit Knochen seinen Umriss
  const u = new THREE.SkinnedMesh(o.geometry, m); u.bind(o.skeleton, o.bindMatrix); u.frustumCulled = o.frustumCulled; u.boundingSphere = o.boundingSphere; u.position.copy(o.position); u.quaternion.copy(o.quaternion); u.scale.copy(o.scale); u.userData.linie = true; o.parent.add(u); return u;
}
