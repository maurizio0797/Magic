// Magic - Rheine. Hier kommt alles zusammen.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import * as S from './stoffe.js';
import * as G from './gelaende.js';
import * as W from './welt.js';
import * as A from './anzeige.js';
import * as Ton from './ton.js';
import { ladeFiguren, Truppe, portraets } from './figuren.js';
import { Zauber } from './zauber.js';
import { Leute } from './bewohner.js';

const $ = s => document.querySelector(s), frage = new URLSearchParams(location.search), foto = frage.get('foto');
const pc = frage.has('handy') ? false : frage.has('pc') || !matchMedia('(pointer: coarse)').matches; document.body.classList.toggle('touch', !pc);
let geladen = 0; const schritt = n => { geladen += n; $('#balken i').style.width = Math.min(geladen, 100) + '%'; };
const luft = () => new Promise(r => setTimeout(r, 0));

async function los() {
  const r = new THREE.WebGLRenderer({ canvas: $('#bild'), antialias: !pc, powerPreference: 'high-performance', preserveDrawingBuffer: !!foto || frage.has('titel') });
  r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.22; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.info.autoReset = false;
  const sz = new THREE.Scene(); sz.fog = new THREE.Fog(0, 1, 2); const kam = new THREE.PerspectiveCamera(58, 1, .12, 1100);
  await Promise.all([S.ladeStoffe().then(() => schritt(18)), G.ladeKarte().then(() => schritt(12))]); await luft();
  W.lichtKarteMalen(pc ? 2048 : 1024); const himmel = W.baueHimmel(sz), boden = G.baueBoden(sz, pc); schritt(10); await luft(); G.baueEms(sz);
  const welt = await W.baueWelt(sz, pc); schritt(18); await luft(); W.baueLichter(sz, pc); const steine = W.baueSteine(sz, welt.netze.kristall), tor = W.baueTor(sz), stern = W.baueBrunnenStern(sz); const gras = G.baueGras(sz, pc ? 90000 : 26000, pc ? 88 : 52, pc);
  const sonne = new THREE.DirectionalLight('#ffb58a', 2.7), sw = pc ? 62 : 38; sonne.castShadow = true; sonne.shadow.mapSize.setScalar(pc ? 3072 : 1536); Object.assign(sonne.shadow.camera, { left: -sw, right: sw, top: sw, bottom: -sw, near: 10, far: 420 }); sonne.shadow.bias = -.0004; sonne.shadow.normalBias = .06; const mond = new THREE.DirectionalLight('#7f97ff', .75); mond.position.set(.52, .42, -.6); sz.add(sonne, sonne.target, mond, new THREE.HemisphereLight('#8c93e6', '#6b4f58', 1.55));
  const pm = new THREE.PMREMGenerator(r), hs = new THREE.Scene(), hk = new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: S.himmelUniformen, vertexShader: 'varying vec3 vD; void main(){ vD=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `varying vec3 vD; ${S.HIMMEL} void main(){ vec3 d=normalize(vD); gl_FragColor=vec4(himmelsfarbe(d)*(d.y<0.?.35:1.6),1.); }` })); hs.add(hk); const umg = pm.fromScene(hs, .03).texture;
  const truppe = new Truppe(await ladeFiguren(sz, umg, () => schritt(9))); const bilder = portraets(r, truppe.f); const zauber = new Zauber(sz), lampe = new THREE.PointLight('#fff', 2.6, 9, 1.8); sz.add(lampe); const leute = new Leute(sz, zauber, steine, truppe, pc); await luft();
  A.baueKarte(); A.baue(truppe, steine, bilder); A.held(0, truppe.held);

  // Stand vom letzten Mal
  let wachN = 0; const merke = () => { try { localStorage.setItem('magic-rheine', JSON.stringify({ w: steine.map(s => +s.wach), i: truppe.i, p: [truppe.held.p.x, truppe.held.p.z] })); } catch { } };
  let alt = null; try { alt = JSON.parse(localStorage.getItem('magic-rheine')); } catch { }
  const START = [-22, 60, Math.PI]; truppe.setze(...START); if (alt?.w?.length === steine.length && !foto) { alt.w.forEach((v, i) => { if (v) { steine[i].wach = true; steine[i].ziel = 1; wachN++; } }); if (wachN) { truppe.setze(alt.p[0], alt.p[1], 0); $('#start button').textContent = 'Weiterspielen'; $('#neu').hidden = false; } } $('#zahl').textContent = `${wachN} von ${steine.length}`;

  // Bild
  let pr = Math.min(devicePixelRatio, pc ? 1.75 : 1.6), comp = null, bloom; if (pc) { comp = new EffectComposer(r, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 })); comp.addPass(new RenderPass(sz, kam)); bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), .34, .62, .9); comp.addPass(bloom); comp.addPass(new OutputPass()); }
  const groesse = () => { const w = innerWidth, h = innerHeight; r.setPixelRatio(pr); r.setSize(w, h, false); if (comp) { comp.setPixelRatio(pr); comp.setSize(w, h); } kam.aspect = w / h; kam.fov = w < h ? 70 : 56; kam.updateProjectionMatrix(); W.punktHoehe.value = h * pr / (2 * Math.tan(kam.fov * Math.PI / 360)); }; addEventListener('resize', groesse); groesse();

  let laeuft = false, t = 0, yaw = Math.PI, kipp = .2, weit = innerWidth < innerHeight ? 7.6 : 6.2, w2 = weit, ortN = '', torTipp = 0, wachZiel = 0, letzteRinge = 0, sperre = 0, blick = new THREE.Vector3(), glocke = 40, spurZ = 0, tief = 0; const zv = new THREE.Vector3(), zp = new THREE.Vector3(), so = new THREE.Vector3();
  blick.copy(truppe.held.p).y += 1.5;
  const wecke = s => { if (s.wach) return; s.wach = true; s.ziel = 1; wachN++; zv.set(s.x, s.y + 1.2, s.z); for (let i = 0; i < 160; i++) { const a = Math.random() * 6.28, q = Math.random(); zauber.funke(s.x + Math.cos(a) * 1.2, s.y + q * 2, s.z + Math.sin(a) * 1.2, Math.cos(a) * 1.4, 1 + Math.random() * 7, Math.sin(a) * 1.4, 1.4 + Math.random() * 2.4, .12 + Math.random() * .3, s.farbe, { br: .7, dreh: 2.2, funkel: 1 }); } zauber.ring(s.x, G.hoehe(s.x, s.z), s.z, s.farbe, 'stern', 6); zauber.blitz(zv.clone(), s.farbe, 60); Ton.erwacht(); A.zaehler(wachN, steine.length); truppe.f.forEach((f, i) => setTimeout(() => f.zeit <= 0 && f.tempo < 2 && f.spiele('Victory'), 700 + i * 130)); if (wachN === steine.length) setTimeout(() => A.hinweis('Alle Steine sind wach! Das Tor im Westen leuchtet.', 9000), 2500); else A.hinweis(`${s.ort.name}: Der Stein ist erwacht!`); merke(); };
  const zaubere = () => { if (sperre > 0) return; sperre = .55; const f = truppe.held; f.spiele('Cast', 1.55); Ton.zauber(f.art);
    let ziel = null, d = 17; for (const s of steine) { const q = Math.hypot(s.x - f.p.x, s.z - f.p.z); if (!s.wach && q < d) { d = q; ziel = s; } } if (ziel) f.ry = Math.atan2(ziel.x - f.p.x, ziel.z - f.p.z); else if (f.tempo < .4) f.ry = yaw;
    setTimeout(() => { const von = f.stab(); const nach = ziel ? new THREE.Vector3(ziel.x, ziel.y + 1.3, ziel.z) : new THREE.Vector3(f.p.x + Math.sin(f.ry) * 15, 0, f.p.z + Math.cos(f.ry) * 15); if (!ziel) nach.y = G.stand(nach.x, nach.z, f.p.y + 2).h + .3; zauber.wirf(von, nach, f, p => { Ton.zauber(f.art, true); for (const s of steine) if (!s.wach && Math.hypot(s.x - p.x, s.z - p.z) < 5) wecke(s); }); }, foto ? 0 : 330); };

  function tick(dt) {
    t += dt; S.zeit.value = t; const h = truppe.held, e = A.ein; sperre -= dt; e.ruhe += dt;
    if (laeuft) {
      if (e.wechsel >= 0) { const i = e.wechsel; e.wechsel = -1; if (truppe.wechsle(i)) { const n = truppe.held; A.held(i, n); zauber.ring(n.p.x, n.p.y, n.p.z, n.f1, n.art, 1.7); for (let k = 0; k < 40; k++) { const a = k * .7; zauber.funke(n.p.x + Math.cos(a) * .6, n.p.y + k * .045, n.p.z + Math.sin(a) * .6, 0, .7, 0, .9, .2, n.f1, { dreh: 2 }); } Ton.zauber(n.art); } return; }
      const w = A.wunsch(), tempo = w.t === 0 ? 0 : w.t < .55 ? h.gang * 1.9 : w.schnell ? 13 : 6.4, a = Math.atan2(w.x, w.z) + yaw + Math.PI; h.bewege(dt, Math.sin(a) * tempo, Math.cos(a) * tempo, e.tasten.has('Space')); truppe.folge(dt);
      if (e.sprung) { e.sprung = false; if (h.spring()) { zauber.ring(h.p.x, h.p.y, h.p.z, h.f1, h.art, 1.2); } } if (e.rede) { e.rede = false; if (!leute.druecke()) e.zauber = true; } if (e.zauber) { e.zauber = false; if (leute.text) leute.weiter(); else zaubere(); }
      if (w.t && e.ruhe > 1.6 && w.z < .5) { let d = (h.ry - yaw) % 6.28318; if (d > 3.14159) d -= 6.28318; if (d < -3.14159) d += 6.28318; yaw += d * dt * .85; }
      yaw += e.dreh; kipp = THREE.MathUtils.clamp(kipp + e.kipp, -.42, 1.25); weit = THREE.MathUtils.clamp(weit + e.zoom, 2.4, 16); e.dreh = e.kipp = e.zoom = 0;
      // Funkenspur beim Schweben, Ringe auf dem Wasser
      if ((spurZ += dt) > .035) { spurZ = 0; for (const f of truppe.f) if (f.heb > .4 && (f === h || Math.random() < .4)) zauber.funke(f.p.x + (Math.random() - .5) * .6, f.p.y + .08 + Math.random() * .25, f.p.z + (Math.random() - .5) * .6, -f.v.x * .06, .15 + Math.random() * .5, -f.v.z * .06, .7 + Math.random() * .9, .07 + Math.random() * .13, Math.random() < .6 ? f.f1 : f.f2, { br: .8, funkel: 1 }); }
      if (h.grund === 'wasser' && !h.luft && t - letzteRinge > (h.tempo > 1 ? .38 : 1.5)) { letzteRinge = t; zauber.ring(h.p.x, h.p.y, h.p.z, h.f1, h.art, .8 + Math.min(h.tempo, 8) * .1); }
      let on = ''; for (const o of G.K.orte) if (Math.hypot(o.x - h.p.x, o.z - h.p.z) < o.r) on = o.name; if (on && on !== ortN) { const o = G.K.orte.find(q => q.name === on); A.ort(o.name, o.text); const s = steine.find(q => q.ort === o); if (!s.wach && wachN < 2) A.hinweis(pc ? 'Hier schläft ein Leuchtstein. Geh hin und zaubere: Klick oder E.' : 'Hier schläft ein Leuchtstein. Geh hin und tippe auf Zaubern.'); } if (on) ortN = on;
      if (Math.hypot(G.K.portal[0] - h.p.x, G.K.portal[2] - h.p.z) < 9 && t - torTipp > 14) { torTipp = t; A.ort('Das Weltentor', wachN === steine.length ? 'Es ist offen. Die nächste Stadt wird noch gebaut.' : `Noch zu. Wecke erst alle Steine (${wachN} von ${steine.length}).`); }
      if ((glocke -= dt) < 0) { glocke = 95; if (Math.hypot(h.p.x + 4, h.p.z + 9) < 160) Ton.glocke(); }
      if (Math.floor(t * 2) !== Math.floor((t - dt) * 2)) { let m = 99; for (const f of G.K.fluss) m = Math.min(m, Math.hypot(f[0] - h.p.x, f[1] - h.p.z)); const we = Math.hypot(G.K.wehr[0] - h.p.x, G.K.wehr[1] - h.p.z); Ton.wasser(Math.max(0, 1 - Math.max(m - 14, 0) / 28) * .35 + Math.max(0, 1 - we / 60) * .8); } if (Math.floor(t / 5) !== Math.floor((t - dt) / 5)) merke();
    } else truppe.f.forEach(f => f.bewege(dt, 0, 0));
    const H = truppe.held; S.spieler.value.copy(H.p); leute.bewege(dt, laeuft); zauber.bewege(dt); for (const s of steine) s.bewege(t, dt); S.wach.value += (wachN / steine.length - S.wach.value) * dt * .5; tor.value += ((wachN === steine.length ? 1 : 0) - tor.value) * dt; stern(t); welt.bewege(t, dt); H.stab(lampe.position); lampe.color.copy(H.f1);
    kamera(dt);
  }
  function platz(a, q) {         // sucht die Seite, auf der die Kamera freie Sicht hat
    const H = truppe.held.p, g = leute.text.b.p, mx = H.x + (g.x - H.x) * .66, mz = H.z + (g.z - H.z) * .66, y = Math.max(H.y, g.y) + 1.3; let best = q, bw = -1;
    for (const k of [q, -q, q * .45, -q * .45, q * 1.7, -q * 1.7]) { let w = .5; while (w < 4.5 && !G.fest(mx - Math.sin(a + k) * w, y + w * .1, mz - Math.cos(a + k) * w, .3)) w += .3; if (w > bw + .6) { bw = w; best = k; } } return best;
  }
  function kamera(dt) {
    const H = truppe.held; if (!laeuft && !foto) { const a = t * .035 + 2.2; kam.position.set(-14 + Math.cos(a) * 44, 15 + Math.sin(t * .05) * 3, 44 + Math.sin(a) * 34); kam.lookAt(-4, 9, 28); blick.copy(H.p).y += 1.5; return; }
    zv.copy(H.p); zv.y += 1.45 + H.heb * .25; const T = leute.text, g = T?.b; if (g) { // im Gespraech schaut die Kamera schraeg ueber die Schulter
      if ((T.kam = (T.kam || 0) + dt) < 1.1) { const a = Math.atan2(g.p.x - H.p.x, g.p.z - H.p.z), q = T.seite ??= platz(a, Math.sin(yaw - a) < 0 ? -.85 : .85); let d = (a + q - yaw) % 6.28318; if (d > 3.14159) d -= 6.28318; if (d < -3.14159) d += 6.28318; yaw += d * (1 - Math.exp(-dt * 6)); kipp += (.10 - kipp) * (1 - Math.exp(-dt * 6)); }
      zv.lerp(zp.copy(g.p).setY(g.p.y + g.kopfHoch * .75), .66); } blick.x += (zv.x - blick.x) * (1 - Math.exp(-dt * 14)); blick.z += (zv.z - blick.z) * (1 - Math.exp(-dt * 14)); blick.y += (zv.y - blick.y) * (1 - Math.exp(-dt * 7)); if (blick.distanceTo(zv) > 12) blick.copy(zv);
    const k = Math.cos(kipp); zp.set(-Math.sin(yaw) * k, Math.sin(kipp), -Math.cos(yaw) * k); const wu = g ? Math.min(weit, 2.7 + g.dick * 2.3) : weit; let frei = wu; for (let d = .7; d < wu; d += .3) if (G.fest(blick.x + zp.x * d, blick.y + zp.y * d, blick.z + zp.z * d, .28)) { frei = Math.max(d - .35, .7); break; } w2 += (frei - w2) * (frei < w2 ? 1 : 1 - Math.exp(-dt * 3)); kam.position.copy(blick).addScaledVector(zp, w2); const b = G.stand(kam.position.x, kam.position.z, kam.position.y).h + .25; if (kam.position.y < b) kam.position.y = b; tief += ((g ? (innerWidth < innerHeight ? .75 : innerHeight < 480 ? .8 : .55) : 0) - tief) * (1 - Math.exp(-dt * 5)); const n = Math.min(w2 / 6, 1) * .35 - tief; kam.lookAt(blick.x, blick.y + n, blick.z); leute.schilder(kam); for (const f of truppe.f) f.o.visible = Math.hypot(f.p.x - kam.position.x, f.p.y + 1.2 - kam.position.y, f.p.z - kam.position.z) > (g && f !== H ? 2.3 : 1.35);
  }
  let nr = 0;
  function male() {
    kam.updateMatrixWorld(); const H = truppe.held.p, m = laeuft || foto ? H : zv.set(-10, 2, 40); himmel.position.copy(kam.position); boden(kam.position); gras.mitte.copy(laeuft || foto ? H : kam.position); if (!laeuft && !foto) gras.mitte.set(-10, 0, 40);
    const px = sw * 2 / sonne.shadow.mapSize.x; so.copy(m); so.x = Math.round(so.x / px / 8) * px * 8; so.z = Math.round(so.z / px / 8) * px * 8; so.y = Math.round(so.y); sonne.target.position.copy(so); sonne.position.copy(so).addScaledVector(S.SONNE, 190);
    r.shadowMap.autoUpdate = pc || nr++ % 2 === 0; welt.zeige(kam, m, sw + 8); r.info.reset(); comp ? comp.render() : r.render(sz, kam);
  }
  // Tempo halten: wird es zaeh, sinkt erst die Aufloesung, dann das Gras
  let uhr = performance.now(), mittel = 16, takt = 0, stufe = 0;
  const lauf = () => { requestAnimationFrame(lauf); if (document.hidden) { uhr = performance.now(); return; } const n = performance.now(), ms = n - uhr; uhr = n; const dt = Math.min(ms / 1000, .05); if (!A.karteOffen()) tick(dt); male(); if (laeuft && nr % 3 === 0 || pc && ++nr % 3 === 0) A.zeichne(); mittel += (Math.min(ms, 120) - mittel) * .04; if (++takt > 110) { takt = 0; if (mittel > 25 && stufe < 6) { stufe++; if (stufe % 2) pr = Math.max(pr * .8, .7); else { gras.anteil(1 - stufe * .13); if (stufe === 4) { sonne.shadow.mapSize.setScalar(1024); sonne.shadow.map?.dispose(); sonne.shadow.map = null; } } groesse(); mittel = 18; } } };
  const kommen = leute.lade(umg); window.magie = { leute, kommen, tick, male, truppe, steine, zaubere, wecke, G, S, r, kam, ein: A.ein, setKam: (y, k, w) => { yaw = y; kipp = k; weit = w2 = w; }, start: () => { laeuft = true; }, wachAlle: n => { steine.slice(0, n).forEach(s => { s.wach = true; s.ziel = 1; s.an.value = 1; }); wachN = n; S.wach.value = n / steine.length; tor.value = n === steine.length ? 1 : 0; } };
  $('#start').classList.add('bereit'); $('#start button').disabled = false;
  const beginne = () => { laeuft = true; Ton.starte(); document.body.classList.add('spielt'); $('#start').classList.add('weg'); setTimeout(() => { $('#start').hidden = true; }, 900); A.ort('Rheine', 'Die Stadt an der Ems'); setTimeout(() => A.hinweis('Wecke die 10 Leuchtsteine. Der erste steht am Marktplatz.', 7000), 4600); };
  $('#start button').onclick = beginne; $('#neu').onclick = () => { steine.forEach(s => { s.wach = false; s.ziel = 0; }); wachN = 0; $('#zahl').textContent = `0 von ${steine.length}`; truppe.setze(...START); beginne(); };
  let stumm = false; $('#ton').onclick = () => { stumm = !stumm; Ton.stumm(stumm); $('#ton').setAttribute('aria-pressed', stumm); $('#ton').textContent = stumm ? 'Ton aus' : 'Ton an'; };
  if (foto) { // Standbild fuer Tests: ?foto=x,z,blick,kipp,weite
    const [x, z, y = 0, k = .2, w = 7] = foto.split(',').map(Number); $('#start').hidden = true; document.body.classList.add('spielt', 'standbild'); laeuft = true; truppe.setze(x, z, y); yaw = y; kipp = k; weit = w2 = w; blick.copy(truppe.held.p).y += 1.5; if (frage.has('wach')) window.magie.wachAlle(+frage.get('wach')); if (frage.has('held')) A.ein.wechsel = +frage.get('held'); const n = +(frage.get('n') || 12); t = +(frage.get('t') || 20); await kommen; for (let i = 0; i < n; i++) tick(.05); if (frage.has('rede')) { leute.druecke(); for (let i = 0; i < +(frage.get('rede') || 60); i++) tick(.04); } if (frage.has('zauber')) { zaubere(); await new Promise(q => setTimeout(q, 30)); for (let i = 0; i < +frage.get('zauber'); i++) tick(.04); } if (frage.has('lauf')) { A.ein.z = -1; A.ein.schnell = frage.get('lauf') > 1; for (let i = 0; i < 50; i++) tick(.04); } if (frage.has('karte')) A.karteAuf(); male(); male(); A.zeichne(); console.info(`Zeichnen: ${r.info.render.calls} Aufrufe, ${(r.info.render.triangles / 1e6).toFixed(2)} Mio Dreiecke`); document.title = 'fertig';
  } else if (frage.has('titel')) { t = 9; for (let i = 0; i < 6; i++) tick(.05); male(); male(); document.body.classList.add('standbild'); document.title = 'fertig'; } else if (!frage.has('test')) lauf(); else document.title = 'fertig';
}
los().catch(e => { console.error(e); $('#start').classList.add('fehler'); $('#start p').textContent = 'Das Laden hat nicht geklappt. Lade die Seite neu.'; });
