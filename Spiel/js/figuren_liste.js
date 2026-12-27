// Hier tauschst du die Figuren aus: Datei nach Spiel/figuren/ legen und den Namen eintragen.
export const FIGUREN = [
  { name: 'Aldemar', wer: 'Sternen-Magier', satz: 'Holt die Sterne vom Himmel.', datei: 'figuren/Aldemar_Handy.glb', art: 'stern', farbe: '#a9b9ff', farbe2: '#fff0b0' },
  { name: 'Ignara', wer: 'Feuer-Zauberin', satz: 'Lässt Funken und Flammen tanzen.', datei: 'figuren/Ignara_Handy.glb', art: 'feuer', farbe: '#ff7a30', farbe2: '#ffd46a' },
  { name: 'Moosbart', wer: 'Wald-Zauberer', satz: 'Lässt alles wachsen und blühen.', datei: 'figuren/Moosbart_Handy.glb', art: 'moos', farbe: '#6dff8c', farbe2: '#e2ff9c' },
  { name: 'Frostan', wer: 'Eis-Zauberer', satz: 'Bringt Eis und Schnee mit.', datei: 'figuren/Frostan_Handy.glb', art: 'eis', farbe: '#7fdcff', farbe2: '#ffffff' },
];
// Die Bewohner von Rheine. stimme = Tonhoehe in Hertz, flug = schwebt. Ihre Texte stehen in texte.js, ihre Plaetze in karte.js.
export const BEWOHNER = [
  { name: 'Krix', wer: 'Kobold, Händler', farbe: '#b9d45a', stimme: 330 },
  { name: 'Hanne', wer: 'Marktfrau', farbe: '#f0a070', stimme: 235 },
  { name: 'Faelan', wer: 'Elf, Spielmann', farbe: '#6fd0dc', stimme: 165 },
  { name: 'Funkel', wer: 'Fee', farbe: '#ff9fe0', stimme: 620, flug: true },
  { name: 'Wido', wer: 'Nachtwächter', farbe: '#8fa8ff', stimme: 120 },
  { name: 'Jupp', wer: 'Fischer', farbe: '#7fc0ea', stimme: 105 },
  { name: 'Grom', wer: 'Brückentroll', farbe: '#a8c878', stimme: 62 },
  { name: 'Nubbi', wer: 'Koboldin, Tüftlerin', farbe: '#ffb04a', stimme: 390 },
  { name: 'Borgrim', wer: 'Zwerg, Schmied', farbe: '#ff9058', stimme: 82 },
  { name: 'Dagna', wer: 'Zwergin, Salzsiederin', farbe: '#ffd76a', stimme: 200 },
  { name: 'Anselm', wer: 'Mönch', farbe: '#d8b0ff', stimme: 135 },
  { name: 'Liora', wer: 'Elfe, Jägerin', farbe: '#9be86a', stimme: 260 },
];
