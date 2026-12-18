/* Lee una rec de Haxball (.hbr2) y devuelve goles, asistencias y minutos.
   Funciona en el navegador (window.UCAnalyzer) y en Node (module.exports). */
(function (root) {
  'use strict';

  const RED = 1, BLUE = 2;

  // Reproduce la rec a alta velocidad y escucha los eventos del motor.
  function analyze(API, bytes, opts) {
    opts = opts || {};
    const onProgress = opts.onProgress || function () {};
    return new Promise(function (resolve, reject) {
      let rr;
      const people = new Map();   // id -> { id, name, flag, secs: {1:0, 2:0} }
      const games = [];
      let game = null, touches = [], tick = 0, settled = false;

      function person(id) {
        let p = people.get(id);
        if (!p) {
          const sp = rr && rr.state.getPlayer(id);
          p = { id: id, name: sp ? sp.name : '#' + id, flag: sp ? sp.flag : '', secs: { 1: 0, 2: 0 } };
          people.set(id, p);
        }
        return p;
      }
      function teamOf(id) {
        const sp = rr.state.getPlayer(id);
        return sp && sp.team ? sp.team.id : 0;
      }
      function newGame() {
        game = { goals: [], red: 0, blue: 0, winner: null, ended: false, secs: 0 };
        games.push(game);
        touches = [];
      }
      function touch(id) {
        if (id == null || id < 0) return;
        const t = teamOf(id);
        if (t !== RED && t !== BLUE) return;
        person(id);
        const last = touches[touches.length - 1];
        if (last && last.id === id) { last.frame = rr.getCurrentFrameNo(); return; }
        touches.push({ id: id, team: t, frame: rr.getCurrentFrameNo() });
        if (touches.length > 12) touches.shift();
      }
      function finish(err) {
        if (settled) return;
        settled = true;
        try { rr && rr.destroy(); } catch (e) { /* ya cerrado */ }
        if (err) return reject(err);
        resolve({
          duration: rr ? rr.length() / 1000 : 0,
          frames: rr ? rr.maxFrameNo : 0,
          games: games.filter(function (g) { return g.secs > 0 || g.goals.length; }),
          players: Array.from(people.values()).map(function (p) {
            return { id: p.id, name: p.name, flag: p.flag, red: Math.round(p.secs[1]), blue: Math.round(p.secs[2]) };
          })
        });
      }

      try {
        rr = API.Replay.read(bytes, {
          onPlayerJoin: function (p) { person(p.id); },
          onGameStart: function () { newGame(); },
          onPositionsReset: function () { touches = []; },
          onPlayerBallKick: function (id) { touch(id); },
          onCollisionDiscVsDisc: function (d1, p1, d2, p2) {
            if (d1 === 0) touch(p2); else if (d2 === 0) touch(p1);
          },
          onTeamGoal: function (teamId) {
            if (!game) newGame();
            const gs = rr.gameState;
            const last = touches[touches.length - 1] || null;
            const prev = touches[touches.length - 2] || null;
            const goal = {
              team: teamId,
              time: gs ? Math.round(gs.timeElapsed) : 0,
              scorer: last ? last.id : null,
              assist: null,
              own: !!(last && last.team !== teamId)
            };
            if (last && !goal.own && prev && prev.team === last.team && prev.id !== last.id) goal.assist = prev.id;
            if (teamId === RED) game.red++; else game.blue++;
            game.goals.push(goal);
            touches = [];
          },
          onGameEnd: function (w) { if (game) { game.winner = w; game.ended = true; } },
          onGameTick: function () {
            if (!game) newGame();
            game.secs += 1 / 60;
            if (++tick % 6) return;          // muestrea cada 0,1 s
            const list = rr.state.players;
            for (let i = 0; i < list.length; i++) {
              const sp = list[i], t = sp.team ? sp.team.id : 0;
              if (t === RED || t === BLUE) person(sp.id).secs[t] += 0.1;
            }
            if (tick % 600 === 0) onProgress(Math.min(1, rr.getCurrentFrameNo() / (rr.maxFrameNo || 1)));
          }
        }, opts.readOptions || {});
      } catch (e) {
        return finish(e);
      }
      // Jugadores que ya estaban en la sala al empezar a grabar.
      rr.state.players.forEach(function (sp) { person(sp.id); });
      rr.onEnd = function () { onProgress(1); finish(); };
      if (!rr.maxFrameNo) return finish();
      rr.setSpeed(opts.speed || 400);
      if (opts.timeoutMs) setTimeout(function () { finish(new Error('La rec tardó demasiado en procesarse.')); }, opts.timeoutMs);
    });
  }

  // ---- Nombres: de nick en la sala a jugador del plantel ----
  function norm(s) {
    return String(s || '').normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
      .replace(/\[[^\]]*\]|\([^)]*\)/g, '').replace(/[^a-z0-9]/g, '');
  }
  function normLoose(s) {
    return String(s || '').normalize('NFKD').toLowerCase().replace(/[^a-z0-9]/g, '');
  }
  // roster: [{ key, name }], aliases: { normNick: key }
  function matchNick(nick, roster, aliases) {
    const n = norm(nick), loose = normLoose(nick);
    if (aliases && aliases[loose]) return aliases[loose];
    if (!n) return null;
    let hit = roster.filter(function (r) { return norm(r.name) === n; });
    if (hit.length === 1) return hit[0].key;
    hit = roster.filter(function (r) {
      const rn = norm(r.name);
      return (rn.length >= 3 && n.indexOf(rn) !== -1) || (n.length >= 3 && rn.indexOf(n) === 0);
    });
    return hit.length === 1 ? hit[0].key : null;
  }

  const api = { analyze: analyze, norm: norm, normLoose: normLoose, matchNick: matchNick, RED: RED, BLUE: BLUE };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.UCAnalyzer = api;
})(typeof self !== 'undefined' ? self : this);
