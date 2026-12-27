// Magic - Wesen von Rheine. Hier kommt alles zusammen.
import './toon.js';
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import * as S from '../stoffe.js';
import * as G from '../gelaende.js';
import * as W from '../welt.js';
import * as A from '../anzeige.js';
import * as Ton from '../ton.js';
import { ladeFiguren, Truppe, portraets } from '../figuren.js';
import { Zauber } from '../zauber.js';
import * as M from './menue.js';
import * as R from './regeln.js';
import * as Klang from './klang.js';
import { ladeWesen, Tier } from './modelle.js';
import { baueHochgras, Wild, Begleiter, frei } from './wild.js';
import { Volk, Rivale, dickkopf, mitLinie } from './volk.js';
import { Schau } from './kampf.js';
import { MEISTER, RIVALEN, RIVAL_WEITER, TRAINER, REDEN, WIESEN, ARTEN } from './daten.js';

const $ = s => document.querySelector(s), frage = new URLSearchParams(location.search), foto = frage.get('foto'), SPEICHER = 'magic-wesen';
const pc = frage.has('handy') ? false : frage.has('pc') || !matchMedia('(pointer: coarse)').matches; document.body.classList.toggle('touch', !pc);
let geladen = 0; const schritt = n => { geladen += n; $('#balken i').style.width = Math.min(geladen, 100) + '%'; };
const luft = () => new Promise(r => setTimeout(r, 0)), wi = d => { d %= 6.28318; return d > 3.14159 ? d - 6.28318 : d < -3.14159 ? d + 6.28318 : d; };

async function los() {
  const r = new THREE.WebGLRenderer({ canvas: $('#bild'), antialias: !pc, powerPreference: 'high-performance', preserveDrawingBuffer: !!foto || frage.has('titel') || frage.has('test') });
  r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.info.autoReset = false;
  const sz = new THREE.Scene(); sz.fog = new THREE.Fog(0, 1, 2); const kam = new THREE.PerspectiveCamera(58, 1, .12, 1100);
  await Promise.all([S.ladeStoffe().then(() => schritt(16)), G.ladeKarte().then(() => schritt(10)), ladeWesen().then(() => schritt(8))]); await luft();
  W.lichtKarteMalen(512); const himmel = W.baueHimmel(sz), boden = G.baueBoden(sz, pc); schritt(10); await luft(); G.baueEms(sz);
  const welt = await W.baueWelt(sz, pc); schritt(18); await luft(); const steine = W.baueSteine(sz, welt.netze.kristall), tor = W.baueTor(sz), stern = W.baueBrunnenStern(sz), gras = G.baueGras(sz, pc ? 70000 : 20000, pc ? 80 : 48, pc), wiesen = baueHochgras(sz, pc); await luft();
  const sonne = new THREE.DirectionalLight('#fff2d6', 3.1), sw = pc ? 58 : 36; sonne.castShadow = true; sonne.shadow.mapSize.setScalar(pc ? 3072 : 1536); Object.assign(sonne.shadow.camera, { left: -sw, right: sw, top: sw, bottom: -sw, near: 10, far: 420 }); sonne.shadow.bias = -.0004; sonne.shadow.normalBias = .06; sz.add(sonne, sonne.target, new THREE.HemisphereLight('#d8ecff', '#a8c890', 1.75));
  const pm = new THREE.PMREMGenerator(r), hs = new THREE.Scene(); hs.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 vD; void main(){ vD=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec3 vD; void main(){ vec3 d=normalize(vD); vec3 c=mix(vec3(.62,.80,.95),vec3(.30,.58,.95),clamp(d.y*1.4,0.,1.)); c=mix(vec3(.32,.42,.22),c,smoothstep(-.12,.10,d.y)); gl_FragColor=vec4(c,1.); }' }))); const umg = pm.fromScene(hs, .03).texture;
  const figs = await ladeFiguren(sz, umg, () => schritt(9)), bilder = portraets(r, figs), zauber = new Zauber(sz), truppe = new Truppe([figs[0]]); for (const f of figs) { dickkopf(f, 1.22); mitLinie(f.o, 1.55); }
  const leute = new Volk(sz, zauber, steine, truppe, pc), wild = new Wild(sz, wiesen, pc, zauber), begleiter = new Begleiter(sz), schau = new Schau({ sz, kam, zauber, held: figs[0] }); await luft();
  A.baueKarte(); A.baue(truppe, steine, bilder);

  // Bild
  let pr = Math.min(devicePixelRatio, pc ? 1.75 : 1.6), comp = null; if (pc) { comp = new EffectComposer(r, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 })); comp.addPass(new RenderPass(sz, kam)); comp.addPass(new UnrealBloomPass(new THREE.Vector2(4, 4), .16, .5, 1)); comp.addPass(new OutputPass()); }
  const groesse = () => { const w = innerWidth, h = innerHeight; r.setPixelRatio(pr); r.setSize(w, h, false); if (comp) { comp.setPixelRatio(pr); comp.setSize(w, h); } kam.aspect = w / h; kam.fov = w < h ? 68 : 52; kam.updateProjectionMatrix(); W.punktHoehe.value = h * pr / (2 * Math.tan(kam.fov * Math.PI / 360)); if (schau.an) schau.schuss('weit'); }; addEventListener('resize', groesse); groesse();

  // ---- Stand
  const START = [-13.4, 42.6, 3.6], neuSt = i => ({ v: 1, figur: i, team: [], stall: [], ding: { glas: 0, mond: 0, saft: 0, kuchen: 0, stern: 0 }, geld: 300, siegel: Array(10).fill(false), hueter: false, drache: false, jupp: false, gefangen: [], gesehen: [], tipp: 0, p: START });
  let st = null, laeuft = false, szene = false, t = 0, yaw = Math.PI, kipp = .24, weit = innerWidth < innerHeight ? 7.2 : 6, w2 = weit, ortN = '', torTipp = -99, letzteRinge = 0, sperre = 0, glocke = 40, spurZ = 0, tief = 0, heilRuhe = 0, drache = null, dracheWeg = 0; const blick = new THREE.Vector3(), zv = new THREE.Vector3(), zp = new THREE.Vector3(), so = new THREE.Vector3();
  const merke = () => { if (!st?.team.length || foto || schau.an) return; const h = truppe.held.p; st.p = [h.x, h.z, truppe.held.ry]; try { localStorage.setItem(SPEICHER, JSON.stringify(st)); } catch { } };
  let alt = null; try { alt = JSON.parse(localStorage.getItem(SPEICHER)); } catch { } if (alt?.v !== 1 || !alt.team?.length) alt = null;
  const wachN = () => st ? st.siegel.filter(Boolean).length : 0, heile = () => R.heile(st.team);
  const glanz = (p, f, n = 60) => { for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, q = .5 + Math.random() * .8; zauber.funke(p.x + Math.cos(a) * q, p.y + Math.random() * .6, p.z + Math.sin(a) * q, 0, .8 + Math.random() * 1.6, 0, .8 + Math.random() * .9, .12 + Math.random() * .2, f, { dreh: 2, br: .5 }); } };
  const zeigTeam = () => { M.leiste(st); const w = st.team.find(R.lebt) || st.team[0]; begleiter.setze(w?.art, truppe.held); };

  // ---- Meister und Zauberer
  const stell = (x, z, ab = 2.6) => { for (let q = ab; q < 9; q += .7) for (let a = 0; a < 12; a++) { const X = x + Math.sin(a * .524) * q, Z = z + Math.cos(a * .524) * q; if (frei(X, Z, .8) !== null && Math.abs(frei(X, Z, .8) - G.hoehe(x, z)) < 1.2) return [X, Z]; } return [x + ab, z]; };
  const rivalen = []; function baueRivalen(i) { const andere = figs.filter((_, k) => k !== i), [px, , pz] = G.K.portal, wo = [[steine[5].x, steine[5].z], [steine[9].x, steine[9].z], [px + 12, pz - 3]]; andere.forEach((f, k) => { const [x, z] = stell(...wo[k], k === 2 ? 0 : 2.6), R_ = new Rivale(f, x, z, k === 2 ? 1.6 : Math.atan2(x - wo[k][0], z - wo[k][1]), bilder[figs.indexOf(f)], 20 + k); R_.rolle = 'R' + k; leute.alle.push(R_); A.leute.push(R_); rivalen.push(R_); }); }
  const meisterVon = b => MEISTER.find(m => m.wer === (b.rolle || b.name)), geschafft = m => m.ort < 0 ? st.hueter : st.siegel[m.ort], hoechste = T => Math.max(...T.map(x => x[1]));
  function schilder() { for (const b of leute.alle) { const m = meisterVon(b), an = m && !geschafft(m); b.schild.classList.toggle('meister', !!an); b.schild.children[1].textContent = m ? an ? `${m.titel}, Stufe ${hoechste(m.team)}` : 'Besiegt' : { Hanne: 'Heilt deine Wesen', Krix: 'Laden', Funkel: 'Tipps' }[b.name] || b.wer; b.titel = m?.titel; } }
  const personVon = m => leute.alle.find(b => (b.rolle || b.name) === m.wer);
  function ziel() {                // wohin als Naechstes?
    const m = MEISTER.find(q => !geschafft(q)); if (m) { const b = personVon(m); return b && { t: `${m.ort < 0 ? 'Weltentor: ' : ''}Besiege ${b.name}`, p: b.p }; } if (!st.drache) return { t: 'Fang den Sternendrachen', p: { x: G.K.portal[0], z: G.K.portal[2] } };
    const n = Object.keys(ARTEN).length; return st.gefangen.length < n ? { t: `Wesenbuch: ${st.gefangen.length} von ${n}` } : null;
  }
  function wecke(s, leise) { if (s.wach) return; s.wach = true; s.ziel = 1; if (leise) return; zv.set(s.x, s.y + 1.2, s.z); for (let i = 0; i < 120; i++) { const a = Math.random() * 6.28, q = Math.random(); zauber.funke(s.x + Math.cos(a) * 1.2, s.y + q * 2, s.z + Math.sin(a) * 1.2, Math.cos(a) * 1.4, 1 + Math.random() * 6, Math.sin(a) * 1.4, 1.4 + Math.random() * 2, .14 + Math.random() * .3, s.farbe, { br: .7, dreh: 2.2 }); } zauber.ring(s.x, G.hoehe(s.x, s.z), s.z, s.farbe, 'stern', 6); Ton.erwacht(); }

  // ---- Reden
  const kampf = async o => { const e = await schau.los(o); return e; };
  schau.vorher = () => { szene = true; if (leute.text) leute.zu(); begleiter.zeige(false, truppe.held); wild.leeren(); };
  schau.nachher = (e, o) => { leute.verstecke = null; if (e === 'gefangen' && o.gegner[0].art === 'Dionyx') st.drache = true; if (e === 'niederlage' || e === 'aufgegeben') { heile(); if (e === 'niederlage') truppe.setze(...START); } blick.copy(truppe.held.p).y += 1.4; yaw = truppe.held.ry; w2 = 3; zeigTeam(); begleiter.zeige(true, truppe.held); wild.ruhe = 3.5; szene = false; A.ein.zauber = A.ein.rede = A.ein.sprung = false; A.ein.wechsel = -1; merke(); };
  async function reden(b) {
    const m = meisterVon(b), H = truppe.held;
    if (m) return meister(b, m); if (b.name === 'Hanne') { await leute.rede(b, [REDEN.Hanne.heil[0]]); heile(); Klang.heilen(); glanz(H.p, new THREE.Color('#8cf08a')); zeigTeam(); merke(); await leute.rede(b, [REDEN.Hanne.heil[1]]); return; }
    if (b.name === 'Krix') { if (await leute.rede(b, REDEN.Krix.gruss, ['Einkaufen', 'Tschüss']) === 0) { await M.laden(st); merke(); } return; }
    if (b.name === 'Funkel') { await leute.rede(b, REDEN.Funkel.tipps[st.tipp++ % REDEN.Funkel.tipps.length]); return; }
    if (b.name === 'Jupp') { const T = TRAINER.Jupp; if (st.jupp) { await leute.rede(b, T.danach); return; } if (await leute.rede(b, T.vor, ['Kämpfen!', 'Später']) !== 0) return; if (await kampf({ gegner: T.team.map(q => R.neu(...q)), npc: b, name: b.name, geld: T.geld }) === 'sieg') { st.jupp = true; merke(); await leute.rede(b, T.nach); } }
  }
  async function meister(b, m) {
    const riv = b.rolle && RIVALEN[b.name], fertig = geschafft(m), hoch = hoechste(m.team);
    if (m.ort < 0 && wachN() < 10) { await leute.rede(b, ['Das ist das Weltentor. Noch ist es zu.', `Komm mit allen zehn Siegeln wieder. Du hast ${wachN()}.`]); return; }
    if (fertig) { if (await leute.rede(b, [riv ? riv.nach[0] : REDEN.spaeter[b.name] || m.nach[0]], ['Tschüss', 'Noch mal kämpfen']) !== 1) return; }
    else if (await leute.rede(b, [...(riv ? riv.vor : m.vor), `Mein stärkstes Wesen hat Stufe ${hoch}. Bist du bereit?`], ['Kämpfen!', 'Später']) !== 0) return;
    if (await kampf({ gegner: m.team.map(([a, s]) => R.neu(a, s)), npc: b, name: b.name, geld: fertig ? Math.round(m.geld / 5) : m.geld }) !== 'sieg' || fertig) return;
    if (m.ort < 0) st.hueter = true; else st.siegel[m.ort] = true; schilder(); merke(); szene = true; await M.warte(.5); Klang.gefangen(); if (m.ort >= 0) wecke(steine[m.ort]);
    const n = wachN(); await leute.rede(b, [...(riv ? [...riv.nach, ...(b.rolle === 'R1' && n < 10 ? [`Dir fehlen noch ${10 - n} Siegel.`] : [RIVAL_WEITER[+b.rolle[1]]])] : m.nach)]); szene = false; if (m.ort >= 0) { A.ort(`Siegel ${n} von 10`, `Der Stein „${steine[m.ort].ort.name}“ ist erwacht`); if (n === 1) M.warte(4.5).then(() => A.hinweis('Wache Steine heilen dein Team. Auf der Karte kannst du zu ihnen reisen.', 8000)); }
  }
  leute.sprich = async b => { if (szene) return; szene = true; try { await reden(b); } finally { szene = schau.an; A.ein.zauber = A.ein.rede = false; } };
  async function wilderKampf(q, schwach) { if (schau.an || szene) return; szene = true; const g = R.neu(q.art, q.stufe); if (schwach) g.kp = Math.ceil(g.kp * .85); const p = q.p.clone(); await kampf({ gegner: [g], wild: true, ort: p, richtung: Math.atan2(p.x - truppe.held.p.x, p.z - truppe.held.p.z) }); if (st.gefangen.length === 2 && !st.erst) { st.erst = true; A.hinweis('Dein erster Fang! Unter „Menü“ siehst du dein Team.', 7000); } }

  // ---- der Sternendrache
  function dracheDa() { if (drache || st.drache || !st.hueter || dracheWeg > 0) return; const [x, y, z] = G.K.portal, [X, Z] = stell(x + 6, z - 1.5, 0); drache = new Tier('Dionyx'); drache.p.set(X, G.stand(X, Z, y + 1).h, Z); drache.ry = Math.atan2(truppe.held.p.x - X, truppe.held.p.z - Z); sz.add(drache.o); }
  async function drachenKampf() {
    szene = true; const p = drache.p.clone(); drache.mache('ruf'); Klang.ruf('Dionyx', .5); await leute.rede(null, ['Ein Stern fällt vom Himmel. Nein, das ist kein Stern!', 'Es ist Dionyx, der Sternendrache von Rheine!']); szene = true; dracheWeg = 1e9; drache.weg(); drache = null;
    const e = await kampf({ gegner: [R.neu('Dionyx', 42)], wild: true, ort: p, richtung: truppe.held.ry, spruch: 'Dionyx, der Sternendrache, erwacht!' }); if (e !== 'gefangen') { dracheWeg = 8; A.hinweis('Dionyx schläft weiter am Tor. Versuch es noch einmal.', 7000); return; } szene = true; await M.warte(.8); truppe.held.spiele('Victory'); Klang.sieg(); await leute.rede(null, [`${truppe.held.name}, du hast es geschafft!`, 'Alle Steine leuchten. Und der Sternendrache ist dein Freund.', st.gefangen.length < 20 ? `In deinem Wesenbuch stehen ${st.gefangen.length} von 20 Wesen. Findest du sie alle?` : 'Und dein Wesenbuch ist voll. Du bist die größte Legende von Rheine!']); szene = false; A.ort('Meister von Rheine', 'Danke fürs Spielen!');
  }

  // ---- Zaubern in der Welt
  function zaubere() {
    if (sperre > 0) return; sperre = .55; const f = truppe.held; f.spiele('Cast', 1.55); Ton.zauber(f.art); let z = null, d = 15; for (const q of wild.t) { const a = Math.hypot(q.p.x - f.p.x, q.p.z - f.p.z); if (a < d && Math.abs(wi(Math.atan2(q.p.x - f.p.x, q.p.z - f.p.z) - yaw)) < 1.2) { d = a; z = q; } } if (z) f.ry = Math.atan2(z.p.x - f.p.x, z.p.z - f.p.z); else if (f.tempo < .4) f.ry = yaw;
    M.warte(.3).then(() => { if (szene) return; const von = f.stab(), nach = z ? z.p.clone().setY(z.p.y + z.hoch * .5) : new THREE.Vector3(f.p.x + Math.sin(f.ry) * 14, 0, f.p.z + Math.cos(f.ry) * 14); if (!z) nach.y = G.stand(nach.x, nach.z, f.p.y + 2).h + .3; zauber.wirf(von, nach, f, p => { Ton.zauber(f.art, true); if (szene) return; const q = wild.t.find(q => Math.hypot(q.p.x - p.x, q.p.z - p.z) < 1.7); if (q) wilderKampf(q, true); }); });
  }

  function tick(dt) {
    M.ticke(dt); const h = truppe.held, e = A.ein; if (M.tafelOffen() && !schau.an) { e.zauber = e.rede = e.sprung = false; e.wechsel = -1; return; }
    t += dt; S.zeit.value = t; sperre -= dt; e.ruhe += dt; heilRuhe -= dt; const steht = szene || leute.text;
    if (schau.an) { e.zauber = e.rede = e.sprung = false; e.wechsel = -1; e.dreh = e.kipp = e.zoom = 0; leute.verstecke = schau.P || h.p; const x = h.p.x, z = h.p.z, y = h.p.y, ry = h.ry; h.v.set(0, 0, 0); h.bewege(dt, 0, 0); h.p.set(x, y, z); h.ry = ry; }
    else if (laeuft) {
      if (leute.text) { if (e.wechsel >= 0) $('#antworten').children[e.wechsel]?.click(); if (e.rede || e.zauber || e.sprung) leute.weiter(); e.rede = e.zauber = e.sprung = false; } e.wechsel = -1;
      const w = steht ? { x: 0, z: 0, t: 0 } : A.wunsch(), tempo = w.t === 0 ? 0 : w.t < .55 ? h.gang * 2.2 : w.schnell ? 13 : 6.4, a = Math.atan2(w.x, w.z) + yaw + Math.PI; h.bewege(dt, Math.sin(a) * tempo, Math.cos(a) * tempo, e.tasten.has('Space')); truppe.folge(dt); begleiter.bewege(dt, h);
      if (!steht) { if (e.sprung && h.spring()) zauber.ring(h.p.x, h.p.y, h.p.z, h.f1, h.art, 1.2); if (e.rede) { if (!leute.druecke()) zaubere(); } else if (e.zauber) zaubere(); } e.sprung = e.rede = e.zauber = false;
      if (w.t && e.ruhe > 1.6 && w.z < .5) yaw += wi(h.ry - yaw) * dt * .85; yaw += e.dreh; kipp = THREE.MathUtils.clamp(kipp + e.kipp, -.42, 1.25); weit = THREE.MathUtils.clamp(weit + e.zoom, 2.4, 16); e.dreh = e.kipp = e.zoom = 0;
      if (h.heb > .4 && (spurZ += dt) > .05) { spurZ = 0; zauber.funke(h.p.x + (Math.random() - .5) * .6, h.p.y + .1 + Math.random() * .2, h.p.z + (Math.random() - .5) * .6, -h.v.x * .06, .15 + Math.random() * .5, -h.v.z * .06, .6 + Math.random() * .6, .10 + Math.random() * .14, Math.random() < .6 ? h.f1 : h.f2, { br: .8 }); }
      if (h.grund === 'wasser' && !h.luft && t - letzteRinge > (h.tempo > 1 ? .38 : 1.5)) { letzteRinge = t; zauber.ring(h.p.x, h.p.y, h.p.z, h.f1, h.art, .8 + Math.min(h.tempo, 8) * .1); }
      const q = wild.bewege(dt, h, kam, !steht); if (q && !steht) wilderKampf(q);
      if (drache) { drache.o.visible = Math.hypot(drache.p.x - h.p.x, drache.p.z - h.p.z) < 90; drache.dreheZu(Math.atan2(h.p.x - drache.p.x, h.p.z - drache.p.z), dt, 2); drache.bewege(dt, 0); if (!steht && Math.hypot(drache.p.x - h.p.x, drache.p.z - h.p.z) < 3.4) drachenKampf(); } else { dracheWeg -= dt; if (st.hueter && Math.hypot(G.K.portal[0] - h.p.x, G.K.portal[2] - h.p.z) < 80) dracheDa(); }
      if (!steht) {
        let on = ''; for (const w_ of WIESEN) if (Math.hypot(w_.x - h.p.x, w_.z - h.p.z) < w_.r) on = w_.n; for (const o of G.K.orte) if (Math.hypot(o.x - h.p.x, o.z - h.p.z) < o.r * .8) on = o.name; if (on && on !== ortN) { const w_ = WIESEN.find(q => q.n === on), o = G.K.orte.find(q => q.name === on); A.ort(on, w_ ? `Wilde Wesen, Stufe ${w_.s[0]} bis ${w_.s[1]}` : o.text); if (w_ && st.gefangen.length < 2) A.hinweis(pc ? 'Lauf in ein Wesen hinein oder triff es mit einem Zauber (Klick).' : 'Lauf in ein Wesen hinein oder tippe auf den Zauber.', 7500); } if (on) ortN = on;
        if (heilRuhe < 0) for (const s of steine) if (s.wach && Math.hypot(s.x - h.p.x, s.z - h.p.z) < 3.2 && st.team.some(w => w.kp < R.werte(w).kp)) { heilRuhe = 6; heile(); Klang.heilen(); glanz(h.p, s.farbe); zeigTeam(); A.hinweis('Der Leuchtstein heilt deine Wesen.', 3200); merke(); }
      }
      if ((glocke -= dt) < 0) { glocke = 140; if (Math.hypot(h.p.x + 4, h.p.z + 9) < 120) Ton.glocke(); }
      if (Math.floor(t * 2) !== Math.floor((t - dt) * 2)) { let m = 99; for (const f of G.K.fluss) m = Math.min(m, Math.hypot(f[0] - h.p.x, f[1] - h.p.z)); const we = Math.hypot(G.K.wehr[0] - h.p.x, G.K.wehr[1] - h.p.z); Ton.wasser(Math.max(0, 1 - Math.max(m - 14, 0) / 28) * .2 + Math.max(0, 1 - we / 60) * .6); }
      if (Math.floor(t * 5) !== Math.floor((t - dt) * 5)) { const z = st.team.length ? ziel() : null; M.ziel(z?.t, z?.p ? Math.hypot(z.p.x - h.p.x, z.p.z - h.p.z) : 0, z?.p ? wi(yaw - Math.atan2(z.p.x - h.p.x, z.p.z - h.p.z)) : 0); $('#ziel i').hidden = !z?.p; } if (Math.floor(t / 5) !== Math.floor((t - dt) / 5) && !steht) merke();
    } else { figs.forEach(f => f.bewege(dt, 0, 0)); titelTiere.forEach((q, i) => { q.bewege(dt, 0); if (!q.akt && Math.random() < dt * .16) q.mache(i % 2 ? 'jubel' : 'ruf'); }); }
    S.spieler.value.copy(h.p); leute.bewege(dt, laeuft); zauber.bewege(dt); for (const s of steine) s.bewege(t, dt); S.wach.value += (wachN() / 10 - S.wach.value) * dt * .5; tor.value += ((wachN() === 10 ? 1 : 0) - tor.value) * dt; stern(t); welt.bewege(t, dt); for (const f of [...schau.lauf]) f(dt);
    schau.an ? schau.tick(dt) : kamera(dt);
  }
  const platz = (a, q) => { const H = truppe.held.p, g = leute.text.b.p, mx = H.x + (g.x - H.x) * .66, mz = H.z + (g.z - H.z) * .66, y = Math.max(H.y, g.y) + 1.3; let best = q, bw = -1; for (const k of [q, -q, q * .45, -q * .45, q * 1.7, -q * 1.7]) { let w = .5; while (w < 4.5 && !G.fest(mx - Math.sin(a + k) * w, y + w * .1, mz - Math.cos(a + k) * w, .3)) w += .3; if (w > bw + .6) { bw = w; best = k; } } return best; };
  function kamera(dt) {
    const H = truppe.held; if (!laeuft && !foto) { const hk = innerWidth < innerHeight; kam.position.set(TB[0] + Math.sin(t * .22) * .7, TB[1] + (hk ? .5 : 0), TB[2] + (hk ? 5.6 : 0)); kam.lookAt(TB[3], TB[4] + (hk ? .4 : 0), TB[5]); blick.copy(H.p).y += 1.5; return; }
    zv.copy(H.p); zv.y += 1.35 + H.heb * .25; const T = leute.text, g = T && !T.b.ohne ? T.b : null; if (g) { if ((T.kam = (T.kam || 0) + dt) < 1.1) { const a = Math.atan2(g.p.x - H.p.x, g.p.z - H.p.z), q = T.seite ??= platz(a, Math.sin(yaw - a) < 0 ? -.85 : .85); yaw += wi(a + q - yaw) * (1 - Math.exp(-dt * 6)); kipp += (.10 - kipp) * (1 - Math.exp(-dt * 6)); } zv.lerp(zp.copy(g.p).setY(g.p.y + g.kopfHoch * .75), .66); }
    const k14 = 1 - Math.exp(-dt * 14); blick.x += (zv.x - blick.x) * k14; blick.z += (zv.z - blick.z) * k14; blick.y += (zv.y - blick.y) * (1 - Math.exp(-dt * 7)); if (blick.distanceTo(zv) > 12) blick.copy(zv);
    const k = Math.cos(kipp); zp.set(-Math.sin(yaw) * k, Math.sin(kipp), -Math.cos(yaw) * k); const wu = g ? Math.min(weit, 2.9 + g.dick * 2.3) : weit; let fr = wu; for (let d = .7; d < wu; d += .3) if (G.fest(blick.x + zp.x * d, blick.y + zp.y * d, blick.z + zp.z * d, .28)) { fr = Math.max(d - .35, .7); break; } w2 += (fr - w2) * (fr < w2 ? 1 : 1 - Math.exp(-dt * 3)); kam.position.copy(blick).addScaledVector(zp, w2); const b = G.stand(kam.position.x, kam.position.z, kam.position.y).h + .25; if (kam.position.y < b) kam.position.y = b;
    tief += ((g ? (innerWidth < innerHeight ? .75 : innerHeight < 480 ? .8 : .55) : 0) - tief) * (1 - Math.exp(-dt * 5)); kam.lookAt(blick.x, blick.y + Math.min(w2 / 6, 1) * .35 - tief, blick.z); leute.schilder(kam); H.o.visible = Math.hypot(H.p.x - kam.position.x, H.p.y + 1.2 - kam.position.y, H.p.z - kam.position.z) > 1.2; if (begleiter.t) begleiter.t.o.visible = !begleiter.aus && begleiter.t.p.distanceTo(kam.position) > 1.3;
  }
  let nr = 0;
  function male() {
    kam.updateMatrixWorld(); const m = schau.an ? zv.set(schau.P.x, 0, schau.P.z) : laeuft || foto ? truppe.held.p : zv.set(TB[3], 2, TB[5]); himmel.position.copy(kam.position); boden(kam.position); gras.mitte.copy(m);
    const px = sw * 2 / sonne.shadow.mapSize.x; so.copy(m); if (schau.an) so.y = truppe.held.p.y; so.x = Math.round(so.x / px / 8) * px * 8; so.z = Math.round(so.z / px / 8) * px * 8; so.y = Math.round(so.y); sonne.target.position.copy(so); sonne.position.copy(so).addScaledVector(S.SONNE, 190);
    r.shadowMap.autoUpdate = pc || nr++ % 2 === 0; welt.zeige(kam, m, sw + 8); r.info.reset(); comp ? comp.render() : r.render(sz, kam);
  }
  let uhr = performance.now(), mittel = 16, takt = 0, stufe = 0;   // wird es zaeh, sinkt erst die Aufloesung, dann das Gras
  const lauf = () => { requestAnimationFrame(lauf); if (document.hidden) { uhr = performance.now(); return; } const n = performance.now(), ms = n - uhr; uhr = n; const dt = Math.min(ms / 1000, .05); if (!A.karteOffen()) tick(dt); male(); if (pc) nr++; if (laeuft && !schau.an && nr % 3 === 0) A.zeichne(); mittel += (Math.min(ms, 120) - mittel) * .04; if (++takt > 110) { takt = 0; if (mittel > 25 && stufe < 6) { stufe++; if (stufe % 2) pr = Math.max(pr * .8, .7); else { gras.anteil(1 - stufe * .13); if (stufe === 4) { sonne.shadow.mapSize.setScalar(1024); sonne.shadow.map?.dispose(); sonne.shadow.map = null; } } groesse(); mittel = 18; } } };

  // ---- Titelbild
  const TB = [-15, 1.9, 65.4, -15, 2.35, 55], titelTiere = []; figs.forEach((f, i) => f.setze(-15 + [-3.5, -1.2, 1.2, 3.5][i], [57.4, 56.8, 56.8, 57.4][i], [.18, .05, -.05, -.18][i]));
  for (const [a, x, z, ry] of [['Glutlamm', -2.3, 59.7, .15], ['Emsel', 0, 60.3, 0], ['Laubkitz', 2.3, 59.7, -.2], ['Pumpernix', 4.6, 59.3, -.3], ['Nachtfux', -4.7, 59.3, .3], ['Glimmling', 6.6, 58, -.4], ['Hamstern', -6.4, 58.6, .4]]) { const q = new Tier(a); q.p.set(-15 + x, G.stand(-15 + x, z, 9).h, z); q.ry = ry; q.o.rotation.y = ry; sz.add(q.o); titelTiere.push(q); }

  const kommen = leute.lade(umg).then(() => { for (const b of leute.alle) if (b.mix && b.kopf) { dickkopf(b, 1.2); if (pc && b.koerper) mitLinie(b.koerper, 1.3); else for (const n of b.netze || []) n.material.color.setScalar(1.3); } schilderFertig(); }); const schilderFertig = () => st && schilder();
  // ---- los geht's
  function betrete(neu, i) {
    titelTiere.forEach(q => q.weg()); titelTiere.length = 0; st = neu ? neuSt(i) : alt; truppe.f = [figs[st.figur]]; truppe.i = 0; schau.held = truppe.held; schau.st = st; const h = truppe.held; h.o.visible = true; baueRivalen(st.figur); st.siegel.forEach((v, k) => { if (v) { wecke(steine[k], true); steine[k].an.value = 1; } }); truppe.setze(...(neu ? START : st.p)); A.held(0, h); yaw = h.ry; blick.copy(h.p).y += 1.4; schilder(); if (!neu) zeigTeam(); laeuft = true; document.body.classList.add('spielt');
  }
  async function beginne(neu, i) {
    Ton.starte(); Klang.spiele('welt'); betrete(neu, i); $('#start').classList.add('weg'); setTimeout(() => { $('#start').hidden = true; }, 600); if (!neu) { A.ort('Rheine', 'Schön, dass du wieder da bist'); return; }
    szene = true; const H = leute.alle.find(b => b.name === 'Hanne'), h = truppe.held; while (!H.da) await M.warte(.1); H.halt(); H.wart = 99; h.ry = Math.atan2(H.p.x - h.p.x, H.p.z - h.p.z); const d = Math.hypot(H.p.x - h.p.x, H.p.z - h.p.z); if (d > 2.6) { h.setze(H.p.x - Math.sin(h.ry) * 2.2, H.p.z - Math.cos(h.ry) * 2.2, h.ry); G.schiebe(h.p, .4); } await M.warte(.6);
    await leute.rede(H, [`Guten Morgen, ${h.name}! Gut, dass du da bist.`, 'Rund um Rheine leben jetzt Zauberwesen. Und die zehn Leuchtsteine sind eingeschlafen!', 'Zehn Meister bewachen die Steine. Besiegst du sie, leuchten die Steine wieder.', 'Aber erst brauchst du ein eigenes Wesen. Such dir eins aus!']); szene = true;
    const a = await M.starterWahl(); st.team.push(R.neu(a, 5)); st.gefangen.push(a); st.gesehen.push(a); st.ding.glas = 5; st.ding.saft = 3; zeigTeam(); begleiter.zeige(true, h); Klang.gefangen(); glanz(begleiter.t.p, new THREE.Color('#ffd23f')); begleiter.t.mache('jubel'); h.spiele('Victory'); await M.warte(1.4);
    await leute.rede(H, [`${a}! Eine gute Wahl. Ihr passt gut zusammen.`, 'Hier, nimm fünf Sternengläser und drei Apfelsäfte mit.', 'Übe erst im hohen Gras. Die Emsaue liegt gleich im Norden.', 'Dann besiege Faelan. Er spielt hier am Marktplatz seine Laute.', 'Sind deine Wesen müde? Komm zu mir. Ich habe immer Kuchen.']); H.wart = 1; szene = false; merke(); A.hinweis(pc ? 'Drück M für die Karte. Dort siehst du alle Wiesen.' : 'Tippe auf die runde Karte. Dort siehst du alle Wiesen.', 8000);
  }
  A.haken.zu = () => !laeuft || szene || schau.an || M.tafelOffen() || !!leute.text; A.haken.auf = k => { for (const w of WIESEN) { const e = document.createElement('span'); e.className = 'wiese'; e.textContent = `${w.s[0]}–${w.s[1]}`; e.title = w.n; e.style.left = ((w.x - 20) / 720 * 100 + 50) + '%'; e.style.top = ((w.z + 20) / 720 * 100 + 50) + '%'; k.append(e); } };
  $('#orte').addEventListener('click', async e => { const s = e.target.classList.contains('wach') && steine.find(q => q.ort.name === e.target.textContent); if (!s || szene) return; szene = true; A.karteAuf(false); Klang.wahl(); await M.blende(true); const [x, z] = stell(s.x, s.z, 2.4); truppe.setze(x, z, Math.atan2(s.x - x, s.z - z)); yaw = truppe.held.ry; blick.copy(truppe.held.p).y += 1.4; begleiter.zeige(true, truppe.held); wild.leeren(); szene = false; ortN = ''; M.blende(false); merke(); });
  const menue = s => { if (laeuft && !szene && !schau.an && !leute.text && !A.karteOffen() && st.team.length) M.tafelOffen() ? M.tafelZu() : (Klang.klick(), M.tafel(st, s, 0, () => { zeigTeam(); merke(); })); }; $('#menue').onclick = () => menue('team'); addEventListener('keydown', e => { if (e.code === 'KeyT' && !e.repeat) menue('team'); if (e.code === 'Escape' && M.tafelOffen() && !schau.an && !szene) M.tafelZu(); });
  let stumm = false; $('#ton').onclick = () => { stumm = !stumm; Ton.stumm(stumm); $('#ton').setAttribute('aria-pressed', stumm); $('#ton').textContent = stumm ? 'Ton aus' : 'Ton an'; }; addEventListener('pagehide', () => { if (!szene) merke(); });
  figs.forEach((f, i) => { const b = document.createElement('button'); b.type = 'button'; b.innerHTML = `<img alt="" src="${bilder[i]}"><b>${f.name}</b><small>${f.zauber}</small>`; b.onclick = () => beginne(true, i); $('#figuren').append(b); });
  $('#weiter').hidden = !alt; $('#neu').classList.toggle('haupt', !alt); $('#neu').classList.toggle('knopf', !!alt); $('#weiter').onclick = () => beginne(false); let sicher = !alt; $('#neu').onclick = () => { if (!sicher) { sicher = true; $('#neu').textContent = 'Alten Stand wirklich löschen?'; return; } $('#los').hidden = true; $('#figurwahl').hidden = false; };
  $('#start').classList.add('bereit');
  window.magie = { S, G, R, M, A, r, kam, sonne, leute, wild, wiesen, begleiter, schau, steine, truppe, figs, kommen, tick, male, zaubere, wecke, wilderKampf, beginne, betrete, zeigTeam, ziel, reden, heile, merke, get st() { return st; }, set alt(v) { alt = v; }, get szene() { return szene; }, get drache() { return drache; }, setKam: (y, k, w) => { yaw = y; kipp = k; weit = w2 = w; } };
  if (foto) { // Standbild fuer Tests: ?foto=x,z,blick,kipp,weite
    const [x, z, y = 0, k = .2, w = 7] = foto.split(',').map(Number); $('#start').hidden = true; betrete(true, +(frage.get('held') || 0)); st.team = [['Glutlamm', 12], ['Emsel', 9], ['Pumpernix', 10]].map(q => R.neu(...q)); st.gefangen = ['Glutlamm', 'Emsel', 'Pumpernix']; st.gesehen = [...st.gefangen, 'Hamstern']; st.ding.glas = 5; st.ding.saft = 2; zeigTeam(); document.body.classList.add('standbild'); truppe.setze(x, z, y); yaw = y; kipp = k; weit = w2 = w; blick.copy(truppe.held.p).y += 1.5; await kommen; begleiter.zeige(true, truppe.held); t = 20; wild.ruhe = 99; for (let i = 0; i < +(frage.get('n') || 60); i++) tick(.05); male(); male(); A.zeichne(); console.info(`Zeichnen: ${r.info.render.calls} Aufrufe, ${(r.info.render.triangles / 1e6).toFixed(2)} Mio Dreiecke`); document.title = 'fertig';
  } else if (frage.has('titel')) { await kommen; t = 9; for (let i = 0; i < 12; i++) tick(.05); if (frage.has('wahl')) $('#neu').click(); male(); male(); document.body.classList.add('standbild'); document.title = 'fertig'; } else if (frage.has('test')) document.title = 'fertig'; else lauf();
}
los().catch(e => { console.error(e); $('#fehler').hidden = false; $('#balken').hidden = true; });
