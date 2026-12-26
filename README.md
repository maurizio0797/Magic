# Magic – Zauberer-Figuren

![Alle vier](Bilder/vorschau.png)
![Aldemar](Bilder/aldemar.png)
![Ignara](Bilder/ignara.png)
![Moosbart](Bilder/moosbart.png)
![Frostan](Bilder/frostan.png)
![Nahaufnahmen](Bilder/nahaufnahmen.png)

| Figur | Typ | Stab-Hand |
|---|---|---|
| Aldemar | Sternen-Magier | links |
| Ignara | Feuer-Zauberin | rechts |
| Moosbart | Wald-Zauberer | links |
| Frostan | Eis-Magier | rechts |

## Ordner

- `Modelle/PC`: ca. 80.000 Dreiecke, Farbtextur 4096, sonst 2048
- `Modelle/Handy`: ca. 30.000 Dreiecke, Farbtextur 2048, sonst 512 bis 1024
- `Blender`: Dateien zum Bearbeiten, mit Texturen und Bau-Skripten
- `Bilder`: Bilder der fertigen PC-Modelle

## Animationen

| Name | Dauer | Schleife |
|---|---|---|
| `Idle` (Stehen) | 3 s | ja |
| `Walk` (Laufen) | 1 s | ja |
| `Cast` (Zaubern) | 1,5 s | nein |
| `Hit` (Treffer) | 0,7 s | nein |
| `Victory` (Sieg) | 1,6 s | ja |

Die Füße stehen in allen Animationen fest auf dem Boden.
Damit sie beim Laufen nicht rutschen, die Figur so schnell bewegen: Aldemar 0,64 m/s, Ignara 0,82 m/s, Moosbart 0,40 m/s, Frostan 0,82 m/s.

Zauber-Effekte an den Knochen `staff_tip` hängen (Stabspitze).
Einheit: Meter. Die Figur steht auf Höhe 0 und schaut nach +Z.

## Laden in Three.js

```js
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const gltf = await new GLTFLoader().loadAsync('Modelle/Handy/Aldemar_Handy.glb');
scene.add(gltf.scene);

const mixer = new THREE.AnimationMixer(gltf.scene);
mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, 'Idle')).play();
// in der Spielschleife: mixer.update(delta);
```

## Neu bauen

Braucht Python 3.13 mit `bpy`, `scipy`, `numpy` und `pillow`.

```
cd Blender/Skripte
python build.py aldemar      # baut PC und Handy nach out/
python ansicht.py aldemar    # Vorschau aus allen Richtungen nach bild/
python pruef.py out/Aldemar_PC.glb bild/test.png   # Posen und Bodenkontakt
```
