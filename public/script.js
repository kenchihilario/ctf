(function () {
  var NAME_KEY = 'ctf-player-v1';
  var entries = Array.prototype.slice.call(document.querySelectorAll('.entry'));
  var progress = document.getElementById('progress');
  var bar = document.getElementById('player-bar');
  var nameInput = document.getElementById('player-name');
  var nameMsg = document.getElementById('player-msg');
  var NAME_RE = /^[A-Za-z0-9][A-Za-z0-9 _\-.]{1,23}$/;

  function cleanName(s) { return String(s || '').replace(/\s+/g, ' ').trim(); }
  function getName() { try { return localStorage.getItem(NAME_KEY) || ''; } catch (e) { return ''; } }
  function setName(n) { try { localStorage.setItem(NAME_KEY, n); } catch (e) {} }
  function solvedKey(n) { return 'ctf-solved-v2:' + n.toLowerCase(); }
  function load(n) {
    try { return JSON.parse(localStorage.getItem(solvedKey(n)) || '{}'); } catch (e) { return {}; }
  }
  function save(n, obj) {
    try { localStorage.setItem(solvedKey(n), JSON.stringify(obj)); } catch (e) {}
  }

  var LEGACY_KEY = 'ctf-solved-v1'; // what the first version of the site saved in the browser
  function legacyIds() {
    try {
      var o = JSON.parse(localStorage.getItem(LEGACY_KEY) || '{}');
      return Object.keys(o).filter(function (k) { return o[k]; });
    } catch (e) { return []; }
  }

  var player = getName();
  var solved = player ? load(player) : {};

  function render() {
    var n = 0;
    entries.forEach(function (entry) {
      var ok = !!solved[entry.dataset.id];
      if (ok) n++;
      entry.classList.toggle('solved', ok);
      entry.querySelector('.entry-status').textContent = ok ? 'solved' : '';
    });
    progress.textContent = n + ' of ' + entries.length + ' solved';
  }

  // one-time: move solves saved by the old site in this browser onto the typed name
  function migrate(done) {
    var ids = legacyIds();
    if (!player || !ids.length) return done();
    fetch('/api/migrate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ player: player, ids: ids })
    }).then(function (r) { return r.json(); }).then(function (j) {
      // 403 = import closed by the organizer; either way stop retrying
      if (j && (j.ok || j.error === 'import is closed')) {
        try { localStorage.removeItem(LEGACY_KEY); } catch (e) {}
      }
    }).catch(function () {}).then(done);
  }

  // pull this player's solves from the server (works on any device with the same name)
  function sync() {
    if (!player) return;
    fetch('/api/scoreboard?player=' + encodeURIComponent(player))
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (!j || !j.solved) return;
        j.solved.forEach(function (id) { solved[id] = true; });
        save(player, solved);
        render();
      }).catch(function () {});
  }

  function showName() {
    nameInput.value = player;
    var old = legacyIds().length;
    nameMsg.textContent = player ? 'Playing as ' + player + '. Change it any time.'
      : old ? 'Enter a name and your ' + old + ' earlier solve' + (old > 1 ? 's' : '') + ' will be added to the scoreboard.'
      : 'Enter a name so your solves show up on the scoreboard.';
  }

  bar.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var n = cleanName(nameInput.value);
    if (!NAME_RE.test(n)) {
      nameMsg.textContent = 'Use 2-24 letters, numbers, spaces, - _ or .';
      return;
    }
    player = n;
    setName(n);
    solved = load(n);
    render();
    migrate(function () { showName(); sync(); });
  });

  // open / close a challenge
  document.querySelectorAll('.entry-head').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var entry = btn.closest('.entry');
      var isOpen = entry.classList.contains('open');
      entry.classList.toggle('open', !isOpen);
      btn.setAttribute('aria-expanded', String(!isOpen));
    });
  });

  // live pwn target, taken from config.js
  var cfg = window.CTF_CONFIG || {};
  var pwn = document.querySelector('[data-pwn-live]');
  if (pwn && cfg.pwnHost) pwn.textContent = 'nc ' + cfg.pwnHost + ' ' + (cfg.pwnPort || 1337);

  // flag submission: checked on the server, so no flag ever ships in this file
  document.querySelectorAll('.flag-form').forEach(function (form) {
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var id = form.dataset.id;
      var input = form.querySelector('input');
      var btn = form.querySelector('button');
      var out = form.querySelector('.result');
      var flag = input.value.trim();
      if (!flag) return;
      if (!player) {
        out.className = 'result bad';
        out.textContent = 'Enter your name at the top of the page first.';
        nameInput.focus();
        return;
      }
      btn.disabled = true;
      out.className = 'result';
      out.textContent = 'Checking…';
      fetch('/api/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id: id, flag: flag, player: player })
      }).then(function (r) {
        return r.json().then(function (j) { return { status: r.status, body: j }; });
      }).then(function (res) {
        if (res.body && res.body.ok) {
          out.className = 'result ok';
          out.textContent = res.body.saved === false
            ? 'Correct, but the scoreboard could not save it. Tell the organizer.'
            : 'Correct. Flag accepted.';
          solved[id] = true;
          save(player, solved);
          render();
          if (window.va) window.va('event', { name: 'flag_solved', data: { challenge: id } });
        } else if (res.status === 200) {
          out.className = 'result bad';
          out.textContent = 'Not the flag. Check your decoding and try again.';
        } else {
          out.className = 'result bad';
          out.textContent = (res.body && res.body.error) || 'The flag checker had a problem. Try again.';
        }
      }).catch(function () {
        out.className = 'result bad';
        out.textContent = 'Could not reach the flag checker. Check your connection and try again.';
      }).then(function () { btn.disabled = false; });
    });
  });

  showName();
  render();
  migrate(sync);
})();
