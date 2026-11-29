<!doctype html>
<html lang="ru">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta name="theme-color" content="#17130F" />
<title>${name} — тренер Dynamite Gym, Казань</title>
<meta name="description" content="${name} — тренер тренажёрного зала Dynamite Gym на Ямашева, 71А в Казани. Записаться на тренировку: ${phoneDisplay}." />
<link rel="canonical" href="https://karpovai9696-spec.github.io/dinamit-gym/trainer-${slug}.html" />
<meta property="og:type" content="profile" />
<meta property="og:site_name" content="Dynamite Gym" />
<meta property="og:locale" content="ru_RU" />
<meta property="og:title" content="${name} — тренер Dynamite Gym" />
<meta property="og:description" content="Тренер зала Dynamite Gym на Ямашева, 71А в Казани. Первая тренировка бесплатно." />
<meta property="og:url" content="https://karpovai9696-spec.github.io/dinamit-gym/trainer-${slug}.html" />
<meta property="og:image" content="https://karpovai9696-spec.github.io/dinamit-gym/assets/trainers/${slug}.webp" />
<script type="application/ld+json">{"@context":"https://schema.org","@type":"Person","name":"${jsonName}","jobTitle":"Тренер","image":"https://karpovai9696-spec.github.io/dinamit-gym/assets/trainers/${slug}.webp","url":"https://karpovai9696-spec.github.io/dinamit-gym/trainer-${slug}.html","worksFor":{"@type":"HealthClub","name":"Dynamite Gym","telephone":"${schemaPhone}","address":{"@type":"PostalAddress","streetAddress":"${jsonStreet}","addressLocality":"Казань","addressCountry":"RU"}}}</script>
<script>
  (function () {
    var root = document.documentElement;
    var saved = null;
    try { saved = localStorage.getItem('dinamite-theme') || localStorage.getItem('dinamit-theme'); } catch (e) {}
    var manual = saved === 'light' || saved === 'dark';
    var system = window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
    root.setAttribute('data-theme', manual ? saved : system);
  })();
</script>
<style>
  :root {
    color-scheme: dark;
    --bg: #17130F; --surface: #241E1A; --raised: #3A322C; --hairline: #453C35;
    --text: #F6F4F0; --muted: #B3ABA4; --accent: #FF6A58; --accent-ink: #FF6A58;
    --on-accent: #17130F; --field-border: #7A736C;
    --font-display: 'Russo One', 'Arial Narrow', sans-serif;
    --font-text: 'Golos Text', 'Segoe UI', sans-serif;
    --font-mono: 'JetBrains Mono', 'Consolas', monospace;
    --radius: 12px; --radius-sm: 2px;
  }
  [data-theme="light"] {
    color-scheme: light;
    --bg: #F6F4F0; --surface: #E2DED7; --raised: #D3CDC4; --hairline: #D3CDC4;
    --text: #17130F; --muted: #5A5652; --accent: #C0241C; --accent-ink: #A81F18;
    --on-accent: #FFFFFF; --field-border: #7A736C;
  }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    background: var(--bg); color: var(--text); font-family: var(--font-text);
    font-size: 16px; line-height: 1.6; -webkit-font-smoothing: antialiased;
  }
  ::selection { background: var(--accent); color: var(--bg); }
  .wrap { max-width: 1040px; margin: 0 auto; padding: 0 24px; }
  header { border-bottom: 1px solid var(--hairline); }
  .head { display: flex; align-items: center; gap: 24px; height: 72px; }
  .logo { display: flex; align-items: center; gap: 10px; text-decoration: none; color: var(--text); }
  .logo-mark { width: 12px; height: 12px; background: var(--accent); border-radius: 3px; }
  .logo-text { font-family: var(--font-display); font-size: 19px; letter-spacing: .08em; }
  .head a.tel { margin-left: auto; color: var(--text); text-decoration: none; font-weight: 800; font-size: 15px; }
  main { padding: 40px 0 72px; }
  .back { display: inline-block; color: var(--muted); text-decoration: none; font-size: 14px; margin-bottom: 28px; }
  .back:hover { color: var(--text); }
  .card { display: grid; grid-template-columns: 1fr 1.25fr; gap: 40px; align-items: start; }
  .photo { border-radius: var(--radius); overflow: hidden; border: 1px solid var(--hairline); background: var(--surface); }
  .photo img { display: block; width: 100%; height: auto; }
  .role { font-family: var(--font-mono); font-size: 12px; letter-spacing: .14em; text-transform: uppercase; color: var(--accent-ink); }
  h1 { font-family: var(--font-display); font-weight: 400; font-size: clamp(28px, 4vw, 44px); line-height: 1.05; text-transform: uppercase; margin: 10px 0 18px; }
  .lead { color: var(--muted); margin-bottom: 28px; }
  dl { display: grid; gap: 0; border-top: 1px solid var(--hairline); margin-bottom: 28px; }
  .row { display: grid; grid-template-columns: 160px 1fr; gap: 16px; padding: 14px 0; border-bottom: 1px solid var(--hairline); }
  dt { font-family: var(--font-mono); font-size: 11px; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); padding-top: 3px; }
  dd { color: var(--text); }
  dd span { color: var(--muted); }
  .actions { display: flex; flex-wrap: wrap; gap: 12px; }
  .btn {
    display: inline-flex; align-items: center; justify-content: center; min-height: 52px; padding: 14px 28px;
    font-family: var(--font-display); font-size: 15px; letter-spacing: .05em; text-transform: uppercase;
    text-decoration: none; border: 2px solid transparent; border-radius: 2px;
    background: var(--accent); color: var(--on-accent); transition: background .2s, transform .2s;
  }
  .btn:hover { background: var(--accent-ink); transform: translateY(-1px); }
  .btn-outline { background: none; border-color: var(--hairline); color: var(--text); }
  .btn-outline:hover { border-color: var(--muted); background: none; }
  footer { border-top: 1px solid var(--hairline); padding: 24px 0; color: var(--muted); font-size: 13px; }
  footer a { color: var(--muted); text-decoration: none; }
  footer a:hover { color: var(--accent); }
  .foot-legal { margin-top: 8px; display: flex; flex-wrap: wrap; gap: 6px 16px; }
  .cookie { position: fixed; left: 0; right: 0; bottom: 0; z-index: 70;
    display: flex; gap: 14px; align-items: center; justify-content: space-between; flex-wrap: wrap;
    padding: 12px 20px; background: var(--surface); border-top: 1px solid var(--hairline); }
  .cookie p { margin: 0; font-size: 13px; color: var(--text-soft); max-width: 720px; }
  .cookie a { color: var(--accent); font-size: 13px; }
  @media (max-width: 720px) { .cookie { flex-direction: column; align-items: flex-start; }
    .cookie .btn { width: 100%; } }
  @media (max-width: 760px) {
    .card { grid-template-columns: 1fr; gap: 24px; }
    .head { height: 60px; }
    .head a.tel { display: none; }
    .row { grid-template-columns: 1fr; gap: 4px; }
  }
</style>
</head>
<body>
<header>
  <div class="wrap head">
    <a class="logo" href="index.html"><span class="logo-mark" aria-hidden="true"></span><span class="logo-text">DYNAMITE GYM</span></a>
    <a class="tel" href="tel:${phoneHref}">${phoneDisplay}</a>
  </div>
</header>
<main>
  <div class="wrap">
    <a class="back" href="index.html#coaches">← Все тренеры</a>
    <div class="card">
      <div class="photo">
        <img src="assets/trainers/${slug}.webp" alt="${name} — тренер Dynamite Gym" width="480" height="640" loading="eager" fetchpriority="high" decoding="async" onerror="this.onerror=null;this.src='assets/trainers/${slug}.jpg'" />
      </div>
      <div>
        <p class="role">${role} · Dynamite Gym</p>
        <h1>${name}</h1>
        <p class="lead">Тренирует в зале на Ямашева, 71А. Первая тренировка — бесплатно, перчатки в аренду — 0 ₽.</p>
        <dl>
          <div class="row"><dt>Направления</dt><dd><span>тренажёрный зал, групповые программы</span></dd></div>
        </dl>
        <div class="actions">
          <a class="btn" href="index.html#lead">Записаться на тренировку</a>
          <a class="btn btn-outline" href="tel:${phoneHref}">Позвонить</a>
        </div>
      </div>
    </div>
  </div>
</main>
<footer>
  <div class="wrap">${footer}</div>
  <div class="wrap foot-legal">
    <a href="privacy.html">Политика обработки персональных данных</a>
    <a href="cookies.html">Политика cookie</a>
  </div>
</footer>

<aside class="cookie" id="cookieBar" hidden aria-label="Уведомление о cookie">
  <p>Мы используем cookie и локальное хранилище: тему оформления и отметку о согласии.
    Рекламных трекеров нет. <a href="cookies.html">Политика cookie</a></p>
  <button class="btn btn-outline" type="button" id="cookieOk">Хорошо, принимаю</button>
</aside>
<script>
  (function () {
    var bar = document.getElementById('cookieBar');
    try { if (!localStorage.getItem('dg_cookie_ok')) bar.hidden = false; } catch (e) {}
    document.getElementById('cookieOk').addEventListener('click', function () {
      try { localStorage.setItem('dg_cookie_ok', '1'); } catch (e) {}
      bar.hidden = true;
    });
  })();
</script>
</body>
</html>
