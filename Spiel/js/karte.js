// Die Welt aus Feldern (1 Feld = 1 Meter). Laufen kann man frei, nicht nur von Feld zu Feld.
// Boden: # dichter Wald (Rand der Welt)  w lichter Wald  . Wiese  p Weg  P Pflaster  ~ Fluss  o Teich  B Steg  " hohes Gras  * Blumen  b Bruecke  S Salz  f Fels  s Treppe  h Holzboden  t Steinboden  W Wand  V nichts
const rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
export class Karte {
  constructor(name, b, h, o = {}) { Object.assign(this, { name, b, h, innen: false, dunkel: false, titel: name }, o); const n = b * h; this.g = Array(n).fill(o.fuell || '#'); this.e = new Int8Array(n); this.fest = new Uint8Array(n); this.obj = []; this.ding = []; this.leute = []; this.tuer = new Map(); this.bruecken = []; }
  i(x, y) { return y * this.b + x; }
  in(x, y) { return x >= 0 && y >= 0 && x < this.b && y < this.h; }
  // fest: 0 frei, 1 ganzes Feld zu, 2 runder Gegenstand in der Mitte
  boden(x, y) { return this.in(x, y) ? this.g[y * this.b + x] : '#'; }
  ebene(x, y) { return this.in(x, y) ? this.e[y * this.b + x] : 0; }
  rechteck(x0, y0, x1, y1, z, nur) { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (this.in(x, y) && (!nur || nur.includes(this.g[this.i(x, y)]))) this.g[this.i(x, y)] = z; }
  hoch(x0, y0, x1, y1, e) { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) this.e[this.i(x, y)] = e; }
  sperr(x0, y0, x1, y1, v = 1) { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (this.in(x, y)) this.fest[this.i(x, y)] = v; }
  setz(art, x, y, o = {}) { const { b = 1, t = 1, fest = 1, ...r } = o; if (fest) this.sperr(x, y, x + b - 1, y + t - 1, fest); const q = { art, x: x + b / 2, z: y + t / 2, e: this.ebene(x, y), b, t, ...r }; this.obj.push(q); return q; }
  dinge(art, x, y, o = {}) { if (art !== 'tuer' && art !== 'leiter') this.fest[this.i(x, y)] = 2; this.ding.push({ art, x, y, ...o }); }
  person(name, x, y, ry = 0, o = {}) { this.fest[this.i(x, y)] = 2; this.leute.push({ name, x, y, ry, ...o }); }
  geht(x, y, zu, tx, ty) { this.tuer.set(this.i(x, y), { zu, x: tx, y: ty }); this.fest[this.i(x, y)] = 0; }
  frei(x, y) { return this.in(x, y) && !'#~oWV'.includes(this.g[this.i(x, y)]) && !this.fest[this.i(x, y)]; }
}

// ---------------------------------------------------------------- Rheine
export const ORTE = [  // Name, Platz, Farbe des Leuchtsteins (ohne Farbe steht dort keiner)
  { ort: 'Marktplatz', x: 45, y: 48, farbe: '#ffd23f' }, { ort: 'Stadtkirche', x: 44, y: 40, farbe: '#7fa4ff', innen: 'kirche' }, { ort: 'Falkenhof', x: 35, y: 89, farbe: '#ff9a4a' },
  { ort: 'Nepomukbrücke', x: 68, y: 48, farbe: '#4fd6ff', oben: true }, { ort: 'Emsmühle', x: 74, y: 31, farbe: '#4fe0b0' }, { ort: 'Basilika', x: 82, y: 57, farbe: '#ff86c0' },
  { ort: 'Kloster Bentlage', x: 45, y: 20, farbe: '#c08cff' }, { ort: 'Saline', x: 12, y: 20, farbe: '#8ff0ff' }, { ort: 'Zauberbaum', x: 13, y: 40, farbe: '#6ff09a' }, { ort: 'Waldhügel', x: 14, y: 77, farbe: '#fff08a' },
  { ort: 'Weltentor', x: 8, y: 60 }, { ort: 'Nordwald', x: 80, y: 13 }, { ort: 'Südwald', x: 80, y: 84 },
];
export function rheine() {
  const K = new Karte('rheine', 96, 102, { titel: 'Rheine' }), r = rnd(4711);
  const wiese = (a, b, c, d) => K.rechteck(a, b, c, d, '.'), weg = (a, b, c, d) => K.rechteck(a, b, c, d, 'p');
  // Lichtungen
  wiese(22, 36, 57, 70); wiese(29, 28, 33, 36); wiese(27, 66, 54, 94); wiese(24, 2, 55, 26); wiese(4, 13, 30, 38); wiese(4, 47, 20, 67); wiese(64, 38, 93, 66); wiese(64, 24, 80, 38); wiese(3, 70, 28, 97); wiese(21, 48, 22, 52);
  // Fluss
  for (let y = 0; y < 102; y++) { const s = y > 44 && y < 62 ? 0 : Math.round(1.6 * Math.sin(y / 9)); K.rechteck(57 + s, y, 64 + s, y, '.', '#'); K.rechteck(58 + s, y, 63 + s, y, '~'); }
  for (const y0 of [0, 96]) K.rechteck(55, y0, 67, y0 + 5, '#', '.');
  K.rechteck(24, 27, 57, 28, 'o');  // Bach vor dem Kloster
  // Wege
  weg(22, 50, 32, 51); weg(39, 59, 40, 80); weg(23, 65, 56, 66); weg(30, 29, 31, 50); weg(30, 51, 31, 65); weg(49, 51, 57, 52); weg(5, 35, 31, 36); weg(38, 18, 39, 26); weg(30, 25, 39, 26); weg(33, 80, 40, 81); weg(33, 81, 34, 92); weg(33, 91, 44, 92); weg(64, 51, 83, 52); weg(67, 32, 68, 52); weg(66, 32, 75, 33); weg(16, 64, 23, 65); weg(9, 64, 16, 65); weg(25, 66, 26, 90); weg(13, 89, 26, 90); weg(82, 48, 83, 53); weg(9, 48, 10, 51); weg(10, 50, 22, 51); weg(54, 82, 57, 83); weg(39, 73, 55, 73); weg(54, 73, 55, 83); weg(64, 82, 73, 83); weg(72, 52, 73, 83); weg(46, 22, 57, 23); weg(38, 22, 46, 23); weg(66, 22, 74, 23); weg(72, 23, 73, 33); weg(18, 33, 19, 35); weg(10, 88, 11, 90);
  K.rechteck(32, 46, 48, 58, 'P'); K.rechteck(44, 44, 44, 46, 'p');
  // Bruecke
  for (const [x, y] of [[57, 51], [58, 22], [57, 82]]) { K.rechteck(x, y, x + 7, y + 1, 'b'); K.setz('bruecke', x, y, { b: 8, t: 2, fest: 0 }); K.bruecken.push([x, y]); }
  for (const x of [30, 31, 38, 39]) K.rechteck(x, 27, x, 28, 'B');
  // Teichgarten der Basilika
  K.rechteck(74, 54, 91, 63, 'o'); K.rechteck(80, 56, 84, 58, '.'); K.rechteck(75, 60, 76, 61, '.'); K.rechteck(88, 55, 89, 56, '.'); K.rechteck(82, 54, 83, 55, 'B'); K.rechteck(88, 54, 89, 54, 'B'); K.rechteck(75, 62, 76, 63, 'B'); K.rechteck(82, 59, 83, 63, 'B');
  // Huegel, Terrassen
  K.hoch(5, 71, 23, 87, 1); K.hoch(7, 73, 21, 83, 2); K.hoch(9, 75, 19, 79, 3); K.hoch(4, 13, 22, 33, 1); K.hoch(4, 38, 14, 46, 1); wiese(4, 38, 14, 46);
  const treppe = (x, y) => { for (const X of [x, x + 1]) { const i = K.i(X, y); K.g[i] = 's'; K.e[i]--; } }; treppe(10, 79); treppe(10, 83); treppe(10, 87); treppe(18, 33); treppe(9, 46);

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
  for (const [x, y] of [[36, 57], [44, 57], [32, 52], [48, 47], [29, 49], [29, 64], [41, 64], [55, 53], [55, 50], [66, 53], [72, 50], [80, 53], [69, 34], [32, 34], [40, 24], [37, 19], [27, 89], [24, 67], [36, 92], [8, 66], [16, 66], [21, 49]]) if (K.frei(x, y)) K.setz('laterne', x, y, { fest: 2 });
  for (const [x, y] of [[36, 53], [43, 53], [70, 53], [42, 22], [70, 34]]) if (K.frei(x, y) && K.frei(x + 1, y)) K.setz('bank', x, y, { b: 2 });
  for (const [x, y, a] of [[32, 48, 'fass'], [35, 47, 'kisten'], [39, 64, 'fass'], [33, 64, 'fass'], [28, 80, 'fass'], [34, 79, 'kisten'], [71, 31, 'kisten'], [65, 33, 'fass'], [22, 22, 'fass'], [23, 45, 'fass'], [47, 57, 'kisten']]) if (K.frei(x, y)) K.setz(a, x, y, { fest: 2 });
  // Hecke um den Kirchhof
  for (let x = 36; x <= 55; x++) if (x < 43 || x > 45) K.setz('hecke', x, 45); K.setz('hecke', 36, 44); K.setz('hecke', 55, 44);
  // Salzfeld
  K.rechteck(4, 22, 20, 31, 'S'); for (const [x, y] of [[5, 23], [12, 24], [18, 23], [7, 27], [15, 28], [19, 27], [10, 30], [4, 30]]) K.setz('salzfels', x, y, { fest: 2 });

  // Leuchtsteine, Feuerschalen, Hoehle
  for (const o of ORTE) if (o.farbe && !o.innen) K.dinge('stein', o.x, o.y, { farbe: o.farbe });
  weg(66, 46, 66, 52); weg(67, 46, 70, 46); weg(70, 46, 70, 52); K.dinge('fackel', 33, 89); K.dinge('fackel', 37, 89);
  for (const [x, y, tx, ty] of [[14, 88, 9, 10], [17, 80, 9, 2]]) { K.setz('hoehle', x, y, { fest: 0 }); K.geht(x, y, 'hoehle', tx, ty); K.sperr(x - 1, y, x - 1, y); K.sperr(x + 1, y, x + 1, y); }
  // Schilder
  const schild = (x, y, text) => { if (K.fest[K.i(x, y)]) throw Error('Schild belegt ' + x + ',' + y); K.g[K.i(x, y)] = '.'; K.dinge('schild', x, y, { text }); };
  schild(32, 57, ['MARKTPLATZ', 'Das Herz von Rheine.']); schild(32, 37, ['Nach Norden: Kloster Bentlage', 'Nach Westen: Saline']); schild(41, 74, ['Nach Süden: Falkenhof', 'Schmiede Borgrim. Hier wird gehämmert.']); schild(65, 50, ['Nach Norden: Emsmühle', 'Nach Osten: Basilika']); schild(23, 52, ['Nach Westen: Zauberbaum']); schild(24, 64, ['Nach Westen: Weltentor', 'Nach Süden: Waldhügel']); schild(21, 34, ['Saline Gottesgabe', 'Hier kommt das Salz her.']); schild(37, 21, ['Kloster Bentlage', 'Anselm liest.']); schild(24, 91, ['Waldhügel', 'Oben sieht man am weitesten.']);
  // Leute. Der Zauberer, den man selbst spielt, fehlt an seinem Platz.
  for (const l of [['Hanne', 38, 47], ['Faelan', 42, 50, .5], ['Funkel', 37, 55], ['Wido', 47, 46, -.5], ['Jupp', 57, 55, 1.57], ['Grom', 56, 49, .4], ['Nubbi', 69, 33], ['Dagna', 16, 35], ['Liora', 21, 48], ['Aldemar', 12, 63, -.4], ['Ignara', 38, 90, -.5], ['Moosbart', 12, 47], ['Frostan', 79, 53]]) K.person(...l);
  // Bewuchs
  const nah = (x, y, z) => [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => z.includes(K.boden(x + a, y + b))); const belegt = new Set(K.ding.map(d => K.i(d.x, d.y)).concat(K.leute.map(l => K.i(l.x, l.y)), [...K.tuer.keys()].flatMap(i => [i, i + K.b])));
  for (const [x0, y0, x1, y1] of [[46, 90, 53, 93], [28, 84, 31, 90], [49, 18, 54, 24], [25, 17, 34, 23], [72, 64, 92, 65], [66, 58, 72, 64], [75, 27, 79, 29], [23, 30, 28, 33], [4, 91, 12, 95], [18, 92, 23, 95], [43, 74, 54, 75], [48, 59, 49, 60]]) for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (K.boden(x, y) === '.' && !K.fest[K.i(x, y)] && !belegt.has(K.i(x, y)) && r() < .93) K.g[K.i(x, y)] = '"';
  for (let y = 0; y < K.h; y++) for (let x = 0; x < K.b; x++) if (K.boden(x, y) === '.' && !K.fest[K.i(x, y)] && !belegt.has(K.i(x, y)) && !nah(x, y, 'S') && r() < .075) K.g[K.i(x, y)] = '*';
  // Wald: am Rand dicht, sonst licht und begehbar
  for (let y = 3; y < K.h - 4; y++) for (let x = 3; x < K.b - 3; x++) if (K.boden(x, y) === '#' && !(x > 54 && x < 68 && (y < 6 || y > 95))) { K.g[K.i(x, y)] = 'w'; if (r() < .1) K.g[K.i(x, y)] = '*'; }
  for (let y = 3; y < K.h - 4; y += 2) for (let x = 3; x < K.b - 3; x += 2) { const w = [[0, 0], [1, 0], [0, 1], [1, 1]].filter(([a, b]) => K.boden(x + a, y + b) === 'w' && !K.fest[K.i(x + a, y + b)] && !belegt.has(K.i(x + a, y + b))); if (w.length > 2 && r() < .42) { const [a, b] = w[Math.floor(r() * w.length)]; K.setz(r() < .84 ? 'baum' : 'busch', x + a, y + b, { v: Math.floor(r() * 3), fest: 2 }); } }
  for (let y = 0; y < K.h - 1; y += 2) for (let x = 0; x < K.b - 1; x += 2) if ([[0, 0], [1, 0], [0, 1], [1, 1]].every(([a, b]) => K.boden(x + a, y + b) === '#')) K.setz('baum', x, y, { b: 2, t: 2, v: Math.floor(r() * 3) });
  for (let y = 0; y < K.h; y++) for (let x = 0; x < K.b; x++) if (K.boden(x, y) === '#' && !K.fest[K.i(x, y)]) K.setz('busch', x, y);
  return K;
}

// ---------------------------------------------------------------- Innenraeume
// W Wand  . Boden  D Ausgang  + Leiter  K Kerze  I Feuerschale  Y Kristall, sonst Moebel
const MOEBEL = { B: 'bett', T: 'tisch', H: 'hocker', R: 'regal', X: 'theke', C: 'kiste', F: 'fass', O: 'ofen', P: 'pflanze', Q: 'kirchenbank', M: 'maschine', E: 'amboss', G: 'fels' }, RUND = 'HFPG';
function raum(name, titel, bild, raus, { boden = 'h', oben, ...o } = {}, leute = []) {
  const K = new Karte(name, bild[0].length, bild.length, { innen: true, titel, ...o }), farbe = ['#8ff0ff', '#c08cff', '#6ff09a'];
  bild.forEach((z, y) => [...z].forEach((c, x) => { K.g[K.i(x, y)] = c === 'W' ? 'W' : boden; if (MOEBEL[c]) K.setz(MOEBEL[c], x, y, { fest: RUND.includes(c) ? 2 : 1 }); else if (c === 'D') K.geht(x, y, 'rheine', ...raus); else if (c === '+') { K.dinge('leiter', x, y); K.geht(x, y, 'rheine', ...oben); } else if (c === 'K') K.dinge('kerze', x, y); else if (c === 'I') K.dinge('fackel', x, y); else if (c === 'Y') K.dinge('stein', x, y, { farbe: farbe[(x + y) % 3], wild: true }); }));
  for (const l of leute) K.person(...l); return K;
}
export const RAEUME = {
  zauberhaus: () => raum('zauberhaus', 'Haus der Zauberer', ['WWWWWWWWWWW', 'WBRB.R.BRBW', 'W.........W', 'W.........W', 'W..HTTH...W', 'WP.HTTH..OW', 'W.........W', 'WC.......FW', 'WWWWWDWWWWW'], [26, 49]),
  hanne: () => raum('hanne', 'Hannes Stube', ['WWWWWWWWW', 'WR.O.O.RW', 'W.......W', 'W.HTTH..W', 'W..TT..BW', 'WP.....CW', 'W.......W', 'WWWWDWWWW'], [26, 57]),
  laden: () => raum('laden', 'Krix’ Laden', ['WWWWWWWWW', 'WRRR.RRRW', 'W.......W', 'WXXXXX..W', 'W.......W', 'WC.....FW', 'WCC...FFW', 'WWWWDWWWW'], [36, 65], {}, [['Krix', 3, 2, 0, { theke: true }]]),
  schmiede: () => raum('schmiede', 'Schmiede', ['WWWWWWWWW', 'WC.O.O.FW', 'W.......W', 'W..E....W', 'W......TW', 'WF.....CW', 'W.......W', 'WWWWDWWWW'], [31, 81], { boden: 't' }, [['Borgrim', 4, 3, -.9]]),
  kirche: () => { const K = raum('kirche', 'Stadtkirche', ['WWWWWWWWWWWWW', 'WP.........PW', 'W...........W', 'W.....K.....W', 'W...........W', 'W...........W', 'W..K.....K..W', 'W...........W', 'W.....K.....W', 'W...........W', 'WQQQQ...QQQQW', 'W...........W', 'WQQQQ...QQQQW', 'W...........W', 'WWWWWWDWWWWWW'], [44, 44], { boden: 't', kirche: true }); K.dinge('stein', 6, 6, { farbe: ORTE[1].farbe }); return K; },
  muehle: () => raum('muehle', 'Emsmühle', ['WWWWWWWWWWW', 'WF.M...M.CW', 'W.........W', 'W.........W', 'W.F.......W', 'W.FF....C.W', 'W.........W', 'W.........W', 'WC.......FW', 'W.........W', 'WWWWWDWWWWW'], [68, 32]),
  kloster: () => raum('kloster', 'Klosterbücherei', ['WWWWWWWWWWWWWWW', 'WRRRRRR.RRRRRRW', 'W.............W', 'W.RRR.RRR.RRR.W', 'W.............W', 'W.RRR.....RRR.W', 'W......T......W', 'W.RRR.....RRR.W', 'W.............W', 'WP.HTTH.HTTH.PW', 'W.............W', 'W.............W', 'WWWWWWWDWWWWWWW'], [37, 9], { boden: 't' }, [['Anselm', 7, 5]]),
  hoehle: () => raum('hoehle', 'Waldhügel-Höhle', ['WWWWWWWWWWWWWWWWWWW', 'WWWI.....+.....IWWW', 'WW...............WW', 'W..Y..G.....G..Y..W', 'W.................W', 'W....G.......G....W', 'W.Y.............Y.W', 'W......G...G......W', 'W.................W', 'WW..Y.........Y..WW', 'WWWI...........IWWW', 'WWWWWWWWWDWWWWWWWWW'], [14, 89], { boden: 'f', hoehle: true, oben: [17, 81] }),
};
