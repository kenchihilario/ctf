(function () {
  var STORE = 'ctf-solved-v1';
  var entries = Array.prototype.slice.call(document.querySelectorAll('.entry'));
  var progress = document.getElementById('progress');

  function load() {
    try { return JSON.parse(localStorage.getItem(STORE) || '{}'); } catch (e) { return {}; }
  }
  function save(obj) {
    try { localStorage.setItem(STORE, JSON.stringify(obj)); } catch (e) {}
  }
  var solved = load();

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
      btn.disabled = true;
      out.className = 'result';
      out.textContent = 'Checking…';
      fetch('/api/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id: id, flag: flag })
      }).then(function (r) {
        return r.json().then(function (j) { return { status: r.status, body: j }; });
      }).then(function (res) {
        if (res.body && res.body.ok) {
          out.className = 'result ok';
          out.textContent = 'Correct. Flag accepted.';
          solved[id] = true;
          save(solved);
          render();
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

  render();
})();
