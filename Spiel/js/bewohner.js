// Die Bewohner: laden, herumlaufen, arbeiten, gruessen und reden.
import * as THREE from 'three';
import * as S from './stoffe.js';
import * as G from './gelaende.js';
import * as Ton from './ton.js';
import { glbLader } from './welt.js';
import { leute as aufKarte } from './anzeige.js';
import { BEWOHNER } from './bewohner_liste.js';
const $ = s => document.querySelector(s), PI2 = Math.PI * 2, winkel = d => { d %= PI2; return d > Math.PI ? d - PI2 : d < -Math.PI ? d + PI2 : d; }, sanft = (dt, k) => 1 - Math.exp(-dt * k);
const V = new THREE.Vector3(), Q = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), OBEN = new THREE.Vector3(0, 1, 0);

export class Bewohner {
  constructor(d, i) {
    Object.assign(this, { gross: 1, flug: 0, mal: 1 }, d); this.i = i; this.f = new THREE.Color(d.farbe); this.o = new THREE.Group(); this.p = this.o.position; this.p.set(d.x, G.stand(d.x, d.z, G.hoehe(d.x, d.z) + .3).h, d.z);
    this.t = i * 1.7; this.wart = 2 + i % 4; this.geh = 0; this.red = 0; this.kopfDreh = 0; this.gegruesst = -99; this.thema = 0; this.da = false; this.d = 1e9; this.funk = 0;
    const e = this.schild = document.createElement('div'); e.innerHTML = '<b></b><span></span>'; e.children[0].textContent = d.name; e.children[1].textContent = d.wer; $('#namen').append(e);
  }
  async lade(l, szene, umg) {
    const g = await l.loadAsync(`bewohner/${this.name}.glb`), s = g.scene; s.scale.setScalar(this.gross); this.koerper = s; this.netze = []; this.fl = [];
    s.updateMatrixWorld(true); this.hoch = new THREE.Box3().setFromObject(s).max.y;
    s.traverse(o => {
      if (o.isMesh) { this.netze.push(o); o.receiveShadow = true; o.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1.1, 0), 2.6); o.material.envMap = umg; o.material.envMapIntensity = .95; S.mitHimmel(o.material); }
      if (o.isBone) { if (o.name === 'head') this.kopf = o; if (/^fluegel/.test(o.name)) this.fl.push({ o, q: o.quaternion.clone(), s: /L$/.test(o.name) ? 1 : -1 }); }
    });
    this.kopfHoch = this.kopf ? this.kopf.getWorldPosition(V).y + .3 * this.gross : this.hoch;
    this.mix = new THREE.AnimationMixer(s); this.clip = {}; for (const a of g.animations) this.clip[a.name.replace(/.*[|]/, '')] = this.mix.clipAction(a);
    for (const n of ['Idle', 'Walk', 'Reden']) this.clip[n].play().setEffectiveWeight(n === 'Idle' ? 1 : 0); this.clip.Idle.time = this.i * .8;
    this.o.add(s); this.o.rotation.y = this.ry; this.o.visible = false; szene.add(this.o); this.da = true;
  }
  spiele(n, mal = 1) { const a = this.clip[n]; if (!a || this.einmal) return; a.reset().setLoop(THREE.LoopRepeat, mal).setEffectiveWeight(0).play(); a.clampWhenFinished = true; this.einmal = { a, n, t: 0, l: a.getClip().duration * mal, w: 0 }; }
  halt() { if (this.einmal) this.einmal.l = Math.min(this.einmal.l, this.einmal.t + .3); this.ziel = null; }
  frei(x, z, y) { const s = G.stand(x, z, y); return s.art === 'boden' && Math.abs(s.h - y) < .45 && !G.fest(x, s.h + .75, z, this.dick + .12) ? s.h : null; }
  neuesZiel(alle) {
    for (let k = 0; k < 8; k++) {
      const a = Math.random() * PI2, q = this.r * Math.sqrt(Math.random()), x = this.x + Math.cos(a) * q, z = this.z + Math.sin(a) * q, dx = x - this.p.x, dz = z - this.p.z, l = Math.hypot(dx, dz); if (l < 1.2) continue;
      if (alle.some(b => b !== this && Math.hypot(b.p.x - x, b.p.z - z) < 1.6)) continue;
      let y = G.stand(this.p.x, this.p.z, this.p.y + .3).h, ok = true; if (!this.flug) for (let w = .35; w <= l + .1 && ok; w += .35) { const h = this.frei(this.p.x + dx * w / l, this.p.z + dz * w / l, y); if (h === null) ok = false; else y = h; }
      if (ok) { this.ziel = { x, z }; return; }
    }
  }
  bewege(dt, held, alle, redet) {
    this.t += dt; const hx = held.p.x - this.p.x, hz = held.p.z - this.p.z, nah = this.d < 4.2 + this.dick && Math.abs(held.p.y - this.p.y) < 3; let tempo = 0, soll = null;
    if (redet || nah && held.tempo < 7) { if (!redet && !this.beachtet) { this.beachtet = true; if (this.t - this.gegruesst > 40) { this.gegruesst = this.t; this.halt(); this.gruss = true; } } if (this.gruss && !this.einmal) { this.gruss = false; this.spiele('Gruss'); } if (redet || this.gegruesst > this.t - 9) { soll = Math.atan2(hx, hz); this.ziel = null; } this.wart = Math.max(this.wart, 1.5); if (redet) this.einmal && this.einmal.n !== 'Gruss' && this.halt(); }
    else if (this.d > 8) { this.beachtet = false; this.gruss = false; }
    if (this.ziel) {
      const dx = this.ziel.x - this.p.x, dz = this.ziel.z - this.p.z, l = Math.hypot(dx, dz); soll = Math.atan2(dx, dz); const schief = Math.abs(winkel(soll - this.ry)); tempo = schief > 1 ? 0 : this.gang * Math.min(1, l * 2 + .25); if (l < .15) { this.ziel = null; this.wart = 2 + Math.random() * 5; } else { this.p.x += Math.sin(this.ry) * tempo * dt; this.p.z += Math.cos(this.ry) * tempo * dt; if ((this.weg = (this.weg || 0) + dt) > 14 || this.d < .9 + this.dick) { this.ziel = null; this.weg = 0; } }
    } else {
      this.weg = 0; if (!this.einmal && !redet && (this.wart -= dt) < 0) { if (Math.random() < this.fleiss) { this.spiele('Arbeit', this.mal); this.wart = 1 + Math.random() * 3 * (1 - this.fleiss); } else { if (this.r) this.neuesZiel(alle); this.wart = 2 + Math.random() * 4; } }
      if (soll === null && !this.r && !nah) soll = this.blick; // wieder an die Arbeit
    }
    let dr = 0; if (soll !== null) { dr = winkel(soll - this.ry); const m = 2.6 * dt; dr = Math.max(-m, Math.min(m, dr * sanft(dt, 6))); this.ry = winkel(this.ry + dr); } this.o.rotation.y = this.ry;
    const s = G.stand(this.p.x, this.p.z, this.p.y + (this.flug ? 0 : .3)), y = s.h + this.flug + (this.flug ? Math.sin(this.t * 1.7) * .16 + Math.sin(this.t * .63) * .1 : 0); this.p.y += (y - this.p.y) * sanft(dt, this.flug ? 4 : 14);
    // Bewegungen mischen
    const dreht = Math.min(Math.abs(dr) / dt / 2.2, 1) * .55, z = Math.max(tempo / this.gang, this.flug ? 0 : dreht); this.geh += (Math.min(z, 1) - this.geh) * sanft(dt, 8); this.red += ((redet && redet.tippt ? 1 : 0) - this.red) * sanft(dt, 5);
    let e = 0; if (this.einmal) { const m = this.einmal; m.t += dt; e = Math.min(m.t / .28, (m.l - m.t) / .28, 1); if (m.t >= m.l) { m.a.stop(); this.einmal = null; e = 0; } else m.a.setEffectiveWeight(e = Math.max(e, 0)); if (this.klang && m.n === 'Arbeit' && this.d < 34) { const u = m.t % 1.2; if (u > .76 && !m.k) { m.k = true; Ton.hammer(1 - this.d / 34); } if (u < .3) m.k = false; } }
    const { Idle, Walk, Reden } = this.clip, rest = 1 - e; Walk.setEffectiveWeight(this.geh * rest); Walk.setEffectiveTimeScale(Math.max(tempo / this.gang, .75)); Reden.setEffectiveWeight(this.red * (1 - this.geh) * rest); Idle.setEffectiveWeight(Math.max((1 - this.geh) * (1 - this.red) * rest, .0001)); this.mix.update(dt);
    // Kopf schaut zum Spieler
    const kd = nah || redet ? Math.max(-.85, Math.min(.85, winkel(Math.atan2(hx, hz) - this.ry))) * (this.einmal?.n === 'Arbeit' ? .4 : .8) : 0; this.kopfDreh += (kd - this.kopfDreh) * sanft(dt, 4);
    if (this.kopf && Math.abs(this.kopfDreh) > .01) { this.o.updateMatrixWorld(); this.kopf.parent.getWorldQuaternion(Q); Q2.setFromAxisAngle(OBEN, this.kopfDreh); this.kopf.quaternion.premultiply(Q).premultiply(Q2).premultiply(Q.invert()); }
    for (const w of this.fl) w.o.quaternion.copy(w.q).premultiply(Q2.setFromAxisAngle(OBEN, w.s * (.12 + Math.sin(this.t * 34) * .55)));
  }
}

export class Leute {
  constructor(szene, zauber, steine, truppe, pc) { Object.assign(this, { szene, zauber, steine, truppe, pc }); this.alle = BEWOHNER.map((d, i) => new Bewohner(d, i)); for (const b of this.alle) b.blick = b.ry; this.nah = null; this.text = null; this.sicht = 0; $('#rede').addEventListener('pointerdown', e => { e.preventDefault(); this.weiter(); }); }
  async lade(umg) {      // nach und nach, die naechsten zuerst. Das Spiel laeuft dabei schon.
    const l = glbLader(), h = this.truppe.held.p, r = [...this.alle].sort((a, b) => Math.hypot(a.x - h.x, a.z - h.z) - Math.hypot(b.x - h.x, b.z - h.z)); let i = 0;
    const einer = async () => { while (i < r.length) { const b = r[i++]; try { await b.lade(l, this.szene, umg); aufKarte.push(b); } catch (e) { console.warn(b.name + ' konnte nicht geladen werden', e); } } }; await Promise.all([einer(), einer()]);
  }
  bewege(dt, laeuft) {
    const H = this.truppe.held, weit = this.pc ? 95 : 60, wen = laeuft ? H.p : V.set(-14, 2, 50).clone(); let nah = null, nd = 1e9;
    for (const b of this.alle) {
      if (!b.da) continue; b.d = Math.hypot(wen.x - b.p.x, wen.z - b.p.z); b.o.visible = b.d < weit; if (!b.o.visible) continue; const s = b.d < (this.pc ? 45 : 22); for (const n of b.netze) n.castShadow = s;
      b.rest = (b.rest || 0) + dt; if (b.d > 40 && b.rest < .066) continue; const z = Math.min(b.rest, .1); b.rest = 0; b.bewege(z, laeuft ? H : FERN, this.alle, this.text?.b === b ? this.text : null);
      if (b.flug && (b.funk += z) > .06 && b.d < 40) { b.funk = 0; this.zauber.funke(b.p.x + (Math.random() - .5) * .3, b.p.y + .15 + Math.random() * .4, b.p.z + (Math.random() - .5) * .3, 0, -.12 - Math.random() * .25, 0, .8 + Math.random() * .8, .05 + Math.random() * .08, b.f, { br: .5, funkel: 1 }); }
      if (!laeuft) continue; if (!b.flug) for (const f of this.truppe.f) { const x = f.p.x - b.p.x, z_ = f.p.z - b.p.z, q = Math.hypot(x, z_), m = b.dick + .34; if (q < m && q > .001 && Math.abs(f.p.y - b.p.y) < b.hoch - .2) { f.p.x = b.p.x + x / q * m; f.p.z = b.p.z + z_ / q * m; G.schiebe(f.p, .3); } }
      const reich = b.d - b.dick; if (reich < 2.3 && Math.abs(H.p.y - b.p.y + b.flug) < 2.2 && reich < nd) { nd = reich; nah = b; }
    }
    this.nah = laeuft && H.tempo < 7 ? nah : null; if (this.text) { const T = this.text; if (T.b.d > 5.5 + T.b.dick || H.tempo > 7) this.zu(); else if (T.tippt) { const n = Math.min(T.s.length, T.n + dt * 42), a = Math.floor(T.n), b = Math.floor(n); T.n = n; if (b !== a) { $('#rede .da').textContent = T.s.slice(0, b); $('#rede .fehlt').textContent = T.s.slice(b); if (Math.floor(b / 3) !== Math.floor(a / 3) && /[a-zäöüß]/i.test(T.s[b - 1] || '')) Ton.stimme(T.b.stimme); } if (n >= T.s.length) { T.tippt = false; $('#rede button').textContent = T.k < T.z.length - 1 ? 'Weiter' : 'Tschüss'; } } }
    document.body.classList.toggle('kannreden', !!this.nah && !this.text);
  }
  schilder(kam) {       // Namen ueber den Koepfen
    const b2 = innerWidth / 2, h2 = innerHeight / 2; this.sicht++;
    for (const b of this.alle) {
      let an = b.da && b.o.visible && b.d < 15 && this.text?.b !== b; if (an) { V.copy(b.p); V.y += b.kopfHoch + (b.name === 'Krix' ? .35 : .16); const w = V.distanceTo(kam.position); if ((this.sicht + b.i) % 8 === 0) { b.zu = false; for (let k = 1; k < 9 && !b.zu; k++) { const t = k / 9; b.zu = G.fest(kam.position.x + (V.x - kam.position.x) * t, kam.position.y + (V.y - kam.position.y) * t, kam.position.z + (V.z - kam.position.z) * t, .05); } } V.project(kam); an = !b.zu && V.z < 1 && Math.abs(V.x) < 1.05 && Math.abs(V.y) < 1.05 && w > 1.2; if (an) b.schild.style.transform = `translate(-50%,-100%) translate(${(b2 + V.x * b2).toFixed(1)}px,${(h2 - V.y * h2).toFixed(1)}px)`; }
      if (b.an !== an) { b.an = an; b.schild.classList.toggle('da', an); } const n = this.nah === b && !this.text; if (b.nn !== n) { b.nn = n; b.schild.classList.toggle('nah', n); }
    }
  }
  druecke() { if (this.text) { this.weiter(); return true; } if (!this.nah) return false; this.auf(this.nah); return true; }     // Taste E oder Knopf "Reden"
  auf(b) {
    const s = this.steine.find(q => q.ort.name === b.stein); let z; if (s?.wach && b.wach && !b.gelobt) { b.gelobt = true; z = b.wach; } else { z = b.themen[b.thema % b.themen.length]; if (s?.wach && b.thema === 0 && b.themen[1]) z = b.themen[b.thema = 1]; b.thema++; }
    b.halt(); const H = this.truppe.held; H.ry = Math.atan2(b.p.x - H.p.x, b.p.z - H.p.z); b.gegruesst = b.t; this.text = { b, z, k: -1 }; const r = $('#rede'); r.style.setProperty('--f', b.farbe); r.querySelector('img').src = `bewohner/bild/${b.name}.webp`; r.querySelector('h3').textContent = b.name; r.querySelector('small').textContent = b.wer; r.hidden = false; document.body.classList.add('redet'); this.weiter();
  }
  weiter() {
    const T = this.text; if (!T) return; if (T.tippt) { T.n = T.s.length - .001; return; } if (++T.k >= T.z.length) { this.zu(); return; }
    T.s = T.z[T.k]; T.n = 0; T.tippt = true; $('#rede .da').textContent = ''; $('#rede .fehlt').textContent = T.s; $('#rede button').textContent = 'Weiter';
  }
  zu() { this.text = null; $('#rede').hidden = true; document.body.classList.remove('redet'); }
}
const FERN = { p: new THREE.Vector3(1e6, 0, 1e6), tempo: 0 };
