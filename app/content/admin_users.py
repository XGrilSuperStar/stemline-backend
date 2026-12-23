ADMIN_USERS_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Signups - Stemline101</title>
<style>
  body { background:#0B0B0D; color:#D8DCE2; font-family:system-ui,sans-serif; padding:1.5rem 1.2rem; max-width:760px; margin:0 auto; }
  a { color:#3CFDE0; }
  .user { background:#17171A; border-radius:6px; padding:12px 14px; margin-bottom:10px; overflow-wrap:anywhere; }
  .user small { display:block; color:#9a9ea5; }
</style>
</head>
<body>
<a href="/">Back to Stemline101</a> &nbsp;|&nbsp; <a href="/admin/reviews">Reviews</a>
<h1>Signups</h1>
<p id="msg">Loading...</p>
<div id="list"></div>
<script>
(async function () {
  var msg = document.getElementById('msg'), list = document.getElementById('list'), token = null;
  try { token = localStorage.getItem('soundlounge101_token'); } catch (e) {}
  try {
    var res = await fetch('/api/v1/admin/users?token=' + encodeURIComponent(token || ''));
    if (res.status === 401 || res.status === 403) { msg.textContent = 'Log in with your admin account first, then reload.'; return; }
    if (!res.ok) throw new Error();
    var users = (await res.json()).users;
    msg.textContent = users.length + ' accounts, ' + users.filter(function (u) { return u.premium; }).length + ' Premium';
    users.forEach(function (u) {
      var row = document.createElement('div'), name = document.createElement('div'), info = document.createElement('small');
      row.className = 'user';
      name.textContent = u.email;
      info.textContent = [u.username, u.joined ? new Date(u.joined).toLocaleDateString() : null, u.premium ? 'Premium' : 'Free'].filter(Boolean).join(' · ');
      row.append(name, info);
      list.appendChild(row);
    });
  } catch (e) { msg.textContent = 'Could not load the list. Try reloading.'; }
})();
</script>
</body>
</html>
"""
