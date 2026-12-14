<!doctype html>
<html lang="ru">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta name="theme-color" content="#F4F2EE" />
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; frame-src 'none'; connect-src 'self'; form-action 'self'; base-uri 'self'; object-src 'none'">
<title>${name} — тренер Dynamite Gym, Казань</title>
<meta name="description" content="${metaDescription}" />
<link rel="canonical" href="https://karpovai9696-spec.github.io/dinamit-gym/trainer-${slug}.html" />
<meta property="og:type" content="profile" />
<meta property="og:site_name" content="Dynamite Gym" />
<meta property="og:locale" content="ru_RU" />
<meta property="og:title" content="${name} — тренер Dynamite Gym" />
<meta property="og:description" content="${ogDescription}" />
<meta property="og:url" content="https://karpovai9696-spec.github.io/dinamit-gym/trainer-${slug}.html" />
<meta property="og:image" content="https://karpovai9696-spec.github.io/dinamit-gym/assets/trainers/${slug}.webp" />
${fontpreload}
<script type="application/ld+json">${personLd}</script>
<script type="application/ld+json">${breadcrumbsLd}</script>
<script>
  (function () {
    var root = document.documentElement;
    var saved = null;
    try { saved = localStorage.getItem('dinamit-theme'); } catch (e) {}
    var manual = saved === 'light' || saved === 'dark';
    root.setAttribute('data-theme', manual ? saved : 'light');
  })();
</script>
<style>
  ${fontfaces}
  ${themecss}
  * { margin: 0; padding: 0; box-sizing: border-box; }
  [hidden] { display: none !important; }
  body {
    background: var(--bg); color: var(--text); font-family: var(--font-text);
    font-size: 16px; line-height: 1.6; -webkit-font-smoothing: antialiased;
  }
  ::selection { background: var(--accent); color: var(--bg); }
  .wrap { max-width: 1040px; margin: 0 auto; padding: 0 24px; }
  header { border-bottom: 1px solid var(--hairline); }
  .head { display: flex; align-items: center; gap: 20px; min-height: 72px; flex-wrap: wrap; padding: 8px 0; }
  .logo { display: flex; align-items: center; gap: 10px; text-decoration: none; color: var(--text); }
  .logo-img { height: var(--logo-height, 40px); width: auto; display: none; }
  .logo-img--on-dark { display: block; }
  [data-theme="light"] .logo-img--on-dark { display: none; }
  [data-theme="light"] .logo-img--on-light { display: block; }
  .logo-text { font-family: var(--font-display); font-size: var(--logo-height, 40px);
    line-height: .82; letter-spacing: -.02em; text-transform: uppercase; }
  @media (max-width: 1200px) { .logo-text { font-size: 28px; } .head .tel { font-size: 13px; } }
  @media (max-width: 860px) { .logo-text { font-size: 23px; line-height: .9; } }
  .head a.tel { margin-left: auto; color: var(--text); text-decoration: none; font-weight: 800; font-size: 15px; }
  .theme-toggle { display: inline-flex; align-items: center; justify-content: center; width: 44px; height: 44px;
    border: 1px solid var(--hairline); border-radius: var(--radius-sm); background: none; color: var(--text); cursor: pointer; }
  main { padding: 28px 0 64px; }
  .crumbs { color: var(--muted); font-size: 13px; margin-bottom: 22px; }
  .crumbs a { color: var(--muted); text-decoration: none; }
  .crumbs a:hover { color: var(--accent); }
  .hero { display: grid; grid-template-columns: 380px minmax(0, 1fr); gap: 48px; align-items: start; }
  .photo { border-radius: var(--radius); overflow: hidden; border: 1px solid var(--hairline); background: var(--surface); }
  .photo img { display: block; width: 100%; height: auto; filter: grayscale(100%) contrast(1.04); }
  .photo--empty { aspect-ratio: 3 / 4; display: flex; align-items: center; justify-content: center; }
  .photo .coach-initials { font-family: var(--font-display); font-size: 64px; letter-spacing: .04em;
    color: var(--muted); text-transform: uppercase; }
  .role { font-family: var(--font-mono); font-size: 12px; letter-spacing: .14em; text-transform: uppercase; color: var(--accent-ink); }
  h1 { font-family: var(--font-display); font-weight: 400; font-size: clamp(28px, 4vw, 44px); line-height: 1.05; text-transform: uppercase; margin: 10px 0 18px; }
  .facts { display: grid; gap: 0; border-top: 1px solid var(--hairline); margin: 0 0 22px; }
  .fact { display: grid; grid-template-columns: 150px 1fr; gap: 14px; padding: 12px 0; border-bottom: 1px solid var(--hairline); }
  .fact dt { font-family: var(--font-mono); font-size: 11px; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); padding-top: 3px; }
  .fact dd { color: var(--text); margin: 0; }
  .fact dd .fact-line { display: block; margin-bottom: 4px; }
  .fact dd .fact-line:last-child { margin-bottom: 0; }
  .offer { display: inline-flex; align-items: center; gap: 8px; margin: 0 0 18px;
    padding: 8px 12px; border-radius: 10px; background: rgba(255, 106, 88, .14);
    color: var(--accent); font-size: 13px; font-weight: 600; line-height: 1.3; }
  .offer::before { content: ''; width: 7px; height: 7px; border-radius: 50%;
    background: currentColor; flex: none; }
  .actions { margin-bottom: 24px; }
  .actions { display: flex; flex-wrap: wrap; gap: 12px; }
  .btn { display: inline-flex; align-items: center; justify-content: center; min-height: 52px; padding: 14px 26px;
    font-family: var(--font-display); font-size: 14px; letter-spacing: .05em; text-transform: uppercase;
    text-decoration: none; border: 2px solid transparent; border-radius: var(--radius-sm);
    background: var(--accent); color: var(--on-accent); transition: background .2s, transform .2s; }
  .btn:hover { background: var(--accent-ink); transform: translateY(-1px); }
  .btn-outline { background: none; border-color: var(--hairline); color: var(--text); }
  .btn-outline:hover { border-color: var(--muted); background: none; }
  .hint { color: var(--muted); font-size: 13px; margin-top: 14px; }
  .sections { margin-top: 52px; display: grid; gap: 36px; }
  section h2 { font-family: var(--font-display); font-weight: 400; font-size: 22px; letter-spacing: .03em; text-transform: uppercase; margin-bottom: 12px; }
  section p { margin: 0 0 10px; }
  .chips { display: flex; flex-wrap: wrap; gap: 8px; }
  .chip { border: 1px solid var(--hairline); border-radius: 2px; padding: 6px 12px; font-size: 14px; color: var(--text-soft); }
  .specialties-grid { display: grid; grid-template-columns: minmax(0, .9fr) minmax(0, 1.1fr);
    gap: 24px; align-items: start; max-width: 860px; }
  ul.list { list-style: none; display: grid; gap: 8px; }
  ul.list li { padding-left: 18px; position: relative; }
  ul.list li::before { content: ''; position: absolute; left: 0; top: .62em; width: 7px; height: 7px; background: var(--accent); border-radius: 2px; }
  .reviews { display: grid; gap: 14px; }
  .review { border: 1px solid var(--hairline); border-radius: var(--radius); padding: 16px 18px; background: var(--surface); }
  .review-head { display: flex; flex-wrap: wrap; gap: 10px; align-items: baseline; margin-bottom: 6px; }
  .review-name { font-weight: 700; }
  .review-date { color: var(--muted); font-size: 12px; font-family: var(--font-mono); }
  .stars { color: var(--accent); letter-spacing: 2px; font-size: 13px; }
  .contacts { border-top: 1px solid var(--hairline); padding-top: 22px; display: flex; flex-wrap: wrap; gap: 14px 28px; align-items: center; }
  .contacts a { color: var(--text); text-decoration: none; font-weight: 700; }
  .contacts a:hover { color: var(--accent); }
  .contacts .muted { color: var(--muted); font-size: 14px; }
  footer { border-top: 1px solid var(--hairline); padding: 24px 0; color: var(--muted); font-size: 13px; }
  footer a { color: var(--muted); text-decoration: none; }
  footer a:hover { color: var(--accent); }
  .foot-legal { margin-top: 8px; display: flex; flex-wrap: wrap; gap: 6px 16px; }
  .cookie { position: fixed; left: 0; right: 0; bottom: 0; z-index: 70;
    display: flex; gap: 14px; align-items: center; justify-content: space-between; flex-wrap: wrap;
    padding: 12px 20px; background: var(--surface); border-top: 1px solid var(--hairline); }
  .cookie p { margin: 0; font-size: 13px; color: var(--text-soft); max-width: 720px; }
  .cookie a { color: var(--accent); font-size: 13px; }
  @media (max-width: 760px) {
    .hero { grid-template-columns: 1fr; gap: 24px; }
    .head { min-height: 60px; }
    .head a.tel { display: none; }
    .fact { grid-template-columns: 1fr; gap: 4px; }
    .cookie { flex-direction: column; align-items: flex-start; }
    .cookie .btn { width: 100%; }
  }

  /* ===== iOS-слой страницы тренера ===== */
  :root { --r-sm: 14px; --r-md: 20px; --r-lg: 26px; --r-pill: 999px;
    --sans: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text',
      'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; }
  body { font-family: var(--sans); letter-spacing: -0.01em; -webkit-font-smoothing: antialiased; }
  .header { background: rgba(23, 19, 15, .72); border-bottom: 1px solid rgba(246, 244, 240, .08); }
  @supports ((backdrop-filter: blur(1px))) {
    .header { -webkit-backdrop-filter: blur(24px) saturate(180%); backdrop-filter: blur(24px) saturate(180%); }
  }
  h1 { font-family: var(--sans); text-transform: none; font-weight: 800;
    letter-spacing: -0.03em; line-height: 1.05; font-size: clamp(30px, 4.6vw, 52px); }
  .role { display: inline-flex; align-items: center; padding: 5px 12px;
    border: 1px solid rgba(246, 244, 240, .12); border-radius: var(--r-pill);
    background: rgba(255, 106, 88, .10); font-family: var(--sans);
    font-size: 12px; letter-spacing: 0.02em; text-transform: none; }
  .photo { border-radius: var(--r-lg); border: 1px solid rgba(246, 244, 240, .10);
    background: rgba(36, 30, 26, .72); box-shadow: 0 18px 44px rgba(0, 0, 0, .28); }
  .facts { border: 1px solid rgba(246, 244, 240, .10); border-radius: var(--r-lg);
    background: rgba(36, 30, 26, .66); padding: 6px 18px; }
  .fact { border-color: rgba(246, 244, 240, .08); }
  .fact dt { font-family: var(--sans); font-size: 12px; letter-spacing: 0.02em; text-transform: none; }
  .btn { border-radius: var(--r-pill); min-height: 48px; font-family: var(--sans);
    text-transform: none; letter-spacing: -0.01em; font-weight: 600; }
  .btn-outline { background: rgba(246, 244, 240, .04); border-color: rgba(246, 244, 240, .12); }
  section h2 { font-family: var(--sans); text-transform: none; font-weight: 700;
    letter-spacing: -0.02em; }
  .chip { border-radius: var(--r-pill); background: rgba(246, 244, 240, .05);
    border-color: rgba(246, 244, 240, .12); font-size: 14px; }
  .review { border-radius: var(--r-md); background: rgba(36, 30, 26, .66);
    border-color: rgba(246, 244, 240, .10); }
  .contacts { border-top-color: rgba(246, 244, 240, .10); }
  .crumbs { font-family: var(--sans); }
  footer { border-top-color: rgba(246, 244, 240, .10); }
  @supports ((backdrop-filter: blur(1px))) {
    .facts, .review, .photo { -webkit-backdrop-filter: blur(16px) saturate(150%);
      backdrop-filter: blur(16px) saturate(150%); }
  }

  /* ---------- Светлая тема: карточка фактов и поверхности ---------- */
  [data-theme="light"] .facts { background: #FFFFFF; border-color: rgba(23, 19, 15, .08);
    box-shadow: 0 12px 32px rgba(23, 19, 15, .05); }
  [data-theme="light"] .fact { border-color: rgba(23, 19, 15, .06); }
  [data-theme="dark"] .fact dt { color: #C9C2BA; }
  [data-theme="light"] .fact dt { color: #75706B; font-weight: 500; }
  [data-theme="light"] .photo { background: #FFFFFF; border-color: rgba(23, 19, 15, .08);
    box-shadow: 0 18px 44px rgba(23, 19, 15, .10); }
  [data-theme="light"] .role { background: rgba(226, 58, 46, .07);
    border-color: rgba(226, 58, 46, .18); color: #A93220; }
  [data-theme="light"] .btn-outline { background: #FFFFFF; border-color: rgba(23, 19, 15, .16); }
  [data-theme="light"] .chip { background: #FFFFFF; border-color: rgba(23, 19, 15, .12); }
  [data-theme="light"] .review { background: #FFFFFF; border-color: rgba(23, 19, 15, .08); }
  [data-theme="light"] header { background: rgba(246, 244, 240, .84);
    border-bottom-color: rgba(23, 19, 15, .08); }
  [data-theme="light"] .offer { background: rgba(226, 58, 46, .07); color: #A93220; }

  /* ---------- Телефон: фото ниже, липкая запись ---------- */
  .mobile-cta { display: none; }
  @media (max-width: 760px) {
    .hero { grid-template-columns: 1fr; gap: 20px; }
    .photo img { width: 100%; height: 340px; object-fit: cover; object-position: top; }
    .offer { font-size: 12px; }
    .actions .btn { flex: 1 1 100%; }
    .specialties-grid { grid-template-columns: 1fr; gap: 18px; }
    body { padding-bottom: calc(84px + env(safe-area-inset-bottom)); }
    .mobile-cta { display: flex; position: fixed; left: 0; right: 0; bottom: 0; z-index: 60;
      gap: 8px; padding: 10px 14px calc(10px + env(safe-area-inset-bottom));
      background: rgba(23, 19, 15, .88); border-top: 1px solid rgba(246, 244, 240, .12);
      -webkit-backdrop-filter: blur(18px) saturate(160%);
      backdrop-filter: blur(18px) saturate(160%); }
    .mobile-cta .btn { flex: 1; min-height: 52px; }
    .mobile-cta .btn-outline { flex: none; width: 52px; padding: 0; }
    [data-theme="light"] .mobile-cta { background: rgba(246, 244, 240, .92);
      border-top-color: rgba(23, 19, 15, .08); }
    .cookie { bottom: calc(84px + env(safe-area-inset-bottom)); }
  }


  /* ==========================================================================
     EDITORIAL LAYER страницы тренера
     ========================================================================== */
  :root { --ed-red: #E23A2E; --ed-ink: #111111; --ed-paper: #F6F4F0; }
  body { background: var(--bg); }
  header { background: var(--bg); border-bottom: 1px solid var(--hairline); }
  .head { min-height: 76px; }
  .crumbs { font-family: var(--font-mono); font-size: 12px; letter-spacing: .09em;
    text-transform: uppercase; color: var(--muted); }
  .crumbs a { color: var(--muted); }
  .crumbs a:hover { color: var(--ed-red); }

  .hero { grid-template-columns: 380px minmax(0, 1fr); gap: 56px; align-items: start; }
  .photo { position: relative; overflow: visible; border-radius: 0; border: 0;
    background: none; box-shadow: none; }
  @supports ((backdrop-filter: blur(1px))) { .photo { backdrop-filter: none; } }
  .photo::before { content: ''; position: absolute; inset: 24px -20px -20px 24px;
    background: var(--ed-red); z-index: 0; }
  .photo--empty::before { display: none; }
  .photo--empty, [data-theme="light"] .photo--empty { background: var(--ed-ink); border: 0; }
  .photo--empty .coach-initials { color: var(--ed-paper); font-size: clamp(72px, 9vw, 132px);
    font-family: var(--font-display); letter-spacing: 0; }
  .photo picture, .photo img { position: relative; z-index: 1; display: block; }
  .photo img { filter: grayscale(1) contrast(1.04); }

  .role { font-family: var(--font-mono); font-size: 12px; letter-spacing: .1em;
    text-transform: uppercase; color: var(--ed-red); background: none; border: 0;
    border-radius: 0; padding: 0; }
  h1 { font-family: var(--font-display); font-weight: 700; text-transform: uppercase;
    font-size: clamp(44px, 6vw, 96px); line-height: .9; letter-spacing: -.01em; margin: 10px 0 16px; }
  .offer { font-family: var(--font-mono); font-size: 12px; letter-spacing: .05em;
    text-transform: uppercase; background: rgba(226, 58, 46, .1); color: #A93220;
    border-radius: 0; padding: 9px 12px; }
  [data-theme="dark"] .offer { background: rgba(255, 106, 88, .14); color: var(--accent); }

  .btn { border-radius: 0; background: var(--ed-ink); color: var(--ed-paper);
    border-color: var(--ed-ink); font-family: var(--font-mono); font-size: 12px;
    letter-spacing: .1em; text-transform: uppercase; font-weight: 500; min-height: 52px; }
  .btn:hover { background: var(--ed-red); border-color: var(--ed-red); color: #fff; }
  .btn-outline { background: none; color: var(--text); border-color: var(--text); }
  .btn-outline:hover { background: none; border-color: var(--ed-red); color: var(--ed-red); }

  .facts { border: 1px solid var(--hairline); border-radius: 0; background: var(--surface);
    box-shadow: none; padding: 6px 18px; }
  [data-theme="light"] .facts { background: #FFFFFF; }
  .fact { border-color: var(--hairline); }
  .fact dt { font-family: var(--font-mono); font-size: 12px; letter-spacing: .09em;
    text-transform: uppercase; color: var(--muted); }
  .fact dd { font-size: 15px; }

  section h2 { font-family: var(--font-display); text-transform: uppercase; font-weight: 700;
    font-size: clamp(28px, 3.2vw, 46px); line-height: .95; letter-spacing: -.01em; }
  .specialties-grid { gap: 32px; max-width: 900px; }
  .chip { border-radius: 0; background: none; border-color: var(--hairline); font-size: 13px;
    font-family: var(--font-mono); text-transform: uppercase; letter-spacing: .04em; }
  ul.list li::before { background: var(--ed-red); border-radius: 0; }
  .review { border-radius: 0; background: var(--surface); }

  footer { background: var(--ed-ink); color: var(--ed-paper); padding: 34px 0 24px; }
  footer a { color: rgba(246, 244, 240, .62); }
  footer a:hover { color: var(--ed-red); }
  footer .muted { color: rgba(246, 244, 240, .62); }

  .mobile-cta { background: var(--ed-ink); border-top: 1px solid rgba(255, 255, 255, .12); }
  .mobile-cta .btn { border-radius: 0; }
  [data-theme="light"] .mobile-cta { background: var(--ed-ink); border-top-color: rgba(255, 255, 255, .12); }
  [data-theme="light"] .mobile-cta .btn-outline { color: var(--ed-paper); border-color: rgba(255, 255, 255, .3); }

  @media (max-width: 760px) {
    .hero { grid-template-columns: 1fr; gap: 24px; }
    .photo::before { inset: 14px -10px -10px 14px; }
    .photo img { height: 340px; object-fit: cover; object-position: top; }
    h1 { font-size: clamp(40px, 11.5vw, 62px); }
    .actions .btn { flex: 1 1 100%; }
  }

  [data-theme="light"] { --bg: #E4E0DA; --surface: #EDE8E1; --raised: #D6D0C7; --hairline: rgba(23,19,15,.16); }
  [data-theme="light"] header { background: #D7D1C8; }
  [data-theme="light"] .facts { background: var(--surface); box-shadow: none; }
  [data-theme="light"] .chip { background: var(--surface); }
</style>
</head>
<body>
<header>
  <div class="wrap head">
    <a class="logo" href="index.html">${logo}</a>
    <a class="tel" href="tel:${phoneHref}">${phoneDisplay}</a>
    <button class="theme-toggle" id="themeToggle" aria-label="Переключить тему" title="Тема оформления">
      <span aria-hidden="true">◐</span>
    </button>
  </div>
</header>
<main>
  <div class="wrap">
    <nav class="crumbs" aria-label="Хлебные крошки">
      <a href="index.html">Главная</a> / <a href="index.html#coaches">Тренеры</a> / ${name}
    </nav>

    <div class="hero">
      ${photoHtml}
      <div class="intro">
        <p class="role">${tierLine}</p>
        <h1>${name}</h1>
        <p class="offer">Тренировки: ${hoursLine}</p>
        <div class="actions">
          <a class="btn" href="index.html?trainer=${slug}#lead">Записаться к тренеру</a>
          <a class="btn btn-outline" href="tel:${phoneHref}">Позвонить</a>
        </div>
        ${factsHtml}
      </div>
    </div>

    <div class="sections">
      ${bioSection}
      ${profileSection}
      ${specSection}
      ${reviewsSection}
      ${socialsSection}
      <section class="contacts">
        <a href="tel:${phoneHref}">${phoneDisplay}</a>
        <a href="${whatsapp}" target="_blank" rel="noopener">Написать в WhatsApp</a>
        <span class="muted">${addressFull} · ${hoursLine}</span>
      </section>
    </div>
  </div>
</main>

<div class="mobile-cta" aria-label="Записаться к тренеру">
  <a class="btn" href="index.html?trainer=${slug}#lead">Записаться</a>
  <a class="btn btn-outline" href="tel:${phoneHref}" aria-label="Позвонить тренеру">
    <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor"
         stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.6a2 2 0 0 1-.5 2.1L8.1 9.6a16 16 0 0 0 6.3 6.3l1.2-1.2a2 2 0 0 1 2.1-.5c.8.3 1.7.6 2.6.7a2 2 0 0 1 1.7 2Z"/>
    </svg>
  </a>
</div>

<footer>
  <div class="wrap">${footer}</div>
  <div class="wrap foot-legal">
    <a href="privacy.html">Политика обработки персональных данных</a>
    <a href="cookies.html">Политика cookie</a>
    <a href="index.html">На главную</a>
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
    var toggle = document.getElementById('themeToggle');
    toggle.addEventListener('click', function () {
      var root = document.documentElement;
      var next = root.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('dinamit-theme', next); } catch (e) {}
    });
  })();
</script>
</body>
</html>
