// Alle Orte des Abenteuers. Die Welt besteht aus Feldern (1 Feld = 1 Schritt), wie bei alten Handheld-Spielen.
// Boden: # Wald  . Wiese  p Weg  P Pflaster  ~ Fluss  o Teich  e Eis  " hohes Gras  * Blumen  b Bruecke  S Salz (rutschig)  k Beet  f Fels  s Treppe  h Holzboden  t Steinboden  W Wand
const rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
export class Karte {
  constructor(name, b, h, o = {}) { Object.assign(this, { name, b, h, zone: 0, innen: false, dunkel: false, titel: name }, o); const n = b * h; this.g = Array(n).fill(o.fuell || '#'); this.e = new Int8Array(n); this.fest = new Uint8Array(n); this.obj = []; this.ding = []; this.leute = []; this.tuer = new Map(); this.orte = []; }
  i(x, y) { return y * this.b + x; }
  in(x, y) { return x >= 0 && y >= 0 && x < this.b && y < this.h; }
  boden(x, y) { return this.in(x, y) ? this.g[y * this.b + x] : '#'; }
  ebene(x, y) { return this.in(x, y) ? this.e[y * this.b + x] : 0; }
  rechteck(x0, y0, x1, y1, z, nur) { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (this.in(x, y) && (!nur || nur.includes(this.g[this.i(x, y)]))) this.g[this.i(x, y)] = z; }
  hoch(x0, y0, x1, y1, e) { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) this.e[this.i(x, y)] = e; }
  sperr(x0, y0, x1, y1, v = 1) { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (this.in(x, y)) this.fest[this.i(x, y)] = v; }
  setz(art, x, y, o = {}) { const { b = 1, t = 1, fest = true, ...r } = o; if (fest) this.sperr(x, y, x + b - 1, y + t - 1); const q = { art, x: x + b / 2, z: y + t / 2, e: this.ebene(x, y), b, t, ...r }; this.obj.push(q); return q; }
  dinge(art, x, y, o = {}) { const d = { art, x, y, id: `${this.name}.${art}.${x}.${y}`, ...o }; this.ding.push(d); return d; }
  geht(x, y, zu, tx, ty) { this.tuer.set(this.i(x, y), { zu, x: tx, y: ty }); this.fest[this.i(x, y)] = 0; }
  frei(x, y) { return this.in(x, y) && !'#~oWV'.includes(this.g[this.i(x, y)]) && !this.fest[this.i(x, y)]; }
}

// ---------------------------------------------------------------- Rheine
export const STEINE = [  // x, y, Name; g = wie weit seine Farbe reicht
  { ort: 'Marktplatz', x: 45, y: 48, g: 10, farbe: '#ffd23f' }, { ort: 'Stadtkirche', x: 45, y: 33, g: 3, farbe: '#7fa4ff', innen: 'kirche' }, { ort: 'Falkenhof', x: 35, y: 89, g: 3, farbe: '#ff9a4a' },
  { ort: 'Nepomukbrücke', x: 68, y: 48, g: 2, farbe: '#4fd6ff' }, { ort: 'Emsmühle', x: 74, y: 31, g: 2, farbe: '#4fe0b0' }, { ort: 'Basilika', x: 82, y: 57, g: 4, farbe: '#ff86c0' },
  { ort: 'Kloster Bentlage', x: 45, y: 20, g: 3, farbe: '#c08cff' }, { ort: 'Saline', x: 9, y: 20, g: 3, farbe: '#8ff0ff' }, { ort: 'Zauberbaum', x: 9, y: 44, g: 3, farbe: '#6ff09a' }, { ort: 'Waldhügel', x: 14, y: 75, g: 5, farbe: '#fff08a' },
];
const SALZ = [ // . glatt, x Felsen. Nach dem Aendern nachspielen: Der Stein muss erreichbar bleiben.
  'xxxxxxxxxxxx.xxxx', '.......x.........', '..x...........x..', '.........x.......', 'x..........x.....', '.....x..........x', '.x...........x...', '........x........', '...x.........x...', 'xxxxxxx.xxxxxxxxx'];
export function rheine() {
  const K = new Karte('rheine', 96, 102, { titel: 'Rheine' }), r = rnd(4711);
  const wiese = (a, b, c, d) => K.rechteck(a, b, c, d, '.'), weg = (a, b, c, d) => K.rechteck(a, b, c, d, 'p');
  // Lichtungen
  wiese(22, 36, 57, 70); wiese(29, 28, 33, 36); wiese(27, 66, 54, 94); wiese(24, 2, 55, 26); wiese(4, 13, 30, 38); wiese(1, 58, 20, 67); wiese(64, 38, 93, 66); wiese(64, 24, 80, 38); wiese(3, 70, 28, 97); wiese(21, 48, 22, 52);
  // Fluss
  for (let y = 0; y < 102; y++) { const s = y > 44 && y < 62 ? 0 : Math.round(1.6 * Math.sin(y / 9)); K.rechteck(57 + s, y, 64 + s, y, '.', '#'); K.rechteck(58 + s, y, 63 + s, y, '~'); }
  K.rechteck(24, 27, 57, 28, 'o'); K.rechteck(22, 27, 23, 28, '#');  // Bach vor dem Kloster
  // Wege
  weg(22, 50, 32, 51); weg(39, 59, 40, 80); weg(23, 65, 56, 66); weg(30, 29, 31, 50); weg(30, 51, 31, 65); weg(49, 51, 57, 52); weg(5, 35, 31, 36); weg(38, 18, 39, 26); weg(30, 25, 39, 26); weg(33, 80, 40, 81); weg(33, 81, 34, 92); weg(33, 91, 44, 92); weg(64, 51, 83, 52); weg(67, 32, 68, 52); weg(66, 32, 75, 33); weg(16, 64, 23, 65); weg(9, 64, 16, 65); weg(25, 66, 26, 90); weg(13, 89, 26, 90); weg(82, 48, 83, 53);
  K.rechteck(32, 46, 48, 58, 'P'); K.rechteck(44, 44, 44, 46, 'p');
  // Bruecke
  K.rechteck(57, 51, 64, 52, 'b'); K.setz('bruecke', 57, 51, { b: 8, t: 2, fest: false });
  // Teichgarten der Basilika
  K.rechteck(74, 54, 91, 63, 'o'); K.rechteck(80, 56, 84, 58, '.'); K.rechteck(75, 60, 76, 61, '.'); K.rechteck(88, 55, 89, 56, '.');
  // Huegel, Terrassen
  K.hoch(5, 72, 23, 87, 1); K.hoch(7, 72, 21, 83, 2); K.hoch(9, 72, 19, 79, 3); for (const x of [10, 11]) { K.g[K.i(x, 79)] = 's'; K.e[K.i(x, 79)] = 2; } K.hoch(4, 13, 22, 33, 1); K.hoch(4, 37, 14, 46, 1);
  // Irrgarten vor dem Zauberbaum
  wiese(4, 38, 14, 46); { const R = rnd(90), W = 9, H = 5, da = new Set(), geh = (cx, cy) => { da.add(cx + ',' + cy); K.g[K.i(2 + cx * 2, 48 + cy * 2)] = 'f'; const v = [[1, 0], [-1, 0], [0, 1], [0, -1]].sort(() => R() - .5); for (const [a, b] of v) { const x = cx + a, y = cy + b; if (x < 0 || y < 0 || x >= W || y >= H || da.has(x + ',' + y)) continue; K.g[K.i(2 + cx * 2 + a, 48 + cy * 2 + b)] = 'f'; geh(x, y); } }; K.rechteck(1, 47, 20, 57, '#'); geh(8, 1); for (const y of [50, 51]) K.rechteck(19, y, 22, y, 'p'); K.g[K.i(19, 51)] = '#'; K.g[K.i(9, 47)] = '.'; K.g[K.i(9, 48)] = 'f'; K.g[K.i(8, 48)] = 'f'; K.g[K.i(10, 48)] = 'f'; }

  // Haeuser: x, y = linke obere Ecke. Die Tuer ist unten in der Mitte.
  const haus = (x, y, stil, farbe, dach, zu, tx, ty) => { K.setz('haus', x, y, { b: 5, t: 4, stil, farbe, dach, r: r() }); const d = [x + 2, y + 3]; if (zu) K.geht(...d, zu, tx, ty); else K.dinge('tuer', ...d); K.rechteck(x + 2, y + 4, x + 2, y + 4, 'p', '.'); };
  haus(24, 45, 1, '#f3e2c0', 'blau', 'zauberhaus', 5, 7); K.rechteck(26, 49, 26, 50, 'p'); haus(24, 53, 1, '#f6c98e', 'rot', 'hanne', 4, 6); K.rechteck(26, 57, 30, 57, 'p'); haus(34, 61, 1, '#cfe3b4', 'rot', 'laden', 4, 6); haus(42, 61, 0, '#e9a68c', 'blau'); haus(49, 61, 1, '#f3e2c0', 'rot'); haus(50, 46, 0, '#dfd3b8', 'rot'); K.rechteck(52, 50, 52, 50, 'p'); haus(50, 54, 1, '#bcd8e8', 'blau'); haus(24, 60, 0, '#e2b27a', 'rot'); haus(24, 39, 1, '#f1d3c8', 'rot'); K.rechteck(26, 43, 30, 43, 'p');
  K.rechteck(36, 65, 36, 65, 'p'); haus(33, 68, 0, '#e6cf9f', 'rot'); haus(43, 68, 1, '#d5e0ee', 'blau'); K.rechteck(35, 72, 45, 72, 'p');
  haus(29, 77, 2, '#b9b2a6', 'blau', 'schmiede', 4, 6); K.rechteck(31, 81, 33, 81, 'p'); haus(86, 38, 1, '#f6c98e', 'rot'); haus(88, 44, 1, '#f3e2c0', 'blau'); K.rechteck(84, 49, 90, 49, 'p'); K.rechteck(90, 48, 90, 48, 'p');
  // Grosse Bauten
  K.setz('dionysius', 37, 37, { b: 18, t: 7 }); K.geht(44, 43, 'kirche', 6, 13); K.setz('basilika', 72, 39, { b: 13, t: 9 }); K.setz('falkenhof', 42, 76, { b: 12, t: 13 }); K.setz('bentlage', 30, 4, { b: 17, t: 13 }); K.sperr(34, 9, 43, 16, 0); K.geht(37, 8, 'kloster', 7, 11); weg(37, 9, 38, 17); K.setz('gradierwerk', 5, 14, { b: 17, t: 4 }); K.setz('muehle', 66, 25, { b: 5, t: 7 }); K.geht(68, 31, 'muehle', 5, 9); K.setz('rad', 65, 28, { b: 1, t: 3 });
  K.dinge('tuer', 78, 47, { text: 'Die Basilika ist zu. An der Tür hängt ein Zettel: „Probe des Kirchenchors. Bitte Ohren zuhalten.“' }); K.dinge('tuer', 48, 88, { text: 'Das Tor vom Falkenhof ist zu. Seit elfhundert Jahren geht es nur sonntags auf.' });
  K.setz('zauberbaum', 7, 39, { b: 5, t: 4 }); K.setz('portal', 5, 59, { b: 7, t: 3 }); K.setz('brunnen', 39, 51, { b: 3, t: 3 });
  // Marktplatz
  for (const [x, y, c] of [[33, 47, 'stand1'], [37, 46, 'stand2'], [33, 56, 'stand3'], [45, 56, 'stand1']]) K.setz(c, x, y, { b: 2, t: 1 });
  for (const [x, y] of [[36, 57], [44, 57], [32, 52], [48, 47], [29, 49], [29, 64], [41, 64], [55, 53], [55, 50], [66, 53], [72, 50], [80, 53], [69, 34], [32, 34], [40, 24], [37, 19], [27, 89], [24, 67], [36, 92], [8, 66], [16, 66], [21, 49]]) if (K.frei(x, y)) K.setz('laterne', x, y);
  for (const [x, y] of [[36, 53], [43, 53], [70, 53], [42, 22], [70, 34]]) if (K.frei(x, y) && K.frei(x + 1, y)) K.setz('bank', x, y, { b: 2 });
  for (const [x, y, a] of [[32, 48, 'fass'], [35, 47, 'kisten'], [39, 64, 'fass'], [33, 64, 'fass'], [28, 80, 'fass'], [34, 79, 'kisten'], [71, 31, 'kisten'], [65, 33, 'fass'], [22, 22, 'fass'], [23, 45, 'fass'], [47, 57, 'kisten']]) if (K.frei(x, y)) K.setz(a, x, y);
  // Hecke um den Kirchhof
  for (let x = 36; x <= 55; x++) if (x !== 44) K.setz('hecke', x, 45); K.setz('hecke', 36, 44); K.setz('hecke', 55, 44);
  // Salzfeld
  K.rechteck(4, 22, 20, 31, 'S'); SALZ.forEach((z, j) => [...z].forEach((c, i) => { if (c === 'x') { K.setz('salzfels', 4 + i, 22 + j); } })); K.rechteck(4, 32, 22, 33, '.'); K.rechteck(4, 18, 22, 21, '.'); for (let y = 22; y <= 31; y++) for (let x = 21; x <= 22; x++) if (K.g[K.i(x, y)] !== '#') { K.g[K.i(x, y)] = '.'; K.setz('fels', x, y); } K.sperr(3, 13, 3, 33);

  // Dinge, die etwas tun
  STEINE.forEach((s, n) => { if (!s.innen) K.dinge('stein', s.x, s.y, { n }); });
  K.dinge('dorn', 44, 45); for (const [x, y] of [[67, 48], [69, 48], [67, 47], [68, 47], [69, 47], [67, 49], [68, 49], [69, 49]]) { K.g[K.i(x, y)] = '.'; K.dinge('dorn', x, y); }
  K.rechteck(66, 46, 66, 52, 'p'); K.rechteck(67, 46, 70, 46, 'p'); K.rechteck(70, 46, 70, 52, 'p');
  K.dinge('fackel', 33, 89); K.dinge('fackel', 37, 89);
  K.dinge('keim', 18, 34); K.dinge('keim', 9, 47);
  for (const [x, y, h] of [[4, 62, 0], [7, 62, 1], [10, 62, 2], [13, 62, 3]]) K.dinge('saeule', x, y, { h });
  for (const x of [7, 8, 9]) K.dinge('tor', x, 61);
  K.setz('hoehle', 14, 88, { fest: false }); K.geht(14, 88, 'hoehle1', 9, 13); K.sperr(13, 88, 13, 88); K.sperr(15, 88, 15, 88); K.setz('hoehle', 17, 80, { fest: false }); K.geht(17, 80, 'hoehle2', 8, 2); K.sperr(16, 80, 16, 80); K.sperr(18, 80, 18, 80);
  // Schilder
  const schild = (x, y, text) => { if (K.fest[K.i(x, y)]) throw Error('Schild belegt ' + x + ',' + y); K.g[K.i(x, y)] === '#' && (K.g[K.i(x, y)] = '.'); K.dinge('schild', x, y, { text }); };
  schild(32, 57, ['MARKTPLATZ', 'Das Herz von Rheine.']); schild(32, 37, ['Nach Norden: Kloster Bentlage', 'Nach Westen: Saline']); schild(41, 74, ['Nach Süden: Falkenhof', 'Schmiede Borgrim. Hier wird gehämmert.']); schild(65, 50, ['Nach Norden: Emsmühle', 'Nach Osten: Basilika']); schild(23, 52, ['Nach Westen: Zauberwald', 'Vorsicht, man verläuft sich leicht.']); schild(24, 64, ['Nach Westen: Weltentor', 'Nach Süden: Waldhügel']); schild(24, 34, ['Saline Gottesgabe', 'Der Boden ist glatt. Man rutscht bis zum nächsten Fels.']); schild(37, 21, ['Kloster Bentlage', 'Bitte leise.']); schild(24, 91, ['Waldhügel', 'Der Weg nach oben führt durch die Höhle.']);
  // Sternsplitter zum Sammeln
  for (const [x, y] of [[23, 69], [56, 63], [92, 65], [79, 26], [54, 4], [26, 24], [28, 37], [2, 52], [6, 85], [53, 93], [75, 60], [29, 94]]) { if (K.g[K.i(x, y)] === '#') K.g[K.i(x, y)] = '.'; K.dinge('splitter', x, y); }
  // Leute
  K.leute.push({ name: 'Hanne', x: 38, y: 47, r: 0, ry: 0 }, { name: 'Faelan', x: 42, y: 51, r: 0, ry: .5 }, { name: 'Funkel', x: 37, y: 55, r: 0, ry: 0 }, { name: 'Wido', x: 46, y: 46, r: 0, ry: -.5 }, { name: 'Jupp', x: 57, y: 55, r: 0, ry: 1.57 }, { name: 'Grom', x: 58, y: 51, r: 0, ry: -1.57, breit: true }, { name: 'Nubbi', x: 69, y: 32, r: 0, ry: 0 }, { name: 'Dagna', x: 20, y: 35, r: 0, ry: 0 }, { name: 'Liora', x: 21, y: 49, r: 0, ry: 0 });
  // Bewuchs
  const nah = (x, y, z) => [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => z.includes(K.boden(x + a, y + b))); const belegt = new Set(K.ding.map(d => K.i(d.x, d.y)).concat(K.leute.map(l => K.i(l.x, l.y)), [...K.tuer.keys()].flatMap(i => [i, i + K.b])));
  for (const [x0, y0, x1, y1] of [[46, 90, 53, 93], [28, 84, 31, 90], [49, 18, 54, 24], [25, 17, 34, 23], [72, 64, 92, 65], [66, 58, 72, 64], [75, 27, 79, 29], [23, 30, 28, 33], [4, 91, 12, 95], [18, 92, 23, 95], [43, 74, 54, 75], [48, 59, 49, 60]]) for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (K.boden(x, y) === '.' && !K.fest[K.i(x, y)] && !belegt.has(K.i(x, y)) && r() < .93) K.g[K.i(x, y)] = '"';
  for (let y = 0; y < K.h; y++) for (let x = 0; x < K.b; x++) if (K.boden(x, y) === '.' && !K.fest[K.i(x, y)] && !belegt.has(K.i(x, y)) && !nah(x, y, 'S') && r() < .075) K.g[K.i(x, y)] = '*';
  for (let y = 0; y < K.h - 1; y += 2) for (let x = 0; x < K.b - 1; x += 2) if ([[0, 0], [1, 0], [0, 1], [1, 1]].every(([a, b]) => K.boden(x + a, y + b) === '#')) K.setz('baum', x, y, { b: 2, t: 2, v: Math.floor(r() * 3), voll: true });
  for (let y = 0; y < K.h; y++) for (let x = 0; x < K.b; x++) if (K.boden(x, y) === '#' && !K.fest[K.i(x, y)]) K.setz('busch', x, y);
  return K;
}

// ---------------------------------------------------------------- Innenraeume
// W Wand  . Boden  D Ausgang  B Bett  T Tisch  H Hocker  R Regal  X Theke  C Kiste  F Fass  O Ofen  P Pflanze  L Lampe  Q Kirchenbank  K Kerze  A Altarstein  Y Kristall-Lampe  M Maschine  E Amboss
const MOEBEL = { B: 'bett', T: 'tisch', H: 'hocker', R: 'regal', X: 'theke', C: 'kiste', F: 'fass', O: 'ofen', P: 'pflanze', L: 'lampe', Q: 'kirchenbank', M: 'maschine', E: 'amboss', G: 'fels' };
function raum(name, titel, zone, bild, zurueck, o = {}) {
  const K = new Karte(name, bild[0].length, bild.length, { innen: true, titel, zone, fuell: 'V', kirche: !!o.kirche, dunkel: !!o.dunkel }), f = o.boden || 'h'; bild.forEach((z, y) => [...z].forEach((c, x) => { const i = K.i(x, y); K.g[i] = c === 'W' ? 'W' : c === ' ' ? 'V' : 'Sof'.includes(c) ? c : f; if (MOEBEL[c]) K.setz(MOEBEL[c], x, y); if (c === 'D') K.geht(x, y, 'rheine', ...zurueck); if (c === 'K') K.dinge('kerze', x, y); if (c === 'U') K.dinge('schieb', x, y); if (c === 'Z') K.dinge('schalter', x, y, { flach: true }); if (c === 'I') K.dinge('fackel', x, y); if (c === 'N') K.dinge('gitter', x, y); if (c === 'J') K.dinge('dorn', x, y); if (c === '+') K.dinge('splitter', x, y); })); return K;
}
export const RAEUME = {
  zauberhaus: () => { const K = raum('zauberhaus', 'Haus der Zauberer', 0, ['WWWWWWWWWWW', 'WBRB.R.BRBW', 'W.........W', 'W.........W', 'W..HTTH...W', 'WP.HTTH..OW', 'W.........W', 'WC.......FW', 'WWWWWDWWWWW'], [26, 49]); return K; },
  hanne: () => raum('hanne', 'Hannes Stube', 0, ['WWWWWWWWW', 'WR.O.O.RW', 'W.......W', 'W.HTTH..W', 'W..TT..BW', 'WP.....CW', 'W.......W', 'WWWWDWWWW'], [26, 57]),
  laden: () => { const K = raum('laden', 'Krix’ Laden', 0, ['WWWWWWWWW', 'WRRR.RRRW', 'W.......W', 'WXXXXX..W', 'W.......W', 'WC.....FW', 'WCC...FFW', 'WWWWDWWWW'], [36, 65]); K.leute.push({ name: 'Krix', x: 3, y: 2, r: 0, ry: 0, theke: true }); return K; },
  schmiede: () => { const K = raum('schmiede', 'Schmiede', 2, ['WWWWWWWWW', 'WC.O.O.FW', 'W.......W', 'W..E....W', 'W......TW', 'WF.....CW', 'W.......W', 'WWWWDWWWW'], [31, 81], { boden: 't' }); K.leute.push({ name: 'Borgrim', x: 4, y: 3, r: 0, ry: -.9 }); return K; },
  kirche: () => { const K = raum('kirche', 'Stadtkirche', 1, ['WWWWWWWWWWWWW', 'WP.........PW', 'W...........W', 'W.....K.....W', 'W...........W', 'W...........W', 'W..K.....K..W', 'W...........W', 'W.....K.....W', 'W...........W', 'WQQQQ...QQQQW', 'W...........W', 'WQQQQ...QQQQW', 'W...........W', 'WWWWWWDWWWWWW'], [44, 44], { boden: 't', kirche: true }); K.dinge('stein', 6, 6, { n: 1 }); return K; },
  muehle: () => { const K = raum('muehle', 'Emsmühle', 4, ['WWWWWWWWWWW', 'WF.M...M.CW', 'W.........W', 'W...Z.Z...W', 'W....Z....W', 'W.U.G.....W', 'W...U..U..W', 'W.........W', 'W.......G.W', 'W.........W', 'WWWWWDWWWWW'], [68, 32]); K.dinge('hebel', 9, 3); return K; },
  kloster: () => { const K = raum('kloster', 'Klosterbücherei', 6, ['WWWWWWWWWWWWWWW', 'WRRRRRR.RRRRRRW', 'W.............W', 'W.RRR.RRR.RRR.W', 'W.............W', 'W.RRR.....RRR.W', 'W......T......W', 'W.RRR.....RRR.W', 'W.............W', 'WP.HTTH.HTTH.PW', 'W.............W', 'W.............W', 'WWWWWWWDWWWWWWW'], [37, 9], { boden: 't' }); K.leute.push({ name: 'Anselm', x: 7, y: 5, r: 0, ry: 0 }); return K; },
  hoehle1: () => { const K = raum('hoehle1', 'Waldhügel-Höhle', 9, ['WWWWWWWWWWWWWWWWWWW', 'WI....WW...WW....IW', 'W.WWW.WW...WW.WWW.W', 'W.W...WWNNNWW...W.W', 'W.W.WWW.....WWW.W.W', 'W.W.....G.G.....W.W', 'W.WWWWW.....WWWWW.W', 'W.................W', 'WWWW.WWW...WWW.WWWW', 'W....W.......W....W', 'W.WWWW.G...G.WWWW.W', 'W.W.............W.W', 'W...W.........W...W', 'WI..W.........W..IW', 'WWWWWWWWWDWWWWWWWWW'], [14, 89], { boden: 'f', dunkel: true }); K.geht(9, 1, 'hoehle2', 8, 8); K.dinge('leiter', 9, 1, { flach: true, hoch: true }); return K; },
  hoehle2: () => { const K = raum('hoehle2', 'Obere Höhle', 9, ['WWWWWWWWWWWWWWWWW', 'W+oooWW...WW....W', 'WooooWW...WW....W', 'Wooo..WNNNW.....W', 'W...............W', 'W..U.........U..W', 'W......G........W', 'W....Z.....Z....W', 'W...............W', 'W...............W', 'WWWWWWWWWWWWWWWWW'], [14, 89], { boden: 'f', dunkel: true }); K.geht(8, 1, 'rheine', 17, 81); K.dinge('leiter', 8, 1, { flach: true, hoch: true }); K.geht(8, 9, 'hoehle1', 9, 2); K.dinge('leiter', 8, 9, { flach: true }); return K; },
};
