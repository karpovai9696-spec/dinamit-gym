<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#F6F4F0">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'none'; frame-src 'none'; base-uri 'none'; form-action 'none'">
<title>${title} — Dynamite Gym</title>
<meta name="description" content="${description}">
<link rel="canonical" href="${canonical}">
<style>
  :root { --bg:#DFDBD4; --text:#17130F; --muted:#5A5652; --accent:#C0241C; --hairline:rgba(23,19,15,.16); --card:#EAE5DE; }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--text);
    font: 16px/1.65 'Golos Text', 'Segoe UI', Arial, sans-serif; }
  .wrap { max-width: 840px; margin: 0 auto; padding: 0 20px; }
  header.top { display:flex; align-items:center; justify-content:space-between; gap:16px;
    padding:18px 0; border-bottom:1px solid var(--hairline); }
  header.top .brand { display:flex; align-items:center; gap:10px; font-weight:700; letter-spacing:-.01em;
    text-transform:uppercase; font-size:30px; line-height:1; }
  header.top img { height:40px; width:auto; display:block; }
  a { color:var(--accent); }
  a:hover { text-decoration:none; }
  a[href^="tel:"], a[href^="mailto:"] { white-space:nowrap; }
  .back { font-size:14px; text-decoration:none; color:var(--muted); }
  main { padding: 26px 0 10px; }
  h1 { font-size: clamp(24px, 3.4vw, 34px); line-height:1.15; margin:0 0 8px; letter-spacing:.01em; }
  h2 { font-size:19px; line-height:1.3; margin:28px 0 8px; }
  p, li { color:var(--text); }
  ul { padding-left: 22px; }
  li { margin: 4px 0; }
  .meta { color:var(--muted); font-size:13px; margin:0 0 18px; }
  .note { margin-top:22px; padding:14px 16px; background:var(--card); border:1px solid var(--hairline); border-radius:10px; }
  .note p { margin:0 0 6px; }
  .note p:last-child { margin:0; }
  table { width:100%; border-collapse:collapse; margin:10px 0 6px; font-size:15px; }
  th, td { text-align:left; padding:8px 10px; border-bottom:1px solid var(--hairline); vertical-align:top; }
  th { color:var(--muted); font-weight:600; }
  footer { margin-top:34px; padding:20px 0 34px; border-top:1px solid var(--hairline); color:var(--muted); font-size:14px; }
  footer p { margin:0 0 6px; }
  footer nav { display:flex; flex-wrap:wrap; gap:6px 14px; margin-top:8px; }
  @media (max-width:600px) { header.top img { height:32px; } main { padding-top:20px; } }
</style>
</head>
<body>
<div class="wrap">
  <header class="top">
    <span class="brand"><img src="assets/brand/logo-on-light.png" alt="Dynamite Gym" width="128" height="113" decoding="async">Dynamite Gym</span>
    <a class="back" href="index.html">← На сайт</a>
  </header>
  <main>
    <h1>${title}</h1>
    <p class="meta">Обновлено: ${updated}</p>
    ${body}
  </main>
  <footer>
    <p>${operatorLine}</p>
    <p>${contactsLine}</p>
    <nav>
      <a href="privacy.html">Политика обработки персональных данных</a>
      <a href="cookies.html">Политика cookie</a>
      <a href="index.html">Главная</a>
    </nav>
  </footer>
</div>
</body>
</html>
