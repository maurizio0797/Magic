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
import { Buehne, knueppel, symbol } from './anzeige.js';

const $ = s => document.querySelector(s), frage = new URLSearchParams(location.search), test = frage.has('test'), SPEICHER = 'magic-welt', B = document.body.classList;
const pc = frage.has('handy') ? false : frage.has('pc') || !matchMedia('(pointer: coarse)').matches; B.toggle('touch', !pc); B.add('titel'); B.add('laedt');
const START = { ort: 'rheine', x: 40.5, z: 55.8, blick: 0 }, TITEL = [38.1, 39.7, 41.3, 42.9], TITELZ = 55.2;   // wo man anfaengt, wo die vier am Anfang stehen
let geladen = 0; const schritt = n => { geladen += n; $('#balken i').style.width = Math.min(geladen, 100) + '%'; }, luft = () => new Promise(r => setTimeout(r, 0)), sanft = (dt, k) => 1 - Math.exp(-dt * k);
const liesSpeicher = () => { try { return JSON.parse(localStorage.getItem(SPEICHER)) || {}; } catch { return {}; } };

async function los() {
  const bild = new Bild($('#bild'), pc, test), { sz } = bild;
  // ---- Groesse: die Buehne liegt immer quer
  const buehne = new Buehne($('#buehne'), pc); let tafel = 0; const groesse = () => { buehne.messe(); tafel = $('#tafel').offsetLeft + $('#tafel').offsetWidth; bild.masse(buehne.W, buehne.H); }; buehne.messe();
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
  function stelle(l) { const f = leute[l.name]; if (!f || !da(l) || !G.K.leute.includes(l)) return; f.o.visible = spielt; f.p.copy(punkt(l.x, l.z)); f.ry = f.soll = l.ry; }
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
  function ziel() {
    const [u, v] = richtung(), x = st.x + u * .7, z = st.z + v * .7;
    let was = null, d = .75; for (const q of [...G.K.nah(x, z), ...G.K.nah(st.x, st.z)]) { if (q.l ? !da(q.l) : !q.o || !(q.o.text || q.o.art === 'tuer' || T.SACHEN[q.o.art])) continue; const e = abstand(q, x, z)[0] - (q.l ? .5 : 0) - (q.l?.theke ? .8 : 0); if (e < d) { d = e; was = q; } }
    return was?.l || d < .45 ? was : null;
  }
  function aktion() {
    if (film || sprung || !spielt || menue) return; const was = ziel(), [u, v] = richtung();
    if (was?.l) { const l = was.l, f = leute[l.name], n = gespraech[l.name] = (gespraech[l.name] ?? -1) + 1, s = T.LEUTE[l.name]; if (f) { f.soll = Math.atan2(st.x - f.p.x, st.z - f.p.z); f.spiele('Gruss', 1.2); } return sag(l.name, s[n % s.length]).then(() => { if (f) f.soll = l.ry; }); }
    if (was) { const { o } = was, l = o.text ? [o.text].flat() : null, s = o.art === 'tuer' ? T.HAUSTUER : T.SACHEN[o.art]; return sag(null, l || [s[Math.floor(o.x * 3 + o.z) % s.length]]); }
    zaubere(st.x + u * 1.6, st.z + v * 1.6);
  }
  // Der Knopf zeigt immer, was er gerade tut
  let tat = '', tatZeit = 0; const TAT = { reden: 'Reden', schauen: 'Ansehen', zaubern: 'Zaubern' }, zeigeTat = () => { const w = ziel(), n = w ? w.l ? 'reden' : 'schauen' : 'zaubern'; if (n === tat) return; tat = n; const [, i, x] = $('#tat').children; i.innerHTML = symbol(n); x.textContent = TAT[n]; $('#tat').classList.toggle('da', n !== 'zaubern'); };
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
    const nah = G.K.tueren.some(t => Math.hypot(t.x - st.x, t.z - st.z) < .7); if (!nah) tuerZu = false; const d = !tuerZu && w && G.tuer(st.x, st.z, u, v); if (d) return tuer(d); B.add('lief'); if (!G.K.innen) { gebiet(); musik(); }
  }
  const tuer = d => szene(async () => { tempo = 0; K.tuer(); await blende(async () => { zeigeOrt(d.zu, d.tx, d.tz, d.blick); await luft(); }); }), blende = async f => { iris = 1; irisZiel = 0; await warte(.36); await f(); await warte(.06); irisZiel = 1; await warte(.2); };

  // ---- Menue: links die Karte, rechts alles zum Antippen
  let menue = false; const el = (e, art, x, f) => { const n = document.createElement(art); if (x) n.textContent = x; if (f) { n.type = 'button'; n.onclick = f; } e.append(n); return n; };
  function oeffne(v) { menue = v; B.toggle('menue', v); $('#menue').hidden = !v; $('#km').innerHTML = symbol(v ? 'zu' : 'menue'); $('#km').setAttribute('aria-label', v ? 'Schließen' : 'Menü'); if (v) { const r = G.karte('rheine'), t = r.tueren.find(q => q.zu === st.ort); karteMalen($('#stadt'), r, st.ort === 'rheine' ? [st.x, st.z] : [t.x, t.z]); liste(); } else $('#bild').focus({ preventScroll: true }); K.klick(); }
  function liste(n) {
    const s = $('#liste'); s.innerHTML = ''; const i = figs.indexOf(ich), kopf = el(s, 'header'), g = el(kopf, 'img'), k = (z, x, f, an) => { const b = el(s, 'button', '', () => { K.klick(); f(); }); b.innerHTML = symbol(z); el(b, 'span', x); if (an !== undefined) { b.setAttribute('role', 'switch'); b.setAttribute('aria-checked', an); el(b, 'i'); } return b; };
    g.src = bilder[i]; g.alt = ''; g.style.setProperty('--f', ich.farbe); el(kopf, 'h2', ich.name); el(kopf, 'p', ortsName); const dauernd = (nr, f) => () => { f(); liste(nr); };
    k('figur', 'Figur wechseln', () => { oeffne(false); titel(); }); k('platz', 'Zum Marktplatz', () => { oeffne(false); szene(() => blende(() => zeigeOrt(START.ort, START.x, START.z))); });
    k('ton', 'Ton', dauernd(2, () => { ton = !ton; K.stumm(!ton); try { localStorage.setItem('magic-ton', ton ? 'an' : 'aus'); } catch { } }), ton); k('retro', 'Retro-Bild', dauernd(3, () => alteAnsicht()), retro);
    if (document.fullscreenEnabled) k('voll', 'Vollbild', async () => { try { if (document.fullscreenElement) await document.exitFullscreen(); else { await document.documentElement.requestFullscreen(); await screen.orientation?.lock?.('landscape').catch(() => { }); } } catch { } if (menue) liste(4); }, !!document.fullscreenElement);
    if (pc) { el(s, 'p').innerHTML = [['Pfeile', 'laufen'], ['Shift', 'rennen'], ['E', 'reden, zaubern'], ['M', 'Menü']].map(([a, b]) => `<em><kbd>${a}</kbd> ${b}</em>`).join(' '); s.querySelectorAll('button')[n ?? 0].focus({ preventScroll: true }); }
  }
  function alteAnsicht(v = !retro) { retro = v; B.toggle('retro', v); bild.retro(v); K.wahl(); merke(); }

  // ---- Start: eine Figur aussuchen. Man sieht sie gross vor dem Brunnen.
  let gewaehlt = 0, schau = TITEL[0]; const karten = figs.map((f, i) => { const b = el($('#wahl'), 'button', '', () => waehle(i)); b.style.setProperty('--f', f.farbe); b.setAttribute('role', 'radio'); b.setAttribute('aria-label', f.name); const g = el(b, 'img'); g.src = bilder[i]; g.alt = ''; return b; });
  function markiere(n) { karten.forEach((k, i) => k.setAttribute('aria-checked', i === n)); const f = figs[n]; $('#auswahl h2').textContent = f.name; $('#auswahl b').textContent = f.wer; $('#auswahl p').textContent = f.satz; return n; }
  function waehle(n) { if (spielt || !figs[n]) return; if (n !== gewaehlt) K.klick(); gewaehlt = markiere(n); const f = figs[n]; f.spiele('Victory', 1.4); f.staucht = -.5; knall(f.p, f); }
  function titel() { merke(); spielt = false; ich = null; tat = ''; B.add('titel'); $('#ort').classList.remove('da'); const w = { ...st }; zeigeOrt(START.ort, START.x, START.z); st = w; bild.kipp = .40; bild.licht('titel'); schau = TITEL[gewaehlt]; figs.forEach((f, i) => { f.o.visible = true; f.p.copy(punkt(TITEL[i], TITELZ)); f.ry = f.soll = .12; }); bild.richte(blickTitel(), 0); }
  function beginn(f) { if (spielt) return; ich = f; gewaehlt = markiere(figs.indexOf(f)); spielt = true; B.remove('titel'); bild.kipp = .80; K.starte(); K.wahl(); let { ort: o, x, z, blick } = st; G.betrete(o); holLeute(); if (!G.frei(x, z)) ({ ort: o, x, z, blick } = START); for (const g of figs) for (const q of g.riss) q.visible = g === f; ortsName = ''; iris = 0; irisZiel = 1; zeigeOrt(o, x, z, blick); f.spiele('Victory', 1.5); merke(); $('#bild').focus({ preventScroll: true }); }
  // Die Figur steht in der Mitte der freien Flaeche rechts neben der Tafel
  const v0 = new THREE.Vector3(), blickTitel = (dt = 0) => { const a = bild.w / bild.h; schau += (TITEL[gewaehlt] - schau) * (dt ? sanft(dt, 6) : 1); bild.nah = 3.1 * a / bild.felder; figs.forEach((f, i) => { const z = TITELZ + (i === gewaehlt ? .55 : 0); f.p.z += (z - f.p.z) * (dt ? sanft(dt, 7) : 1); }); return v0.set(schau - tafel / 2 / bild.w * 3.1 * a + Math.sin(t * .4) * .05, .34, TITELZ + .4); };

  // ---- Eingabe
  const druckA = () => { if (B.contains('titel')) { if (!B.contains('laedt')) beginn(figs[gewaehlt]); } else if (kasten.offen) kasten.weiter(); else aktion(); }, druckM = () => { if (spielt && !film) oeffne(!menue); };
  const amTitel = (x, y) => { if (B.contains('titel') && !B.contains('laedt') && (x || y)) { waehle((gewaehlt + (x + y > 0 ? 1 : 3)) % 4); return true; } };
  addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; K.starte(); musik(); const r = RI[e.code]; if (r) { e.preventDefault(); if (!e.repeat && amTitel(...r)) return; if (menue) { const l = [...$('#liste').querySelectorAll('button')], n = l.indexOf(document.activeElement); return l[(n + (r[0] + r[1] > 0 ? 1 : l.length - 1)) % l.length].focus(); } if (spielt) halt.add(e.code); return; } if (e.repeat) return; if (['KeyE', 'Space', 'Enter'].includes(e.code)) { if (e.target.tagName === 'BUTTON' && e.code !== 'KeyE') return; e.preventDefault(); druckA(); } else if (e.code.startsWith('Shift') || e.code === 'KeyX') rennt = true; else if (e.code === 'KeyM' || e.code === 'Escape') druckM(); else if (e.code === 'KeyR' && spielt) alteAnsicht(); });
  addEventListener('keyup', e => { halt.delete(e.code); if (e.code.startsWith('Shift') || e.code === 'KeyX') rennt = false; }); addEventListener('blur', () => { halt.clear(); rennt = false; merke(); });
  addEventListener('pointerdown', () => { K.starte(); musik(); }); addEventListener('contextmenu', e => e.preventDefault());
  knueppel($('#lauf'), $('#stick'), buehne, (r, s) => { kreuz = r; rennt = s; });
  const tk = $('#tat'); tk.addEventListener('pointerdown', e => { e.preventDefault(); tk.classList.add('an'); K.starte(); druckA(); }); for (const n of ['pointerup', 'pointercancel', 'pointerleave']) tk.addEventListener(n, () => tk.classList.remove('an')); tk.addEventListener('click', e => { if (!e.detail) druckA(); });
  $('#km').innerHTML = symbol('menue'); $('#km').onclick = druckM; $('#los').onclick = () => beginn(figs[gewaehlt]); $('#rede').addEventListener('click', () => kasten.weiter());
  $('#menue').addEventListener('click', e => { if (e.target.id === 'menue') oeffne(false); });
  $('#bild').addEventListener('click', e => { if (kasten.offen) return kasten.weiter(); if (spielt || B.contains('laedt')) return; const [x] = buehne.punkt(e); let b = 0, d = 1e9; figs.forEach((f, i) => { const p = f.p.clone().project(bild.kam), q = Math.abs((p.x * .5 + .5) * buehne.W - x); if (q < d) { d = q; b = i; } }); waehle(b); });

  // ---- Takt
  function tick(dt) {
    dt = Math.min(dt, .1); t += dt; S.zeit.value = t; for (const u of [...uhren]) if ((u.t -= dt) <= 0) { uhren.splice(uhren.indexOf(u), 1); u.r(); } kasten.tick(dt); if (spielt) laufe(dt); if (spielt && !film && (tatZeit -= dt) < 0) { tatZeit = .1; zeigeTat(); } if ((speicherZeit += dt) > 3) { speicherZeit = 0; merke(); }
    for (const n in leute) { const f = leute[n], w = bild.felder; f.innen.visible = Math.abs(f.p.x - bild.blick.x) < w * .6 + 3 && Math.abs(f.p.z - bild.blick.z) < w * .75 + 3; if (f.o.visible && f.innen.visible) f.bewege(dt, { tempo: f === ich && !sprung ? tempo : 0, redet: kasten.wer === n && kasten.tippt }); }
    if (ortsZeit > 0 && (ortsZeit -= dt) <= 0) $('#ort').classList.remove('da'); ort.bewege(t, dt, spielt ? ich.p : v0); zauber.bewege(dt);
    if (spielt) v0.copy(ich.p); else blickTitel(dt); if (G.K.innen && spielt) { const k = G.K, h = bild.felder * bild.nah / 2; v0.x = k.b + .5 < h * 2 ? k.b / 2 : Math.max(h - 1, Math.min(k.b - h + 1, v0.x)); if (!k.hoehle && k.h < 12) v0.z = v0.z * .35 + (k.h / 2 + .6) * .65; }
    const s = bild.richte(v0, spielt ? dt : 0, G.K.innen ? 0 : vx * .22, G.K.innen ? 0 : vz * .22), z0 = bild.blick; ort.zeige(z0.x, z0.z, spielt ? s.b : 14, spielt ? s.t : 18); bild.mitte(spielt ? ich.p : v0); S.held.value.copy(spielt ? ich.p : v0.clone().setY(-9));
    const id = irisZiel - iris; iris += Math.sign(id) * Math.min(Math.abs(id), dt / .34); bild.u.uIris.value.z = iris >= 1 ? 9 : iris * iris * 1.25;
  }
  // ---- Los
  const alt = liesSpeicher(); titel(); if ((alt.ort === 'rheine' || RAEUME[alt.ort]) && [alt.x, alt.z, alt.blick].every(Number.isFinite)) st = { ort: alt.ort, x: alt.x, z: alt.z, blick: alt.blick };
  gewaehlt = markiere(Math.max(0, figs.findIndex(f => f.name === alt.held))); schritt(20); await luft(); tick(.016); bild.male(); await luft(); await Promise.all(Object.values(lade)); if (alt.retro) alteAnsicht(true); tick(.016); bild.male(); await luft();
  B.remove('laedt'); $('#balken').hidden = true; $('#auswahl').hidden = false; $('#los').textContent = alt.held ? 'Weiterspielen' : 'Spielen'; groesse();
  if (test) { window.magie = { get st() { return st; }, get ich() { return ich; }, get film() { return film; }, get sprung() { return sprung; }, set richt(v) { kreuz = v; }, set rennt(v) { rennt = v; }, G, bild, kasten, halt, figs, leute, tick, male: () => bild.male(), beginn, titel, zeigeOrt, aktion, oeffne, waehle, buehne, alteAnsicht }; document.title = 'fertig'; return; }
  let l = performance.now(), lang = 0, bilderN = 0; let glatt = 1 / 60; const lauf = j => { requestAnimationFrame(lauf); if (document.hidden) { l = j; return; } const dt = (j - l) / 1000; l = j; glatt += (Math.min(dt, .1) - glatt) * (Math.abs(dt - glatt) > .012 ? 1 : .15); tick(glatt); bild.male(); if (dt < .2) { lang += dt; if (++bilderN === 50) { const f = bilderN / lang; if (f < 50 && bild.pr > 1) { bild.pr = Math.max(1, bild.pr * .85); groesse(); } lang = 0; bilderN = 0; } } }; requestAnimationFrame(lauf);
}
los().catch(e => { console.error(e); $('#balken').hidden = true; $('#fehler').hidden = false; document.title = 'Fehler'; });
