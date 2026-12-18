{
'use strict';
const A = window.UCAnalyzer;
const $ = id => document.getElementById(id);
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

// ---------- Plantel base ----------
const BASE = [
  ['White CAP','cl'],['Msk SC','cl'],['Kyro','cl'],['Sentix','cl'],['Bsaik','cl'],['Toni','cl'],
  ['Buffon','cl'],['Lynn','cl'],['G10','cl'],['Kors','cl'],['Krokaiser','cl'],['Mss','cl'],['Xock','cl'],
  ['Vnilla','ar'],['Rebashh','ar'],['Psyco','ar'],['ROY','ar'],['Quark','uy']
].map(([name, flag]) => ({ key: A.norm(name), name, flag, base: true }));
const RIVAL = '_rival';
const MIN_SECS = 20;           // menos que esto en cancha no cuenta como partido jugado

const FLAGS = {
  cl: '<svg class="flag" width="21" height="14" viewBox="0 0 21 14" aria-hidden="true"><rect width="21" height="14" fill="#fff"/><rect y="7" width="21" height="7" fill="#d52b1e"/><rect width="7" height="7" fill="#0039a6"/><path d="M3.5 1.6l.9 2.6h2.7l-2.2 1.6.8 2.6-2.2-1.6-2.2 1.6.8-2.6L.2 4.2h2.7z" fill="#fff" transform="scale(.82) translate(.8 .4)"/></svg>',
  ar: '<svg class="flag" width="21" height="14" viewBox="0 0 21 14" aria-hidden="true"><rect width="21" height="14" fill="#74acdf"/><rect y="4.67" width="21" height="4.67" fill="#fff"/><circle cx="10.5" cy="7" r="1.6" fill="#f6b40e"/></svg>',
  uy: '<svg class="flag" width="21" height="14" viewBox="0 0 21 14" aria-hidden="true"><rect width="21" height="14" fill="#fff"/><g fill="#0038a8"><rect x="7" y="1.55" width="14" height="1.55"/><rect x="7" y="4.66" width="14" height="1.55"/><rect y="7.77" width="21" height="1.55"/><rect y="10.88" width="21" height="1.55"/></g><rect width="7" height="7.77" fill="#fff"/><circle cx="3.5" cy="3.9" r="1.9" fill="#fcd116"/></svg>',
  pe: '<svg class="flag" width="21" height="14" viewBox="0 0 21 14" aria-hidden="true"><rect width="21" height="14" fill="#fff"/><rect width="7" height="14" fill="#d91023"/><rect x="14" width="7" height="14" fill="#d91023"/></svg>',
  other: '<svg class="flag" width="21" height="14" viewBox="0 0 21 14" aria-hidden="true"><rect width="21" height="14" fill="#9aa7bf"/></svg>'
};
const flag = f => FLAGS[f] || FLAGS.other;
const initials = n => { const w = String(n).trim().split(/\s+/); return (w.length > 1 ? w[0][0] + w[1][0] : w[0].slice(0, 2)).toUpperCase(); };
const disc = (k, cls) => `<span class="disc ${cls || ''}" aria-hidden="true">${esc(initials(nameOf(k)))}</span>`;
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
let shown = {};                // valores ya mostrados, para contar desde ahí

// ---------- Estado ----------
let matches = [];              // [{id, ...doc}]
let config = { extra: [], alias: {} };
let configLoaded = false;
let canWrite = true;
let sortKey = 'g';
let review = null;             // revisión de la rec en curso

const roster = () => BASE.concat((config.extra || []).map(p => ({ ...p, base: false })));
const byKey = k => roster().find(p => p.key === k);
const nameOf = k => byKey(k)?.name || k;

// ---------- Almacenamiento compartido (db) o local de respaldo ----------
const store = {
  mode: 'local', db: null,
  async init(onMatches, onConfig, onNote) {
    const hasClaude = !!(window.claude && window.claude.use);
    const db = hasClaude ? await Promise.race([window.claude.use('db'), new Promise(r => setTimeout(() => r(undefined), 15000))]) : null;
    if (db) {
      this.mode = 'db'; this.db = db;
      let ok = false;
      const timer = setTimeout(() => { if (!ok) onNote('No se pudo conectar con los datos del equipo todavía. Puede que lo que ves esté desactualizado.'); }, 10000);
      db.collection('partidos').onSnapshot(s => {
        if (!s.metadata.fromCache) { ok = true; clearTimeout(timer); onNote(''); }
        onMatches(s.docs.map(d => ({ id: d.id, ...d.data() })), !s.metadata.fromCache);
      }, e => { clearTimeout(timer); onNote('Los datos del equipo no están disponibles en esta vista (' + e.code + ').'); });
      db.doc('config/plantel').onSnapshot(s => onConfig(s.exists ? s.data() : null, !s.metadata.fromCache), () => {});
      try {
        const user = await window.claude.use('user');
        const can = user && user.can ? await user.can('data.write') : null;
        if (can === false) canWrite = false;
      } catch (e) { /* sin datos de permisos: se intenta escribir igual */ }
      return;
    }
    if (db === undefined) onNote('Los datos del equipo tardan en responder. Se usará este navegador mientras tanto.');
    else onNote(hasClaude ? 'Inicia sesión para ver y guardar la tabla del equipo. Mientras tanto se guarda solo en este navegador.' : 'Modo local: los partidos se guardan solo en este navegador.');
    const read = () => { try { return JSON.parse(localStorage.getItem('uc-hax') || '{}'); } catch (e) { return {}; } };
    this.local = read();
    this.local.partidos = this.local.partidos || {};
    this._om = onMatches; this._oc = onConfig;
    onMatches(Object.entries(this.local.partidos).map(([id, d]) => ({ id, ...d })), true);
    onConfig(this.local.config || null, true);
  },
  _save() { try { localStorage.setItem('uc-hax', JSON.stringify(this.local)); } catch (e) { /* sin almacenamiento */ } },
  async saveMatch(id, doc) {
    if (this.db) return this.db.doc('partidos/' + id).set(doc);
    this.local.partidos[id] = doc; this._save();
    this._om(Object.entries(this.local.partidos).map(([i, d]) => ({ id: i, ...d })), true);
  },
  async deleteMatch(id) {
    if (this.db) return this.db.doc('partidos/' + id).delete();
    delete this.local.partidos[id]; this._save();
    this._om(Object.entries(this.local.partidos).map(([i, d]) => ({ id: i, ...d })), true);
  },
  async saveConfig(doc) {
    if (this.db) return this.db.doc('config/plantel').set(doc);
    this.local.config = doc; this._save(); this._oc(doc, true);
  }
};

// ---------- Cálculo de la tabla ----------
function computeStats() {
  const s = {};
  roster().forEach(p => { s[p.key] = { key: p.key, pj: 0, g: 0, a: 0, ag: 0 }; });
  const get = k => s[k] || (s[k] = { key: k, pj: 0, g: 0, a: 0, ag: 0 });
  for (const m of matches) {
    const played = new Set((m.jugaron || []).map(j => j.key));
    for (const g of m.goles || []) {
      if (g.uc && !g.own && g.autor) { get(g.autor).g++; played.add(g.autor); }
      if (g.uc && !g.own && g.asis) { get(g.asis).a++; played.add(g.asis); }
      if (!g.uc && g.own && g.autor) get(g.autor).ag++;
    }
    played.forEach(k => get(k).pj++);
  }
  return Object.values(s).map(r => ({ ...r, ga: r.g + r.a, avg: r.pj ? r.g / r.pj : 0 }));
}
function sorted(rows) {
  const k = sortKey;
  return rows.slice().sort((x, y) => (y.pj > 0) - (x.pj > 0) || y[k] - x[k] || y.g - x.g || y.a - x.a || y.avg - x.avg || nameOf(x.key).localeCompare(nameOf(y.key)));
}
const avgTxt = r => r.pj ? r.avg.toFixed(2).replace('.', ',') : '–';

function render() {
  const rows = sorted(computeStats());
  const lead = rows[0];
  const maxG = Math.max(1, ...rows.map(r => r.g));
  $('rows').innerHTML = rows.map((r, i) => {
    const p = byKey(r.key) || { name: r.key, flag: 'other' };
    const isLead = i === 0 && r.pj > 0 && r[sortKey] > 0;
    const med = r.pj && r[sortKey] > 0 && i < 3 ? 'p' + (i + 1) : '';
    return `<tr class="${isLead ? 'lead' : ''}${r.pj ? '' : ' zero'}" style="--i:${i}">
      <td class="pos">${r.pj ? (med ? `<span class="medal ${med}">${i + 1}</span>` : i + 1) : ''}</td>
      <td><span class="who">${disc(r.key, med)}${flag(p.flag)}${esc(p.name)}</span></td>
      <td>${r.pj}</td><td><span class="gcell"><span class="track"><i class="${med}" style="--w:${Math.round(r.g / maxG * 100)}%;--i:${i}"></i></span><span class="g" data-k="${esc(r.key)}" data-n="${r.g}">${shown[r.key] != null ? shown[r.key] : 0}</span></span></td><td>${r.a}</td><td>${r.ga}</td><td class="avg">${avgTxt(r)}</td></tr>`;
  }).join('');
  countUp();
  document.querySelectorAll('th button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.sort === sortKey)));

  // Titular con el dato
  const goals = matches.reduce((n, m) => n + (m.gf || 0), 0);
  const top = rows.filter(r => r.g > 0).sort((x, y) => y.g - x.g || x.pj - y.pj);
  const fin = $('finding');
  if (!matches.length) {
    $('title').textContent = 'Goleadores UC';
    fin.textContent = 'Sube la rec del primer partido y la tabla se arma sola: goles, asistencias y promedio.';
  } else if (top.length) {
    const t = top[0], tied = top.filter(r => r.g === t.g);
    const gl = `${t.g} ${t.g === 1 ? 'gol' : 'goles'}`;
    let lead;
    if (tied.length === 1) {
      $('title').textContent = nameOf(t.key) + ' lidera';
      lead = `<b>${gl}</b> en ${t.pj} ${t.pj === 1 ? 'partido' : 'partidos'} (${esc(avgTxt(t))} por partido).`;
    } else if (tied.length <= 3) {
      const ns = tied.map(r => nameOf(r.key));
      $('title').textContent = 'Empate arriba';
      lead = `<b>${esc(ns.slice(0, -1).join(', '))} y ${esc(ns[ns.length - 1])}</b> suman ${gl} cada uno.`;
    } else {
      $('title').textContent = 'Empate arriba';
      lead = `<b>${tied.length} jugadores</b> suman ${gl} cada uno.`;
    }
    const astTop = rows.slice().sort((x, y) => y.a - x.a)[0];
    fin.innerHTML = lead +
      (astTop && astTop.a ? ` Más asistencias: <b>${esc(nameOf(astTop.key))}</b>, ${astTop.a}.` : '');
  } else {
    $('title').textContent = 'Goleadores UC';
    fin.textContent = 'Todavía no hay goles de UC en las recs cargadas.';
  }
  const last = matches.slice().sort((a, b) => (b.fecha || '').localeCompare(a.fecha || ''))[0];
  const recent = byDate().slice(0, 5).reverse();
  $('meta').innerHTML = matches.length
    ? esc(`${matches.length} ${matches.length === 1 ? 'partido' : 'partidos'} · ${goals} goles de UC · último: ${fmtDate(last.fecha)}${last.rival ? ' vs ' + last.rival : ''}`) +
      `<br><span style="display:inline-block;margin-top:10px">Racha</span><span class="streak" aria-label="Últimos resultados">${recent.map((m, i) => { const c = m.gf > m.gc ? 'w' : m.gf < m.gc ? 'l' : 'd'; return `<span class="${c}" style="--i:${i}" title="${esc(fmtDate(m.fecha))} UC ${m.gf}–${m.gc} ${esc(m.rival || '')}">${({ w: 'G', d: 'E', l: 'P' })[c]}</span>`; }).join('')}</span>`
    : (store.mode === 'db' ? 'Aún no hay partidos cargados.' : 'Aún no hay partidos cargados en este navegador.');
  const scorers = rows.filter(r => r.g > 0).sort((x, y) => y.g - x.g);
  $('ticker').hidden = !scorers.length;
  if (scorers.length) {
    const one = '<div>' + scorers.map(r => `<span class="it">${disc(r.key)}${esc(nameOf(r.key))} <b>${r.g}</b>${r.a ? ` <span style="opacity:.85">+${r.a} asist.</span>` : ''}</span>`).join('') + '</div>';
    const html = one + one.replace('<div>', '<div aria-hidden="true">');
    if ($('tickerRun').innerHTML !== html) $('tickerRun').innerHTML = html;
  }
  pitchNames(scorers.length ? scorers.map(r => r.key) : roster().map(p => p.key));

  renderMatches();
  renderRoster();
}

const byDate = () => matches.slice().sort((a, b) => (b.fecha || '').localeCompare(a.fecha || '') || (b.subido || '').localeCompare(a.subido || ''));
function countUp() {
  const els = document.querySelectorAll('#rows .g[data-n]');
  const t0 = performance.now(), D = reduced() ? 0 : 900;
  const from = new Map([...els].map(e => [e, +e.textContent || 0]));
  els.forEach(e => { shown[e.dataset.k] = +e.dataset.n; });
  const step = now => {
    const k = D ? Math.min(1, (now - t0) / D) : 1, ease = 1 - Math.pow(1 - k, 3);
    els.forEach(e => { const a = from.get(e), b = +e.dataset.n; e.textContent = Math.round(a + (b - a) * ease); });
    if (k < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
function fmtDate(iso) {
  if (!iso) return 'sin fecha';
  const [y, m, d] = iso.split('-').map(Number);
  return new Date(y, m - 1, d).toLocaleDateString('es-CL', { day: 'numeric', month: 'short' });
}
const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };

function renderMatches() {
  const box = $('matches');
  if (!matches.length) { box.innerHTML = '<p class="empty">Cuando subas una rec aparecerá aquí con su marcador y sus goleadores.</p>'; return; }
  const list = byDate();
  box.innerHTML = list.map((m, i) => {
    const sc = {};
    (m.goles || []).forEach(g => { if (g.uc && !g.own && g.autor) sc[g.autor] = (sc[g.autor] || 0) + 1; });
    const who = Object.entries(sc).sort((a, b) => b[1] - a[1]).map(([k, n]) => `<span class="ws">${disc(k)}${esc(nameOf(k))}${n > 1 ? ' ×' + n : ''}</span>`).join('');
    const cls = m.gf > m.gc ? 'w' : m.gf < m.gc ? 'l' : '';
    return `<div class="match" data-id="${esc(m.id)}" style="--i:${i}">
      <span class="date">${esc(fmtDate(m.fecha))}</span>
      <span class="res"><span class="sc ${cls}">UC ${m.gf}–${m.gc}</span> ${esc(m.rival || 'Rival')}</span>
      <span class="who-scored">${who || 'Sin goles de UC'}</span>
      <span class="del">${canWrite ? `<button class="btn ghost" type="button" data-del="${esc(m.id)}">Eliminar</button>` : ''}</span>
    </div>`;
  }).join('');
}

function renderRoster() {
  $('roster').innerHTML = roster().map(p => `<span class="chip">${disc(p.key)}${flag(p.flag)}${esc(p.name)}${!p.base && canWrite ? `<button type="button" data-rm="${esc(p.key)}" aria-label="Quitar a ${esc(p.name)} del plantel">✕</button>` : ''}</span>`).join('');
  $('addForm').hidden = !canWrite;
}

// ---------- Subida y lectura de la rec ----------
let apiPromise = null;
function loadAPI() {
  if (apiPromise) return apiPromise;
  apiPromise = new Promise((res, rej) => {
    const s = document.createElement('script');
    s.src = 'vendor/haxball-api.js';
    s.onload = () => {
      try {
        const deps = {
          setTimeout: setTimeout.bind(window), clearTimeout: clearTimeout.bind(window),
          setInterval: setInterval.bind(window), clearInterval: clearInterval.bind(window),
          requestAnimationFrame: cb => setTimeout(() => cb(performance.now()), 1),
          cancelAnimationFrame: clearTimeout.bind(window),
          console, performance, crypto: window.crypto, fetch: window.fetch && window.fetch.bind(window),
          WebSocket: window.WebSocket, RTCPeerConnection: window.RTCPeerConnection,
          RTCIceCandidate: window.RTCIceCandidate, RTCSessionDescription: window.RTCSessionDescription,
          JSON5: window.JSON5, pako: window.pako
        };
        res(window.abcHaxballAPI(deps, {}));
      } catch (e) { rej(e); }
    };
    s.onerror = () => rej(new Error('No se pudo cargar el lector de recs.'));
    document.head.appendChild(s);
  });
  return apiPromise;
}

const drop = $('drop');
function setBall(p) { pitch.progress(p); }
function setDrop(title, hint, state) {
  if (state === 'idle' && title === 'Suelta la rec aquí') setTimeout(() => pitch.start(), 300);
  $('dropTitle').textContent = title; $('dropHint').textContent = hint;
  drop.classList.toggle('busy', state === 'busy');
  drop.classList.toggle('idle', state === 'idle');
  $('file').disabled = state === 'busy' || !canWrite;
}

async function sha(bytes) {
  try {
    const h = await crypto.subtle.digest('SHA-256', bytes);
    return Array.from(new Uint8Array(h).slice(0, 10), b => b.toString(16).padStart(2, '0')).join('');
  } catch (e) {
    let x = 2166136261; for (let i = 0; i < bytes.length; i++) { x ^= bytes[i]; x = Math.imul(x, 16777619); }
    return 'f' + (x >>> 0).toString(16) + bytes.length.toString(16);
  }
}

async function handleFile(file) {
  if (!file) return;
  if (!canWrite) return;
  if (!/\.hbr2?$/i.test(file.name)) { showError(`«${file.name}» no es una rec de Haxball. Sube el archivo .hbr2 que guarda el juego al grabar.`); return; }
  setDrop('Leyendo la rec…', 'el balón avanza mientras se revisa el partido', 'busy');
  pitch.stop();
  setBall(0);
  try {
    const bytes = new Uint8Array(await file.arrayBuffer());
    const id = await sha(bytes);
    const dup = matches.find(m => m.id === id);
    if (dup) { setDrop('Suelta la rec aquí', 'o toca para elegir el archivo .hbr2', 'idle'); setBall(0); showError(`Esta rec ya está cargada: ${fmtDate(dup.fecha)} vs ${dup.rival || 'rival'}.`); return; }
    const API = await loadAPI();
    const res = await A.analyze(API, bytes, { onProgress: setBall, speed: 600, timeoutMs: 120000 });
    setBall(1);
    if (!res.games.length && !res.players.length) throw new Error('vacía');
    startReview(id, file.name, res);
    setDrop('Rec leída', 'revisa el partido abajo y guárdalo', 'idle');
    pitch.goal(true);
  } catch (e) {
    console.error(e);
    setBall(0);
    setDrop('Suelta la rec aquí', 'o toca para elegir el archivo .hbr2', 'idle');
    showError('No se pudo leer esa rec. Revisa que sea un .hbr2 grabado con la versión actual de Haxball e inténtalo de nuevo.');
  }
}

function showError(text) {
  review = null;
  const box = $('reviewBox');
  box.hidden = false;
  box.innerHTML = `<div class="review"><p class="msg err" role="alert">${esc(text)}</p><div class="foot"><button class="btn ghost" type="button" id="rvClose">Cerrar</button></div></div>`;
}

// ---------- Revisión ----------
function startReview(id, fileName, res) {
  const alias = config.alias || {};
  const ppl = res.players.filter(p => p.red + p.blue >= 1).map(p => {
    const side = p.red >= p.blue ? 1 : 2;
    return { id: p.id, nick: p.name, side, secs: p.red + p.blue, red: p.red, blue: p.blue, key: A.matchNick(p.name, roster(), alias) };
  });
  // Lado de UC: donde más tiempo jugaron los del plantel
  let red = 0, blue = 0;
  ppl.forEach(p => { if (p.key && p.key !== RIVAL) { red += p.red; blue += p.blue; } });
  const ucSide = blue > red ? 2 : 1;
  ppl.forEach(p => { if (!p.key) p.key = p.side === ucSide ? '' : RIVAL; });
  const goals = [];
  res.games.forEach(g => g.goals.forEach(x => goals.push({ ...x, autoA: true, autoB: true, autor: null, asis: null })));
  review = { id, fileName, duration: res.duration, games: res.games.length, ucSide, ppl, goals, rival: '', fecha: today(), saving: false, err: '' };
  resolveGoals();
  drawReview();
  $('reviewBox').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  claudeHot();
}

function keyForId(pid) { const p = review.ppl.find(x => x.id === pid); return p && p.key && p.key !== RIVAL ? p.key : null; }
function nickForId(pid) { const p = review.ppl.find(x => x.id === pid); return p ? p.nick : ''; }
function resolveGoals() {
  review.goals.forEach(g => {
    if (g.autoA) g.autor = keyForId(g.scorer);
    if (g.autoB) g.asis = keyForId(g.assist);
  });
}
function reviewScore() {
  let uc = 0, rv = 0;
  review.goals.forEach(g => { if (g.team === review.ucSide) uc++; else rv++; });
  return { uc, rv };
}
const mmss = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

function opts(sel, withRival, emptyLabel) {
  return (emptyLabel != null ? `<option value=""${!sel ? ' selected' : ''}>${esc(emptyLabel)}</option>` : '') +
    roster().map(p => `<option value="${esc(p.key)}"${sel === p.key ? ' selected' : ''}>${esc(p.name)}</option>`).join('') +
    (withRival ? `<option value="${RIVAL}"${sel === RIVAL ? ' selected' : ''}>No es de UC</option>` : '');
}

function drawReview() {
  const r = review, box = $('reviewBox');
  if (!r) { box.hidden = true; box.innerHTML = ''; return; }
  const { uc, rv } = reviewScore();
  const sideBtn = (s, label) => `<button type="button" data-side="${s}" aria-pressed="${r.ucSide === s}"><span class="dot ${s === 1 ? 'r' : 'b'}"></span>${label}</button>`;
  const pending = r.ppl.filter(p => p.side === r.ucSide && !p.key).length;
  const people = r.ppl.slice().sort((a, b) => (a.side === r.ucSide ? 0 : 1) - (b.side === r.ucSide ? 0 : 1) || b.secs - a.secs);
  box.hidden = false;
  box.innerHTML = `<div class="review" aria-labelledby="rvTitle">
    <h2 id="rvTitle">Revisa el partido</h2>
    <p class="sub">${esc(r.fileName)} · ${mmss(r.duration)} de rec${r.games > 1 ? ` · ${r.games} juegos dentro de la rec, se suman como un partido` : ''}</p>
    <div class="score" aria-live="polite"><span class="team">UC</span><span class="num">${uc}–${rv}</span><span class="team">${esc(r.rival || 'Rival')}</span></div>
    <div class="grid2">
      <label class="f">Rival<input type="text" id="rvRival" value="${esc(r.rival)}" placeholder="Nombre del equipo rival" maxlength="40" autocomplete="off"></label>
      <label class="f">Fecha del partido<input type="date" id="rvFecha" value="${esc(r.fecha)}"></label>
      <div class="f" role="group" aria-labelledby="sideLbl"><span id="sideLbl" style="font-weight:600;font-size:14px">UC jugó de</span><span class="seg">${sideBtn(1, 'Rojo')}${sideBtn(2, 'Azul')}</span></div>
    </div>

    <h3>Goles</h3>
    ${r.goals.length ? `<div class="list">${r.goals.map((g, i) => {
      const isUC = g.team === r.ucSide;
      const sn = nickForId(g.scorer), an = nickForId(g.assist);
      if (!isUC) return `<div class="li goal"><span class="min">${mmss(g.time)}</span><span><span class="tag">Rival</span> ${g.own && g.autor ? 'autogol de <b>' + esc(nameOf(g.autor)) + '</b>' : esc(sn || 'Gol rival')}</span><span></span><span></span></div>`;
      if (g.own) return `<div class="li goal"><span class="min">${mmss(g.time)}</span><span><span class="tag uc">UC</span> Autogol de ${esc(sn || 'un rival')}</span><span class="note">No suma a nadie</span><span></span></div>`;
      return `<div class="li goal"><span class="min">${mmss(g.time)}</span><span><span class="tag uc">UC</span> <small class="note">nick: ${esc(sn || '¿?')}${an ? ' ← ' + esc(an) : ''}</small></span>
        <label class="f">Gol<select data-goal="${i}" data-f="autor">${opts(g.autor, false, 'Sin asignar')}</select></label>
        <label class="f">Asistencia<select data-goal="${i}" data-f="asis">${opts(g.asis, false, 'Sin asistencia')}</select></label></div>`;
    }).join('')}</div>` : '<p class="note">No hubo goles en esta rec.</p>'}

    <h3>¿Quién es quién?</h3>
    <p class="note">${pending ? `<span class="tag warn">${pending} sin asignar</span> ` : ''}Nicks que jugaron en la rec. Lo que asignes aquí se recuerda para las próximas recs.</p>
    <div class="list">${people.map((p, i) => `<div class="li"><span class="nick"><span class="dot ${p.side === 1 ? 'r' : 'b'}"></span>${esc(p.nick)} <small>${mmss(p.secs)}</small></span>
      <label class="f"><span class="sr">Jugador del plantel para ${esc(p.nick)}</span><select data-person="${p.id}">${opts(p.key, true, 'Sin asignar')}</select></label></div>`).join('')}</div>

    ${r.err ? `<p class="msg err" role="alert">${esc(r.err)}</p>` : ''}
    <div class="foot">
      <button class="btn primary" type="button" id="rvSave"${r.saving ? ' disabled' : ''}>${r.saving ? 'Guardando…' : 'Guardar partido'}</button>
      <button class="btn ghost" type="button" id="rvClose">Descartar</button>
    </div>
  </div>`;
}

async function saveReview() {
  const r = review;
  if (!r || r.saving) return;
  const missing = r.goals.filter(g => g.team === r.ucSide && !g.own && !g.autor).length;
  const jugaron = [];
  r.ppl.forEach(p => {
    if (!p.key || p.key === RIVAL) return;
    const secs = r.ucSide === 1 ? p.red : p.blue;
    if (secs < MIN_SECS) return;
    const ex = jugaron.find(j => j.key === p.key);
    if (ex) ex.secs += secs; else jugaron.push({ key: p.key, secs: Math.round(secs) });
  });
  const { uc, rv } = reviewScore();
  const doc = {
    v: 1, fecha: r.fecha || today(), rival: (r.rival || '').trim().slice(0, 40), gf: uc, gc: rv,
    lado: r.ucSide === 1 ? 'rojo' : 'azul', duracion: Math.round(r.duration), archivo: r.fileName.slice(0, 80),
    subido: new Date().toISOString(), jugaron,
    goles: r.goals.map(g => ({
      t: g.time, uc: g.team === r.ucSide, own: !!g.own,
      autor: g.team === r.ucSide ? (g.own ? null : g.autor || null) : (g.own ? keyForId(g.scorer) : null),
      asis: g.team === r.ucSide && !g.own ? g.asis || null : null,
      nick: nickForId(g.scorer) || null, nickAsis: nickForId(g.assist) || null
    }))
  };
  // Alias aprendidos
  const alias = { ...(config.alias || {}) };
  let aliasChanged = false;
  r.ppl.forEach(p => {
    if (!p.key) return;
    const auto = A.matchNick(p.nick, roster(), {});
    const loose = A.normLoose(p.nick);
    if (!loose) return;
    if (p.key === RIVAL && !auto) { if (alias[loose] && alias[loose] !== RIVAL) { alias[loose] = RIVAL; aliasChanged = true; } return; }
    if (p.key !== auto && alias[loose] !== p.key) { alias[loose] = p.key; aliasChanged = true; }
  });
  r.saving = true; r.err = missing ? '' : ''; drawReview();
  try {
    await store.saveMatch(r.id, doc);
    celebrate(`¡Partido guardado! UC ${doc.gf}–${doc.gc} ${doc.rival || 'Rival'}`, doc.gf > doc.gc);
    if (aliasChanged && configLoaded) await store.saveConfig({ extra: config.extra || [], alias });
    review = null; drawReview(); claudeHot();
    setDrop('Suelta la rec aquí', 'o toca para elegir el archivo .hbr2', 'idle'); setBall(0);
    $('tabla').scrollIntoView({ behavior: 'auto', block: 'start' });
  } catch (e) {
    r.saving = false;
    r.err = e && e.code === 'quota_exceeded' ? 'La base de datos está llena. Elimina partidos viejos y vuelve a intentarlo.'
      : e && e.code === 'invalid_argument' ? 'No tienes permiso para guardar partidos aquí. Pide acceso de colaborador al dueño de la página.'
      : 'No se pudo guardar. Revisa tu conexión y vuelve a intentarlo.';
    if (e && e.code === 'invalid_argument') { canWrite = false; render(); }
    drawReview();
  }
}

// ---------- Eventos ----------
$('file').addEventListener('change', e => { handleFile(e.target.files[0]); e.target.value = ''; });
['dragenter', 'dragover'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); if (canWrite) drop.classList.add('over'); }));
['dragleave', 'drop'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.remove('over'); }));
drop.addEventListener('drop', e => { if (canWrite && !drop.classList.contains('busy')) handleFile(e.dataTransfer.files[0]); });
// Soltar en cualquier parte de la página también sirve
addEventListener('dragover', e => e.preventDefault());
addEventListener('drop', e => { e.preventDefault(); if (canWrite && !drop.classList.contains('busy') && e.dataTransfer.files[0]) handleFile(e.dataTransfer.files[0]); });

document.querySelector('thead').addEventListener('click', e => {
  const b = e.target.closest('button[data-sort]'); if (!b) return;
  sortKey = b.dataset.sort; render();
});

$('reviewBox').addEventListener('click', e => {
  const t = e.target.closest('button'); if (!t) return;
  if (t.id === 'rvClose') { review = null; drawReview(); claudeHot(); setDrop('Suelta la rec aquí', 'o toca para elegir el archivo .hbr2', 'idle'); setBall(0); return; }
  if (t.id === 'rvSave') return saveReview();
  if (t.dataset.side && review) {
    const s = +t.dataset.side; if (s === review.ucSide) return;
    review.ucSide = s;
    review.ppl.forEach(p => { if (!p.key || p.key === RIVAL) p.key = A.matchNick(p.nick, roster(), config.alias || {}) || (p.side === s ? '' : RIVAL); });
    resolveGoals(); drawReview(); claudeHot();
  }
});
$('reviewBox').addEventListener('change', e => {
  const t = e.target; if (!review) return;
  if (t.dataset.person) {
    const p = review.ppl.find(x => x.id === +t.dataset.person); if (p) p.key = t.value;
    resolveGoals(); drawReview();
    $('reviewBox').querySelector(`select[data-person="${p.id}"]`)?.focus();
  } else if (t.dataset.goal) {
    const g = review.goals[+t.dataset.goal]; const f = t.dataset.f;
    g[f] = t.value || null; if (f === 'autor') g.autoA = false; else g.autoB = false;
  } else if (t.id === 'rvFecha') review.fecha = t.value;
  claudeHot();
});
$('reviewBox').addEventListener('input', e => {
  if (e.target.id === 'rvRival' && review) {
    review.rival = e.target.value;
    const tm = $('reviewBox').querySelectorAll('.score .team')[1]; if (tm) tm.textContent = review.rival || 'Rival';
    claudeHot();
  }
});

$('matches').addEventListener('click', async e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.del) {
    b.textContent = '¿Seguro? Toca para eliminar'; b.dataset.confirm = b.dataset.del; delete b.dataset.del;
    setTimeout(() => { if (b.isConnected && b.dataset.confirm) { b.dataset.del = b.dataset.confirm; delete b.dataset.confirm; b.textContent = 'Eliminar'; } }, 4000);
    return;
  }
  if (b.dataset.confirm) {
    b.disabled = true; b.textContent = 'Eliminando…';
    try { await store.deleteMatch(b.dataset.confirm); } catch (err) { b.disabled = false; b.textContent = 'No se pudo eliminar'; }
  }
});

$('roster').addEventListener('click', async e => {
  const b = e.target.closest('button[data-rm]'); if (!b || !configLoaded) return;
  const extra = (config.extra || []).filter(p => p.key !== b.dataset.rm);
  await store.saveConfig({ extra, alias: config.alias || {} }).catch(() => {});
});
$('addForm').addEventListener('submit', async e => {
  e.preventDefault();
  const name = $('newName').value.trim(); if (!name || !configLoaded) return;
  const key = A.norm(name);
  if (!key || roster().some(p => p.key === key)) { $('newName').setCustomValidity('Ese jugador ya está en el plantel.'); $('newName').reportValidity(); return; }
  const extra = (config.extra || []).concat([{ key, name: name.slice(0, 24), flag: $('newFlag').value }]);
  $('addBtn').disabled = true;
  try { await store.saveConfig({ extra, alias: config.alias || {} }); $('newName').value = ''; }
  catch (err) { $('storeNote').textContent = 'No se pudo agregar el jugador.'; }
  $('addBtn').disabled = false;
});
$('newName').addEventListener('input', e => e.target.setCustomValidity(''));

$('copy').addEventListener('click', async () => {
  const rows = sorted(computeStats()).filter(r => r.pj);
  const pad = (s, n) => String(s).padEnd(n), lp = (s, n) => String(s).padStart(n);
  const txt = '**Goleadores UC** (' + matches.length + ' partidos)\n```\n' + pad('#', 3) + pad('Jugador', 12) + lp('PJ', 4) + lp('G', 4) + lp('A', 4) + lp('Prom', 6) + '\n' +
    rows.map((r, i) => pad(i + 1, 3) + pad(nameOf(r.key).slice(0, 11), 12) + lp(r.pj, 4) + lp(r.g, 4) + lp(r.a, 4) + lp(avgTxt(r), 6)).join('\n') + '\n```';
  const b = $('copy'), old = b.innerHTML;
  try { await navigator.clipboard.writeText(txt); b.lastChild.textContent = '¡Copiada!'; }
  catch (err) { b.lastChild.textContent = 'No se pudo copiar'; }
  setTimeout(() => { b.innerHTML = old; }, 2000);
});

addEventListener('claude:export', e => e.detail.setRows('#stats', sorted(computeStats()).map((r, i) => ({
  '#': r.pj ? i + 1 : '', Jugador: nameOf(r.key), PJ: r.pj, Goles: r.g, Asistencias: r.a, 'G+A': r.ga, Promedio: avgTxt(r)
}))));

// ---------- Cancha animada ----------
const pitch = (() => {
  const pls = [...document.querySelectorAll('#players .pl')];
  const base = [[160, 200], [300, 120], [290, 285], [680, 200], [545, 125], [560, 280]];
  const pos = base.map(b => b.slice());
  const ballEl = $('ballC');
  let ball = [420, 200], seg = null, raf = 0, running = false, visible = true, score = [0, 0], t = 0, last = 0, wait = 0;
  const ph = base.map((_, i) => i * 1.7);
  function place() {
    pls.forEach((g, i) => g.setAttribute('transform', `translate(${pos[i][0].toFixed(1)} ${pos[i][1].toFixed(1)})`));
    ballEl.setAttribute('cx', ball[0].toFixed(1)); ballEl.setAttribute('cy', ball[1].toFixed(1));
  }
  // Jugada: el equipo que ataca se la pasa y remata
  function newPlay() {
    const blue = Math.random() < .7;               // UC ataca más
    const team = blue ? [3, 4, 5] : [0, 1, 2];
    const order = team.sort(() => Math.random() - .5).slice(0, 2 + (Math.random() < .5));
    const goalX = blue ? 20 : 820, goalY = 150 + Math.random() * 100;
    return { steps: order.map(i => ({ to: i })).concat([{ goal: [goalX, goalY], team: blue ? 1 : 0, side: blue ? 'L' : 'R' }]), k: 0 };
  }
  let play = null;
  function nextSeg() {
    if (!play || play.k >= play.steps.length) play = newPlay();
    const st = play.steps[play.k++];
    const target = st.goal ? st.goal : pos[st.to];
    seg = { from: ball.slice(), to: target.slice(), d: st.goal ? 650 : 900 + Math.random() * 500, s: 0, st };
  }
  function frame(now) {
    if (!running) return;
    const dt = Math.min(50, now - (last || now)); last = now; t += dt / 1000;
    pos.forEach((p, i) => {
      const b = base[i];
      let x = b[0] + Math.sin(t * .9 + ph[i]) * 26, y = b[1] + Math.cos(t * 1.1 + ph[i]) * 22;
      if (seg && seg.st.to === i) { x += (ball[0] - x) * .35; y += (ball[1] - y) * .35; }
      p[0] += (x - p[0]) * .08; p[1] += (y - p[1]) * .08;
    });
    if (wait > 0) { wait -= dt; if (wait <= 0) { ball = [420, 200]; nextSeg(); } }
    else if (seg) {
      seg.s += dt;
      const k = Math.min(1, seg.s / seg.d), e = 1 - Math.pow(1 - k, 2);
      const to = seg.st.goal ? seg.to : pos[seg.st.to];
      ball = [seg.from[0] + (to[0] - seg.from[0]) * e, seg.from[1] + (to[1] - seg.from[1]) * e];
      if (k >= 1) {
        if (seg.st.goal) { score[seg.st.team]++; goal(false, seg.st.side); wait = 1500; seg = null; }
        else { ball = [to[0] + (seg.st.to > 2 ? -26 : 26), to[1]]; nextSeg(); }
      }
    } else nextSeg();
    place();
    raf = requestAnimationFrame(frame);
  }
  function goal(big, side) {
    const g = $('golTxt'); g.classList.remove('on'); void g.getBBox(); g.classList.add('on');
    const n = $(side === 'R' ? 'netR' : 'netL'); n.classList.remove('net-on'); void n.getBBox(); n.classList.add('net-on');
    $('scoreTxt').textContent = `${score[0]} – ${score[1]}`;
    if (big) burst(60);
  }
  function start() {
    if (running || reduced() || !visible || document.hidden || drop.classList.contains('busy')) { place(); return; }
    running = true; last = 0; raf = requestAnimationFrame(frame);
  }
  function stop() { running = false; cancelAnimationFrame(raf); }
  function progress(p) { stop(); seg = null; play = null; ball = [50 + p * 770, 200]; place(); }
  new IntersectionObserver(es => { visible = es[0].isIntersecting; visible ? start() : stop(); }).observe(drop);
  document.addEventListener('visibilitychange', () => document.hidden ? stop() : start());
  return { start, stop, progress, goal: big => { goal(big, 'R'); } };
})();
function pitchNames(keys) {
  document.querySelectorAll('#players .pl text').forEach((t, i) => { t.textContent = keys[i] ? initials(nameOf(keys[i])) : 'UC'; });
}

// ---------- Celebración ----------
function burst(n) {
  if (reduced()) return;
  let c = $('confetti');
  if (!c) { c = document.createElement('canvas'); c.id = 'confetti'; document.body.appendChild(c); }
  const dpr = devicePixelRatio || 1, W = innerWidth, H = innerHeight;
  c.width = W * dpr; c.height = H * dpr; c.style.width = W + 'px'; c.style.height = H + 'px';
  const x = c.getContext('2d'); x.scale(dpr, dpr);
  const cols = ['#5689e5', '#ffffff', '#e56e56', '#f2b632', '#0b3d91'];
  const ps = Array.from({ length: n }, () => ({ x: W / 2 + (Math.random() - .5) * W * .3, y: H * .35, vx: (Math.random() - .5) * 14, vy: -6 - Math.random() * 12, r: 5 + Math.random() * 8, c: cols[Math.random() * cols.length | 0] }));
  const t0 = performance.now();
  (function f(now) {
    x.clearRect(0, 0, W, H);
    ps.forEach(p => { p.vy += .45; p.vx *= .99; p.x += p.vx; p.y += p.vy; x.beginPath(); x.arc(p.x, p.y, p.r, 0, 7); x.fillStyle = p.c; x.fill(); x.lineWidth = 2; x.strokeStyle = '#000'; x.stroke(); });
    if (now - t0 < 2600) requestAnimationFrame(f); else x.clearRect(0, 0, W, H);
  })(t0);
}
function celebrate(text, win) {
  burst(win ? 160 : 70);
  const t = $('toast'); t.textContent = text; t.classList.add('on');
  clearTimeout(celebrate.h); celebrate.h = setTimeout(() => t.classList.remove('on'), 3200);
}

// Conservar la revisión si la página se recarga con una nueva versión
function claudeHot() { window.claude?.hot?.snapshot?.(() => ({ review })); }
function boot(data) {
  if (data && data.review && data.review.goals) { review = { ...data.review, saving: false }; drawReview(); }
}

// ---------- Arranque ----------
render();
setDrop('Suelta la rec aquí', 'o toca para elegir el archivo .hbr2', 'idle');
store.init(
  (list) => { matches = list; render(); },
  (doc, confirmed) => { if (doc) config = { extra: doc.extra || [], alias: doc.alias || {} }; if (doc || confirmed) configLoaded = true; render(); if (review) drawReview(); },
  (note) => { $('storeNote').textContent = note; }
).then(() => {
  if (!canWrite) { setDrop('Solo lectura', 'pide acceso de colaborador para subir recs', 'idle'); drop.classList.add('locked'); }
  render();
});
if (window.claude?.hot?.ready) window.claude.hot.ready(boot); else boot(window.claude?.hot?.data || {});
}
