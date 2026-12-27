# Magic

## Die Welt: Rheine

![Rheine](Bilder/welt-rheine.jpg)

Offene Welt im Browser, für PC und Handy. Erste Stadt: Rheine an der Ems, frei nachgebaut.

- Spiel: Ordner `Spiel`. Lokal starten: `python3 -m http.server -d Spiel`, dann `http://localhost:8000` öffnen.
- Figuren tauschen: `Spiel/js/figuren_liste.js`
- Bewohner ändern (Texte, Orte, Namen): `Spiel/js/bewohner_liste.js`
- Karte ändern: `Welt/skripte/karte.py`
- Häuser und Orte ändern: `Welt/skripte/haeuser.py`, `orte.py`, `natur.py`
- Neu bauen (Python mit bpy, numpy, scipy, pillow), im Ordner `Welt/skripte`:
  `python texturen.py ../../Spiel/daten`, `python alles.py ../../Spiel/daten`, `python karte.py ../../Spiel/daten`

## Das Spiel: Wesen von Rheine

![Wesen von Rheine](Bilder/wesen-von-rheine.jpg)

Fangen, trainieren, kämpfen: 20 eigene Zauberwesen, 10 Meister und ein Sternendrache. Die Welt ist dieselbe, aber hell und im Comic-Stil.

- Starten: `python3 -m http.server -d Spiel`, dann `http://localhost:8000/wesen.html` öffnen
- Wesen, Attacken, Wiesen, Meister und Texte ändern: `Spiel/js/wesen/daten.js`
- Aussehen der Wesen ändern: `Welt/skripte/wesen/wesen.py`, dann dort `python bau.py ../../../Spiel/daten` (Python mit numpy, scikit-image, fast-simplification)
- Menübilder der Wesen: `Spiel/wesen`

## Bewohner

![Bewohner](Bilder/bewohner.jpg)

Zwölf Leute wohnen in Rheine. Keiner davon ist ein Zauberer. Reden: Taste `E`, am Handy der Knopf „Reden“.

| Name | Wer | Wo |
|---|---|---|
| Krix | Kobold, Händler | Marktplatz |
| Hanne | Marktfrau | Marktplatz |
| Faelan | Elf, Spielmann | Marktplatz |
| Funkel | Fee | Marktplatz |
| Wido | Nachtwächter | Stadtkirche |
| Jupp | Fischer | an der Ems |
| Grom | Brückentroll | Nepomukbrücke |
| Nubbi | Koboldin, Tüftlerin | Emsmühle |
| Borgrim | Zwerg, Schmied | Falkenhof |
| Dagna | Zwergin, Salzsiederin | Saline |
| Anselm | Mönch | Kloster Bentlage |
| Liora | Elfe, Jägerin | Alter Zauberbaum |

- Modelle: `Spiel/bewohner`, je ca. 14.000 Dreiecke und 1 MB. Bewegungen: `Idle`, `Walk`, `Reden`, `Gruss`, `Arbeit`
- Aussehen ändern: `Blender/Bewohner/leute.py`, dann dort `python bau.py krix` und `python bild_portraet.py krix`

# Figuren

![Vorschau](Bilder/vorschau.png)
![Gesichter](Bilder/gesichter.png)

| Figur | Typ |
|---|---|
| Aldemar | Sternen-Magier |
| Ignara | Feuer-Zauberin |
| Moosbart | Wald-Zauberer |

## Ordner

- `Modelle/PC`: ca. 45.000 Dreiecke, Texturen 2048
- `Modelle/Handy`: ca. 16.000 Dreiecke, Texturen 1024
- `Blender`: Dateien zum Bearbeiten, mit Texturen und Bau-Skripten

## Animationen

| Name | Dauer | Schleife |
|---|---|---|
| `Idle` (Stehen, Atmen, Blinzeln, Umschauen) | 6 s | ja |
| `Walk` (Laufen) | 1 s | ja |
| `Cast` (Zaubern) | 1,5 s | nein |
| `Hit` (Treffer) | 0,7 s | nein |
| `Victory` (Sieg) | 1,6 s | ja |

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

Im Ordner `Blender/Skripte` (braucht `bpy`, `scipy`, `pillow`; vorher den Ordner `out` anlegen):

- `python build.py aldemar` baut eine Figur (auch `ignara`, `moosbart`)
- `paint.py` enthält Haut, Schmutz, Nähte und Flicken
- `python vorschau.py out/Aldemar_PC.glb bild.png` macht ein Bild
