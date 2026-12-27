// Magic - Die Welt von Rheine. Hier kommt alles zusammen.
import * as THREE from 'three';
import * as S from './stoffe.js';
import { Zauber } from './zauber.js';
import { Bild } from './bild.js';
import { Ort } from './ort.js';
import { Gang } from './gang.js';
import { ORTE, RAEUME, abstand } from './karte.js';
import { ladeZauberer, ladeBewohner, portraets } from './figur.js';
import { BEWOHNER } from './figuren_liste.js';
import * as T from './texte.js';
import * as K from './klang.js';
import { Kasten, karteMalen } from './kasten.js';

const $ = s => document.querySelector(s), frage = new URLSearchParams(location.search), test = frage.has('test'), SPEICHER = 'magic-welt', B = document.body.classList;
const pc = frage.has('handy') ? false : frage.has('pc') || !matchMedia('(pointer: coarse)').matches; B.toggle('touch', !pc); B.add('titel'); $('#start').classList.add('laedt');
const START = { ort: 'rheine', x: 40.5, z: 55.8, blick: 0 }, TITEL = [[37.6, 56.1], [39.5, 56.6], [41.5, 56.6], [43.4, 56.1]];   // wo man anfaengt, wo die vier am Anfang stehen
let geladen = 0; const schritt = n => { geladen += n; $('#balken i').style.width = Math.min(geladen, 100) + '%'; }, luft = () => new Promise(r => setTimeout(r, 0)), sanft = (dt, k) => 1 - Math.exp(-dt * k);
const liesSpeicher = () => { try { return JSON.parse(localStorage.getItem(SPEICHER)) || {}; } catch { return {}; } };

async function los() {
  const bild = new Bild($('#bild'), pc, test), { sz } = bild;
  // ---- Groesse: hochkant wie ein kleines Geraet, sonst volles Bild
  const groesse = () => { const w = innerWidth, h = innerHeight, hk = !pc && h > w * 1.15; B.toggle('hochkant', hk); B.toggle('quer', !pc && !hk); if (hk) document.documentElement.style.setProperty('--h', Math.round(Math.min(w * 1.28, h - 300)) + 'px'); const r = $('#schirm').getBoundingClientRect(); bild.masse(Math.max(50, Math.round(r.width)), Math.max(50, Math.round(r.height))); };
  const figs = await ladeZauberer(sz, () => schritt(15)), bilder = portraets(bild.r, figs), zauber = new Zauber(sz); zauber.licht.distance = 9; groesse(); addEventListener('resize', groesse);
  const knall = (p, f) => { zauber.blitz(p.clone().setY(p.y + .7), f.f1, 14); zauber.ring(p.x, p.y, p.z, f.f1, f.art, 1.25); for (let i = 0; i < 70; i++) { const a = Math.random() * 6.28, e = Math.random(), c = Math.random() < .6 ? f.f1 : f.f2, x = Math.cos(a), z = Math.sin(a), s = .06 + Math.random() * .14; f.art === 'feuer' ? zauber.funke(p.x + x * .2, p.y + .2, p.z + z * .2, x * e * 1.6, .8 + Math.random() * 3, z * e * 1.6, .5 + Math.random() * .8, s * 1.6, c, { g: .8, br: 1.5 }) : f.art === 'eis' ? zauber.funke(p.x, p.y + .2, p.z, x * (1 + e * 3), Math.random() * 3, z * (1 + e * 3), .7 + Math.random() * .8, s, c, { g: -3, br: 1.2 }) : f.art === 'moos' ? zauber.funke(p.x + x * e, p.y + .1, p.z + z * e, 0, .5 + Math.random() * 1.4, 0, 1 + Math.random() * 1.2, s, c, { br: .4, dreh: 1.6 }) : zauber.funke(p.x, p.y + .3, p.z, x * (.5 + e * 2.4), Math.random() * 2.6, z * (.5 + e * 2.4), .8 + Math.random(), s * 1.2, c, { g: -.6, br: 1.5, funkel: 1 }); } };

  // ---- Stand: st ist alles, was gespeichert wird
  const G = new Gang(), orte = {}, leute = Object.fromEntries(figs.map(f => [f.name, f])), lade = {}, gespraech = {};
  let st = { ...START }, ich = null, ort = null, spielt = false, film = false, t = 0, sprung = null, tempo = 0, vx = 0, vz = 0, eben = 0, schritte = 0, tuerZu = false, ortsName = '', ortsZeit = 0, letzterBoden = '', speicherZeit = 0, uhren = [], iris = 1, irisZiel = 1, retro = false, ton = true;
  try { ton = localStorage.getItem('magic-ton') !== 'aus'; } catch { } K.stumm(!ton);
  const merke = () => { if (!spielt) return; try { localStorage.setItem(SPEICHER, JSON.stringify({ ...st, held: ich.name, retro })); } catch { } };
  const warte = s => new Promise(r => uhren.push({ t: s, r })), fuss = (x, z) => G.K.fuss ? G.K.fuss(x, z) : 0, punkt = (x, z) => new THREE.Vector3(x, fuss(x, z), z), richtung = () => [Math.sin(st.blick), Math.cos(st.blick)];

  // ---- Leute. Wer selbst gespielt wird, steht nicht noch einmal in der Stadt.
  const da = l => l.name !== ich?.name; G.fehlt = l => !da(l);
  function stelle(l) { const f = leute[l.name]; if (!f || !da(l) || !G.K.leute.includes(l)) return; f.o.visible = true; f.p.copy(punkt(l.x, l.z)); f.ry = f.soll = l.ry; }
  function holLeute() { for (const f of Object.values(leute)) f.o.visible = f === ich; for (const l of G.K.leute) { if (leute[l.name]) stelle(l); else lade[l.name] ||= ladeBewohner(l.name, sz).then(f => { leute[l.name] = f; f.o.visible = false; stelle(l); }).catch(e => console.warn('Bewohner fehlt', l.name, e)); } }
  function zeigeOrt(n, x, z, blick = 0) {
    G.betrete(n); Object.assign(st, { ort: n, x, z, blick }); const neu = orte[n] ||= new Ort(G.K); if (ort) sz.remove(ort.g); ort = neu; sz.add(ort.g); holLeute(); vx = vz = 0; tuerZu = true; if (ich) { ich.p.copy(punkt(x, z)); eben = ich.p.y; ich.soll = ich.ry = blick; }
    sprung = null; letzterBoden = ''; const { innen, hoehle } = G.K; sz.background = new THREE.Color(hoehle ? '#1a1034' : innen ? '#2a1840' : '#3c9a5c'); bild.nah = innen && !hoehle ? .92 : 1; bild.licht(hoehle ? 'hoehle' : innen ? 'drinnen' : 'draussen'); bild.u.uDunkel.value = hoehle ? .8 : 0; ort.zuletzt[0] = 1e9; if (ich) bild.richte(ich.p, 0); musik(); gebiet();
  }
  const musik = () => K.spiele(!spielt ? 'stadt' : G.K.hoehle ? 'hoehle' : G.K.innen ? 'haus' : st.x < 23 ? 'wald' : 'stadt');
  function gebiet() { let n = G.K.titel; if (!G.K.innen) { let d = 1e9; for (const o of ORTE) { const e = Math.hypot(o.x - st.x, o.y - st.z); if (e < d) { d = e; n = o.ort; } } } if (n === ortsName) return; ortsName = n; $('#ort').textContent = n; if (spielt) { $('#ort').classList.add('da'); ortsZeit = 2.4; } }
  const kasten = new Kasten(n => { const i = figs.findIndex(f => f.name === n); if (i >= 0) return { bild: bilder[i], farbe: figs[i].farbe, stimme: { Aldemar: 105, Ignara: 250, Moosbart: 90, Frostan: 135 }[n] }; const b = BEWOHNER.find(b => b.name === n); return b && { bild: `bewohner/bild/${n}.webp`, farbe: b.farbe, stimme: b.stimme }; });
  const szene = async f => { if (film) return; film = true; B.add('film'); try { await f(); } finally { film = false; B.remove('film'); merke(); } }, sag = (n, z) => szene(async () => { K.leiser(true); await kasten.sag(n, z); K.leiser(false); });

  // ---- A-Knopf: reden, anschauen, sonst zaubern
  function aktion() {
    if (film || sprung || !spielt || menue) return; const [u, v] = richtung(), x = st.x + u * .7, z = st.z + v * .7;
    let was = null, d = .75; for (const q of [...G.K.nah(x, z), ...G.K.nah(st.x, st.z)]) { if (q.l ? !da(q.l) : !q.o || !(q.o.text || q.o.art === 'tuer' || T.SACHEN[q.o.art])) continue; const e = abstand(q, x, z)[0] - (q.l ? .5 : 0) - (q.l?.theke ? .8 : 0); if (e < d) { d = e; was = q; } }
    if (was?.l) { const l = was.l, f = leute[l.name], n = gespraech[l.name] = (gespraech[l.name] ?? -1) + 1, s = T.LEUTE[l.name]; if (f) { f.soll = Math.atan2(st.x - f.p.x, st.z - f.p.z); f.spiele('Gruss', 1.2); } return sag(l.name, s[n % s.length]).then(() => { if (f) f.soll = l.ry; }); }
    if (was && d < .45) { const { o } = was, l = o.text ? [o.text].flat() : null, s = o.art === 'tuer' ? T.HAUSTUER : T.SACHEN[o.art]; return sag(null, l || [s[Math.floor(o.x * 3 + o.z) % s.length]]); }
    zaubere(st.x + u * 1.6, st.z + v * 1.6);
  }
  const zaubere = (x, y) => szene(async () => { const f = ich; f.spiele('Cast', 1.7); K.zauber(f.art, 1); await warte(.42); const z = punkt(x, y); z.y = Math.max(z.y, f.p.y); const a = f.stab(); for (let i = 0; i < 26; i++) { const q = i / 26, p = a.clone().lerp(z, q); p.y += Math.sin(q * 3.14) * .4 + .3 * q; zauber.funke(p.x, p.y, p.z, (Math.random() - .5) * .6, .3, (Math.random() - .5) * .6, .35 + q * .3, .13, i % 3 ? f.f1 : f.f2, { br: 2 }); } await warte(.12); knall(z, f); bild.wackel = .5; });

  // ---- Laufen
  const halt = new Set(), RI = { ArrowUp: [0, -1], KeyW: [0, -1], ArrowDown: [0, 1], KeyS: [0, 1], ArrowLeft: [-1, 0], KeyA: [-1, 0], ArrowRight: [1, 0], KeyD: [1, 0] }; let kreuz = null, rennt = false;
  const wunsch = () => { let x = 0, y = 0; if (kreuz) [x, y] = kreuz; else for (const k of halt) { x += RI[k][0]; y += RI[k][1]; } const l = Math.hypot(x, y); return l > .01 ? [x / l, y / l] : null; };
  const STAUB = new THREE.Color('#fff0cc'), GRUEN = new THREE.Color('#8fe05a'), staub = (n, k, f = STAUB, h = .06) => { for (let i = 0; i < n; i++) { const a = Math.random() * 6.28; zauber.funke(st.x + Math.cos(a) * .12, ich.p.y + h, st.z + Math.sin(a) * .12, Math.cos(a) * k - vx * .10, .35 + Math.random() * .3, Math.sin(a) * k - vz * .10, .30 + Math.random() * .22, .13 + Math.random() * .08, f, { br: 3 }); } };
  function laufe(dt) {
    if (sprung) { const s = sprung; s.t += dt / .40; const k = Math.min(s.t, 1); st.x = s.x + (s.X - s.x) * k; st.z = s.z + (s.Z - s.z) * k; ich.p.set(st.x, s.h + (s.H - s.h) * (s.H > s.h ? 1 - (1 - k) ** 2 : k * k) + Math.sin(k * 3.14) * .6, st.z); if (k < 1) return; sprung = null; eben = ich.p.y; ich.staucht = 1; staub(9, 1.3); return; }
    const w = !film && !menue && wunsch(), soll = w ? rennt ? 7.0 : 4.3 : 0, [u, v] = w || [0, 0], zug = 1 - Math.exp(-dt * (w ? 13 : 17)); vx += (u * soll - vx) * zug; vz += (v * soll - vz) * zug; let l = Math.hypot(vx, vz); if (l < .06) { vx = vz = tempo = 0; G.kante = 0; tuerZu &&= !!G.K.tueren.some(t => Math.hypot(t.x - st.x, t.z - st.z) < .7); return; }
    const r = G.lauf(st.x, st.z, vx / l, vz / l, l * dt, dt); if (w) st.blick = ich.soll = Math.atan2(u, v); tempo = r.weg / dt; if (w && tempo < soll * .12 && l > soll * .8 && !r.sprung && !G.kante) K.stoss(); if (r.weg < l * dt * .7) { const q = Math.max(.25, tempo / l); vx *= q ** .3; vz *= q ** .3; } st.x = r.x; st.z = r.z;
    if (r.sprung) { const { x: X, z: Z } = r.sprung; sprung = { t: 0, x: st.x, z: st.z, X, Z, h: ich.p.y, H: fuss(X, Z) }; K.sprung(); ich.staucht = -.7; return; } eben += (fuss(st.x, st.z) - eben) * (1 - Math.exp(-dt * 22)); ich.p.set(st.x, eben, st.z);
    const b = G.K.boden(st.x, st.z); if ((schritte += r.weg) > (rennt ? .95 : 1.5)) { schritte = 0; if (b === 'gras') { K.gras(); staub(4, 1, GRUEN, .3); } else if (rennt || b === 'weg') staub(rennt ? 3 : 1, .35); } letzterBoden = b;
    const nah = G.K.tueren.some(t => Math.hypot(t.x - st.x, t.z - st.z) < .7); if (!nah) tuerZu = false; const d = !tuerZu && w && G.tuer(st.x, st.z, u, v); if (d) return tuer(d); if (!G.K.innen) { gebiet(); musik(); }
  }
  const tuer = d => szene(async () => { tempo = 0; K.tuer(); await blende(async () => { zeigeOrt(d.zu, d.tx, d.tz, d.blick); await luft(); }); }), blende = async f => { iris = 1; irisZiel = 0; await warte(.36); await f(); await warte(.06); irisZiel = 1; await warte(.2); };

  // ---- Menue
  let menue = false, blatt = 'Karte'; const BLAETTER = ['Karte', 'Mehr'], el = (e, art, x, f) => { const n = document.createElement(art); if (x) n.textContent = x; if (f) { n.type = 'button'; n.onclick = f; } e.append(n); return n; };
  function oeffne(v) { menue = v; B.toggle('menue', v); $('#menue').hidden = !v; if (v) seite(blatt); K.klick(); }
  function seite(n) {
    blatt = n; const nav = $('#menue nav'), s = $('#seite'); nav.innerHTML = s.innerHTML = ''; for (const b of BLAETTER) el(nav, 'button', b, () => { K.klick(); seite(b); }).className = b === n ? 'an' : ''; el(nav, 'button', '✕', () => oeffne(false)).setAttribute('aria-label', 'Schließen');
    if (n === 'Karte') { const c = el(s, 'canvas'), r = G.karte('rheine'), t = r.tueren.find(q => q.zu === st.ort); c.id = 'stadt'; karteMalen(c, r, st.ort === 'rheine' ? [st.x, st.z] : [t.x, t.z]); return; }
    const k = (x, f) => { el(s, 'button', x, f).className = 'knopf'; }; k('Andere Figur wählen', () => { oeffne(false); titel(); }); k('Zurück zum Marktplatz', () => { oeffne(false); szene(() => blende(() => zeigeOrt(START.ort, START.x, START.z))); }); k(retro ? 'Bild: alt und grün' : 'Bild: neu und bunt', () => { alteAnsicht(); seite('Mehr'); }); k(ton ? 'Ton: an' : 'Ton: aus', () => { ton = !ton; K.stumm(!ton); try { localStorage.setItem('magic-ton', ton ? 'an' : 'aus'); } catch { } seite('Mehr'); }); el(s, 'p', 'Dein Platz in der Welt wird von selbst gespeichert.');
  }
  function alteAnsicht(v = !retro) { retro = v; B.toggle('retro', v); bild.retro(v); K.wahl(); merke(); }

  // ---- Start: eine Figur aussuchen
  const karten = figs.map((f, i) => { const b = el($('#wahl'), 'button', '', () => beginn(f)); b.style.setProperty('--f', f.farbe); const g = el(b, 'img'); g.src = bilder[i]; g.alt = ''; el(b, 'span', f.name); return b; });
  function markiere(n) { karten.forEach((k, i) => k.classList.toggle('an', i === n)); return n; } let gewaehlt = 0;
  function titel() { merke(); spielt = false; ich = null; B.add('titel'); $('#start').classList.remove('weg'); $('#ort').classList.remove('da'); const w = { ...st }; zeigeOrt(START.ort, START.x, START.z); st = w; figs.forEach((f, i) => { f.o.visible = true; f.p.copy(punkt(...TITEL[i])); f.ry = f.soll = (1.5 - i) * -.10; }); bild.richte(blickTitel(), 0); }
  function beginn(f) { if (spielt) return; ich = f; gewaehlt = markiere(figs.indexOf(f)); spielt = true; B.remove('titel'); $('#start').classList.add('weg'); K.starte(); K.wahl(); let { ort: o, x, z, blick } = st; G.betrete(o); holLeute(); if (!G.frei(x, z)) ({ ort: o, x, z, blick } = START); for (const g of figs) for (const q of g.riss) q.visible = g === f; ortsName = ''; iris = 0; irisZiel = 1; zeigeOrt(o, x, z, blick); f.spiele('Victory', 1.5); merke(); $('#bild').focus({ preventScroll: true }); }
  const v0 = new THREE.Vector3(), blickTitel = () => v0.set(40.5 + Math.sin(t * .3) * .6, 0, (bild.h < 500 ? 56.4 : 55.6) + Math.cos(t * .23) * .25);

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
    for (const n in leute) { const f = leute[n], w = bild.felder; f.innen.visible = Math.abs(f.p.x - bild.blick.x) < w * .6 + 3 && Math.abs(f.p.z - bild.blick.z) < w * .75 + 3; if (f.o.visible && f.innen.visible) f.bewege(dt, { tempo: f === ich && !sprung ? tempo : 0, redet: kasten.wer === n && kasten.tippt }); }
    if (ortsZeit > 0 && (ortsZeit -= dt) <= 0) $('#ort').classList.remove('da'); ort.bewege(t, dt, spielt ? ich.p : v0); zauber.bewege(dt);
    if (spielt) v0.copy(ich.p); else blickTitel(); if (G.K.innen && spielt) { const k = G.K, h = bild.felder * bild.nah / 2; v0.x = k.b + .5 < h * 2 ? k.b / 2 : Math.max(h - 1, Math.min(k.b - h + 1, v0.x)); if (!k.hoehle && k.h < 12) v0.z = v0.z * .35 + (k.h / 2 + .6) * .65; }
    const s = bild.richte(v0, spielt ? dt : 0, G.K.innen ? 0 : vx * .22, G.K.innen ? 0 : vz * .22), z0 = bild.blick; ort.zeige(z0.x, z0.z, s.b, s.t); bild.mitte(spielt ? ich.p : v0); S.held.value.copy(spielt ? ich.p : v0.clone().setY(-9));
    const id = irisZiel - iris; iris += Math.sign(id) * Math.min(Math.abs(id), dt / .34); bild.u.uIris.value.z = iris >= 1 ? 9 : iris * iris * 1.25;
  }
  // ---- Los
  const alt = liesSpeicher(); titel(); if ((alt.ort === 'rheine' || RAEUME[alt.ort]) && [alt.x, alt.z, alt.blick].every(Number.isFinite)) st = { ort: alt.ort, x: alt.x, z: alt.z, blick: alt.blick };
  gewaehlt = markiere(Math.max(0, figs.findIndex(f => f.name === alt.held))); schritt(20); await luft(); tick(.016); bild.male(); await luft(); await Promise.all(Object.values(lade)); if (alt.retro) alteAnsicht(true); tick(.016); bild.male(); await luft();
  $('#start').classList.remove('laedt'); $('#balken').hidden = true; $('#wahl').hidden = $('#frage').hidden = false;
  if (test) { window.magie = { get st() { return st; }, get ich() { return ich; }, get film() { return film; }, get sprung() { return sprung; }, set richt(v) { kreuz = v; }, set rennt(v) { rennt = v; }, G, bild, kasten, halt, figs, leute, tick, male: () => bild.male(), beginn, titel, zeigeOrt, aktion, oeffne, seite, alteAnsicht }; document.title = 'fertig'; return; }
  let l = performance.now(), lang = 0, bilderN = 0; let glatt = 1 / 60; const lauf = j => { requestAnimationFrame(lauf); if (document.hidden) { l = j; return; } const dt = (j - l) / 1000; l = j; glatt += (Math.min(dt, .1) - glatt) * (Math.abs(dt - glatt) > .012 ? 1 : .15); tick(glatt); bild.male(); if (dt < .2) { lang += dt; if (++bilderN === 50) { const f = bilderN / lang; if (f < 50 && bild.pr > 1) { bild.pr = Math.max(1, bild.pr * .85); groesse(); } lang = 0; bilderN = 0; } } }; requestAnimationFrame(lauf);
}
los().catch(e => { console.error(e); $('#balken').hidden = true; $('#fehler').hidden = false; document.title = 'Fehler'; });
