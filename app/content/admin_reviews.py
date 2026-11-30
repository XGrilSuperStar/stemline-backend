

ADMIN_REVIEWS_HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Review queue - Stemline101</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Stencil:wght@800&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
  :root {
    --void: #0B0B0D;
    --concrete: #17171A;
    --concrete-hi: #1F2024;
    --line: rgba(216,220,226,0.14);
    --chrome: #D8DCE2;
    --dim: rgba(216,220,226,0.62);
    --ember: #B8562E;
    --amber: #E7A33E;
    --green: #6FA97E;
    --red: #C4453A;
    --glow: #3CFDE0;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--void); color: var(--chrome);
    font-family: 'Inter', system-ui, sans-serif; line-height: 1.5;
    padding: 1.5rem 1.2rem 4rem;
  }
  .wrap { max-width: 760px; margin: 0 auto; }
  a { color: var(--glow); }
  .back { display: inline-block; margin-bottom: 1.4rem; text-decoration: none; font-size: 0.9rem; color: var(--dim); }
  .back:hover { color: var(--chrome); }
  h1 {
    font-family: 'Big Shoulders Stencil', sans-serif; font-weight: 800;
    font-size: clamp(2rem, 6vw, 2.8rem); letter-spacing: 0.02em; line-height: 1.05;
    margin-bottom: 0.3rem;
  }
  .lede { color: var(--dim); font-size: 0.95rem; margin-bottom: 1.6rem; max-width: 56ch; }

  .tabs { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-bottom: 1.2rem; }
  .tab {
    font-family: inherit; font-size: 0.92rem; font-weight: 500; color: var(--dim);
    background: var(--concrete); border: 1px solid var(--line); border-radius: 999px;
    padding: 0.5rem 1rem; cursor: pointer;
  }
  .tab:hover { color: var(--chrome); }
  .tab[aria-selected="true"] { color: #10110f; background: var(--chrome); border-color: var(--chrome); }
  .tab .count { font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; margin-left: 0.4rem; opacity: 0.75; }

  .status { min-height: 1.4rem; margin-bottom: 0.8rem; font-size: 0.9rem; color: var(--green); }
  .status.error { color: var(--red); }

  .review {
    background: var(--concrete); border: 1px solid var(--line);
    border-left: 4px solid var(--amber); border-radius: 4px;
    padding: 1.1rem 1.2rem 1.2rem; margin-bottom: 1rem;
  }
  .review.approved { border-left-color: var(--green); }
  .review.rejected { border-left-color: var(--red); }
  .review-head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.4rem 0.9rem; margin-bottom: 0.6rem; }
  .stars { color: var(--amber); font-size: 1.05rem; letter-spacing: 0.08em; }
  .stars .off { color: rgba(216,220,226,0.25); }
  .name { font-weight: 600; }
  .date { margin-left: auto; font-size: 0.82rem; color: var(--dim); font-family: 'JetBrains Mono', monospace; }
  .comment { white-space: pre-wrap; overflow-wrap: anywhere; max-width: 68ch; margin-bottom: 1rem; }

  label.reply-label { display: block; font-size: 0.85rem; color: var(--dim); margin-bottom: 0.35rem; }
  textarea {
    width: 100%; min-height: 4.2rem; resize: vertical;
    background: var(--void); color: var(--chrome); border: 1px solid var(--line); border-radius: 3px;
    font-family: inherit; font-size: 0.92rem; line-height: 1.45; padding: 0.6rem 0.7rem;
  }
  textarea:focus-visible, button:focus-visible, a:focus-visible { outline: 2px solid var(--glow); outline-offset: 2px; }

  .actions { display: flex; flex-wrap: wrap; gap: 0.6rem; margin-top: 0.8rem; }
  .btn {
    font-family: inherit; font-size: 0.9rem; font-weight: 600; cursor: pointer;
    border-radius: 3px; padding: 0.55rem 1.1rem; border: 1px solid var(--line);
    background: var(--concrete-hi); color: var(--chrome);
  }
  .btn:hover { border-color: var(--chrome); }
  .btn:disabled { opacity: 0.5; cursor: wait; }
  .btn.approve { background: var(--green); border-color: var(--green); color: #0d1a11; }
  .btn.reject { background: transparent; border-color: var(--red); color: #f08a80; }
  .btn.delete { margin-left: auto; background: transparent; border-color: transparent; color: var(--dim); text-decoration: underline; font-weight: 500; }
  .btn.delete:hover { color: var(--red); }

  .empty, .notice {
    background: var(--concrete); border: 1px dashed var(--line); border-radius: 4px;
    padding: 1.6rem 1.3rem; color: var(--dim);
  }
  .notice a { font-weight: 600; }
</style>
</head>
<body>
<div class="wrap">
  <a class="back" href="/">&larr; Back to Stemline101</a>
  <h1>Review queue</h1>
  <p class="lede">New reviews wait here until you approve them. Only approved reviews appear on the public Reviews page.</p>

  <div class="tabs" role="tablist" id="tabs">
    <button class="tab" role="tab" data-tab="pending" aria-selected="true">Pending <span class="count" id="count-pending">0</span></button>
    <button class="tab" role="tab" data-tab="approved" aria-selected="false">Approved <span class="count" id="count-approved">0</span></button>
    <button class="tab" role="tab" data-tab="rejected" aria-selected="false">Rejected <span class="count" id="count-rejected">0</span></button>
  </div>

  <div class="status" id="status" role="status" aria-live="polite"></div>
  <div id="list"></div>
</div>

<script>
(function () {
  var TOKEN = localStorage.getItem('soundlounge101_token');
  var currentTab = 'pending';
  var listEl = document.getElementById('list');
  var statusEl = document.getElementById('status');

  function el(tag, cls, txt) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (txt != null) e.textContent = txt;
    return e;
  }

  function say(msg, isError) {
    statusEl.textContent = msg || '';
    statusEl.className = 'status' + (isError ? ' error' : '');
  }

  function showNotice(html) {
    listEl.innerHTML = '';
    var n = el('div', 'notice');
    n.innerHTML = html;
    listEl.appendChild(n);
  }

  async function api(path, method, body) {
    var sep = path.indexOf('?') === -1 ? '?' : '&';
    var opts = { method: method || 'GET' };
    if (body !== undefined) {
      opts.headers = { 'Content-Type': 'application/json' };
      opts.body = JSON.stringify(body);
    }
    var res = await fetch(path + sep + 'token=' + encodeURIComponent(TOKEN), opts);
    var data = null;
    try { data = await res.json(); } catch (e) {}
    if (!res.ok) {
      var err = new Error((data && typeof data.detail === 'string') ? data.detail : 'Something went wrong.');
      err.status = res.status;
      throw err;
    }
    return data;
  }

  function fmtDate(iso) {
    if (!iso) return '';
    var d = new Date(/(Z|[+-]\d\d:?\d\d)$/.test(iso) ? iso : iso + 'Z');
    return d.toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' }) + ' · ' + d.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' });
  }

  function starsEl(n) {
    var s = el('span', 'stars');
    s.setAttribute('aria-label', n + ' out of 5 stars');
    for (var i = 1; i <= 5; i++) {
      var star = el('span', i <= n ? '' : 'off', '\u2605');
      s.appendChild(star);
    }
    return s;
  }

  function button(label, cls, onClick) {
    var b = el('button', 'btn ' + (cls || ''), label);
    b.type = 'button';
    b.addEventListener('click', onClick);
    return b;
  }

  function card(r) {
    var c = el('article', 'review ' + r.status);
    var head = el('div', 'review-head');
    head.appendChild(starsEl(r.stars));
    head.appendChild(el('span', 'name', r.display_name));
    head.appendChild(el('span', 'date', fmtDate(r.created_at)));
    c.appendChild(head);
    c.appendChild(el('p', 'comment', r.comment));

    var lab = el('label', 'reply-label', 'Your reply. Saved with this review, not sent to the reviewer.');
    var ta = el('textarea');
    ta.id = 'reply-' + r.id;
    ta.maxLength = 2000;
    ta.value = r.admin_reply || '';
    lab.htmlFor = ta.id;
    c.appendChild(lab);
    c.appendChild(ta);

    var actions = el('div', 'actions');
    var all = [];
    function run(btn, label, path, method, withReply, doneMsg) {
      var b = button(label, btn, async function () {
        all.forEach(function (x) { x.disabled = true; });
        say('');
        try {
          await api(path, method, withReply ? { reply: ta.value } : undefined);
          say(doneMsg);
          await load();
        } catch (e) {
          say(e.message, true);
          all.forEach(function (x) { x.disabled = false; });
        }
      });
      all.push(b);
      return b;
    }

    var base = '/api/v1/admin/reviews/' + r.id;
    if (r.status === 'pending') {
      actions.appendChild(run('approve', 'Approve', base + '/approve', 'POST', true, 'Approved. It is now on the public Reviews page.'));
      actions.appendChild(run('reject', 'Reject', base + '/reject', 'POST', true, 'Rejected. It stays here, hidden from the public.'));
    } else if (r.status === 'approved') {
      actions.appendChild(run('', 'Move back to pending', base + '/restore', 'POST', true, 'Moved back to pending. It is no longer public.'));
    } else {
      actions.appendChild(run('', 'Move back to pending', base + '/restore', 'POST', true, 'Moved back to pending.'));
    }
    actions.appendChild(run('', 'Save reply', base + '/reply', 'POST', true, 'Reply saved.'));

    var del = button('Delete forever', 'delete', async function () {
      if (!window.confirm('Delete this review forever? This cannot be undone.')) return;
      all.forEach(function (x) { x.disabled = true; });
      try {
        await api(base, 'DELETE');
        say('Deleted.');
        await load();
      } catch (e) {
        say(e.message, true);
        all.forEach(function (x) { x.disabled = false; });
      }
    });
    all.push(del);
    actions.appendChild(del);

    c.appendChild(actions);
    return c;
  }

  function setCounts(counts) {
    ['pending', 'approved', 'rejected'].forEach(function (k) {
      document.getElementById('count-' + k).textContent = counts[k];
    });
  }

  var EMPTY = {
    pending: 'No pending reviews. New ones show up here as soon as someone submits.',
    approved: 'No approved reviews yet.',
    rejected: 'Nothing rejected.'
  };

  async function load() {
    try {
      var data = await api('/api/v1/admin/reviews?status=' + currentTab);
      setCounts(data.counts);
      listEl.innerHTML = '';
      if (!data.reviews.length) {
        listEl.appendChild(el('div', 'empty', EMPTY[currentTab]));
        return;
      }
      data.reviews.forEach(function (r) { listEl.appendChild(card(r)); });
    } catch (e) {
      if (e.status === 401) {
        showNotice('Your login has expired. <a href="/">Log in on the main site</a>, then reload this page.');
      } else if (e.status === 403) {
        showNotice('This account is not the admin account. <a href="/">Log in as the admin</a> to see the queue.');
      } else {
        showNotice('Could not load reviews: ' + e.message);
      }
    }
  }

  document.querySelectorAll('.tab').forEach(function (t) {
    t.addEventListener('click', function () {
      currentTab = t.dataset.tab;
      document.querySelectorAll('.tab').forEach(function (x) {
        x.setAttribute('aria-selected', x === t ? 'true' : 'false');
      });
      say('');
      load();
    });
  });

  if (!TOKEN) {
    showNotice('You are not logged in here. <a href="/">Log in on the main site</a> with your admin account, then come back to this page.');
  } else {
    load();
  }
})();
</script>
</body>
</html>
"""
