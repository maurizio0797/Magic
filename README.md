# Magic

## Das Spiel: Die Welt von Rheine

![Die Welt von Rheine](Bilder/welt.jpg)

Eine offene Welt im Stil alter Handheld-Spiele, mit Blick von oben. Am Anfang wählst du einen der vier Zauberer. Dann läufst du frei durch Rheine, redest mit den Leuten und zauberst. Zurzeit ohne Geschichte und ohne Aufgaben.

- Starten: `python3 -m http.server -d Spiel`, dann `http://localhost:8000` öffnen
- PC: Pfeile laufen, `Shift` rennen, `E` reden und zaubern, `M` Menü, `R` alter Bildschirm
- Handy: immer quer. Links mit dem Daumen ziehen zum Laufen, ganz nach außen ziehen zum Rennen. Rechts ist ein Knopf, der zeigt, was er gerade tut: Reden, Ansehen oder Zaubern
- Das Menü oben rechts hat Stadtkarte, Figurenwechsel, Ton, Retro-Bild und Vollbild
- An Stufen läuft man einfach dagegen, dann springt die Figur

| Was ändern? | Datei |
|---|---|
| Karte, Räume, Plätze der Leute | `Spiel/js/karte.js` |
| Häuser, Kirchen, Dinge, Möbel | `Spiel/js/bauten.js` |
| Bäume, Büsche, Gras, Blumen | `Spiel/js/pflanzen.js` |
| Wiese, Wege, Pflaster, Wasser, Klippen | `Spiel/js/boden.js` |
| Comic-Look: Licht, Muster, Tuschelinien | `Spiel/js/stoffe.js` |
| Kamera und alter Bildschirm | `Spiel/js/bild.js` |
| Rauch, Schmetterlinge, Vögel, Enten | `Spiel/js/leben.js` |
| Texte | `Spiel/js/texte.js` |
| Musik und Geräusche | `Spiel/js/klang.js` |
| Figuren tauschen, Namen, Farben, Stimmen | `Spiel/js/figuren_liste.js` |
| Laufen, Anstoßen, Springen | `Spiel/js/gang.js` |
| Ablauf, Figurenwahl, Menü | `Spiel/js/spiel.js` |
| Querformat, Zeichen, Laufknüppel | `Spiel/js/anzeige.js` |
| Aussehen von Menü, Auswahl und Knöpfen | `Spiel/spiel.css` |

Die ganze Welt entsteht beim Laden aus Code. Es gibt keine Bilddateien für die Karte. Wege, Fluss und Hügel sind geschwungene Linien in `karte.js`.

Schriften Fredoka und Pixelify Sans: freie Lizenz (SIL OFL)

## Bewohner

![Bewohner](Bilder/bewohner.jpg)

Zwölf Leute wohnen in Rheine. Keiner davon ist ein Zauberer.

| Name | Wer | Wo |
|---|---|---|
| Krix | Kobold, Händler | in seinem Laden |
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
