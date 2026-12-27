// Alles zum Aendern: Arten, Attacken, Gegner, Wiesen und Texte.
export const ELEMENTE = {
  normal: { n: 'Normal', f: '#9a93a8', stark: [], schwach: ['stein'] },
  feuer: { n: 'Feuer', f: '#f0592a', stark: ['wald', 'eis'], schwach: ['wasser', 'stein', 'feuer'] },
  wasser: { n: 'Wasser', f: '#2f8fe6', stark: ['feuer', 'stein'], schwach: ['wald', 'wasser'] },
  wald: { n: 'Wald', f: '#3fa540', stark: ['wasser', 'stein'], schwach: ['feuer', 'eis', 'wald'] },
  eis: { n: 'Eis', f: '#2ab3cf', stark: ['wald', 'stern'], schwach: ['feuer', 'eis'] },
  stein: { n: 'Stein', f: '#94673f', stark: ['feuer', 'eis'], schwach: ['wasser', 'wald'] },
  stern: { n: 'Stern', f: '#dd9a00', stark: ['spuk'], schwach: ['stein', 'stern'] },
  spuk: { n: 'Spuk', f: '#7a52cc', stark: ['stern'], schwach: ['spuk', 'normal'] },
};
// p = Staerke, g = Trefferchance in Prozent, w = Wirkung, mal = so oft pro Kampf
export const ATTACKEN = {
  Rempler: { t: 'normal', p: 40, g: 100 }, Kopfnuss: { t: 'normal', p: 62, g: 92 }, Wirbeltanz: { t: 'normal', p: 80, g: 88 },
  Knurren: { t: 'normal', p: 0, g: 100, w: 'schwach', mal: 2, i: 'Gegner greift schwächer an' }, Anfeuern: { t: 'normal', p: 0, g: 100, w: 'stark', mal: 2, i: 'Eigene Angriffe werden stärker' }, Nickerchen: { t: 'normal', p: 0, g: 100, w: 'heil', mal: 2, i: 'Heilt die Hälfte der Kraft' },
  Funkenflug: { t: 'feuer', p: 45, g: 100, w: 'brand', c: .12 }, Glutwolle: { t: 'feuer', p: 68, g: 95, w: 'brand', c: .2 }, Feuersturm: { t: 'feuer', p: 95, g: 85, w: 'brand', c: .25 },
  Spritzer: { t: 'wasser', p: 45, g: 100 }, Emswelle: { t: 'wasser', p: 68, g: 96 }, Hochwasser: { t: 'wasser', p: 95, g: 86 },
  Blattwurf: { t: 'wald', p: 45, g: 100 }, Rankenschlag: { t: 'wald', p: 66, g: 97 }, Waldzorn: { t: 'wald', p: 95, g: 87 }, Wurzelsaft: { t: 'wald', p: 50, g: 100, w: 'saug', i: 'Holt etwas Kraft zurück' },
  Frosthauch: { t: 'eis', p: 45, g: 100 }, Eisnadel: { t: 'eis', p: 68, g: 95 }, Schneesturm: { t: 'eis', p: 95, g: 84 },
  Kieselwurf: { t: 'stein', p: 45, g: 98 }, Krustenschlag: { t: 'stein', p: 70, g: 94 }, Felssturz: { t: 'stein', p: 95, g: 84 }, Dickfell: { t: 'stein', p: 0, g: 100, w: 'panzer', mal: 2, i: 'Hält danach mehr aus' },
  Glitzern: { t: 'stern', p: 45, g: 100 }, Sternschnuppe: { t: 'stern', p: 68, g: 96 }, Himmelslicht: { t: 'stern', p: 95, g: 87 }, Schlaflied: { t: 'stern', p: 0, g: 68, w: 'schlaf', mal: 2, i: 'Gegner schläft ein' },
  Buh: { t: 'spuk', p: 45, g: 100 }, Schattengriff: { t: 'spuk', p: 68, g: 96 }, Glockenschreck: { t: 'spuk', p: 95, g: 86 },
};
const auge = (f, tief, o = {}) => ({ f, tief, lid: '#888', ...o });
// w = Grundwerte: Kraft, Angriff, Abwehr, Tempo. l = lernt [Stufe, Attacke]. wird = [Stufe, Art]. fang = wie leicht zu fangen (0 bis 1)
export const ARTEN = {
  Glutlamm: { nr: 1, t: 'feuer', w: [46, 56, 44, 58], wird: [16, 'Loderbock'], fang: .35, xp: 66, l: [[1, 'Rempler'], [1, 'Funkenflug'], [7, 'Anfeuern'], [12, 'Glutwolle'], [22, 'Kopfnuss']], auge: auge('#ffb03a', '#a83a10', { mund: '#ffd9c0', strich: '#ffe9d0' }), text: 'Seine Wolle glüht wie ein Kaminfeuer. Wer friert, darf kuscheln.' },
  Loderbock: { nr: 2, kopf: 1.28, t: 'feuer', w: [76, 88, 70, 78], fang: .15, xp: 160, l: [[1, 'Rempler'], [1, 'Funkenflug'], [1, 'Anfeuern'], [12, 'Glutwolle'], [22, 'Kopfnuss'], [30, 'Feuersturm']], auge: auge('#ffd04a', '#d0561a', { streng: true, lid: '#4a2c3e', mund: '#ffd9c0', strich: '#ffe9d0' }), text: 'Rennt er los, sieht man nachts einen Feuerstreifen am Waldhügel.' },
  Emsel: { nr: 3, t: 'wasser', w: [50, 50, 50, 56], wird: [16, 'Emsturm'], fang: .35, xp: 66, l: [[1, 'Rempler'], [1, 'Spritzer'], [7, 'Knurren'], [12, 'Emswelle'], [22, 'Wirbeltanz']], auge: auge('#3a7ad8', '#142a66'), text: 'Halb Amsel, halb Ems. Badet zehnmal am Tag und singt dabei.' },
  Emsturm: { nr: 4, kopf: 1.5, t: 'wasser', w: [82, 80, 76, 74], fang: .15, xp: 160, l: [[1, 'Rempler'], [1, 'Spritzer'], [1, 'Knurren'], [12, 'Emswelle'], [22, 'Wirbeltanz'], [30, 'Hochwasser']], auge: auge('#ffc23a', '#9a5a10', { streng: true, lid: '#2f7fd8' }), text: 'Steht stundenlang still im Fluss. Ein Flügelschlag, und die Ems tritt über.' },
  Laubkitz: { nr: 5, t: 'wald', w: [52, 48, 52, 54], wird: [16, 'Kronenhirsch'], fang: .35, xp: 66, l: [[1, 'Rempler'], [1, 'Blattwurf'], [7, 'Nickerchen'], [12, 'Rankenschlag'], [22, 'Wurzelsaft']], auge: auge('#7a4a2a', '#2e160a'), text: 'Hört mit seinen Blattohren das Gras wachsen. Wirklich.' },
  Kronenhirsch: { nr: 6, kopf: 1.25, t: 'wald', w: [86, 78, 78, 70], fang: .12, xp: 165, l: [[1, 'Rempler'], [1, 'Blattwurf'], [1, 'Nickerchen'], [12, 'Rankenschlag'], [22, 'Wurzelsaft'], [30, 'Waldzorn']], auge: auge('#6fae3a', '#24480f', { streng: true, lid: '#a9683a' }), text: 'Sein Geweih ist ein Baum. Im Frühling nisten Vögel darin.' },
  Pumpernix: { nr: 7, t: 'stein', w: [60, 50, 66, 26], wird: [18, 'Brockernix'], fang: .55, xp: 58, l: [[1, 'Rempler'], [4, 'Kieselwurf'], [9, 'Dickfell'], [14, 'Krustenschlag']], auge: auge('#c8843a', '#4a2410', { mund: '#3a1c0c' }), text: 'Dunkel, schwer und sehr lange haltbar. Riecht nach Bäckerei.' },
  Brockernix: { nr: 8, kopf: 1.3, t: 'stein', w: [96, 84, 98, 34], fang: .18, xp: 155, l: [[1, 'Rempler'], [1, 'Kieselwurf'], [9, 'Dickfell'], [14, 'Krustenschlag'], [28, 'Felssturz']], auge: auge('#ffb03a', '#a84a10', { streng: true, lid: '#5c3824' }), text: 'Eine einzige Scheibe von ihm würde ein ganzes Dorf satt machen.' },
  Glimmling: { nr: 9, t: 'stern', w: [44, 52, 40, 66], wird: [17, 'Sternfalter'], fang: .55, xp: 56, flug: .22, fluegel: 'schwirr', l: [[1, 'Rempler'], [3, 'Glitzern'], [10, 'Schlaflied'], [15, 'Sternschnuppe']], auge: auge('#8a5ae0', '#2c1a5a'), text: 'Zeigt nachts verlaufenen Leuten den Weg. Meistens den falschen.' },
  Sternfalter: { nr: 10, kopf: 1.12, t: 'stern', w: [72, 84, 64, 92], fang: .2, xp: 152, flug: .22, fluegel: 'falter', l: [[1, 'Rempler'], [1, 'Glitzern'], [10, 'Schlaflied'], [15, 'Sternschnuppe'], [27, 'Himmelslicht']], auge: auge('#b48aff', '#3a1f7a', { mund: '#7a3a6a' }), text: 'Auf seinen Flügeln steht der Himmel von morgen.' },
  Bimmel: { nr: 11, t: 'spuk', w: [48, 54, 46, 52], wird: [19, 'Bammel'], fang: .45, xp: 62, flug: .18, l: [[1, 'Rempler'], [3, 'Buh'], [9, 'Knurren'], [15, 'Schattengriff']], auge: auge('#6a4ae0', '#22124a'), text: 'Wohnt in alten Glocken. Läutet gern um drei Uhr nachts.' },
  Bammel: { nr: 12, kopf: 1.1, t: 'spuk', w: [82, 86, 74, 60], fang: .16, xp: 160, flug: .2, l: [[1, 'Rempler'], [1, 'Buh'], [9, 'Knurren'], [15, 'Schattengriff'], [28, 'Glockenschreck']], auge: auge('#ffe14a', '#f08a1a', { streng: true, lid: '#5a478f', mund: '#ffe9a0', strich: '#ffe9a0' }), text: 'Wer seine Glocke hört, bekommt Bammel. Daher der Name.' },
  Blubbschneck: { nr: 13, t: 'wasser', w: [66, 52, 70, 22], fang: .5, xp: 74, l: [[1, 'Rempler'], [3, 'Spritzer'], [11, 'Nickerchen'], [17, 'Emswelle'], [30, 'Hochwasser']], auge: auge('#ff7a6a', '#7a1f2a'), text: 'Trägt immer drei Seifenblasen bei sich. Für Notfälle.' },
  Pilzbert: { nr: 14, t: 'wald', w: [62, 58, 58, 36], fang: .5, xp: 72, l: [[1, 'Rempler'], [4, 'Blattwurf'], [10, 'Wurzelsaft'], [18, 'Rankenschlag'], [30, 'Waldzorn']], auge: auge('#4a3a30', '#1a100c'), text: 'Bitte nicht essen. Er redet sonst drei Tage nicht mit dir.' },
  Salzling: { nr: 15, t: 'eis', w: [60, 66, 72, 48], fang: .4, xp: 92, l: [[1, 'Rempler'], [1, 'Frosthauch'], [10, 'Dickfell'], [16, 'Eisnadel'], [30, 'Schneesturm']], auge: auge('#3ab0e0', '#0f4a7a'), text: 'Gewachsen in der Saline Gottesgabe. Macht jede Suppe besser.' },
  Frostkauz: { nr: 16, t: 'eis', w: [68, 70, 60, 72], fang: .32, xp: 104, l: [[1, 'Rempler'], [1, 'Frosthauch'], [12, 'Schlaflied'], [18, 'Eisnadel'], [30, 'Schneesturm']], auge: auge('#ffc93a', '#e07a10'), text: 'Wo er landet, blühen Eisblumen. Auch im August.' },
  Kaminkatz: { nr: 17, kopf: 1.12, t: 'feuer', w: [54, 66, 48, 80], fang: .42, xp: 82, l: [[1, 'Rempler'], [3, 'Funkenflug'], [11, 'Knurren'], [17, 'Glutwolle'], [30, 'Feuersturm']], auge: auge('#ffd83a', '#f0861a', { mund: '#ff9a5a', strich: '#ffb05a' }), text: 'Schläft am liebsten im Ofen. Wenn er an ist.' },
  Hamstern: { nr: 18, t: 'stern', w: [56, 48, 50, 54], fang: .75, xp: 50, l: [[1, 'Rempler'], [5, 'Glitzern'], [11, 'Nickerchen'], [18, 'Sternschnuppe'], [26, 'Wirbeltanz']], auge: auge('#5a3420', '#22100a'), text: 'Hamstert Sternschnuppen in den Backen. Darum glitzert er beim Niesen.' },
  Nachtfux: { nr: 19, kopf: 1.12, t: 'spuk', w: [70, 78, 58, 90], fang: .24, xp: 122, l: [[1, 'Rempler'], [1, 'Buh'], [12, 'Schlaflied'], [18, 'Schattengriff'], [30, 'Glockenschreck']], auge: auge('#c9b0ff', '#6a3ae0', { streng: true, lid: '#4a4fa8' }), text: 'Er hat drei Schwänze. Einer ist immer schon im nächsten Traum.' },
  Dionyx: { nr: 20, kopf: 1.35, t: 'stern', w: [106, 104, 92, 96], fang: .28, xp: 300, fluegel: 'drache', l: [[1, 'Sternschnuppe'], [1, 'Dickfell'], [1, 'Emswelle'], [1, 'Himmelslicht'], [44, 'Felssturz']], auge: auge('#ffe27a', '#f0a020', { streng: true, lid: '#2c3a9a' }), text: 'Der Sternendrache von Rheine. Er schläft hinter dem Weltentor, seit es die Stadt gibt.' },
};
export const STARTER = ['Glutlamm', 'Emsel', 'Laubkitz'];
export const DINGE = {
  glas: { n: 'Sternenglas', viele: 'Sternengläser', i: 'Fängt wilde Wesen.', preis: 60, f: 1 }, mond: { n: 'Mondglas', viele: 'Mondgläser', i: 'Fängt doppelt so gut.', preis: 180, f: 2 },
  saft: { n: 'Apfelsaft', viele: 'Apfelsäfte', i: 'Heilt 40 Kraft.', preis: 50, heil: 40 }, kuchen: { n: 'Apfelkuchen', viele: 'Apfelkuchen', i: 'Heilt die ganze Kraft.', preis: 160, heil: 9999 }, stern: { n: 'Weckstern', viele: 'Wecksterne', i: 'Weckt ein besiegtes Wesen.', preis: 220, weck: .5 },
};
// Wiesen mit hohem Gras: x, z, r = Ort und Groesse. s = Stufen. w = [Art, Haeufigkeit]
export const WIESEN = [
  { n: 'Emsaue', x: 10, z: -76, r: 27, s: [2, 4], w: [['Hamstern', 5], ['Glimmling', 3], ['Emsel', 1], ['Pilzbert', 2]] },
  { n: 'Westwiese', x: -138, z: 4, r: 34, s: [4, 7], w: [['Pumpernix', 4], ['Hamstern', 3], ['Kaminkatz', 2], ['Laubkitz', 1], ['Glutlamm', 1]] },
  { n: 'Südwiese', x: -88, z: 128, r: 34, s: [7, 10], w: [['Glimmling', 3], ['Kaminkatz', 3], ['Pilzbert', 3], ['Bimmel', 2], ['Glutlamm', 1]] },
  { n: 'Blubberwiese', x: 172, z: 112, r: 30, s: [10, 14], w: [['Blubbschneck', 5], ['Emsel', 2], ['Pumpernix', 3], ['Hamstern', 2]] },
  { n: 'Kirschgarten', x: 158, z: -52, r: 36, s: [13, 17], w: [['Laubkitz', 3], ['Glimmling', 3], ['Nachtfux', 1], ['Pilzbert', 3], ['Glutlamm', 2]] },
  { n: 'Kuhweide', x: 10, z: 268, r: 36, s: [16, 20], w: [['Kaminkatz', 3], ['Blubbschneck', 3], ['Bimmel', 3], ['Pumpernix', 2], ['Nachtfux', 1]] },
  { n: 'Salzwiese', x: -160, z: -160, r: 32, s: [20, 24], w: [['Salzling', 5], ['Frostkauz', 2], ['Brockernix', 1], ['Glimmling', 2]] },
  { n: 'Klosterwiese', x: -128, z: -284, r: 34, s: [24, 28], w: [['Frostkauz', 4], ['Bammel', 2], ['Nachtfux', 2], ['Salzling', 3]] },
  { n: 'Zauberwiese', x: -186, z: -18, r: 30, s: [27, 31], w: [['Sternfalter', 3], ['Kronenhirsch', 1], ['Nachtfux', 3], ['Bammel', 2]] },
  { n: 'Hügelwiese', x: -160, z: 196, r: 30, s: [30, 34], w: [['Loderbock', 2], ['Emsturm', 2], ['Kronenhirsch', 2], ['Brockernix', 3], ['Sternfalter', 2]] },
];
// Meister bewachen je einen Leuchtstein. ort = Nummer des Steins. Reihenfolge = empfohlener Weg
export const MEISTER = [
  { wer: 'Faelan', ort: 0, titel: 'Meister vom Marktplatz', geld: 200, team: [['Hamstern', 5], ['Glimmling', 6]], vor: ['Ah, ein neuer Wesenmeister! Ich spiele das Lied, du spielst den Kampf.', 'Schaffst du mein Team, weckst du den Stein vom Marktplatz.'], nach: ['Bravo! Das wird eine schöne Strophe.', 'Der nächste Meister ist Wido. Er wacht an der Stadtkirche.'] },
  { wer: 'Wido', ort: 1, titel: 'Meister der Stadtkirche', geld: 320, team: [['Bimmel', 9], ['Kaminkatz', 9]], vor: ['Halt! Wer da? Ein Wesenmeister? So spät noch?', 'Meine Wesen kommen aus dem Glockenturm. Keine Angst. Oder doch.'], nach: ['Potz Blitz! Das hat meine Laterne ausgepustet.', 'Geh über den Fluss. Aber erst musst du an Grom vorbei.'] },
  { wer: 'Grom', ort: 2, titel: 'Meister der Nepomukbrücke', geld: 450, team: [['Pilzbert', 11], ['Blubbschneck', 11], ['Pumpernix', 12]], vor: ['Grom bewacht Brücke. Grom hat auch Wesen.', 'Pilzbert ist Bruder von Klaus. Klaus wohnt auf Schulter.'], nach: ['Du stark. Grom klatscht. Vorsicht, laut.', 'Bei Mühle wohnt Nubbi. Klein. Aber schlau.'] },
  { wer: 'Nubbi', ort: 3, titel: 'Meisterin der Emsmühle', geld: 600, team: [['Glimmling', 15], ['Blubbschneck', 16], ['Kaminkatz', 16]], vor: ['Nicht anfassen! Ach so, du willst kämpfen? Prima!', 'Ich habe meine Wesen geölt. Metaphorisch. Meistens.'], nach: ['Zerlegt! Komplett zerlegt! Wie machst du das?', 'Borgrim im Falkenhof ist als Nächstes dran. Der ist stur wie Eisen.'] },
  { wer: 'Borgrim', ort: 4, titel: 'Meister vom Falkenhof', geld: 800, team: [['Kaminkatz', 18], ['Brockernix', 19], ['Loderbock', 20]], vor: ['Hrmpf. Endlich jemand mit Mumm.', 'Meine Wesen sind im Schmiedefeuer groß geworden. Pass auf deine Finger auf.'], nach: ['Saubere Arbeit. Das sage ich sonst nur zu mir.', 'An der Basilika wartet einer aus deiner Zunft. Zieh dich warm an.'] },
  { wer: 'R0', ort: 5, titel: 'Meister der Basilika', geld: 1000, team: [['Nachtfux', 23], ['Blubbschneck', 23], ['Sternfalter', 24]] },
  { wer: 'Dagna', ort: 6, titel: 'Meisterin der Saline', geld: 1200, team: [['Salzling', 26], ['Brockernix', 26], ['Frostkauz', 27]], vor: ['Prost! Willst du kämpfen oder trinken? Kämpfen? Auch gut!', 'Meine Wesen sind salzig. Und eiskalt.'], nach: ['Beim Barte meiner Tante! Darauf hebe ich den Krug.', 'Bruder Anselm im Kloster ist der Nächste. Sei bitte leise.'] },
  { wer: 'Anselm', ort: 7, titel: 'Meister von Bentlage', geld: 1400, team: [['Bammel', 29], ['Frostkauz', 29], ['Sternfalter', 30]], vor: ['Friede sei mit dir. Und jetzt: Kampf.', 'Im alten Buch steht, ich verliere heute. Mal sehen, ob es recht hat.'], nach: ['Das Buch hatte recht. Wie ärgerlich.', 'Liora wacht am Alten Zauberbaum. Geh leise durch den Wald.'] },
  { wer: 'Liora', ort: 8, titel: 'Meisterin vom Zauberbaum', geld: 1700, team: [['Pilzbert', 31], ['Sternfalter', 32], ['Kronenhirsch', 33]], vor: ['Der Baum hat mir erzählt, dass du kommst.', 'Zeig ihm, wie sehr deine Wesen dir vertrauen.'], nach: ['Der Baum lächelt. Du siehst es nur nicht.', 'Oben auf dem Waldhügel steht der letzte Stein.'] },
  { wer: 'R1', ort: 9, titel: 'Meister vom Waldhügel', geld: 2000, team: [['Brockernix', 33], ['Emsturm', 33], ['Loderbock', 34]] },
  { wer: 'R2', ort: -1, titel: 'Hüter des Weltentors', geld: 4000, team: [['Sternfalter', 36], ['Frostkauz', 36], ['Bammel', 37], ['Kronenhirsch', 38]] },
];
export const RIVALEN = {        // die Zauberer, die du nicht spielst
  Aldemar: { vor: ['Ich habe die Sterne gefragt. Sie sagen, es wird knapp.', 'Komm, junger Freund. Zeig mir dein Licht!'], nach: ['Die Sterne hatten recht. Es war knapp. Für mich.'] }, Ignara: { vor: ['Na endlich! Ich brenne schon darauf. Wörtlich.', 'Halt deinen Hut fest!'], nach: ['Heiß! Richtig heiß! Das machen wir bald wieder.'] },
  Moosbart: { vor: ['Hoho! Setz dich, trink einen Tee. Nein? Erst kämpfen?', 'Na gut. Aber der Tee wird kalt.'], nach: ['Hoho! Du bist gewachsen wie eine junge Eiche.'] }, Frostan: { vor: ['Du kommst spät.', 'Ich hoffe, dein Team ist wärmer angezogen als du.'], nach: ['Eindrucksvoll. Ich schmelze. Ein wenig.'] },
};
export const RIVAL_WEITER = ['Weiter geht es im Nordwesten, bei Dagna an der Saline.', 'Alle zehn Steine leuchten! Jetzt öffnet sich im Westen das Weltentor.', 'Geh hindurch zum Tor. Er wartet auf dich. Der Sternendrache.'];
export const TRAINER = { Jupp: { geld: 260, team: [['Emsel', 10], ['Blubbschneck', 11]], vor: ['Pssst. Die Fische schlafen. Aber meine Wesen sind wach.', 'Lust auf einen kleinen Kampf am Ufer?'], nach: ['So groß war er, dein Sieg! So!'], danach: ['Heute beißt nichts. Außer Emsel. In meinen Hut.'] } };
export const REDEN = {
  Hanne: { heil: ['Ihr seht müde aus. Hier, ein Stück Apfelkuchen für alle!', 'So. Deine Wesen sind wieder munter.'] },
  Krix: { gruss: ['Psst! Krix hat Gläser. Krix hat Saft. Alles fast legal.'] },
  Funkel: { tipps: [['Huhu! Wilde Wesen wohnen im hohen Gras.', 'Mach sie erst schwach. Dann wirf ein Sternenglas!'], ['Wasser löscht Feuer. Feuer verbrennt Wald. Wald trinkt Wasser.', 'Und Stern gegen Spuk ist immer gut. Aber auch andersherum!'], ['Wache Leuchtsteine heilen deine Wesen.', 'Und auf der Karte kannst du zu ihnen reisen. Huiii!'], ['Manche Wesen verwandeln sich, wenn sie stark genug sind.', 'Ich verwandle mich auch jeden Morgen. In eine müde Fee.']] },
  spaeter: { Wido: 'Alles ruhig. Nur die Glocke kichert.', Grom: 'Brücke steht noch. Klaus grüßt dich.', Nubbi: 'Ich baue gerade ein Sternenglas mit Henkel!', Borgrim: 'Hrmpf. Zurück an den Amboss.', Dagna: 'Prost, Meister! Der Stein glitzert wie Salz.', Anselm: 'Pssst. Ich lese gerade Kapitel zwei.', Liora: 'Der Baum fragt oft nach dir.', Faelan: 'Ich dichte noch. Was reimt sich auf Pumpernix?' },
};
