// Der Kampf in der Welt: Platz suchen, Kamera, Auftritte, Attacken, Fangen, Verwandeln.
import * as THREE from 'three';
import * as S from '../stoffe.js';
import * as G from '../gelaende.js';
import { Tier } from './modelle.js';
import { ARTEN, ATTACKEN, ELEMENTE, DINGE } from './daten.js';
import * as R from './regeln.js';
import * as M from './menue.js';
import * as Klang from './klang.js';
import { frei, naherBaum, platt } from './wild.js';
const { warte, sag } = M, V = new THREE.Vector3(), V2 = new THREE.Vector3(), zuf = a => (Math.random() - .5) * 2 * a, der = w => ({ Kaminkatz: 'Die ' }[w.art] || '') + w.art;
const ART = { feuer: 'feuer', wasser: 'eis', eis: 'eis', wald: 'moos', stein: 'stern', stern: 'stern', spuk: 'moos', normal: 'stern' }, HELL = { feuer: '#ffd23f', wasser: '#9fe0ff', eis: '#e8fbff', wald: '#c8f27a', stein: '#d9b48a', stern: '#fff3b0', spuk: '#d2b4ff', normal: '#ffffff' };
const figurFuer = t => ({ art: ART[t], f1: new THREE.Color(ELEMENTE[t].f), f2: new THREE.Color(HELL[t]) });

export function platzFuer(x0, z0, vor) {   // freie Flaeche fuer den Kampf; vor = Wunschrichtung
  let best = null; for (let ring = 0; ring < 6; ring++) { for (let a = 0; a < (ring ? 9 : 1); a++) { const cx = x0 + Math.cos(a * .698 + ring) * ring * 3.2, cz = z0 + Math.sin(a * .698 + ring) * ring * 3.2; const y = frei(cx, cz, .8); if (y === null || Math.abs(y - G.hoehe(cx, cz)) > .5) continue;
    for (let k = 0; k < 8; k++) { const r = vor + k * Math.PI / 4, dx = Math.sin(r), dz = Math.cos(r); let s = 100 - ring * 5 - Math.min(k, 8 - k) * 2.2;
      for (const [l, q, gew] of [[-2.5, 0, 26], [2.5, 0, 26], [-5, 0, 16], [5, 0, 16], [-7, 2.6, 12], [-4.6, 2.2, 10], [0, 1.6, 8], [0, 0, 14], [-7.6, 0, 6]]) { const X = cx + dx * l - dz * q, Z = cz + dz * l + dx * q, h = frei(X, Z, .7); if (h === null || Math.abs(G.stand(X, Z, G.hoehe(X, Z) + 1).h - h) > .2) s -= gew * 2; else s -= Math.min(Math.abs(h - y), 2) * gew * .35 + (Math.abs(h - y) > .4 ? gew * .8 : 0); if (naherBaum(X, Z) < 1.5) s -= gew * .6; }
      const kx = cx - dx * 5.1 - dz * 2.05, kz = cz - dz * 5.1 + dx * 2.05, ky = Math.max(y + 1.8, G.hoehe(kx, kz) + .4); for (const l of [-2.5, 2.5]) for (let w = 0; w < .95; w += .1) if (G.fest(kx + (cx + dx * l - kx) * w, ky + (y + .6 - ky) * w, kz + (cz + dz * l - kz) * w, .15)) { s -= 22; break; }
      if (!best || s > best.s) best = { s, x: cx, z: cz, r }; } } if (best && best.s > 86) break; } return best || { x: x0, z: z0, r: vor, s: 0 };
}
export class Schau {
  constructor(c) { Object.assign(this, c); this.an = false; this.pos = new THREE.Vector3(); this.ziel = new THREE.Vector3(); this.kp = new THREE.Vector3(); this.kz = new THREE.Vector3(); this.wackel = 0; this.s = [null, null]; this.t = 0; }
  // Orte: l = laengs (minus = deine Seite), q = quer, h = Hoehe
  ort(l, q, h = 0, z = new THREE.Vector3()) { const P = this.P, dx = Math.sin(P.r), dz = Math.cos(P.r), x = P.x + dx * l - dz * q, y = P.z + dz * l + dx * q; return z.set(x, G.stand(x, y, G.hoehe(x, y) + 1).h + h, y); }
  schuss(n, hart) {
    const hoch = innerWidth < innerHeight, flach = innerHeight < 480, g = s => { const q = this.s[s]; return Math.max(q ? q.tier.hoch * q.m + q.tier.flug * .5 : 1, .9); }, H = g(1), A = g(0), z = Math.max(H - 1.4, 0), b = Math.max(A - 1.35, 0); if (n === 'weit') { this.ort((hoch ? -6.3 : -5.1) - z * .7 - b * .8, (hoch ? 1.45 : 2.05) + b * (hoch ? .4 : 1.1), (hoch ? 2.5 : 1.75) + z * .2 + b * .7, this.kp); this.ort(1.2, hoch ? .1 : flach ? .5 : .35, (hoch ? .5 : .55) + z * .25, this.kz); }
    else if (n === 'gegner') { this.ort(-1.1 - H * .7, hoch ? .6 : 1.5, .9 + H * .45, this.kp); this.ort(2.5, 0, H * .5 + (this.s[1]?.tier.flug || 0) * .5 - (hoch ? .3 : .2), this.kz); } else if (n === 'eigen') { this.ort(.9 + A * .8, 1.7, .75 + A * .5, this.kp); this.ort(-2.5, 0, A * .5 - (hoch ? .3 : .12), this.kz); }
    else if (n === 'trainer') { this.ort(hoch ? .6 : 1.4, hoch ? .2 : 1.2, 1.6, this.kp); this.ort(5, hoch ? 1.6 : 1.9, hoch ? 1.0 : 1.15, this.kz); } else if (n === 'glas') { this.ort(.2, 1.3, .8, this.kp); this.ort(2.5, 0, .1, this.kz); }
    const u = G.stand(this.kp.x, this.kp.z, this.kp.y).h + .35; if (this.kp.y < u) this.kp.y = u; if (hart) { this.pos.copy(this.kp); this.ziel.copy(this.kz); }
  }
  tick(dt) {
    if (!this.an) return; this.t += dt; const k = 1 - Math.exp(-dt * 4.2); this.pos.lerp(this.kp, k); this.ziel.lerp(this.kz, k); this.wackel *= Math.exp(-dt * 7);
    this.kam.position.copy(this.pos); this.kam.position.x += Math.sin(this.t * .5) * .10 + zuf(this.wackel); this.kam.position.y += Math.sin(this.t * .37) * .05 + zuf(this.wackel); this.kam.lookAt(this.ziel); const u = (innerWidth <= 620 ? 235 : innerHeight <= 480 ? 125 : 190) * .45; this.kam.setViewOffset(innerWidth, innerHeight, 0, u, innerWidth, innerHeight);
    for (const s of this.s) if (s) { const t = s.tier; if (s.wachs !== undefined) { s.g += (s.wachs - s.g) * (1 - Math.exp(-dt * 9)); t.o.scale.setScalar(Math.max(s.g * s.m, .001)); t.o.visible = s.g > .02; } t.bewege(dt, 0); }
    if (this.glas) { const g = this.glas; g.t += dt; g.tick?.(dt); }
  }
  tier(seite, w, wachs = true) { const alt = this.s[seite]; if (alt) alt.tier.weg(); const t = new Tier(w.art); this.ort(seite ? 2.5 : -2.5, 0, 0, t.p); t.ry = this.P.r + (seite ? Math.PI : 0); t.o.rotation.y = t.ry; t.schild = null; this.sz.add(t.o); const m = Math.min(Math.max(1.3 / t.hoch, 1), 1.55); this.s[seite] = { tier: t, w, m, kp: w.kp, g: wachs ? 0 : 1, wachs: 1 }; t.o.scale.setScalar(m); if (wachs) t.o.scale.setScalar(.001); return t; }
  mitte(s, z = new THREE.Vector3()) { const t = this.s[s].tier; return z.copy(t.p).setY(t.p.y + (t.flug + t.hoch * .5) * this.s[s].m); }
  auf(s, z) { this.mitte(s, z || V).project(this.kam); return [(V.x * .5 + .5) * innerWidth, (.5 - V.y * .5) * innerHeight]; }
  zeig(s) { const q = this.s[s]; M.plakette(s, q.w, q.kp); }
  puff(p, f, n = 26, w = 1) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, e = Math.random(); this.zauber.funke(p.x, p.y, p.z, Math.cos(a) * (1 + e * 2.5) * w, zuf(2.2) + 1, Math.sin(a) * (1 + e * 2.5) * w, .4 + Math.random() * .5, .16 + Math.random() * .26, i % 3 ? f.f2 : f.f1, { br: 2.4 }); } }
  async raus(s, w, name) {        // ein Wesen kommt aus dem Glas
    const f = figurFuer(ARTEN[w.art].t), t = this.tier(s, w); this.zauber.ring(t.p.x, t.p.y, t.p.z, f.f1, f.art, 1.7); this.puff(this.mitte(s), f, 34); Klang.wurf(); t.mache('ruf'); await warte(.35); Klang.ruf(w.art, w.s > 25 ? .8 : 1); this.zeig(s);
  }
  // ---- eine Attacke zeigen
  async attacke(s, name) {
    const A = ATTACKEN[name], t = this.s[s].tier, f = figurFuer(A.t), g = 1 - s; const p = sag(`${der(this.s[s].w)} setzt ${name} ein!`, .95); this.schuss(s ? 'weit' : 'weit'); await warte(.4);
    if (!A.p) { t.mache('zauber'); this.zauber.ring(t.p.x, t.p.y, t.p.z, f.f1, f.art, 1.8); for (let i = 0; i < 40; i++) { const a = i * .7; this.zauber.funke(t.p.x + Math.cos(a) * .7, t.p.y + i * .03, t.p.z + Math.sin(a) * .7, 0, .9, 0, .9, .2, i % 2 ? f.f1 : f.f2, { dreh: 2 }); } Klang.wahl(); await p; return; }
    if (A.t === 'normal') { t.mache('angriff'); const v = t.p.clone(), z = this.s[g].tier.p, l = v.distanceTo(z) - t.lang - this.s[g].tier.dick * this.s[g].m - .2; await this.gleite(t, v.clone().lerp(z, Math.max(l, .5) / v.distanceTo(z)), .22, .3); this.puff(this.mitte(g), f, 20, .8); this.gleite(t, v, .3, .15); return; }
    t.mache('zauber', .9); await warte(.28); const von = this.mitte(s, new THREE.Vector3()).addScaledVector(V2.set(Math.sin(t.ry), .2, Math.cos(t.ry)), t.lang), nach = this.mitte(g, new THREE.Vector3()); const stark = A.p > 80 ? 5 : A.p > 60 ? 3 : 1;
    if (A.t === 'stein' || stark === 5 && A.t !== 'feuer') { for (let i = 0; i < 26 + stark * 8; i++) this.zauber.funke(nach.x + zuf(1.2), nach.y + 3.2 + Math.random() * 1.4, nach.z + zuf(1.2), 0, -7 - Math.random() * 3, 0, .45 + Math.random() * .12, .2 + Math.random() * .3, i % 3 ? f.f1 : f.f2, { br: 0, g: -6 }); Klang.wurf(); await warte(.42); this.zauber.knall(nach, f, .9); }
    else for (let i = 0; i < stark; i++) { const z = nach.clone().add(V2.set(zuf(.25), zuf(.2), zuf(.25))); this.zauber.wirf(von, z, f); if (i < stark - 1) await warte(.09); else { Klang.wurf(); await warte(Math.min(von.distanceTo(nach) / 26, .4)); } }
  }
  gleite(t, z, d, h) { const a = t.p.clone(); let q = 0; return new Promise(r => { const f = dt => { q += dt / d; const k = Math.min(q, 1), e = k * k * (3 - 2 * k); t.p.lerpVectors(a, z, e); t.p.y += Math.sin(k * Math.PI) * h; if (k >= 1) { this.lauf.delete(f); r(); } }; this.lauf.add(f); }); }
  lauf = new Set();
  async spiele(E, k) {
    for (const e of E) {
      const q = this.s[e.s]; switch (e.e) {
        case 'attacke': await this.attacke(e.s, e.name); break;
        case 'daneben': M.zahl('Daneben!', ...this.auf(1 - e.s), 'wort'); await sag('Das ging daneben!', .8); break;
        case 'schaden': { q.kp = e.kp; q.tier.mache('treffer'); this.wackel = .05 + (e.f > 1 || e.kr ? .08 : 0); Klang.treffer(e.f > 1 ? 1.2 : e.f < 1 ? .5 : .85); const [x, y] = this.auf(e.s); M.zahl(e.n, x, y - 20, e.f > 1 || e.kr ? 'gut' : ''); this.zeig(e.s); this.leiste?.(); await warte(.55); if (e.f > 1) await sag('Das war sehr stark!', .8); else if (e.f < 1) await sag('Das wirkt nur schwach.', .8); if (e.kr) await sag('Ein Volltreffer!', .7); break; }
        case 'heil': { if (e.w && e.w !== q.w) break; const n = e.kp - q.kp; q.kp = e.kp; Klang.heilen(); if (n > 0) M.zahl('+' + n, ...this.auf(e.s), 'heil'); this.puff(this.mitte(e.s), figurFuer('wald'), 18, .5); this.zeig(e.s); await warte(.6); break; }
        case 'wert': await sag(`${der(q.w)} ${e.t}`, .9); break; case 'nichts': await sag('Es passiert nichts.', .8); break;
        case 'brennt': M.zustand(e.s, 'brennt'); this.zeig(e.s); this.puff(this.mitte(e.s), figurFuer('feuer'), 24, .6); await sag(`${der(q.w)} brennt!`, .9); break;
        case 'brand': q.kp = e.kp; q.tier.mache('treffer', .4); this.puff(this.mitte(e.s), figurFuer('feuer'), 18, .5); Klang.treffer(.4); this.zeig(e.s); await sag(`Die Glut tut ${q.w.art} weh.`, .8); break;
        case 'einschlafen': M.zustand(e.s, 'schläft'); q.tier.laune = { auge: 'zu', mund: 'klein' }; this.zeig(e.s); await sag(`${der(q.w)} schläft ein.`, .9); break;
        case 'schlaeft': await sag(`${der(q.w)} schläft tief und fest.`, .9); break; case 'wacht': M.zustand(e.s, ''); q.tier.laune = null; this.zeig(e.s); await sag(`${der(q.w)} ist aufgewacht!`, .8); break;
        case 'ko': M.zustand(e.s, ''); q.kp = 0; q.tier.laune = null; q.tier.mache('ko'); Klang.ruf(q.w.art, .55); await warte(.35); await sag(`${der(q.w)} ist besiegt.`, 1); q.wachs = 0; this.puff(this.mitte(e.s), figurFuer('normal'), 24, .6); await warte(.35); M.plakette(e.s, q.w, 0, false); break;
        case 'xp': if (e.vorn) { this.zeig(0); await sag(`${der(e.w)} bekommt ${e.n} Punkte.`, .85); } break;
        case 'stufe': Klang.stufe(); if (e.vorn && this.s[0]?.w === e.w) { this.s[0].kp = e.w.kp; this.s[0].tier.mache('jubel'); this.zeig(0); } await sag(`${der(e.w)} ist jetzt Stufe ${e.s}!`, 1); break;
        case 'neueAttacke': { const alt = R.lerneAttacke(e.w, e.a); await sag(alt ? `${der(e.w)} vergisst ${alt} und lernt ${e.a}!` : `${der(e.w)} lernt ${e.a}!`, 1.3); break; }
        case 'naechster': { const w = k.w(1); await sag(`${this.name} schickt ${w.art} los!`, .8); this.merke(w.art); await this.raus(1, w); await warte(.4); break; }
        case 'rein': { M.zustand(0, ''); if (this.s[0]) { this.s[0].wachs = 0; await sag(`${der(this.s[0].w)}, komm zurück!`, .6); } this.held.spiele('Cast', 1.6); await this.raus(0, k.w(0)); await sag(`Los, ${k.w(0).art}!`, .7); break; }
        case 'ding': await sag(`Du benutzt ${DINGE[e.d].n} für ${e.w.art}.`, .9); break;
        case 'flucht': await sag('Du bist entwischt!', .8); break; case 'fluchtNein': await sag('Weglaufen klappt nicht!', .8); break;
        case 'glas': await this.wirfGlas(e); break;
      }
    }
  }
  baueGlas(d) { const g = new THREE.Group(), pr = [[0, 0], [.15, .0], [.17, .04], [.17, .22], [.11, .30], [.11, .34], [0, .34]].map(p => new THREE.Vector2(...p)), st = (c, o) => S.mitHimmel(new THREE.MeshStandardMaterial({ color: c, roughness: .2, ...o })); const gl = new THREE.Mesh(new THREE.LatheGeometry(pr, 20), st(d === 'mond' ? '#c9b0ff' : '#9fe4ff', { transparent: true, opacity: .62, emissive: d === 'mond' ? '#7a52cc' : '#2fa8ee', emissiveIntensity: .25 })), k = new THREE.Mesh(new THREE.CylinderGeometry(.12, .12, .07, 16), st('#b8743a')); k.position.y = .37; const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 + Math.PI / 2, r = i % 2 ? .045 : .10; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } const sm = st('#ffd23f', { emissive: '#ffb000', emissiveIntensity: .5 }); for (const v of [1, -1]) { const m = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: .03, bevelEnabled: false }), sm); m.position.set(0, .14, v > 0 ? .155 : -.185); g.add(m); } g.add(gl, k); g.traverse(o => { o.castShadow = o.isMesh; }); const r = new THREE.Group(); g.position.y = -.17; r.add(g); return r; }
  async wirfGlas(e) {
    const st = this.st; st.ding[e.d]--; this.held.spiele('Cast', 1.5); await sag(`Du wirfst ein ${DINGE[e.d].n}!`, .45); const q = this.s[1], o = this.baueGlas(e.d), a = this.held.stab(new THREE.Vector3()), m = this.mitte(1, new THREE.Vector3()), boden = this.ort(2.5, 0); this.sz.add(o); Klang.wurf(); let ph = 0; const G_ = this.glas = { t: 0 };
    await new Promise(r => { G_.tick = () => { const k = Math.min(G_.t / .55, 1); o.position.lerpVectors(a, m, k); o.position.y += Math.sin(k * Math.PI) * 1.4; o.rotation.x = G_.t * 14; if (k >= 1) { G_.tick = null; r(); } }; });
    q.wachs = 0; Klang.wahl(); this.puff(m, figurFuer('stern'), 46, 1); M.plakette(1, q.w, q.kp, false); this.schuss('glas'); G_.t = 0; o.rotation.set(0, 0, 0); await new Promise(r => { G_.tick = () => { const t = G_.t - .35; if (t < 0) return; const h = Math.abs(Math.cos(Math.min(t * 5, 7.85))) * Math.exp(-t * 2.2) * (m.y - boden.y); o.position.set(boden.x, boden.y + .17 + h, boden.z); if (t > 1.3) { G_.tick = null; r(); } }; });
    const wackel = async () => { Klang.wackel(); G_.t = 0; await new Promise(r => { G_.tick = () => { const t = G_.t / .5; o.rotation.z = Math.sin(t * Math.PI * 2) * .42 * (1 - t); if (t >= 1) { o.rotation.z = 0; G_.tick = null; r(); } }; }); await warte(.38); };
    for (let i = 0; i < e.k; i++) await wackel();
    if (e.ja) { Klang.gefangen(); this.zauber.ring(boden.x, boden.y, boden.z, new THREE.Color('#ffd23f'), 'stern', 1.8); this.puff(o.position, figurFuer('stern'), 60, 1.1); await sag(`Geschafft! ${der(q.w)} gehört jetzt zu dir!`, 2.2); }
    else { this.puff(o.position, figurFuer('normal'), 40, 1); Klang.treffer(.6); this.sz.remove(o); q.wachs = 1; q.tier.mache('jubel', .8); Klang.ruf(q.w.art); this.zeig(1); this.schuss('weit'); await sag(['Oh nein! Es ist sofort entwischt!', 'Fast! Es ist wieder draußen!', 'So knapp! Gleich noch mal!'][Math.min(e.k, 2)], 1.1); }
    this.sz.remove(o); this.glas = null;
  }
  async verwandle(w) {
    const alt = w.art, t0 = this.tier(0, w, false); this.s[1]?.tier.weg(); this.s[1] = null; M.plakette(0, w, w.kp, false); this.schuss('eigen'); await sag(`Oh! Was passiert mit ${alt}?`, 1.2); Klang.wandel(); const f = figurFuer(ARTEN[alt].t);
    for (let i = 0; i < 9; i++) { this.s[0].wachs = i % 2 ? .55 : 1.15; this.zauber.ring(t0.p.x, t0.p.y, t0.p.z, f.f1, f.art, 1 + i * .15); this.puff(this.mitte(0), f, 26, .7); await warte(.22); } R.verwandle(w); const t = this.tier(0, w); this.schuss('eigen'); this.puff(this.mitte(0), f, 90, 1.4); this.zauber.ring(t.p.x, t.p.y, t.p.z, f.f1, f.art, 2.6); t.mache('jubel'); await warte(.3); Klang.ruf(w.art, .8); Klang.sieg(); this.merke(w.art, true); await sag(`${alt} ist jetzt ${w.art}!`, 2.4);
  }
  merke(a, hat) { const st = this.st; if (!st.gesehen.includes(a)) st.gesehen.push(a); if (hat && !st.gefangen.includes(a)) st.gefangen.push(a); }

  // ---- der ganze Kampf. o: {gegner:[Wesen], wild, npc, name, geld}
  async los(o) {
    const st = this.st, H = this.held, alt = { h: H.p.clone(), ry: H.ry, n: o.npc?.p.clone(), nry: o.npc?.ry }; this.name = o.name || ''; Klang.schreck(); this.vorher?.(o); await M.blende(true); Klang.spiele('kampf');
    const wo = o.ort || H.p, vor = o.npc ? Math.atan2(o.npc.p.x - H.p.x, o.npc.p.z - H.p.z) : o.richtung ?? H.ry; this.P = platzFuer((wo.x + (o.npc?.p.x ?? wo.x)) / 2, (wo.z + (o.npc?.p.z ?? wo.z)) / 2, vor); this.an = true; this.s = [null, null];
    platt.value.set(this.P.x, this.P.z, 7.5); this.ort(-4.6, -2.5, 0, V); H.setze(V.x, V.z, this.P.r); H.p.y = V.y; if (o.npc) { this.ort(4.9, 1.7, 0, V); o.npc.p.copy(V); o.npc.p.y += o.npc.flug || 0; o.npc.ry = this.P.r + Math.PI; o.npc.kampf = true; }
    const k = this.k = new R.Kampf(st.team, o.gegner, { wild: !!o.wild }); M.kampfAuf(true); for (const s of [0, 1]) M.zustand(s, '');
    if (o.wild) { this.tier(1, k.w(1), false); this.schuss('gegner', true); M.blende(false); await warte(.35); this.s[1].tier.mache('ruf'); Klang.ruf(k.w(1).art, k.w(1).s > 25 ? .7 : 1); this.merke(k.w(1).art); this.zeig(1); await sag(o.spruch || `Ein wildes Wesen! Es ist ${k.w(1).art}!`, 1.5); }
    else { this.schuss('trainer', true); M.blende(false); await sag(`${o.name} will kämpfen!`, 1.2); this.schuss('gegner'); this.merke(k.w(1).art); await sag(`${o.name} schickt ${k.w(1).art} los!`, .5); await this.raus(1, k.w(1)); await warte(.7); }
    this.schuss('weit'); await warte(.25); H.spiele('Cast', 1.6); await this.raus(0, k.w(0)); await sag(`Los, ${k.w(0).art}!`, .8);
    while (!k.ende) {
      this.schuss('weit'); const a = await M.kampfWahl(k, st); if (a.a === 'aufgeben') { k.ende = 'aufgegeben'; break; } if (a.a === 'ding') st.ding[a.d]--; const E = k.runde(a); await this.spiele(E, k);
      if (!k.ende && !R.lebt(k.w(0))) { const q = await M.kampfTeam(k, st, true); k.rein(q.i); this.s[0].tier.weg(); this.s[0] = null; await this.spiele([{ e: 'rein', s: 0 }], k); }
    }
    let ende = k.ende; M.zustand(0, ''); M.zustand(1, '');
    if (ende === 'gefangen') { const w = o.gegner[0]; this.merke(w.art, true); w.kp = Math.max(w.kp, 1); if (st.team.length < 6) st.team.push(w); else { st.stall.push(w); await sag(`Dein Team ist voll. ${w.art} wartet im Stall.`, 1.6); } }
    if (ende === 'sieg') { this.s[0] && R.lebt(this.s[0].w) && this.s[0].tier.mache('jubel'); H.spiele('Victory'); Klang.sieg(); if (o.wild) { const g = 6 + o.gegner[0].s * 3; st.geld += g; await sag(`Gewonnen! Du findest ${g} Taler.`, 1.4); } else { st.geld += o.geld; await sag(`Gewonnen! ${o.name} gibt dir ${o.geld} Taler.`, 1.8); } }
    if (ende === 'niederlage' || ende === 'aufgegeben') { Klang.traurig(); await sag(ende === 'aufgegeben' ? 'Du hörst auf. Das ist auch mal in Ordnung.' : 'Alle deine Wesen sind müde. Hanne kümmert sich um sie.', 2); }
    for (const w of st.team) if (w.reif && R.lebt(w)) await this.verwandle(w);
    await M.blende(true); for (const s of this.s) s?.tier.weg(); this.s = [null, null]; this.an = false; this.kam.clearViewOffset(); platt.value.z = 0; M.kampfAuf(false); H.setze(alt.h.x, alt.h.z, alt.ry); H.p.y = alt.h.y; if (o.npc) { o.npc.p.copy(alt.n); o.npc.ry = alt.nry; o.npc.kampf = false; } this.nachher?.(ende, o); Klang.spiele('welt'); M.blende(false); return ende;
  }
}
