// Magic - Die Welt von Rheine. Hier kommt alles zusammen.
import './toon.js';
import * as THREE from 'three';
import * as S from './stoffe.js';
import { Zauber } from './zauber.js';
import { Bild } from './bild.js';
import { Ort, formen } from './ort.js';
import { Gang } from './gang.js';
import { ORTE, RAEUME } from './karte.js';
import { ladeZauberer, ladeBewohner, portraets } from './figur.js';
import { BEWOHNER } from './figuren_liste.js';
import * as T from './texte.js';
import * as K from './klang.js';
import { Kasten, karteMalen } from './kasten.js';

const $ = s => document.querySelector(s), frage = new URLSearchParams(location.search), test = frage.has('test'), SPEICHER = 'magic-welt', B = document.body.classList;
const pc = frage.has('handy') ? false : frage.has('pc') || !matchMedia('(pointer: coarse)').matches; B.toggle('touch', !pc); B.add('titel'); $('#start').classList.add('laedt');
const START = { ort: 'rheine', x: 40.5, y: 56.5, blick: 0 }, TITEL = [38.2, 39.9, 41.6, 43.3];   // wo man anfaengt, wo die vier am Anfang stehen
let geladen = 0; const schritt = n => { geladen += n; $('#balken i').style.width = Math.min(geladen, 100) + '%'; }, luft = () => new Promise(r => setTimeout(r, 0)), sanft = (dt, k) => 1 - Math.exp(-dt * k);
const liesSpeicher = () => { try { return JSON.parse(localStorage.getItem(SPEICHER)) || {}; } catch { return {}; } };

async function los() {
  const bild = new Bild($('#bild'), pc, test), { sz } = bild;
  // ---- Groesse: hochkant wie ein kleines Geraet, sonst volles Bild
  const groesse = () => { const w = innerWidth, h = innerHeight, hk = !pc && h > w * 1.15; B.toggle('hochkant', hk); B.toggle('quer', !pc && !hk); if (hk) document.documentElement.style.setProperty('--h', Math.round(Math.min(w * 1.28, h - 300)) + 'px'); const r = $('#schirm').getBoundingClientRect(); bild.masse(Math.max(50, Math.round(r.width)), Math.max(50, Math.round(r.height))); };
  await Promise.all([S.ladeStoffe().then(() => schritt(15)), S.glbLader().loadAsync('daten/bauten.glb').then(g => { formen.leiste = {}; g.scene.traverse(o => { if (o.isMesh) formen.leiste[o.name] = o.geometry; }); schritt(20); })]); await luft();
  const figs = await ladeZauberer(sz, bild.umg, () => schritt(10)), bilder = portraets(bild.r, figs), zauber = new Zauber(sz); zauber.licht.distance = 9; groesse(); addEventListener('resize', groesse);
  const knall = (p, f) => { zauber.blitz(p.clone().setY(p.y + .7), f.f1, 14); zauber.ring(p.x, p.y, p.z, f.f1, f.art, 1.25); for (let i = 0; i < 70; i++) { const a = Math.random() * 6.28, e = Math.random(), c = Math.random() < .6 ? f.f1 : f.f2, x = Math.cos(a), z = Math.sin(a), s = .06 + Math.random() * .14; f.art === 'feuer' ? zauber.funke(p.x + x * .2, p.y + .2, p.z + z * .2, x * e * 1.6, .8 + Math.random() * 3, z * e * 1.6, .5 + Math.random() * .8, s * 1.6, c, { g: .8, br: 1.5 }) : f.art === 'eis' ? zauber.funke(p.x, p.y + .2, p.z, x * (1 + e * 3), Math.random() * 3, z * (1 + e * 3), .7 + Math.random() * .8, s, c, { g: -3, br: 1.2 }) : f.art === 'moos' ? zauber.funke(p.x + x * e, p.y + .1, p.z + z * e, 0, .5 + Math.random() * 1.4, 0, 1 + Math.random() * 1.2, s, c, { br: .4, dreh: 1.6 }) : zauber.funke(p.x, p.y + .3, p.z, x * (.5 + e * 2.4), Math.random() * 2.6, z * (.5 + e * 2.4), .8 + Math.random(), s * 1.2, c, { g: -.6, br: 1.5, funkel: 1 }); } };

  // ---- Stand: st ist alles, was gespeichert wird
  const G = new Gang(), orte = {}, leute = Object.fromEntries(figs.map(f => [f.name, f])), lade = {}, gespraech = {};
  let st = { ...START }, ich = null, ort = null, spielt = false, film = false, t = 0, sprung = null, tempo = 0, ortsName = '', ortsZeit = 0, letztesFeld = -1, speicherZeit = 0, uhren = [], iris = 1, irisZiel = 1, retro = false, ton = true;
  try { ton = localStorage.getItem('magic-ton') !== 'aus'; } catch { } K.stumm(!ton);
  const merke = () => { if (!spielt) return; try { localStorage.setItem(SPEICHER, JSON.stringify({ ...st, held: ich.name, retro })); } catch { } };
  const warte = s => new Promise(r => uhren.push({ t: s, r })), punkt = (x, z) => new THREE.Vector3(x, ort.fuss(x, z), z), richtung = () => [Math.sin(st.blick), Math.cos(st.blick)];

  // ---- Leute. Wer selbst gespielt wird, steht nicht noch einmal in der Stadt.
  const da = l => l.name !== ich?.name;
  function stelle(l) { const f = leute[l.name]; if (!f || !da(l) || !G.K.leute.includes(l)) return; f.o.visible = true; f.p.copy(punkt(l.x + .5, l.y + .5)); f.ry = f.soll = l.ry; }
  function holLeute() { for (const f of Object.values(leute)) f.o.visible = f === ich; for (const l of G.K.leute) { G.K.fest[G.K.i(l.x, l.y)] = da(l) ? 2 : 0; if (leute[l.name]) stelle(l); else lade[l.name] ||= ladeBewohner(l.name, sz, bild.umg).then(f => { leute[l.name] = f; f.retro(retro); f.o.visible = false; stelle(l); }).catch(e => console.warn('Bewohner fehlt', l.name, e)); } }
  function zeigeOrt(n, x, y, blick = 0) {
    G.betrete(n); Object.assign(st, { ort: n, x, y, blick }); const neu = orte[n] ||= new Ort(G.K); if (ort) sz.remove(ort.g); ort = neu; sz.add(ort.g); holLeute(); if (ich) { ich.p.copy(punkt(x, y)); ich.soll = ich.ry = blick; }
    sprung = null; letztesFeld = -1; sz.background = new THREE.Color(G.K.innen ? '#120a1a' : '#143d24'); bild.nah = G.K.innen && !G.K.hoehle ? .94 : 1; const dunkel = !!G.K.hoehle; bild.u.uDunkel.value = dunkel ? .55 : 0; bild.lampe.intensity = dunkel ? 9 : 0; bild.sonne.intensity = dunkel ? 1.3 : 3; bild.himmel.intensity = dunkel ? 1.05 : 1.7; ort.zuletzt[0] = 1e9; if (ich) bild.richte(ich.p, 0); musik(); gebiet();
  }
  const musik = () => K.spiele(!spielt ? 'stadt' : G.K.hoehle ? 'hoehle' : G.K.innen ? 'haus' : st.x < 23 ? 'wald' : 'stadt');
  function gebiet() { let n = G.K.titel; if (!G.K.innen) { let d = 1e9; for (const o of ORTE) { const e = Math.hypot(o.x - st.x, o.y - st.y); if (e < d) { d = e; n = o.ort; } } } if (n === ortsName) return; ortsName = n; $('#ort').textContent = n; if (spielt) { $('#ort').classList.add('da'); ortsZeit = 2.4; } }
  const kasten = new Kasten(n => { const i = figs.findIndex(f => f.name === n); if (i >= 0) return { bild: bilder[i], farbe: figs[i].farbe, stimme: { Aldemar: 105, Ignara: 250, Moosbart: 90, Frostan: 135 }[n] }; const b = BEWOHNER.find(b => b.name === n); return b && { bild: `bewohner/bild/${n}.webp`, farbe: b.farbe, stimme: b.stimme }; });
  const szene = async f => { if (film) return; film = true; B.add('film'); try { await f(); } finally { film = false; B.remove('film'); merke(); } }, sag = (n, z) => szene(async () => { K.leiser(true); await kasten.sag(n, z); K.leiser(false); });

  // ---- A-Knopf: reden, anschauen, sonst zaubern
  function aktion() {
    if (film || sprung || !spielt || menue) return; const [u, v] = richtung(), x = st.x + u * .8, y = st.y + v * .8;
    let wer = null, d = .95; for (const l of G.K.leute) if (da(l)) { const e = Math.hypot(l.x + .5 - x, l.y + .5 + (l.theke ? 1 : 0) - y); if (e < d) { d = e; wer = l; } }
    if (wer) { const f = leute[wer.name], n = gespraech[wer.name] = (gespraech[wer.name] ?? -1) + 1, z = T.LEUTE[wer.name]; if (f) { f.soll = Math.atan2(st.x - f.p.x, st.y - f.p.z); f.spiele('Gruss', 1.2); } return sag(wer.name, z[n % z.length]).then(() => { if (f) f.soll = wer.ry; }); }
    const X = Math.floor(x), Y = Math.floor(y), c = G.K.ding.find(c => c.art !== 'leiter' && Math.hypot(c.x + .5 - x, c.y + .5 - y) < .75); if (c) return sag(null, c.text ? [c.text].flat() : c.art === 'tuer' ? [T.HAUSTUER[(c.x + c.y) % T.HAUSTUER.length]] : T.SACHEN[c.art]);
    const o = G.K.in(X, Y) && G.K.fest[G.K.i(X, Y)] && G.K.obj.find(o => T.SACHEN[o.art] && Math.abs(x - o.x) < o.b / 2 && Math.abs(y - o.z) < o.t / 2); if (o) { const z = T.SACHEN[o.art]; return sag(null, [z[(X * 3 + Y) % z.length]]); }
    zaubere(st.x + u * 1.5, st.y + v * 1.5);
  }
  const zaubere = (x, y) => szene(async () => { const f = ich; f.spiele('Cast', 1.7); K.zauber(f.art, 1); await warte(.42); const z = punkt(x, y); z.y = Math.max(z.y, f.p.y); const a = f.stab(); for (let i = 0; i < 26; i++) { const q = i / 26, p = a.clone().lerp(z, q); p.y += Math.sin(q * 3.14) * .4 + .3 * q; zauber.funke(p.x, p.y, p.z, (Math.random() - .5) * .6, .3, (Math.random() - .5) * .6, .35 + q * .3, .13, i % 3 ? f.f1 : f.f2, { br: 2 }); } await warte(.12); knall(z, f); bild.wackel = .5; });

  // ---- Laufen
  const halt = new Set(), RI = { ArrowUp: [0, -1], KeyW: [0, -1], ArrowDown: [0, 1], KeyS: [0, 1], ArrowLeft: [-1, 0], KeyA: [-1, 0], ArrowRight: [1, 0], KeyD: [1, 0] }; let kreuz = null, rennt = false;
  const wunsch = () => { let x = 0, y = 0; if (kreuz) [x, y] = kreuz; else for (const k of halt) { x += RI[k][0]; y += RI[k][1]; } const l = Math.hypot(x, y); return l > .01 ? [x / l, y / l] : null; };
  const STAUB = new THREE.Color('#fff4dc'), GRUEN = new THREE.Color('#6cd04a');
  function laufe(dt) {
    if (sprung) { const s = sprung; s.t += dt / .36; const k = Math.min(s.t, 1); st.x = s.x + (s.X - s.x) * k; st.y = s.y + (s.Y - s.y) * k; ich.p.set(st.x, s.h + (s.H - s.h) * (s.H > s.h ? 1 - (1 - k) ** 2 : k * k) + Math.sin(k * 3.14) * .5, st.y); if (k < 1) return; sprung = null; for (let i = 0; i < 8; i++) zauber.funke(st.x, ich.p.y + .05, st.y, Math.cos(i * .8) * 1.3, .4, Math.sin(i * .8) * 1.3, .35, .12, STAUB, { br: 3 }); return; }
    const w = !film && !menue && wunsch(); if (!w) { tempo = 0; G.kante = 0; return; } const [u, v] = w, soll = rennt ? 7.2 : 4.2, r = G.lauf(st.x, st.y, u, v, soll * dt, dt); st.blick = ich.soll = Math.atan2(u, v); tempo = r.weg / dt; if (tempo < soll * .15 && !r.sprung && !G.kante) K.stoss(); Object.assign(st, { x: r.x, y: r.y });
    if (r.sprung) { const { x: X, y: Y } = r.sprung; sprung = { t: 0, x: st.x, y: st.y, X, Y, h: ich.p.y, H: ort.fuss(X, Y) }; K.sprung(); return; } ich.p.copy(punkt(st.x, st.y));
    const i = G.K.i(Math.floor(st.x), Math.floor(st.y)); if (i === letztesFeld) return; letztesFeld = i; if (G.K.g[i] === '"') { K.gras(); for (let i = 0; i < 4; i++) zauber.funke(st.x, ich.p.y + .3, st.y, (Math.random() - .5) * 2, 1.2, (Math.random() - .5) * 2, .4, .07, GRUEN, { g: -4 }); }
    const d = G.K.tuer.get(i); if (d) return tuer(d); if (!G.K.innen) { gebiet(); musik(); }
  }
  const tuer = d => szene(async () => { tempo = 0; K.tuer(); await blende(async () => { const oben = d.zu === 'hoehle' && d.y < 5; zeigeOrt(d.zu, d.x + .5, d.y + .5, d.zu === 'rheine' || oben ? 0 : Math.PI); await luft(); }); }), blende = async f => { iris = 1; irisZiel = 0; await warte(.36); await f(); await warte(.06); irisZiel = 1; await warte(.2); };

  // ---- Menue
  let menue = false, blatt = 'Karte'; const BLAETTER = ['Karte', 'Mehr'], el = (e, art, x, f) => { const n = document.createElement(art); if (x) n.textContent = x; if (f) { n.type = 'button'; n.onclick = f; } e.append(n); return n; };
  function oeffne(v) { menue = v; B.toggle('menue', v); $('#menue').hidden = !v; if (v) seite(blatt); K.klick(); }
  function seite(n) {
    blatt = n; const nav = $('#menue nav'), s = $('#seite'); nav.innerHTML = s.innerHTML = ''; for (const b of BLAETTER) el(nav, 'button', b, () => { K.klick(); seite(b); }).className = b === n ? 'an' : ''; el(nav, 'button', '✕', () => oeffne(false)).setAttribute('aria-label', 'Schließen');
    if (n === 'Karte') { const c = el(s, 'canvas'), r = G.karte('rheine'), i = [...r.tuer].find(([, q]) => q.zu === st.ort)?.[0]; c.id = 'stadt'; karteMalen(c, r, st.ort === 'rheine' ? [st.x, st.y] : [i % r.b + .5, Math.floor(i / r.b) + .5]); return; }
    const k = (x, f) => { el(s, 'button', x, f).className = 'knopf'; }; k('Andere Figur wählen', () => { oeffne(false); titel(); }); k('Zurück zum Marktplatz', () => { oeffne(false); szene(() => blende(() => zeigeOrt(START.ort, START.x, START.y))); }); k(retro ? 'Bild: alt und grün' : 'Bild: neu und bunt', () => { alteAnsicht(); seite('Mehr'); }); k(ton ? 'Ton: an' : 'Ton: aus', () => { ton = !ton; K.stumm(!ton); try { localStorage.setItem('magic-ton', ton ? 'an' : 'aus'); } catch { } seite('Mehr'); }); el(s, 'p', 'Dein Platz in der Welt wird von selbst gespeichert.');
  }
  function alteAnsicht(v = !retro) { retro = v; B.toggle('retro', v); bild.retro(v); for (const f of Object.values(leute)) f.retro(v); K.wahl(); merke(); }

  // ---- Start: eine Figur aussuchen
  const karten = figs.map((f, i) => { const b = el($('#wahl'), 'button', '', () => beginn(f)); b.style.setProperty('--f', f.farbe); const g = el(b, 'img'); g.src = bilder[i]; g.alt = ''; el(b, 'span', f.name); return b; });
  function markiere(n) { karten.forEach((k, i) => k.classList.toggle('an', i === n)); return n; } let gewaehlt = 0;
  function titel() { merke(); spielt = false; ich = null; B.add('titel'); $('#start').classList.remove('weg'); $('#ort').classList.remove('da'); const w = { ...st }; zeigeOrt(START.ort, START.x, START.y); st = w; figs.forEach((f, i) => { f.o.visible = true; f.p.copy(punkt(TITEL[i], 56.5)); f.ry = f.soll = 0; }); bild.richte(blickTitel(), 0); }
  function beginn(f) { if (spielt) return; ich = f; gewaehlt = markiere(figs.indexOf(f)); spielt = true; B.remove('titel'); $('#start').classList.add('weg'); K.starte(); K.wahl(); let { ort: o, x, y, blick } = st; G.betrete(o); holLeute(); if (!G.frei(x, y)) ({ ort: o, x, y, blick } = START); ortsName = ''; iris = 0; irisZiel = 1; zeigeOrt(o, x, y, blick); f.spiele('Victory', 1.5); merke(); $('#bild').focus({ preventScroll: true }); }
  const v0 = new THREE.Vector3(), blickTitel = () => v0.set(40.8 + Math.sin(t * .3) * .8, 0, (bild.h < 500 ? 56.5 : 56) + Math.cos(t * .23) * .3);

  // ---- Eingabe
  const druckA = () => { if (B.contains('titel')) { if (!$('#wahl').hidden) beginn(figs[gewaehlt]); } else if (kasten.offen) kasten.weiter(); else aktion(); }, druckB = v => { rennt = v; if (v) { if (menue) oeffne(false); else if (kasten.offen) kasten.weiter(); } }, druckM = () => { if (spielt && !film) oeffne(!menue); };
  const amTitel = (x, y) => { if (B.contains('titel') && !$('#wahl').hidden && (x || y)) { gewaehlt = markiere((gewaehlt + (x + y > 0 ? 1 : 3)) % 4); K.klick(); return true; } };
  addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; K.starte(); musik(); const r = RI[e.code]; if (r) { e.preventDefault(); if (!e.repeat && amTitel(...r)) return; if (menue && r[0] && !e.repeat) return seite(BLAETTER[BLAETTER.indexOf(blatt) ? 0 : 1]); if (spielt) halt.add(e.code); return; } if (e.repeat) return; if (['KeyE', 'Space', 'Enter'].includes(e.code)) { if (e.target.tagName === 'BUTTON' && e.code !== 'KeyE') return; e.preventDefault(); druckA(); } else if (e.code.startsWith('Shift') || e.code === 'KeyX') druckB(true); else if (e.code === 'KeyM' || e.code === 'Escape') druckM(); else if (e.code === 'KeyR' && spielt) alteAnsicht(); });
  addEventListener('keyup', e => { halt.delete(e.code); if (e.code.startsWith('Shift') || e.code === 'KeyX') rennt = false; }); addEventListener('blur', () => { halt.clear(); rennt = false; merke(); });
  addEventListener('pointerdown', () => { K.starte(); musik(); }); addEventListener('contextmenu', e => e.preventDefault());
  const kr = $('#kreuz'); let kz = null; const lese = e => { const r = kr.getBoundingClientRect(), x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height / 2, l = Math.hypot(x, y); kreuz = l > r.width * .08 ? [x / l, y / l] : null; const [u, v] = kreuz || [0, 0], an = { links: u < -.38, rechts: u > .38, hoch: v < -.38, runter: v > .38 }; for (const i of kr.children) i.classList.toggle('an', !!an[i.classList[0]]); };
  kr.addEventListener('pointerdown', e => { e.preventDefault(); kz = e.pointerId; try { kr.setPointerCapture(kz); } catch { } lese(e); if (kreuz) amTitel(...kreuz.map(Math.round)); }); kr.addEventListener('pointermove', e => { if (e.pointerId === kz) lese(e); }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) kr.addEventListener(n, e => { if (e.pointerId !== kz) return; kz = kreuz = null; for (const i of kr.children) i.classList.remove('an'); });
  for (const [s, an, aus] of [['#ka', druckA, null], ['#kb', () => druckB(true), () => druckB(false)]]) { const b = $(s); b.addEventListener('pointerdown', e => { e.preventDefault(); b.classList.add('an'); K.starte(); an(); }); for (const n of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(n, () => { b.classList.remove('an'); aus?.(); }); b.addEventListener('click', e => { if (!e.detail) { an(); aus?.(); } }); }
  $('#km').onclick = druckM; $('#kr').onclick = () => { if (spielt) alteAnsicht(); }; $('#rede').addEventListener('click', () => kasten.weiter());

  // ---- Takt
  function tick(dt) {
    dt = Math.min(dt, .1); t += dt; S.zeit.value = t; for (const u of [...uhren]) if ((u.t -= dt) <= 0) { uhren.splice(uhren.indexOf(u), 1); u.r(); } kasten.tick(dt); if (spielt) laufe(dt); if ((speicherZeit += dt) > 3) { speicherZeit = 0; merke(); }
    for (const n in leute) { const f = leute[n]; if (f.o.visible) f.bewege(dt, { tempo: f === ich && !sprung ? tempo : 0, redet: kasten.wer === n && kasten.tippt }); }
    if (ortsZeit > 0 && (ortsZeit -= dt) <= 0) $('#ort').classList.remove('da'); ort.bewege(t); zauber.bewege(dt);
    if (spielt) v0.copy(ich.p); else blickTitel(); if (G.K.innen && spielt) { const k = G.K, h = bild.felder * bild.nah / 2; v0.x = k.b + 1.5 < h * 2 ? k.b / 2 : Math.max(h - 1, Math.min(k.b - h + 1, v0.x)); if (!k.hoehle && k.h < 12) v0.z = v0.z * .35 + (k.h / 2 + .6) * .65; }
    const s = bild.richte(v0, spielt ? dt : 0), z0 = bild.blick; ort.zeige(z0.x, z0.z, s.b, s.t); bild.durchblick(spielt ? ich.p : v0, spielt); if (spielt) bild.lampe.position.copy(ich.p).setY(ich.p.y + 1.8);
    const id = irisZiel - iris; iris += Math.sign(id) * Math.min(Math.abs(id), dt / .34); bild.u.uIris.value.z = iris >= 1 ? 9 : iris * iris * 1.25;
  }
  // ---- Los
  const alt = liesSpeicher(); titel(); if ((alt.ort === 'rheine' || RAEUME[alt.ort]) && [alt.x, alt.y, alt.blick].every(Number.isFinite)) st = { ort: alt.ort, x: alt.x, y: alt.y, blick: alt.blick };
  gewaehlt = markiere(Math.max(0, figs.findIndex(f => f.name === alt.held))); schritt(20); await luft(); tick(.016); bild.male(); await luft(); await Promise.all(Object.values(lade)); if (alt.retro) alteAnsicht(true); tick(.016); bild.male(); await luft();
  $('#start').classList.remove('laedt'); $('#balken').hidden = true; $('#wahl').hidden = $('#frage').hidden = false;
  if (test) { window.magie = { get st() { return st; }, get ich() { return ich; }, get film() { return film; }, get sprung() { return sprung; }, set richt(v) { kreuz = v; }, set rennt(v) { rennt = v; }, G, bild, kasten, halt, figs, leute, tick, male: () => bild.male(), beginn, titel, zeigeOrt, aktion, oeffne, seite, alteAnsicht }; document.title = 'fertig'; return; }
  let l = performance.now(), lang = 0, bilderN = 0; const lauf = j => { requestAnimationFrame(lauf); if (document.hidden) { l = j; return; } const dt = (j - l) / 1000; l = j; tick(dt); bild.male(); if (dt < .2) { lang += dt; if (++bilderN === 90) { const f = bilderN / lang; if (f < 34 && bild.pr > .8) { bild.pr = Math.max(.8, bild.pr * .8); groesse(); } lang = 0; bilderN = 0; } } }; requestAnimationFrame(lauf);
}
los().catch(e => { console.error(e); $('#balken').hidden = true; $('#fehler').hidden = false; document.title = 'Fehler'; });
