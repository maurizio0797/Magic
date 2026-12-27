// Freie Modelle (CC0) aus modelle/dinge.glb. Sie bekommen dieselben Farben, Muster und Tuschelinien wie der Rest.
import { THREE } from './form.js';
import { glbLader } from './stoffe.js';
const alle = {}, F = new THREE.Color();
export async function ladeModelle(datei = 'modelle/dinge.glb') { const g = await glbLader().loadAsync(datei); g.scene.traverse(o => { if (o.isMesh) alle[o.name] = o.geometry; }); }
export const gibt = n => n in alle, namen = () => Object.keys(alle);
// Stellt ein Modell in den Baukasten. s = Groesse
export function modell(B, n, x = 0, y = 0, z = 0, ry = 0, s = 1, linie = 1) {
  const g = alle[n]; if (!g) throw new Error('Modell fehlt: ' + n); const c = g.attributes.color.array;
  return B.bei(x, y, z, ry, () => B.geo(g, i => c[i * 4 + 3], i => F.setRGB(c[i * 4] / 255, c[i * 4 + 1] / 255, c[i * 4 + 2] / 255, THREE.SRGBColorSpace), 1, { linie }), s);
}
