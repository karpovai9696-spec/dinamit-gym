<!doctype html>
<html lang="ru">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; frame-src 'self' https://yandex.ru https://*.yandex.ru https://www.google.com; connect-src 'self'; form-action 'self'; base-uri 'self'; object-src 'none'">
<meta name="theme-color" content="#F4F2EE" />
<!-- Соцсети и поисковики -->
<meta property="og:type" content="website" />
<meta property="og:site_name" content="Dynamite Gym" />
<meta property="og:locale" content="ru_RU" />
<meta property="og:url" content="https://karpovai9696-spec.github.io/dinamit-gym/" />
<meta property="og:title" content="{{seo.ogTitle}}" />
<meta property="og:description" content="{{seo.ogDescription}}" />
<meta property="og:image" content="https://karpovai9696-spec.github.io/dinamit-gym/assets/og-cover.jpg" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta property="og:image:alt" content="{{seo.ogImageAlt}}" />
<meta name="twitter:card" content="summary_large_image" />
<title>{{seo.title}}</title>
<meta name="description" content="{{seo.description}}" />
<script>
  /* Тема — по настройке браузера. Ручной выбор запоминается и перекрывает систему.
     Скрипт стоит до CSS: страница сразу красится в нужный цвет, без вспышки. */
  (function () {
    var root = document.documentElement;
    var saved = null;
    try { saved = localStorage.getItem('dinamit-theme'); } catch (e) {}
    var manual = saved === 'light' || saved === 'dark';
    root.setAttribute('data-theme', manual ? saved : 'light');
    root.setAttribute('data-theme-source', manual ? 'manual' : 'brand');
    root.classList.add('js');
  })();
</script>
<link rel="canonical" href="https://karpovai9696-spec.github.io/dinamit-gym/" />
<!--c:fontpreload:start-->
<!--c:fontpreload:end-->
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "HealthClub",
  "name": "Dynamite Gym",
  "alternateName": "Динамит",
  "description": "Фитнес-центр в Казани: тренажёрный зал, кардиозона, зона бокса, групповые занятия, финская сауна.",
  "url": "https://karpovai9696-spec.github.io/dinamit-gym/",
  "image": "https://karpovai9696-spec.github.io/dinamit-gym/assets/og-cover.jpg",
  "telephone": "+7-900-123-45-67",
  "priceRange": "800–29000 ₽",
  "currenciesAccepted": "RUB",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "просп. Ямашева, 71А, 3 этаж, ТЦ Бахетле, главный вход",
    "addressLocality": "Казань",
    "addressRegion": "Республика Татарстан",
    "addressCountry": "RU"
  },
  "geo": {
    "@type": "GeoCoordinates",
    "latitude": 55.82617,
    "longitude": 49.135447
  },
  "openingHoursSpecification": [
    {
      "@type": "OpeningHoursSpecification",
      "dayOfWeek": [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
      ],
      "opens": "08:00",
      "closes": "21:00"
    }
  ],
  "areaServed": {
    "@type": "City",
    "name": "Казань"
  },
  "makesOffer": [
    {
      "@type": "Offer",
      "name": "Разовое занятие",
      "price": "800",
      "priceCurrency": "RUB",
      "itemOffered": {
        "@type": "Service",
        "name": "Разовое посещение тренажёрного зала"
      }
    },
    {
      "@type": "Offer",
      "name": "Абонемент на 1 месяц",
      "price": "3900",
      "priceCurrency": "RUB",
      "itemOffered": {
        "@type": "Service",
        "name": "Безлимитный абонемент на месяц"
      }
    },
    {
      "@type": "Offer",
      "name": "Абонемент на 6 месяцев",
      "price": "21000",
      "priceCurrency": "RUB",
      "itemOffered": {
        "@type": "Service",
        "name": "Безлимитный абонемент на 6 месяцев"
      }
    },
    {
      "@type": "Offer",
      "name": "Абонемент на 12 месяцев",
      "price": "29000",
      "priceCurrency": "RUB",
      "itemOffered": {
        "@type": "Service",
        "name": "Безлимитный абонемент на 12 месяцев"
      }
    }
  ]
  
}
</script>
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "Вопрос один?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Ответ один."
      }
    },
    {
      "@type": "Question",
      "name": "Вопрос два?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Ответ два."
      }
    }
  ]
}
</script>
<style>
  /*c:fontfaces:start*/
  /*c:fontfaces:end*/
  /* ============ ДИЗАЙН-СИСТЕМА «КОСТЯНОЙ + УГОЛЬНЫЙ + КРАСНЫЙ» (цвета логотипа) ============ */
  /*c:themecss:start*/
  /*c:themecss:end*/

  * { margin: 0; padding: 0; box-sizing: border-box; }
  [hidden] { display: none !important; }
  html { scroll-behavior: smooth; }
  body {
    background: var(--bg);
    color: var(--text);
    font-family: var(--font-text);
    font-size: 16px;
    line-height: 1.6;
    -webkit-font-smoothing: antialiased;
  }
  ::selection { background: var(--accent); color: var(--bg); }

  .container { max-width: var(--container); margin: 0 auto; padding: 0 24px; }
  section { padding: 96px 0; }
  @media (max-width: 640px) { section { padding: 64px 0; } }

  /* ---------- Заголовки секций ---------- */
  .sec-label {
    display: flex; align-items: center; gap: 14px;
    font-family: var(--font-mono); font-size: 12px; letter-spacing: 0.14em;
    color: var(--accent-ink); text-transform: uppercase; margin-bottom: 20px;
  }
  .sec-label::after { content: ''; height: 1px; width: 64px; background: var(--hairline); }
  .sec-title {
    font-family: var(--font-display); font-weight: 400;
    font-size: clamp(32px, 4.4vw, 52px); line-height: 1.06;
    letter-spacing: 0.01em; text-transform: uppercase; margin-bottom: 16px;
  }
  .sec-sub { text-wrap: pretty; color: var(--muted); max-width: 560px; font-size: 17px; }

  /* ---------- Шапка ---------- */
  .header {
    position: fixed; inset: 0 0 auto 0; z-index: 50;
    background: rgba(23, 19, 15, 0.92); backdrop-filter: blur(8px);
    border-bottom: 1px solid var(--hairline);
  }
  .header-in { display: flex; align-items: center; gap: 32px; height: 72px; }
  section[id] { scroll-margin-top: 96px; }
  .logo { display: flex; align-items: center; gap: 10px; text-decoration: none; color: var(--text); }
  .logo-mark { width: 12px; height: 12px; background: var(--accent); border-radius: 3px; }
  .logo-text { font-family: var(--font-display); font-size: var(--logo-height, 40px);
    line-height: .82; letter-spacing: -0.02em; text-transform: uppercase; white-space: nowrap; }
  @media (max-width: 1200px) {
    .logo-text { font-size: 28px; }
    .nav { gap: 16px; }
    .nav a { font-size: 11px; letter-spacing: .08em; }
    .head-phone { font-size: 12px; white-space: nowrap; }
  }
  @media (max-width: 860px) { .logo-text { font-size: 23px; line-height: .9; letter-spacing: -.01em; } }
  .logo-img { height: var(--logo-height, 40px); width: auto; display: none; }
  .logo-img--on-dark { display: block; }
  [data-theme="light"] .logo-img--on-dark { display: none; }
  [data-theme="light"] .logo-img--on-light { display: block; }
  .footer-logo .logo-img { height: calc(var(--logo-height, 40px) * 0.7); }
  .footer-logo .logo-img--on-dark { display: block; }
  [data-theme="light"] .footer-logo .logo-img--on-dark { display: none; }
  [data-theme="light"] .footer-logo .logo-img--on-light { display: block; }
  @media (max-width: 720px) { .logo-img { height: calc(var(--logo-height, 40px) * 0.88); } }
  .nav { display: flex; gap: 28px; margin-left: auto; }
  .nav a {
    color: var(--muted); text-decoration: none; font-size: 14px; font-weight: 600;
    letter-spacing: 0.04em; text-transform: uppercase; transition: color 0.2s;
  }
  .nav a:hover { color: var(--text); }
  .head-phone {
    font-weight: 800; font-size: 15px; color: var(--text); text-decoration: none;
    padding: 10px 18px; border: 1px solid var(--hairline); border-radius: var(--radius-pill);
    transition: border-color 0.2s;
  }
  .head-phone:hover { border-color: var(--accent); }
  .theme-toggle {
    display: inline-flex; align-items: center; justify-content: center;
    width: 44px; height: 44px; flex-shrink: 0;
    border-radius: var(--radius-pill); border: 1px solid var(--hairline);
    background: none; color: var(--text); cursor: pointer;
    transition: border-color 0.2s, color 0.2s;
  }
  .theme-toggle:hover { border-color: var(--accent); }
  .theme-toggle svg { width: 19px; height: 19px; }
  .theme-toggle .icon-sun { display: none; }
  [data-theme="light"] .theme-toggle .icon-sun { display: block; }
  [data-theme="light"] .theme-toggle .icon-moon { display: none; }
  .burger { display: none; }
  @media (max-width: 900px) {
    .nav { display: none; }
    .burger {
      display: flex; flex-direction: column; gap: 5px; margin-left: auto;
      background: none; border: 1px solid var(--hairline); border-radius: var(--radius-sm);
      padding: 12px 11px; cursor: pointer;
    }
    .burger span { display: block; width: 20px; height: 2px; background: var(--text); }
  }
  @media (max-width: 640px) {
    .header-in { height: 60px; gap: 12px; }
    .mobile-menu { inset: 60px 0 auto 0; }
    .logo-img { height: 32px; }
    .head-phone {
      display: inline-flex; align-items: center; justify-content: center;
      width: 40px; height: 40px; padding: 0; font-size: 0;
      border-radius: var(--radius-sm);
    }
    .head-phone::before { content: '\260E'; font-size: 18px; line-height: 1; }
  }
  .mobile-menu {
    display: none; position: fixed; inset: 72px 0 auto 0; z-index: 49;
    background: var(--surface); border-bottom: 1px solid var(--hairline);
    padding: 16px 24px 24px;
  }
  .mobile-menu.open { display: block; }
  .mobile-menu a {
    display: block; padding: 14px 0; color: var(--text); text-decoration: none;
    font-family: var(--font-display); font-size: 26px; letter-spacing: 0.06em;
    border-bottom: 1px solid var(--hairline);
  }
  .mobile-menu a:last-child { border-bottom: 0; }
  .mobile-menu .mm-phone { color: var(--accent-ink); }

  /* ---------- Кнопки ---------- */
  .btn {
    display: inline-flex; align-items: center; justify-content: center; gap: 10px;
    font-family: var(--font-display); font-size: 16px; letter-spacing: 0.05em;
    text-transform: uppercase; text-decoration: none;
    padding: 14px 28px; border-radius: var(--radius-sm); border: 2px solid transparent;
    cursor: pointer; transition: background 0.2s, border-color 0.2s, color 0.2s;
    min-height: 52px;
  }
  .btn-primary { background: var(--accent); color: var(--on-accent); }
  .btn-primary:hover { background: var(--accent-hover); border-color: var(--accent-hover); }
  .btn-primary:active { background: var(--accent-active); border-color: var(--accent-active); }
  .btn-outline { border-color: var(--hairline); color: var(--text); }
  .btn-outline:hover { border-color: var(--muted); }
  .btn:disabled, .btn.disabled {
    background: var(--raised); color: var(--muted); cursor: not-allowed; border-color: var(--hairline);
  }
  :focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }

  /* ---------- Первый экран: плакат ---------- */
  .hero { position: relative; padding: 72px 0 0; }
  .hero-in {
    display: grid; grid-template-columns: minmax(0, 1.06fr) minmax(0, 1fr);
    gap: 56px; align-items: center;
    min-height: clamp(540px, 72vh, 780px); padding-block: 40px 56px;
  }
  .hero-copy { max-width: 580px; }
  .hero-meta {
    margin: 14px 0 0; font-family: var(--font-mono); font-size: 12px; letter-spacing: .04em;
    color: var(--muted);
  }
  .hero-meta a { color: var(--muted); }
  .hero-eyebrow {
    font-family: var(--font-mono); font-size: 12px; letter-spacing: 0.16em;
    text-transform: uppercase; color: var(--muted); margin-bottom: 18px;
  }
  .hero-title {
    font-family: var(--font-display); font-weight: 400;
    font-size: clamp(34px, 4.2vw, 58px); line-height: 1.0; letter-spacing: 0.005em;
    text-transform: uppercase; margin: 0 0 20px;
  }
  .hero-sub { text-wrap: pretty; font-size: 18px; line-height: 1.5; color: var(--muted); max-width: 34ch; margin: 0; }
  .hero-cta { margin-top: 30px; display: flex; flex-direction: column; align-items: flex-start; gap: 12px; }
  .hero-note { font-family: var(--font-mono); font-size: 12px; letter-spacing: 0.04em; color: var(--muted); }
  .hero-facts {
    list-style: none; display: flex; flex-wrap: wrap; gap: 8px 22px;
    margin: 30px 0 0; padding: 20px 0 0; border-top: 1px solid var(--hairline);
    font-size: 14px; color: var(--text-soft);
  }
  .hero-facts li { display: flex; align-items: center; gap: 8px; }
  .hero-facts li::before {
    content: ''; width: 6px; height: 6px; border-radius: 50%;
    background: var(--accent-ink); flex: none;
  }
  .hero-photo {
    width: 100%; aspect-ratio: 3 / 2; align-self: center;
    border-radius: var(--radius); overflow: hidden;
    border: 1px solid var(--hairline); background: var(--surface);
  }
  .kin { display: inline-block; overflow: hidden; vertical-align: bottom; padding-bottom: .1em; margin-bottom: -.1em; }
  .kin b {
    display: inline-block; font-weight: inherit;
    animation: kin-rise .6s cubic-bezier(.22, 1, .36, 1) both;
    animation-delay: calc(var(--i, 0) * 80ms + 120ms);
  }
  @keyframes kin-rise { from { transform: translateY(115%); } to { transform: translateY(0); } }
    .coach-photo img { filter: grayscale(1); transition: filter .45s ease, transform .45s ease; }
  /* на тач-устройствах hover нет: иначе портреты навсегда остаются ч/б */
  @media (hover: none) { .coach-photo img { filter: none; } }
  .coach-card:hover .coach-photo img { filter: grayscale(0); transform: scale(1.03); }
    /* ---------- Бегущая строка ---------- */
  .ticker {
    background: var(--surface); border-top: 1px solid var(--hairline); border-bottom: 1px solid var(--hairline);
    overflow: hidden; -webkit-mask-image: linear-gradient(90deg, transparent, #000 6%, #000 94%, transparent);
    mask-image: linear-gradient(90deg, transparent, #000 6%, #000 94%, transparent);
  }
  .ticker-in {
    display: flex; flex-wrap: wrap; justify-content: center; gap: 0 4px;
  }
  .ticker-in span {
    font-family: var(--font-mono); font-size: 13px; letter-spacing: .14em; text-transform: uppercase;
    color: var(--muted); padding: 14px 24px; white-space: nowrap;
  }
  .ticker-in span::after { content: '·'; margin-left: 24px; color: var(--accent-ink); }
  /* Бегущая строка — декор: при reduce просто не показываем, чтобы не было трёх рядов текста */
    .hero-photo img {
    display: block; width: 100%; height: 100%; object-fit: cover; object-position: 42% 45%;
    color: transparent;
  }
  .hero-foot { border-top: 1px solid var(--hairline); padding: 18px 0; font-size: 13px; color: var(--muted); letter-spacing: 0.04em; }
  .hero-foot .container { display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
  @media (max-width: 900px) {
    .hero { padding: 60px 0 0; }
    .hero-in { grid-template-columns: 1fr; gap: 30px; min-height: 0; padding-block: 26px 40px; }
    .hero-title { font-size: clamp(32px, 8.6vw, 52px); }
    .hero-photo { order: 2; aspect-ratio: 16 / 10; }
  }
  @media (max-width: 380px) {
    .hero-sub { display: none; }
    .hero-cta .btn { width: 100%; }
  }

  /* ---------- О зале ---------- */
  .about-grid { display: grid; grid-template-columns: 1.05fr 1fr; gap: 56px; align-items: start; margin-top: 48px; }
  .about-photos { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
  .about-photos .ph { border-radius: var(--radius); overflow: hidden; border: 1px solid var(--hairline); }
  .about-photos img { display: block; width: 100%; height: 100%; object-fit: cover; filter: saturate(0.85) contrast(1.02); }
  .about-photos .ph-main { grid-column: 1 / -1; aspect-ratio: 16 / 10; }
  .about-photos .ph-small { aspect-ratio: 4 / 3; }
  .about-list { list-style: none; display: grid; gap: 0; margin-top: 8px; }
  .about-list li {
    display: flex; gap: 18px; padding: 22px 0; border-bottom: 1px solid var(--hairline);
  }
  .about-list li:first-child { border-top: 1px solid var(--hairline); }
  .about-num { font-family: var(--font-mono); font-size: 12px; color: var(--accent-ink); padding-top: 5px; }
  .about-list b { display: block; font-size: 17px; margin-bottom: 4px; }
  .about-list p { color: var(--muted); font-size: 15px; }
  @media (max-width: 900px) { .about-grid { grid-template-columns: 1fr; gap: 36px; } }

  /* ---------- Программы ---------- */
  .programs { background: var(--surface); border-top: 1px solid var(--hairline); border-bottom: 1px solid var(--hairline); }
  .dir-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-top: 44px; }
  .dir-card {
    background: var(--bg); border: 1px solid var(--hairline); border-radius: var(--radius);
    overflow: hidden; display: flex; flex-direction: column;
    transition: border-color 0.2s;
  }
  .dir-card:hover { border-color: var(--accent); }
  .dir-photo { aspect-ratio: 4 / 3; background: var(--raised); position: relative; overflow: hidden; }
  .dir-photo img { width: 100%; height: 100%; object-fit: cover; filter: saturate(0.85); }
  .dir-photo .ph-tag {
    position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
    font-family: var(--font-mono); font-size: 11px; letter-spacing: 0.12em; color: var(--muted);
    text-transform: uppercase; text-align: center; padding: 12px;
  }
  .dir-body { padding: 22px 22px 26px; }
  .dir-num { font-family: var(--font-mono); font-size: 12px; color: var(--accent-ink); letter-spacing: 0.1em; }
  .dir-title { font-family: var(--font-display); font-size: 25px; letter-spacing: 0.03em; margin: 8px 0 8px; }
  .dir-desc { text-wrap: pretty; color: var(--muted); font-size: 14px; line-height: 1.55; }
  @media (max-width: 1000px) { .dir-grid { grid-template-columns: 1fr 1fr; } }
  @media (max-width: 560px) { .dir-grid { grid-template-columns: 1fr; } }

  /* ---------- Тренеры ---------- */
  .coach-filters { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 22px; }
  @media (max-width: 720px) {
    .coach-filters { flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; padding-bottom: 4px; }
    .coach-filters::-webkit-scrollbar { display: none; }
    .coach-filter { flex-shrink: 0; }
  }
  .coach-filter { font-family: var(--font-mono); font-size: 12px; letter-spacing: .06em;
    text-transform: uppercase; padding: 8px 12px; cursor: pointer; color: var(--text);
    background: none; border: 1px solid var(--hairline); border-radius: var(--radius-sm); }
  .coach-filter:hover { border-color: var(--muted); }
  .coach-filter[aria-pressed="true"] { background: var(--accent); border-color: var(--accent); color: var(--on-accent); }
  .coach-card[hidden] { display: none; }
  .lead-trainer { margin: 0 0 12px; padding: 10px 14px; border-left: 3px solid var(--accent);
    background: var(--surface); color: var(--text-soft); font-size: 14px; }
  .coach-grid {
    display: flex; flex-wrap: nowrap; gap: 16px; margin-top: 26px;
    overflow-x: auto; overscroll-behavior-x: contain; scroll-behavior: smooth;
    scroll-snap-type: x mandatory; scroll-padding-inline: 4px;
    padding-bottom: 12px; scrollbar-width: none;
  }
  .coach-grid::-webkit-scrollbar { display: none; }
  .coach-grid > * { flex: 0 0 250px; scroll-snap-align: start; }
  @media (hover: hover) {
    .coach-grid { mask-image: linear-gradient(to right, #000 calc(100% - 28px), transparent); }
  }
  .coach-card { background: var(--surface); border: 1px solid var(--hairline); border-radius: var(--radius); overflow: hidden; }
  .coach-photo { aspect-ratio: 3 / 4; background: var(--raised); overflow: hidden; }
  .coach-photo--empty { display: flex; align-items: center; justify-content: center; }
  .coach-initials { font-family: var(--font-display); font-size: 44px; letter-spacing: .04em;
    color: var(--muted); text-transform: uppercase; }
  .coach-photo img { display: block; width: 100%; height: 100%; object-fit: cover; object-position: 50% 30%; }
  .coach-link { display: block; color: inherit; text-decoration: none; }
  .coach-link:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
  .coach-body { padding: 16px 18px 20px; border-top: 1px solid var(--hairline); }
  .coach-name { font-family: var(--font-text); font-weight: 700; font-size: 18px;
    letter-spacing: -0.01em; line-height: 1.25; }
  .coach-spec { color: var(--muted); font-size: 13px; margin-top: 4px; }
  /* Карточки тренеров статичные: без подъёма, масштаба и смены фильтра */
  .coach-grid .coach-card, .coach-grid .coach-card:hover {
    transform: none !important; transition: none !important; opacity: 1 !important;
  }
  .coach-grid .coach-photo img { transition: none !important; }
  .coach-grid .coach-card:hover .coach-photo img {
    transform: none !important; filter: grayscale(1) !important;
  }

  /* ---------- Расписание ---------- */
  .table-wrap { overflow-x: auto; margin-top: 44px; border: 1px solid var(--hairline); border-radius: var(--radius); }
  .table-wrap:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
  .sched th:first-child, .sched td:first-child { position: sticky; left: 0; z-index: 1; background: var(--surface); }
  .sched thead th:first-child { background: var(--bg); }
  table.sched { width: 100%; border-collapse: collapse; min-width: 640px; background: var(--surface); }
  .sched th, .sched td { padding: 16px 18px; text-align: center; font-size: 15px; }
  .sched caption { caption-side: top; text-align: left; padding: 14px 18px; font-family: var(--font-mono); font-size: 11px; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); }
  .sched thead th {
    font-family: var(--font-mono); font-size: 12px; letter-spacing: 0.1em; color: var(--accent);
    text-transform: uppercase; border-bottom: 1px solid var(--hairline); background: var(--bg);
  }
  .sched tbody tr { border-bottom: 1px solid var(--hairline); }
  .sched tbody tr:last-child { border-bottom: 0; }
  .sched td:first-child { font-weight: 800; color: var(--text); }
  .sched td { color: var(--muted); }
  .sched-foot { margin-top: 14px; font-size: 13px; color: var(--muted); }

  /* ---------- Цены ---------- */
  .price-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 44px; align-items: stretch; }
  .price-card {
    background: var(--surface); border: 1px solid var(--hairline); border-radius: var(--radius);
    padding: 32px 30px; display: flex; flex-direction: column; position: relative;
  }
  .price-card.featured { border-color: var(--accent); background: var(--raised); }
  .price-card .btn-outline { border-color: #4A4038; color: var(--text); }
  .price-card .btn-outline:hover { border-color: var(--muted); background: #2E2721; }
  .price-chip {
    position: absolute; top: 16px; right: 16px;
    background: var(--accent); color: var(--on-accent);
    font-family: var(--font-mono); font-size: 11px; letter-spacing: 0.14em; text-transform: uppercase;
    padding: 5px 14px; border-radius: var(--radius-pill);
  }
  .price-label { font-family: var(--font-mono); font-size: 12px; letter-spacing: 0.14em; color: var(--muted); text-transform: uppercase; }
  .price-amount { font-family: var(--font-display); font-size: 54px; line-height: 1; margin: 14px 0 4px; }
  .price-per { color: var(--muted); font-size: 14px; }
  .price-list { list-style: none; margin: 24px 0 28px; display: grid; gap: 10px; }
  .price-list li { display: flex; gap: 10px; color: var(--text-soft); font-size: 15px; }
  .price-list li::before { content: '—'; color: var(--accent-ink); flex-shrink: 0; }
  .price-card .btn { margin-top: auto; width: 100%; }
  @media (max-width: 860px) { .price-grid { grid-template-columns: 1fr; max-width: 460px; } }

  /* ---------- Почему мы ---------- */
  .why-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-top: 44px; }
  .why-item { border-top: 1px solid var(--hairline); padding-top: 20px; }
  .why-num { font-family: var(--font-mono); font-size: 12px; color: var(--accent-ink); letter-spacing: 0.1em; }
  .why-title { font-size: 17px; font-weight: 800; margin: 10px 0 6px; }
  .why-desc { color: var(--muted); font-size: 14px; }
  @media (max-width: 900px) { .why-grid { grid-template-columns: 1fr 1fr; } }
  @media (max-width: 520px) { .why-grid { grid-template-columns: 1fr; } }



  /* ---------- Мобильная версия: плотный ритм и своя сетка ---------- */
  @media (max-width: 720px) {
    section { padding: 48px 0; }

    .sec-label { font-size: 11px; margin-bottom: 11px; }
    .sec-title { font-size: 24px; line-height: 1.08; margin-bottom: 10px; }
    .sec-sub { font-size: 15px; line-height: 1.5; max-width: none; }
    .dir-title { font-size: 19px; }
    .dir-desc { font-size: 14px; }
    .coach-name { font-size: 15px; }
    .price-amount { font-size: 38px; }
    .price-label { font-size: 11px; }
    .why-title { font-size: 16px; }
    .faq-item summary { font-size: 16px; }
    .c-card .c-text { font-size: 16px; }

    /* сетки подтягиваем к заголовку, а не 44 px */
    .dir-grid, .coach-grid, .price-grid, .why-grid, .faq-list, .contact-grid, .about-grid { margin-top: 20px; }

    /* цены — столбиком: три тарифа видно сразу, это блок сравнения */
    .price-grid {
      display: grid; grid-template-columns: 1fr; gap: 12px;
      margin-inline: 0; padding: 0; overflow: visible;
    }
    .price-grid > * { flex: none; }
    .price-card { padding: 22px 18px; }
    .price-chip { top: -11px; left: 18px; }

    /* цены первого экрана: короткой строкой, это главный фильтр по бюджету */
    .hero-facts { margin-top: 18px; padding-top: 14px; gap: 4px 14px; font-size: 13px; }
    .hero-title { font-size: 30px; }
    .hero-sub { font-size: 15px; }
    .hero-in { gap: 22px; padding-block: 20px 28px; }

    /* расписание: карточки по дням, все колонки видны без скролла */
    .table-wrap { overflow: visible; border: 0; border-radius: 0; }
    table.sched { display: block; min-width: 0; background: none; }
    .sched caption { padding: 0 0 12px; }
    .sched thead {
      position: absolute; width: 1px; height: 1px; overflow: hidden;
      clip: rect(0 0 0 0); white-space: nowrap;
    }
    .sched tbody, .sched tr { display: block; }
    .sched tr {
      border: 1px solid var(--hairline); border-radius: var(--radius);
      background: var(--surface); padding: 14px 16px; margin-bottom: 10px;
    }
    .sched th, .sched td { display: block; border: 0; padding: 0; text-align: left; }
    .sched th:first-child, .sched td:first-child {
      position: static; background: none; display: block; text-align: left;
      font-size: 16px; font-weight: 700; margin-bottom: 8px;
    }
    .sched td { display: flex; justify-content: space-between; gap: 14px; padding: 3px 0; font-size: 14px; }
    .sched td::before { content: attr(data-col); color: var(--muted); font-size: 12px; letter-spacing: .04em; }
    .sched-foot { margin-top: 14px; }

    /* карта на телефоне бесполезна без маршрута: показываем только ссылку */
    .map { min-height: 0; height: 180px; }
  }

  /* ---------- Мобильные карусели: свайп вместо длинной страницы ---------- */
  @media (max-width: 720px) {
    .about-photos, .dir-grid, .coach-grid, .price-grid {
      display: flex; flex-wrap: nowrap; gap: 12px;
      overflow-x: auto; overscroll-behavior-x: contain;
      /* proximity, а не mandatory: лента не «прыгает» между карточками при свайпе */
      scroll-snap-type: x proximity; -webkit-overflow-scrolling: touch;
      scroll-behavior: smooth; scroll-padding-inline: 24px;
      margin-inline: -24px; padding: 0 24px 10px;
      scrollbar-width: none;
    }
    .about-photos::-webkit-scrollbar, .dir-grid::-webkit-scrollbar,
    .coach-grid::-webkit-scrollbar, .price-grid::-webkit-scrollbar { display: none; }
    .about-photos > *, .dir-grid > *, .coach-grid > *, .price-grid > * {
      flex: 0 0 78%; scroll-snap-align: start; scroll-snap-stop: normal;
    }
    .about-photos .ph-main { grid-column: auto; aspect-ratio: 16 / 10; }
    .price-grid { max-width: none; }
    .coach-name { font-size: 17px; }
  }
  @media (max-width: 420px) {
    .about-photos > *, .dir-grid > *, .coach-grid > *, .price-grid > * { flex-basis: 84%; }
  }

  /* ---------- Навигация ленты тренеров ---------- */
  .coach-nav { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-top: 18px; }
  .rail-count {
    font-family: var(--font-mono); font-size: 12px; letter-spacing: .12em;
    color: var(--muted); margin: 0; font-variant-numeric: tabular-nums;
  }
  .coach-arrows { display: flex; gap: 8px; }
  .coach-arrow {
    width: 44px; height: 40px; display: inline-flex; align-items: center; justify-content: center;
    border: 1px solid var(--hairline); border-radius: var(--radius-sm); background: none;
    color: var(--text); font-size: 22px; line-height: 1; cursor: pointer;
  }
  .coach-arrow:hover { border-color: var(--accent); color: var(--accent); }
  .coach-arrow:disabled { opacity: .35; cursor: default; }
  @media (max-width: 720px) {
    .coach-arrows { display: none; }
  }

  /* ---------- Нижняя панель записи (только телефон) ---------- */
  .m-bar { display: none; }
  @media (max-width: 720px) {
    .m-bar {
      position: fixed; left: 0; right: 0; bottom: 0; z-index: 60;
      display: flex; gap: 8px; align-items: center;
      padding: 10px 16px calc(10px + env(safe-area-inset-bottom));
      background: var(--bg); border-top: 1px solid var(--hairline);
      transform: translateY(110%); opacity: 0; pointer-events: none;
      transition: transform .3s cubic-bezier(.22,.61,.36,1), opacity .3s;
    }
    .m-bar.is-on { transform: none; opacity: 1; pointer-events: auto; }
    .m-bar__btn { flex: 1; min-height: 48px; font-size: 14px; padding: 12px 16px; }
    .m-bar__call {
      flex: none; width: 48px; height: 48px; display: grid; place-items: center;
      border: 2px solid var(--hairline); border-radius: 2px; color: var(--text); text-decoration: none;
    }
    .m-bar__call:hover { border-color: var(--muted); }
    body { padding-bottom: 76px; }
    /* бегущая строка дублирует «Программы» и ест 40 px */
    .ticker { display: none; }
    /* справочные блоки не нуждаются в паузе между блоками */
    #schedule, #why, #faq { padding: 32px 0; }
  }

  /* ---------- Движение ---------- */
  /* Движение уважает системную настройку: см. блок reduce ниже. */
  :root { --reveal-y: 22px; --reveal-t: .6s; }
  .reveal {
    transition: opacity var(--reveal-t) cubic-bezier(.22,.61,.36,1),
                transform var(--reveal-t) cubic-bezier(.22,.61,.36,1);
  }
  html.js .reveal { opacity: 0; transform: translateY(var(--reveal-y)); }
  html.js .reveal.is-in { opacity: 1; transform: none; }
  html.js .reveal img { transform: scale(1.03); transition: transform .8s cubic-bezier(.22,.61,.36,1); }
  html.js .reveal.is-in img { transform: none; }
  .btn:hover { transform: translateY(-1px); }
  .btn:active { transform: translateY(0); }
  .dir-card, .coach-card, .price-card, .c-card { transition: border-color .2s, transform .25s cubic-bezier(.22,.61,.36,1); }
  .dir-card:hover, .coach-card:hover, .price-card:hover, .c-card:hover { transform: translateY(-3px); }
  html.is-preview .cookie, html.is-preview .m-bar { display: none !important; }
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation-duration: .01ms !important; animation-iteration-count: 1 !important; }
    html { scroll-behavior: auto; }
    html.js .reveal { opacity: 1; transform: none; transition: none; }
    html.js .reveal img { transform: none; }
    .btn:hover, .dir-card:hover, .coach-card:hover, .price-card:hover, .c-card:hover { transform: none; }
  }
  /* При reduce убираем движение, но оставляем мягкое появление:
     сайт не «мёртвый», а вестибулярную нагрузку не создаёт. */
    /* ---------- Вопросы ---------- */
  .faq-list { margin-top: 40px; border-top: 1px solid var(--hairline); }
  .faq-item { border-bottom: 1px solid var(--hairline); }
  .faq-item summary {
    display: flex; align-items: baseline; justify-content: space-between; gap: 20px;
    padding: 22px 0; cursor: pointer; list-style: none;
    font-family: var(--font-display); font-size: 20px; letter-spacing: 0.02em;
    color: var(--text); transition: color 0.2s;
  }
  .faq-item summary::-webkit-details-marker { display: none; }
  .faq-item summary:hover { color: var(--accent-ink); }
  .faq-item summary::after { content: '+'; color: var(--accent-ink); font-size: 22px; line-height: 1; flex: none; }
  .faq-item[open] summary::after { content: '–'; }
  .faq-item p { color: var(--muted); max-width: 74ch; padding-bottom: 22px; font-size: 16px; }
  @media (max-width: 640px) { .faq-item summary { font-size: 18px; padding: 18px 0; } }

  /* ---------- Анкета ---------- */
  .lead { background: var(--surface); border-top: 1px solid var(--hairline); border-bottom: 1px solid var(--hairline); }
  .lead-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 56px; align-items: center; }
  .lead-form {
    background: var(--bg); border: 1px solid var(--hairline); border-radius: var(--radius);
    padding: 32px 28px; display: grid; gap: 18px;
  }
  .field { display: grid; gap: 8px; }
  .field-row { display: grid; gap: 18px; }
  @media (min-width: 760px) { .field-row { grid-template-columns: 1fr 1fr; } }
  .field label { font-family: var(--font-mono); font-size: 12px; letter-spacing: 0.1em; color: var(--muted); text-transform: uppercase; }
  .field input, .field select {
    width: 100%; height: 48px; background: var(--surface); border: 2px solid var(--field-border);
    border-radius: var(--radius-sm); color: var(--text);
    font-family: var(--font-text); font-size: 16px; padding: 0 16px;
    transition: border-color 0.2s, box-shadow 0.2s; appearance: none;
  }
  .field select { background-image: linear-gradient(45deg, transparent 50%, var(--muted) 50%), linear-gradient(135deg, var(--muted) 50%, transparent 50%); background-position: calc(100% - 21px) 50%, calc(100% - 16px) 50%; background-size: 5px 5px; background-repeat: no-repeat; }
  .field input::placeholder { color: var(--placeholder); }
  .field input::placeholder { color: var(--muted); opacity: .85; }
  .field input:focus, .field select:focus {
    outline: none; border-color: var(--accent); box-shadow: 0 0 0 3px var(--focus-ring);
  }
  .field.error input, .field.error select { border-color: var(--error); }
  .field.error label { color: var(--error); }
  .field .err-msg { display: none; color: var(--error); font-size: 13px; }
  .field.error .err-msg { display: block; }
  .lead-form .btn { width: 100%; }
  .consent { display: flex; gap: 10px; align-items: flex-start; margin: 14px 0 10px;
    font-size: 13px; line-height: 1.45; color: var(--text-soft); cursor: pointer; }
  .consent input { width: 20px; height: 20px; flex: 0 0 20px; accent-color: var(--accent); margin: 0; }
  .consent a { color: var(--accent); }
  .consent-error .consent { color: var(--error); }
  .consent-err { display: none; color: var(--error); font-size: 13px; margin: 0 0 8px; }
  .consent-error .consent-err { display: block; }
  .footer-legal { display: flex; flex-wrap: wrap; gap: 6px 16px; margin-top: 10px; font-size: 13px; }
  .footer-legal a { color: var(--muted); text-decoration: none; }
  .footer-legal a:hover { color: var(--accent); }
  .cookie { position: fixed; left: 0; right: 0; bottom: 0; z-index: 70;
    display: flex; gap: 16px; align-items: center; justify-content: space-between; flex-wrap: wrap;
    padding: 14px 24px; background: var(--surface); border-top: 1px solid var(--hairline);
    box-shadow: 0 -10px 30px rgba(0, 0, 0, .22); }
  .cookie__text { max-width: 760px; }
  .cookie__text p { margin: 0 0 4px; font-size: 13px; line-height: 1.5; color: var(--text-soft); }
  .cookie__text a { color: var(--accent); font-size: 13px; }
  .cookie__text { max-width: 640px; }
  .cookie .btn { min-height: 44px; padding: 10px 18px; white-space: nowrap; }
  body.cookie-open .m-bar { bottom: 96px; }
  @media (max-width: 720px) {
    .cookie { padding: 12px 16px 14px; align-items: flex-start; flex-direction: column; }
    .cookie .btn { width: 100%; }
    body.cookie-open .m-bar { bottom: 148px; }
  }
  .lead-note { font-size: 12.5px; color: var(--muted); text-align: center; }
  .lead-note a { color: var(--muted); }
  .lead-ok {
    display: none; text-align: center; padding: 24px 0;
  }
  .lead-ok b { font-family: var(--font-display); font-size: 30px; letter-spacing: 0.05em; display: block; margin-bottom: 8px; }
  .lead-ok p { color: var(--muted); }
  .lead-ok:focus { outline: none; }
  .lead-ok-manual { margin: 10px 0 0; }
  .lead-ok-manual a { color: var(--accent-ink); }
  .lead-copy { margin-top: 14px; min-height: 44px; }
  .lead-error { display: none; color: var(--error); font-size: 14px; line-height: 1.4; text-align: center; }
  .lead-error a { color: var(--error); }
  .hp { position: absolute; left: -9999px; width: 1px; height: 1px; opacity: 0; pointer-events: none; }
  @media (max-width: 900px) { .lead-grid { grid-template-columns: 1fr; gap: 36px; } }

  /* ---------- Контакты ---------- */
  .contact-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 44px; }
  .contact-info { display: grid; gap: 14px; align-content: start; }
  .c-card { background: var(--surface); border: 1px solid var(--hairline); border-radius: var(--radius); padding: 24px 26px; }
  .c-card .c-label { font-family: var(--font-mono); font-size: 11px; letter-spacing: 0.14em; color: var(--accent-ink); text-transform: uppercase; margin-bottom: 8px; }
  .c-card .c-text { font-size: 18px; font-weight: 700; }
  .c-card .c-sub { color: var(--muted); font-size: 14px; margin-top: 4px; }
  .messengers { display: flex; gap: 10px; margin-top: 2px; }
  .chip {
    display: inline-flex; align-items: center; gap: 8px;
    border: 1px solid var(--hairline); border-radius: var(--radius);
    padding: 12px 18px; color: var(--text); text-decoration: none;
    font-size: 14px; font-weight: 600; transition: border-color 0.2s;
  }
  .chip:hover { border-color: var(--muted); }
  .map {
    position: relative; border: 1px solid var(--hairline); border-radius: var(--radius);
    overflow: hidden; min-height: 320px; background: var(--surface);
  }
  .map iframe {
    display: block; width: 100%; height: 100%; min-height: 320px; border: 0;
    border-radius: var(--radius); filter: brightness(.82) contrast(1.05) saturate(.85);
  }
  @media (max-width: 860px) { .contact-grid { grid-template-columns: 1fr; } }

  /* ---------- Футер ---------- */
  .footer { border-top: 1px solid var(--hairline); padding: 28px 0; }
  .footer .container { display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; }
  .footer-logo { display: flex; align-items: center; gap: 8px; font-family: var(--font-display); font-size: 18px; letter-spacing: 0.08em; }
  .footer-logo .logo-mark { width: 9px; height: 9px; }
  .footer-note { color: var(--muted); font-size: 13px; }


  /* Цены на телефоне — столбиком, поверх правила каруселей (оно ниже по файлу не помогает) */
  @media (max-width: 720px) {
    .price-grid {
      display: grid; grid-template-columns: 1fr; gap: 12px;
      margin: 20px 0 0; padding: 0; overflow: visible;
    }
    .price-grid > * { flex: none; width: auto; }
  }

  /* ============================================================
     iOS 26 layer: формы, материалы, типографика, контролы.
     Цвета бренда не меняются — только поверхности, радиусы и шкала.
     ============================================================ */
  :root {
    --r-xs: 10px; --r-sm: 14px; --r-md: 20px; --r-lg: 26px; --r-xl: 32px;
    --r-pill: 999px;
    --sans: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text',
      'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
    --shadow-1: 0 1px 2px rgba(0, 0, 0, .22), 0 6px 20px rgba(0, 0, 0, .16);
    --shadow-2: 0 18px 44px rgba(0, 0, 0, .28), 0 4px 12px rgba(0, 0, 0, .18);
    --glass: rgba(36, 30, 26, .72);
    --glass-strong: rgba(36, 30, 26, .92);
    --glass-line: rgba(246, 244, 240, .10);
  }
  [data-theme="light"] {
    --shadow-1: 0 1px 2px rgba(23, 19, 15, .06), 0 8px 24px rgba(23, 19, 15, .08);
    --shadow-2: 0 20px 48px rgba(23, 19, 15, .14), 0 3px 10px rgba(23, 19, 15, .08);
    --glass: rgba(255, 255, 255, .72);
    --glass-strong: rgba(255, 255, 255, .92);
    --glass-line: rgba(23, 19, 15, .08);
  }

  body {
    font-family: var(--sans);
    letter-spacing: -0.01em;
    -webkit-font-smoothing: antialiased;
  }

  /* --- Типографика: снимаем капс и жёсткий дисплейный шрифт с заголовков --- */
  .hero-title, .sec-title {
    font-family: var(--sans);
    text-transform: none;
    font-weight: 800;
    letter-spacing: -0.032em;
    line-height: 1.03;
  }
  .hero-title { font-size: clamp(34px, 5.2vw, 62px); }
  .sec-title { font-size: clamp(25px, 3.4vw, 38px); }
  .hero-sub, .sec-sub { font-size: 17px; line-height: 1.5; color: var(--text-soft); }
  .hero-note, .hero-meta { font-family: var(--sans); font-size: 13px; letter-spacing: 0; }
  .coach-name { font-family: var(--sans); font-weight: 700; font-size: 17px; letter-spacing: -0.02em; }
  .coach-spec { font-size: 13px; line-height: 1.35; }
  .price-label, .price-per, .why-num, .faq-item summary::after { font-family: var(--sans); }
  .price-amount { font-family: var(--sans); font-weight: 800; letter-spacing: -0.04em; }

  /* --- Кнопки: капсулы, press-эффект, фокус-кольцо --- */
  .btn {
    border-radius: var(--r-pill);
    min-height: 48px;
    padding: 13px 22px;
    font-family: var(--sans);
    font-weight: 600;
    font-size: 16px;
    letter-spacing: -0.01em;
    text-transform: none;
    transition: transform .12s ease, opacity .12s ease, background .18s ease,
      border-color .18s ease, box-shadow .18s ease;
  }
  .btn:active { transform: scale(.97); opacity: .92; }
  .btn:focus-visible { outline: none; box-shadow: 0 0 0 4px var(--focus-ring), var(--shadow-1); }
  .btn-primary { box-shadow: 0 6px 18px rgba(0, 0, 0, .22); }
  .btn-primary:hover { box-shadow: 0 10px 24px rgba(0, 0, 0, .26); }
  .btn-outline {
    border-color: var(--glass-line);
    background: rgba(246, 244, 240, .04);
    border-radius: var(--r-pill);
  }
  [data-theme="light"] .btn-outline { background: rgba(255, 255, 255, .55); }
  .btn-outline:hover { border-color: var(--muted); background: rgba(246, 244, 240, .08); }

  /* --- Шапка: стеклянная панель --- */
  .header {
    background: var(--glass);
    border-bottom: 1px solid var(--glass-line);
  }
  @supports ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
    .header {
      background: color-mix(in srgb, var(--bg) 72%, transparent);
      -webkit-backdrop-filter: blur(24px) saturate(180%);
      backdrop-filter: blur(24px) saturate(180%);
    }
  }
  .header-in { height: 64px; gap: 18px; }
  .nav a {
    font-family: var(--sans);
    font-size: 15px;
    font-weight: 500;
    text-transform: none;
    letter-spacing: -0.01em;
    color: var(--text-soft);
  }
  .nav a:hover { color: var(--text); }
  .head-phone {
    border-radius: var(--r-pill);
    border-color: var(--glass-line);
    background: rgba(246, 244, 240, .05);
    font-family: var(--sans);
    font-weight: 600;
    letter-spacing: -0.01em;
  }
  [data-theme="light"] .head-phone { background: var(--ed-ink); color: var(--ed-paper);
    border-color: var(--ed-ink); border-radius: 0; }
  .theme-toggle, .burger { border-radius: var(--r-pill); background: rgba(246, 244, 240, .05); }
  [data-theme="light"] .theme-toggle,
  [data-theme="light"] .burger { background: rgba(255, 255, 255, .6); }

  /* --- Мобильное меню: лист со стеклом --- */
  .mobile-menu {
    background: var(--glass-strong);
    border-bottom: 1px solid var(--glass-line);
    border-radius: 0 0 var(--r-lg) var(--r-lg);
  }
  @supports ((backdrop-filter: blur(1px))) {
    .mobile-menu {
      -webkit-backdrop-filter: blur(28px) saturate(180%);
      backdrop-filter: blur(28px) saturate(180%);
    }
  }
  .mobile-menu a {
    font-family: var(--sans);
    font-size: 17px;
    text-transform: none;
    letter-spacing: -0.01em;
    border-radius: var(--r-sm);
    padding: 14px 16px;
  }

  /* --- Hero: мягкое свечение акцента и капсулы фактов --- */
  .hero { position: relative; }
  .hero::before {
    content: '';
    position: absolute;
    inset: -10% -20% auto -20%;
    height: 60%;
    background: radial-gradient(60% 60% at 30% 0%, rgba(255, 106, 88, .16), transparent 70%);
    pointer-events: none;
    z-index: 0;
  }
  .hero-in { position: relative; z-index: 1; }
  .hero-facts { gap: 8px; flex-wrap: wrap; }
  .hero-facts li {
    border: 1px solid var(--glass-line);
    background: rgba(246, 244, 240, .05);
    border-radius: var(--r-pill);
    padding: 7px 14px;
    font-family: var(--sans);
    font-size: 13px;
    color: var(--text-soft);
  }
  [data-theme="light"] .hero-facts li { background: rgba(255, 255, 255, .6); }
  .hero-facts li::before { background: var(--accent); }
  .hero-photo img { border-radius: var(--r-xl); }

  /* --- Секции: группированные панели --- */
  .dir-card, .price-card, .coach-card, .faq-item, .lead-form, .table-wrap {
    border-radius: var(--r-lg);
    border: 1px solid var(--glass-line);
    background: var(--glass);
    box-shadow: var(--shadow-1);
  }
  @supports ((backdrop-filter: blur(1px))) {
    .dir-card, .price-card, .coach-card, .faq-item, .lead-form, .table-wrap {
      -webkit-backdrop-filter: blur(18px) saturate(160%);
      backdrop-filter: blur(18px) saturate(160%);
    }
  }
  .dir-card { padding: 22px; }
  .dir-card h3 { font-family: var(--sans); font-weight: 700; letter-spacing: -0.02em; }
  .dir-desc, .dir-card p { font-size: 15px; line-height: 1.45; }

  /* --- Тренеры: карточки статичные, стеклянные, скруглённые --- */
  .coach-card { overflow: hidden; }
  .coach-photo { border-radius: 0; }
  .coach-body { padding: 14px 16px 16px; }
  .coach-card:hover { transform: none; }

  /* --- Тарифы --- */
  .price-chip {
    border-radius: var(--r-pill);
    font-family: var(--sans);
    font-weight: 700;
    letter-spacing: 0.01em;
    text-transform: none;
    padding: 6px 14px;
  }
  .price-list li { font-size: 15px; line-height: 1.4; }
  .price-list li::before { content: '✓'; color: var(--accent); font-weight: 800; }
  .price-card .btn { width: 100%; }

  /* --- Расписание: карточка со стеклом и hairline-строками --- */
  .table-wrap { overflow: hidden; }
  .sched th, .sched thead th {
    font-family: var(--sans);
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.01em;
    text-transform: none;
    color: var(--muted);
    background: rgba(246, 244, 240, .04);
  }
  [data-theme="light"] .sched th { background: rgba(23, 19, 15, .04); }
  .sched td { border-color: var(--glass-line); font-size: 15px; }

  /* --- FAQ: строки как в настройках iOS --- */
  .faq-list { display: grid; gap: 10px; border: 0; }
  .faq-item { overflow: hidden; }
  .faq-item summary {
    padding: 18px 20px;
    font-family: var(--sans);
    font-size: 16px;
    font-weight: 600;
    letter-spacing: -0.01em;
  }
  .faq-item summary::after {
    content: '›';
    font-size: 22px;
    line-height: 1;
    color: var(--muted);
    transform: rotate(90deg);
    transition: transform .2s ease;
  }
  .faq-item[open] summary::after { transform: rotate(-90deg); }
  .faq-item p { padding: 0 20px 18px; font-size: 15px; }

  /* --- Анкета: инпуты как в iOS --- */
  .lead-form { padding: 24px 22px; }
  .field label {
    font-family: var(--sans);
    font-size: 13px;
    font-weight: 600;
    text-transform: none;
    letter-spacing: 0;
    color: var(--muted);
  }
  .field input, .field select {
    min-height: 50px;
    border-radius: var(--r-sm);
    border: 1px solid var(--glass-line);
    background: rgba(246, 244, 240, .05);
    padding: 13px 15px;
    font-family: var(--sans);
    font-size: 16px;
    color: var(--text);
  }
  [data-theme="light"] .field input,
  [data-theme="light"] .field select { background: rgba(255, 255, 255, .65); }
  .field input:focus, .field select:focus {
    outline: none;
    border-color: var(--accent);
    box-shadow: 0 0 0 4px var(--focus-ring);
  }
  .consent input { border-radius: 6px; }
  .consent span { font-size: 13px; line-height: 1.45; color: var(--muted); }

  /* --- Нижняя панель: плавающая капсула --- */
  .m-bar {
    left: 12px; right: 12px; bottom: 12px;
    border-radius: var(--r-pill);
    background: var(--glass-strong);
    border: 1px solid var(--glass-line);
    box-shadow: var(--shadow-2);
    padding: 8px;
    gap: 8px;
  }
  @supports ((backdrop-filter: blur(1px))) {
    .m-bar {
      -webkit-backdrop-filter: blur(30px) saturate(200%);
      backdrop-filter: blur(30px) saturate(200%);
    }
  }
  .m-bar .btn { border-radius: var(--r-pill); min-height: 48px; }
  .m-bar__call { border-radius: var(--r-pill); border-width: 1px; border-color: var(--glass-line); }

  /* --- Cookie-баннер: карточка со стеклом --- */
  .cookie {
    left: 12px; right: 12px; bottom: 12px;
    border-radius: var(--r-lg);
    background: var(--glass-strong);
    border: 1px solid var(--glass-line);
    box-shadow: var(--shadow-2);
    padding: 16px 18px;
  }
  @supports ((backdrop-filter: blur(1px))) {
    .cookie {
      -webkit-backdrop-filter: blur(28px) saturate(180%);
      backdrop-filter: blur(28px) saturate(180%);
    }
  }
  .cookie p { font-size: 13px; line-height: 1.45; color: var(--text-soft); }

  /* --- Бегущая строка: спокойные капсулы, без движения --- */
  .ticker-in span {
    font-family: var(--sans);
    font-size: 12px;
    letter-spacing: 0.02em;
    text-transform: none;
    color: var(--muted);
    padding: 12px 18px;
  }

  /* --- Футер --- */
  .footer { font-size: 13px; }
  .footer a { font-size: 13px; }

  @media (max-width: 720px) {
    .header-in { height: 58px; gap: 10px; }
    .hero-title { font-size: clamp(30px, 8.6vw, 40px); }
    .sec-title { font-size: 26px; }
    .dir-card, .price-card, .coach-card, .faq-item, .lead-form, .table-wrap {
      border-radius: var(--r-md);
    }
    .hero::before { inset: -6% -30% auto -30%; height: 46%; }
  }

  /* --- iOS: фильтры-сегменты, тарифные метки, мелкие детали --- */
  .coach-filters {
    gap: 6px;
    padding: 4px;
    background: rgba(246, 244, 240, .04);
    border: 1px solid var(--glass-line);
    border-radius: var(--r-pill);
    width: fit-content;
    max-width: 100%;
  }
  [data-theme="light"] .coach-filters { background: rgba(255, 255, 255, .55); }
  .coach-filter {
    font-family: var(--sans);
    font-size: 14px;
    font-weight: 500;
    letter-spacing: -0.01em;
    text-transform: none;
    border: 0;
    background: transparent;
    color: var(--muted);
    border-radius: var(--r-pill);
    padding: 8px 16px;
    min-height: 36px;
  }
  .coach-filter:hover { color: var(--text); border-color: transparent; }
  .coach-filter[aria-pressed="true"] {
    background: var(--accent);
    border-color: var(--accent);
    color: var(--on-accent);
    box-shadow: 0 4px 14px rgba(0, 0, 0, .22);
  }
  .price-label {
    font-family: var(--sans);
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.02em;
    text-transform: none;
    color: var(--muted);
  }
  .price-per { font-family: var(--sans); font-size: 13px; }
  .price-card.featured {
    border-color: var(--accent);
    box-shadow: var(--shadow-2);
  }
  .sec-sub { color: var(--muted); }
  .faq-item p { color: var(--text-soft); }
  .dir-card:hover { box-shadow: var(--shadow-2); }
  .sched caption, .table-wrap caption { font-family: var(--sans); font-size: 13px; }
  .footer { border-top: 1px solid var(--glass-line); }
  @media (max-width: 720px) {
    .coach-filters { flex-wrap: nowrap; overflow-x: auto; width: auto; }
  }

  @media (prefers-contrast: more) {
    .header, .mobile-menu, .m-bar, .cookie, .dir-card, .price-card,
    .coach-card, .faq-item, .lead-form, .table-wrap {
      -webkit-backdrop-filter: none; backdrop-filter: none;
      background: var(--surface);
      box-shadow: none;
    }
  }

  /* ---------- Дополнительные тарифы ---------- */
  .price-extra-wrap { display: grid; grid-template-columns: 1fr 1fr; gap: 14px;
    margin-top: 14px; align-items: start; }
  .price-extra { border: 1px solid var(--hairline); border-radius: var(--radius);
    background: var(--surface); padding: 20px 22px; }
  .price-extra h3 { font-family: var(--font-display); font-size: 15px; letter-spacing: .04em;
    text-transform: uppercase; margin: 0 0 10px; }
  .price-extra-list { display: grid; gap: 0; }
  .price-row { display: flex; justify-content: space-between; gap: 16px; padding: 10px 0;
    border-bottom: 1px solid var(--hairline); font-size: 14px; color: var(--text-soft); }
  .price-row:last-child { border-bottom: 0; }
  .price-row b { font-weight: 700; color: var(--text); white-space: nowrap; }
  .price-extra-note { margin: 12px 0 0; font-size: 12.5px; color: var(--muted); }
  @media (max-width: 720px) { .price-extra-wrap { grid-template-columns: 1fr; } }

  /* ---------- Расписание: плотнее строки ---------- */
  .sched th, .sched td { padding: 12px 14px; font-size: 14px; line-height: 1.35; }
  .sched td { color: var(--text-soft); }
  .sched td:first-child { font-size: 15px; }

  /* ---------- Карточка тренера: текст поверх фото ---------- */
  .coach-grid { scroll-snap-type: x mandatory; }
  .coach-card { scroll-snap-align: start; }
  .coach-link { position: relative; display: block; border-radius: var(--radius); }
  .coach-body {
    position: absolute; left: 0; right: 0; bottom: 0; padding: 13px 14px 14px;
    border-top: 0; background: #111111;
  }
  .coach-name { color: #fff; font-size: 17px; line-height: 1.25; padding-right: 38px; }
  .coach-spec { color: rgba(246,244,240,.72); font-size: 12.5px; line-height: 1.35;
    margin-top: 4px; padding-right: 38px;
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .coach-badge { position: absolute; top: 10px; left: 10px; z-index: 2;
    font-size: 11px; font-weight: 600; letter-spacing: .02em; color: #fff;
    background: rgba(23,19,15,.6); border: 1px solid rgba(255,255,255,.12);
    -webkit-backdrop-filter: blur(8px); backdrop-filter: blur(8px);
    padding: 4px 10px; border-radius: 999px; }
  .coach-go { position: absolute; right: 12px; bottom: 15px; width: 30px; height: 30px;
    border-radius: 999px; display: grid; place-items: center; color: var(--accent);
    background: rgba(255,106,88,.16); border: 1px solid rgba(255,255,255,.14); }
  .coach-go svg { width: 15px; height: 15px; }
  .coach-link:focus-visible { outline: 2px solid var(--accent); outline-offset: 4px; border-radius: var(--radius); }
  /* Карточки статичные: без transform/filter при наведении */
  .coach-photo img, .coach-card:hover .coach-photo img { filter: grayscale(1); transform: none; transition: none; }


  /* ==========================================================================
     EDITORIAL LAYER — референс: крупный узкий шрифт, красные блоки, бумага.
     Идёт после iOS-слоя и перекрывает стекло/капсулы.
     ========================================================================== */
  :root {
    --ed-red: #E23A2E;
    --ed-ink: #111111;
    --ed-paper: #F6F4F0;
    --ed-mono: var(--font-mono);
  }
  .container { max-width: 1240px; padding-left: 32px; padding-right: 32px; }
  body { background: var(--bg); }

  /* ---------- шапка ---------- */
  .header { background: var(--bg); border-bottom: 1px solid var(--hairline); box-shadow: none; }
  @supports ((backdrop-filter: blur(1px))) {
    .header { -webkit-backdrop-filter: none; backdrop-filter: none; }
  }
  .header-in { min-height: 76px; gap: 24px; }
  .logo-text { letter-spacing: -0.01em; }
  .nav { gap: 26px; }
  .nav a { font-family: var(--ed-mono); font-size: 12px; letter-spacing: .12em;
    text-transform: uppercase; font-weight: 500; }
  .nav a:hover { color: var(--ed-red); }
  .head-phone { background: var(--ed-ink); color: var(--ed-paper); border-radius: 0;
    padding: 14px 18px; font-family: var(--ed-mono); font-size: 12px; letter-spacing: .08em;
    font-weight: 500; }
  .head-phone:hover { background: var(--ed-red); color: #fff; }
  .theme-toggle { border-radius: 0; }

  /* ---------- hero ---------- */
  .hero { padding: 74px 0 68px; }
  .hero::before { display: none; }
  .hero-in { grid-template-columns: 1.08fr .92fr; gap: 48px; align-items: end; }
  .hero-title { font-family: var(--font-display); font-weight: 700; text-transform: uppercase;
    font-size: clamp(54px, 7.1vw, 112px); line-height: .86; letter-spacing: -.01em; }
  .hero-title .kin { overflow: visible; padding-bottom: 0; margin-bottom: 0; }
  .hero-title .kin b { animation: none; }
  .c-card { border-radius: 0; background: var(--bg); }
  .hero-sub { font-size: 15px; line-height: 1.55; max-width: 390px; margin: 28px 0 30px;
    color: var(--text-soft); }
  .hero-cta { gap: 18px; align-items: center; }
  .hero-cta .btn-primary { background: var(--ed-ink); color: var(--ed-paper); border-radius: 0;
    padding: 17px 26px; font-family: var(--ed-mono); font-size: 11px; font-weight: 500;
    letter-spacing: .14em; text-transform: uppercase; }
  .hero-cta .btn-primary:hover { background: var(--ed-red); color: #fff; }
  .hero-note { font-family: var(--ed-mono); font-size: 12px; letter-spacing: .03em;
    color: var(--muted); }
  .hero-meta { margin-top: 18px; font-family: var(--ed-mono); font-size: 12px;
    letter-spacing: .06em; text-transform: uppercase; color: var(--muted); }
  .hero-facts { display: flex; flex-wrap: wrap; gap: 10px 22px; margin-top: 22px; }
  .hero-facts li { background: none; border: 0; padding: 0; border-radius: 0;
    font-family: var(--ed-mono); font-size: 12px; letter-spacing: .05em;
    text-transform: uppercase; color: var(--text-soft); }
  .hero-facts li::before { content: '●'; color: var(--ed-red); margin-right: 6px; }
  .hero-photo { position: relative; overflow: visible; border-radius: 0; z-index: 1; }
  .hero-copy { position: relative; z-index: 2; }
  .hero-photo picture { position: relative; z-index: 1; display: block; }
  .hero-photo::before { content: ''; position: absolute; inset: 26px -22px -22px 26px;
    background: var(--ed-red); z-index: 0; }
  .hero-photo img { border-radius: 0; filter: grayscale(1) contrast(1.05); }

  /* ---------- бегущая строка ---------- */
  .ticker { background: var(--ed-ink); border: 0; }
  .ticker-in span { font-family: var(--ed-mono); font-size: 12px; letter-spacing: .14em;
    text-transform: uppercase; color: var(--ed-paper); }
  .ticker-in span::after { color: var(--ed-red); }

  /* ---------- заголовки секций ---------- */
  .sec-title { font-family: var(--font-display); text-transform: uppercase; font-weight: 700;
    font-size: clamp(36px, 4.6vw, 64px); line-height: .9; letter-spacing: -.01em; }
  .sec-title::before { content: ''; display: inline-block; width: 9px; height: 9px;
    background: var(--ed-red); margin-right: 16px; vertical-align: .32em; }
  .sec-sub { font-size: 15px; max-width: 540px; color: var(--muted); }

  /* ---------- о зале ---------- */
  .about-grid { gap: 48px; }
  .about-num { color: #A93220; font-family: var(--ed-mono); }
  [data-theme="dark"] .about-num { color: #FF8676; }
  .about-list h3, .about-item h3 { font-family: var(--font-display); text-transform: uppercase; }

  /* ---------- программы ---------- */
  .dir-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 40px;
    border-top: 1px solid var(--hairline); }
  .dir-card { border: 0; border-bottom: 1px solid var(--hairline); border-radius: 0;
    background: none; padding: 24px 0; }
  .dir-card:hover { background: none; box-shadow: none; border-color: var(--hairline); }
  .dir-title { font-family: var(--font-display); text-transform: uppercase; font-size: 28px; }
  .dir-num { color: #A93220; font-family: var(--ed-mono); }
  [data-theme="dark"] .dir-num { color: #FF8676; }
  .dir-desc { font-size: 14px; color: var(--muted); }

  /* ---------- тренеры ---------- */
  .coach-filters { background: none; border: 0; border-bottom: 1px solid var(--hairline);
    border-radius: 0; gap: 0; }
  .coach-filter { background: none; border: 0; border-bottom: 2px solid transparent;
    border-radius: 0; padding: 12px 14px; font-family: var(--ed-mono); font-size: 11px;
    letter-spacing: .1em; text-transform: uppercase; }
  .coach-filter[aria-pressed="true"] { background: none; color: var(--text);
    border-bottom-color: var(--ed-red); }
  .coach-card { border-radius: 0; }
  .coach-arrow { border-radius: 0; }
  .coach-name { font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0; }
  .coach-spec { font-family: var(--font-text); color: #F6F4F0;
    text-shadow: 0 1px 3px rgba(0, 0, 0, .55); }

  /* ---------- цены ---------- */
  .price-grid { gap: 0; border-top: 1px solid var(--hairline); }
  .price-card { border: 0; border-bottom: 1px solid var(--hairline); border-radius: 0;
    background: none; padding: 26px 22px; }
  .price-card.featured { background: var(--ed-ink); color: var(--ed-paper); }
  .price-card.featured .price-label, .price-card.featured .price-per,
  .price-card.featured .price-amount, .price-card.featured .price-list li { color: var(--ed-paper); }
  .price-card.featured .price-list li::before { color: var(--ed-red); }
  .price-card .btn { border-radius: 0; background: var(--ed-ink); color: var(--ed-paper);
    border-color: var(--ed-ink); }
  .price-card.featured .btn { background: #B3261C; border-color: #B3261C; color: #fff; }
  .price-amount { font-family: var(--font-display); font-size: clamp(44px, 4vw, 58px);
    letter-spacing: -.01em; }
  .price-label { font-family: var(--ed-mono); font-size: 12px; letter-spacing: .09em;
    text-transform: uppercase; }
  .price-extra { border-radius: 0; background: var(--surface); }
  .price-chip { border-radius: 0; background: #B3261C; color: #fff; font-size: 12px; }

  /* ---------- расписание ---------- */
  .sched { border: 1px solid var(--hairline); }
  .sched thead th, [data-theme="light"] .sched thead th,
  [data-theme="light"] .sched thead th:first-child {
    background: var(--ed-ink); color: var(--ed-paper); border: 0;
    font-family: var(--ed-mono); font-size: 12px; letter-spacing: .09em; }
  .sched td { font-family: var(--font-text); }

  /* ---------- FAQ ---------- */
  .faq-item { background: none; border: 0; border-bottom: 1px solid var(--hairline);
    border-radius: 0; }
  .faq-item summary { font-family: var(--font-display); text-transform: uppercase;
    font-size: 20px; letter-spacing: 0; }
  .faq-item summary::after { color: var(--ed-red); }

  /* ---------- заявка ---------- */
  .lead-form { background: var(--ed-ink); color: var(--ed-paper); border-radius: 0; }
  .lead-form .field label, .lead-form .field > span { color: rgba(246, 244, 240, .72); }
  .lead-form .field input, .lead-form .field select {
    border-radius: 0; background: rgba(255, 255, 255, .12); color: var(--ed-paper);
    border-color: rgba(255, 255, 255, .28); }
  .lead-form .field input::placeholder { color: rgba(246, 244, 240, .66); opacity: 1; }
  #lead, #coaches, #about, #programs, #schedule, #prices, #why, #faq {
    background: var(--bg); }
  .lead-form .consent { color: rgba(246, 244, 240, .85); }
  .lead-form .consent span { color: rgba(246, 244, 240, .85); }
  .lead-form .consent a { color: #FF8676; }
  .lead-form .field.error input { border-color: #FF8676; }
  .lead-form .btn { border-radius: 0; background: #B3261C; border-color: #B3261C; color: #fff; }

  /* ---------- футер ---------- */
  footer { background: var(--ed-ink); color: var(--ed-paper); margin-top: 72px;
    padding: 44px 0 30px; }
  footer .footer-logo { color: var(--ed-paper); }
  footer .footer-note { color: rgba(246, 244, 240, .62); }
  footer .footer-legal a { color: rgba(246, 244, 240, .62); }
  footer .footer-legal a:hover { color: var(--ed-red); }

  /* ---------- телефон ---------- */
  @media (max-width: 860px) {
    .container { padding-left: 20px; padding-right: 20px; }
    .hero { padding: 64px 0 44px; }
    .hero-in { grid-template-columns: 1fr; gap: 28px; }
    .hero-title { font-size: clamp(44px, 13vw, 76px); }
    .hero-photo::before { inset: 16px -12px -12px 16px; }
    .dir-grid { grid-template-columns: 1fr; }
    .sec-title { font-size: clamp(30px, 9vw, 44px); }
    .price-card { padding: 22px 18px; }
    .head-phone { width: 42px; height: 42px; padding: 0; font-size: 0;
      border-radius: 0; background: var(--ed-ink); }
    .head-phone::before { content: '\260E'; font-size: 18px; color: var(--ed-paper); }
    .theme-toggle { display: none; }
    .header-in { height: 60px; gap: 10px; }
    .hero-title { font-size: clamp(36px, 10.4vw, 56px); line-height: .88;
      overflow-wrap: anywhere; }
    .hero-title .kin { overflow: visible; }
    .c-card { padding: 20px; }
  }

  /* ---------- Статистика ---------- */
  .stats { border-top: 1px solid var(--hairline); border-bottom: 1px solid var(--hairline); }
  .stats-in { display: grid; grid-template-columns: repeat(4, 1fr); gap: 24px; padding: 34px 0; }
  .stat b { display: block; font-family: var(--font-display); font-weight: 700;
    font-size: clamp(36px, 4vw, 62px); line-height: .95; letter-spacing: -.01em; }
  .stat b em { color: var(--ed-red); font-style: normal; }
  .stat span { display: block; margin-top: 6px; font-family: var(--ed-mono); font-size: 12px;
    letter-spacing: .09em; text-transform: uppercase; color: var(--muted); }
  @media (max-width: 860px) {
    .stats-in { grid-template-columns: 1fr 1fr; gap: 22px 16px; padding: 26px 0; }
  }

  /* ---------- Финская сауна ---------- */
  .sauna { background: var(--ed-ink); color: var(--ed-paper); padding: 64px 0; }
  .sauna .sec-title { color: var(--ed-paper); }
  .sauna .sec-sub { color: rgba(246, 244, 240, .72); max-width: 540px; }
  .sauna-in { display: grid; grid-template-columns: 1.1fr .9fr; gap: 48px; align-items: center; }
  .sauna-list { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 22px; padding: 0; list-style: none; }
  .sauna-list li { font-family: var(--ed-mono); font-size: 12px; letter-spacing: .06em;
    text-transform: uppercase; border: 1px solid rgba(246, 244, 240, .25); padding: 8px 12px; }
  .sauna-visual { position: relative; border: 1px solid rgba(246, 244, 240, .16);
    padding: 28px; min-height: 280px; display: flex; align-items: center;
    justify-content: space-between; gap: 24px; overflow: hidden;
    background:
      repeating-linear-gradient(90deg, rgba(255, 255, 255, .045) 0 2px, transparent 2px 28px),
      linear-gradient(120deg, #2b1a13 0%, #17110e 62%); }
  .sauna-visual::before { content: ''; position: absolute; width: 300px; height: 300px;
    right: -70px; top: -70px; border-radius: 50%;
    background: radial-gradient(circle, rgba(226, 58, 46, .55), transparent 66%);
    filter: blur(8px); }
  .sauna-gauge { position: relative; flex: none; width: 170px; height: 170px;
    border-radius: 50%; display: grid; place-items: center;
    background: conic-gradient(var(--ed-red) 0 72%, rgba(246, 244, 240, .14) 72% 100%); }
  .sauna-gauge::before { content: ''; position: absolute; inset: 12px; border-radius: 50%;
    background: #17110e; }
  .sauna-gauge b { position: relative; font-family: var(--font-display); font-weight: 700;
    font-size: 54px; line-height: 1; color: var(--ed-paper); text-align: center; }
  .sauna-gauge small { display: block; margin-top: 6px; font-family: var(--ed-mono);
    font-size: 9px; letter-spacing: .16em; text-transform: uppercase;
    color: rgba(246, 244, 240, .6); }
  .sauna-note { position: relative; font-family: var(--ed-mono); font-size: 11px;
    letter-spacing: .14em; text-transform: uppercase; color: rgba(246, 244, 240, .65); }
  .sauna-note b { display: block; margin-top: 10px; font-family: var(--font-display);
    font-weight: 700; font-size: 26px; letter-spacing: 0; text-transform: none;
    color: var(--ed-paper); }
  @media (max-width: 860px) {
    .sauna { padding: 44px 0; }
    .sauna-in { grid-template-columns: 1fr; gap: 28px; }
  }

  /* ---------- Тренеры: две строки вместо длинной ленты ---------- */
  #coaches .coach-grid { display: grid; grid-auto-flow: column;
    grid-template-rows: repeat(2, auto); grid-auto-columns: 240px; gap: 14px;
    overflow-x: auto; scroll-snap-type: x mandatory; align-items: start;
    padding-bottom: 6px; }
  @media (max-width: 860px) {
    #coaches .coach-grid { grid-auto-columns: 200px; gap: 10px; }
  }
  /* ---------- Логотип в футере: светлый круг ---------- */
  .footer-logo .logo-img { width: 64px; height: 64px; object-fit: contain;
    background: var(--ed-paper); border-radius: 50%; padding: 10px; box-sizing: border-box; }

  /* ---------- Шапка: название как логотип ---------- */
  /* шапка: шрифт и размер не меняем */

  /* ---------- Почему мы: история, а не карточки ---------- */
  #why .why-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 36px 56px; margin-top: 38px; }
  #why .why-item { border-top: 1px solid var(--hairline); padding-top: 22px; }
  #why .why-item:nth-child(1) { grid-column: 1 / -1; border-top: 0; padding-top: 0; }
  #why .why-num { font-family: var(--ed-mono); font-size: 12px; color: var(--ed-red); }
  #why .why-title { font-family: var(--font-display); font-weight: 700; text-transform: uppercase;
    font-size: clamp(24px, 2.6vw, 38px); line-height: .95; margin: 12px 0 8px; }
  #why .why-item:nth-child(1) .why-title { font-size: clamp(40px, 5.2vw, 72px); max-width: 900px; }
  #why .why-desc { color: var(--text-soft); font-size: 15px; line-height: 1.55; max-width: 62ch; }

  /* ---------- Зал: разделитель «Доп услуги» ---------- */
  .about-divider { grid-column: 1 / -1; border-top: 1px solid var(--hairline); padding-top: 18px;
    margin-top: 8px; }
  .about-divider span { font-family: var(--ed-mono); font-size: 12px; letter-spacing: .14em;
    text-transform: uppercase; color: var(--ed-red); }

  /* ---------- Доп услуги ---------- */
  .extra { background: var(--bg); }
  .extra-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 14px; margin-top: 38px; }
  .extra-card { border: 1px solid var(--hairline); padding: 24px; background: var(--surface); }
  .extra-num { font-family: var(--ed-mono); font-size: 12px; color: var(--ed-red); }
  .extra-card h3 { font-family: var(--font-display); font-weight: 700; text-transform: uppercase;
    font-size: 26px; margin: 10px 0 8px; }
  .extra-card p { color: var(--muted); font-size: 14px; margin: 0; }
  .extra-card--sauna { padding: 0; display: flex; flex-direction: column; }
  .extra-card--sauna img { width: 100%; height: 220px; object-fit: cover; display: block; }
  .extra-card--sauna > div { padding: 20px 24px 24px; }
  @media (max-width: 860px) { .extra-grid { grid-template-columns: 1fr; } }

  /* ---------- Модалка записи ---------- */
  .modal { position: fixed; inset: 0; z-index: 90; display: none; }
  body.modal-open { overflow: hidden; }
  .modal.open { display: flex; align-items: center; justify-content: center; padding: 20px;
    background: rgba(17, 17, 17, .66); }
  .modal-card { position: relative; width: min(460px, 100%); background: var(--ed-paper);
    color: var(--ed-ink); border: 1px solid var(--ed-ink); padding: 28px; }
  [data-theme="dark"] .modal-card { background: #17130F; color: var(--ed-paper);
    border-color: rgba(246, 244, 240, .25); }
  .modal-close { position: absolute; top: 8px; right: 12px; background: none; border: 0;
    font-size: 28px; line-height: 1; cursor: pointer; color: inherit; }
  .modal-card h2 { font-family: var(--font-display); font-weight: 700; text-transform: uppercase;
    font-size: 34px; margin: 0 0 6px; }
  .modal-card > p { color: var(--muted); font-size: 14px; margin: 0 0 16px; }
  .modal-card form { display: grid; gap: 12px; }
  .modal-card .field span { font-family: var(--ed-mono); font-size: 11px; letter-spacing: .1em;
    text-transform: uppercase; color: var(--muted); }
  .modal-card input[type="text"], .modal-card input[type="tel"] {
    width: 100%; min-height: 48px; padding: 0 14px; background: var(--bg);
    color: var(--text); border: 1px solid var(--hairline); font-size: 16px; }
  .modal-card .consent { font-size: 12.5px; color: var(--muted); }
  .modal-card .btn { width: 100%; margin-top: 4px; }
  .modal-ok { display: none; padding: 12px 0 4px; }
  .modal-ok.is-on { display: block; }
  .modal-ok b { display: block; font-family: var(--font-display); font-size: 26px;
    text-transform: uppercase; margin-bottom: 6px; }
  .modal-ok p { color: var(--muted); margin: 0; }
  .modal-error { color: #B3261C; font-size: 12.5px; margin: 0; }

  /* ---------- Карта: переключатель ---------- */
  .map-column { display: flex; flex-direction: column; gap: 10px; }
  .map-switch { display: flex; gap: 6px; }
  .map-switch button { font-family: var(--ed-mono); font-size: 12px; letter-spacing: .08em;
    text-transform: uppercase; padding: 10px 14px; border: 1px solid var(--hairline);
    background: none; color: var(--text); cursor: pointer; }
  .map-switch button.is-on { background: var(--ed-ink); color: var(--ed-paper);
    border-color: var(--ed-ink); }
  .map-column .map { flex: 1; }

  /* ==========================================================================
     Мобильная вёрстка: серый фон, одна колонка, компактное расписание
     ========================================================================== */
  [data-theme="light"] {
    --bg: #DFDBD4;
    --surface: #EAE5DE;
    --raised: #D2CCC3;
    --hairline: rgba(23, 19, 15, .16);
    --glass: rgba(237, 232, 225, .82);
    --glass-strong: rgba(237, 232, 225, .96);
  }
  .c-card { background: var(--surface); }
  /* шапка чуть темнее фона */
  [data-theme="light"] .header { background: #D7D1C8; }
  /* у фактов первого экрана не белые плашки */
  [data-theme="light"] .hero-facts li { background: transparent; }
  /* расписание светлее фона, но не белое */
  [data-theme="light"] .table-wrap { background: transparent; }
  [data-theme="light"] .coach-filters { background: transparent; }

  @media (max-width: 860px) {
    #why .why-grid { grid-template-columns: 1fr; gap: 24px; }
    #why .why-item:nth-child(1) .why-title { font-size: clamp(34px, 10vw, 48px); }
    #why .why-title { font-size: clamp(24px, 7.6vw, 34px); }
    .extra-card { padding: 20px; }
    .extra-card--sauna > div { padding: 16px 20px 20px; }
    .price-card.featured { padding-top: 20px; }
    .price-chip { position: static; display: inline-block; align-self: flex-start;
      width: auto; margin: 0 0 10px; padding: 4px 10px; font-size: 11px; }
    .c-card { padding: 18px; }
  }

  /* Расписание на телефоне: вкладки по дням вместо гигантских карточек */
  @media (max-width: 860px) {
    .coach-filters { flex-wrap: wrap; overflow: visible; }
    .coach-filter { padding: 10px 10px; }
    .about-photos { display: grid; grid-template-columns: 1fr 1fr; gap: 10px;
      overflow: visible; padding-bottom: 0; }
    .about-photos .ph-main { grid-column: 1 / -1; }
    .about-photos .ph { width: auto; flex: none; }
    .about-photos img { width: 100%; height: 150px; object-fit: cover; }
    .about-photos .ph-main img { height: 220px; }
  }

  .sched-mobile { border: 1px solid var(--hairline); background: var(--surface); padding: 14px; }
  .sched-tabs { display: grid; grid-template-columns: repeat(7, 1fr); gap: 4px;
    margin-bottom: 12px; }
  .sched-tabs::-webkit-scrollbar { display: none; }
  .sched-tab { border: 1px solid var(--hairline); background: none; color: var(--text);
    padding: 9px 2px; font-family: var(--ed-mono); font-size: 11px; letter-spacing: .04em;
    text-transform: uppercase; cursor: pointer; text-align: center; }
  .sched-tab.is-on { background: var(--ed-ink); color: var(--ed-paper); border-color: var(--ed-ink); }
  .sched-list { display: grid; }
  .sched-row { display: flex; justify-content: space-between; align-items: baseline; gap: 16px;
    padding: 11px 0; border-bottom: 1px solid var(--hairline); font-size: 14px; }
  .sched-row:last-child { border-bottom: 0; }
  .sched-row b { font-family: var(--font-display); font-size: 17px; min-width: 54px; }
  .sched-row span { text-align: right; color: var(--text-soft); }
  .sched-empty { color: var(--muted); font-size: 14px; padding: 10px 0; }

  body { overflow-x: hidden; }
  .map-links { display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: 12px; color: var(--muted); }
  .map-links a { color: var(--accent-ink); text-decoration: none; }
  .map-links a:hover { text-decoration: underline; }
  @media (max-width: 860px) {
    .map-column .map { height: 300px; min-height: 300px; }
    .map-column .map iframe { height: 300px; min-height: 300px; }
  }

  [data-theme="light"] .header { background: #D7D1C8; }
  [data-theme="light"] .hero-facts li { background: transparent; }
  [data-theme="light"] .table-wrap { background: transparent; }
  [data-theme="light"] .coach-filters { background: transparent; }

  /* ==========================================================================
     POWER EDITORIAL — финальный визуальный слой (ТЗ GPT-6.3 Astra)
     Светлая журнальная палитра от логотипа: #E23A2E / #17130F / #DFDBD4
     ========================================================================== */
  :root {
    --bg: #DFDBD4;
    --surface: #EAE5DE;
    --surface-alt: #D7D2CA;
    --text: #17130F;
    --text-soft: #3E3832;
    --muted: #554F48;
    --hairline: #B8B0A6;
    --line: #B8B0A6;
    --line-soft: #CCC5BB;
    --line-strong: #756E65;
    --raised: #D7D2CA;
    --accent: #E23A2E;
    --accent-ink: #AC281F;
    --ed-red: #E23A2E;
    --ed-ink: #17130F;
    --ed-paper: #F4F1EC;
    --glass: transparent;
    --glass-strong: #D7D2CA;
  }
  body { background: var(--bg); color: var(--text); }
  .container { max-width: 1320px; padding-left: 40px; padding-right: 40px; }

  /* ---------- шапка: как колонтитул журнала ---------- */
  .header {
    background: #D7D2CA !important;
    border-bottom: 1px solid var(--line-strong);
    box-shadow: none;
    -webkit-backdrop-filter: none; backdrop-filter: none;
  }
  .header-in { min-height: 72px; gap: 18px; }
  .nav { gap: 22px; }
  .nav a { font-size: 11px; letter-spacing: .1em; color: #3E3832; }
  .nav a:hover { color: var(--red, #E23A2E); }
  .head-phone {
    background: transparent !important; color: var(--text) !important;
    border: 1px solid var(--line-strong); padding: 11px 14px;
    font-family: var(--ed-mono); font-size: 11px; letter-spacing: .05em;
    white-space: nowrap;
  }
  .head-phone:hover { background: var(--text) !important; color: #F4F1EC !important; }
  .head-cta {
    display: inline-flex; align-items: center; justify-content: center;
    min-height: 42px; padding: 0 16px; background: var(--accent, #E23A2E);
    color: #F4F1EC; border: 1px solid var(--accent, #E23A2E);
    font-family: var(--ed-mono); font-size: 11px; letter-spacing: .08em;
    text-transform: uppercase; text-decoration: none; white-space: nowrap;
  }
  .head-cta:hover { background: var(--text); border-color: var(--text); color: #F4F1EC; }
  .theme-toggle { display: none !important; }
  @media (max-width: 1320px) { .head-cta { display: none; } }

  /* ---------- ритм секций ---------- */
  #why, #about, #schedule, #extra, #coaches, #prices, #faq, #contacts {
    padding: 52px 0 !important;
  }
  .lead { padding: 52px 0; background: var(--bg) !important; border-top: 1px solid var(--line-strong); border-bottom: 1px solid var(--line-strong); }

  /* ---------- hero: обложка журнала ---------- */
  .hero { padding: 36px 0 44px !important; position: relative; }
  .hero-in { grid-template-columns: 1.04fr .96fr; gap: 44px; align-items: end; }
  .hero-title {
    font-family: var(--font-display); font-weight: 700; text-transform: uppercase;
    font-size: clamp(52px, 6.1vw, 96px); line-height: .9; letter-spacing: -.025em;
  }
  .hero-title .hero-accent { color: var(--accent, #E23A2E); }
  .hero-sub { font-size: 15.5px; line-height: 1.5; max-width: 430px; margin: 22px 0 24px; color: #3E3832; }
  .hero-cta { gap: 16px; align-items: center; }
  .hero-cta .btn-primary {
    background: var(--accent, #E23A2E); border: 1px solid var(--accent, #E23A2E);
    color: #F4F1EC; border-radius: 0; padding: 16px 24px;
    font-family: var(--ed-mono); font-size: 11px; letter-spacing: .12em; text-transform: uppercase;
  }
  .hero-cta .btn-primary:hover { background: var(--text); border-color: var(--text); color: #F4F1EC; }
  .hero-note { color: #554F48; }
  .hero-meta { color: #554F48; }
  .hero-facts { border-top: 1px solid var(--line-strong); padding-top: 14px; margin-top: 18px; gap: 8px 20px; }
  .hero-facts li { color: #3E3832; }
  .hero-photo { position: relative; overflow: visible; border-radius: 0; }
  .hero-photo::before { display: none !important; }
  .hero-photo picture { position: relative; z-index: 1; display: block; }
  .hero-photo img { border-radius: 0; filter: grayscale(1) contrast(1.08); }
  @media (min-width: 1200px) {
    .hero::before {
      content: 'DYNAMITE GYM · КАЗАНЬ'; display: block !important;
      position: absolute; left: 10px; top: 50%; transform: translateY(-50%) rotate(180deg);
      writing-mode: vertical-rl; font-family: var(--ed-mono); font-size: 9px;
      letter-spacing: .22em; color: #6E665D; white-space: nowrap;
    }
  }

  /* ---------- заголовки секций ---------- */
  .sec-title {
    font-family: var(--font-display); text-transform: uppercase; font-weight: 700;
    font-size: clamp(40px, 4.6vw, 68px); line-height: .92; letter-spacing: -.02em;
    margin-bottom: 20px;
  }
  .sec-title::before {
    content: ''; display: inline-block; width: 32px; height: 3px;
    background: var(--accent, #E23A2E); margin-right: 14px; vertical-align: middle;
  }
  .sec-sub { font-size: 15px; color: #554F48; max-width: 620px; }

  /* ---------- «Почему мы»: три равные колонки ---------- */
  #why .why-grid {
    display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0;
    margin-top: 28px; border-top: 1px solid var(--line-strong); border-bottom: 1px solid var(--line-strong);
  }
  #why .why-item, #why .why-item:nth-child(1) {
    grid-column: auto; border: 0; border-top: 0; padding: 20px 22px 22px; background: transparent;
  }
  #why .why-item + .why-item { border-left: 1px solid var(--line); }
  #why .why-num {
    display: block; font-family: var(--font-display); font-size: clamp(46px, 4.2vw, 66px);
    line-height: 1; letter-spacing: -.02em; color: var(--text);
  }
  #why .why-title, #why .why-item:nth-child(1) .why-title {
    font-family: var(--font-display); font-size: clamp(19px, 1.8vw, 25px); line-height: 1.05;
    margin: 12px 0 8px; color: var(--accent-ink, #AC281F); text-transform: uppercase;
  }
  #why .why-desc { font-size: 14.5px; line-height: 1.5; color: #3E3832; max-width: 34ch; }

  /* ---------- «Зал»: фотографический разворот ---------- */
  .about-grid { grid-template-columns: 1.12fr .88fr; gap: 36px; align-items: start; }
  .about-photos { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
  .about-photos .ph { border: 0; border-radius: 0; overflow: hidden; }
  .about-photos .ph-main { grid-column: 1 / -1; }
  .about-photos img { filter: grayscale(1) contrast(1.04); border-radius: 0; }
  .about-photos .ph:last-child img { filter: saturate(.85) contrast(1.02); }
  .about-list li { padding: 14px 0; }
  .about-list li b { font-family: var(--font-display); text-transform: uppercase; font-size: 17px; }
  .about-divider { border-top: 1px solid var(--line-strong); padding-top: 12px; }
  .about-num { color: var(--accent-ink, #AC281F); }

  /* ---------- расписание: печатная таблица ---------- */
  #schedule .table-wrap {
    border: 0; border-radius: 0; margin-top: 24px; background: transparent;
    box-shadow: none; overflow-x: auto;
  }
  table.sched { border: 0; background: transparent; font-size: 14px; }
  table.sched caption { color: #554F48; padding: 0 0 12px; font-family: var(--ed-mono); font-size: 11px; letter-spacing: .12em; }
  table.sched thead th, [data-theme="light"] .sched thead th {
    background: var(--surface-alt, #D7D2CA) !important; color: var(--text) !important;
    border: 0; border-bottom: 1px solid var(--text);
    font-family: var(--ed-mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase;
  }
  table.sched thead th:first-child, [data-theme="light"] .sched thead th:first-child {
    background: var(--surface-alt, #D7D2CA) !important; color: var(--text) !important;
  }
  table.sched tbody td { border-bottom: 1px solid var(--line); background: transparent; }
  table.sched tbody td:first-child, [data-theme="light"] .sched tbody td:first-child {
    background: var(--bg) !important; font-weight: 700;
  }
  #schedule .sched-mobile { border: 1px solid var(--line); border-radius: 0; }
  .sched-tab.is-on { background: var(--accent, #E23A2E); border-color: var(--accent, #E23A2E); color: #F4F1EC; }

  /* ---------- доп услуги: четыре компактные колонки ---------- */
  #extra .extra-grid {
    grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 0;
    border-top: 1px solid var(--line-strong); border-bottom: 1px solid var(--line-strong);
    margin-top: 26px;
  }
  #extra .extra-card {
    background: transparent; border: 0; border-right: 1px solid var(--line);
    border-radius: 0; padding: 18px 20px 22px;
  }
  #extra .extra-card:last-child { border-right: 0; }
  #extra .extra-card h3 { font-size: clamp(20px, 1.8vw, 25px); margin: 10px 0 8px; line-height: 1.05; }
  #extra .extra-card p { font-size: 13.5px; line-height: 1.45; color: #3E3832; }
  #extra .extra-num { font-family: var(--ed-mono); color: var(--accent-ink, #AC281F); }
  #extra .extra-card--sauna { padding: 0; display: flex; flex-direction: column; }
  #extra .extra-card--sauna img { height: 150px; width: 100%; object-fit: cover; }
  #extra .extra-card--sauna > div { padding: 16px 20px 20px; }

  /* ---------- тренеры: журнальный каталог ---------- */
  .coach-card { border: 0; border-bottom: 1px solid var(--line-strong); border-radius: 0; background: transparent; overflow: hidden; }
  .coach-photo { border-radius: 0; }
  .coach-photo img { filter: grayscale(1) contrast(1.06); }
  .coach-body {
    position: static !important; background: transparent !important; color: var(--text) !important;
    padding: 12px 0 14px !important;
  }
  .coach-name {
    color: var(--text) !important; font-family: var(--font-display); text-transform: uppercase;
    font-size: clamp(17px, 1.3vw, 21px); line-height: 1.05; padding-right: 28px; letter-spacing: 0;
  }
  .coach-spec { color: #554F48 !important; text-shadow: none !important; font-family: var(--font-text); font-size: 12.5px; padding-right: 28px; }
  .coach-go {
    background: none !important; border: 0 !important; color: var(--accent, #E23A2E) !important;
    width: 22px; height: 22px; right: 0; bottom: 14px;
  }
  .coach-go svg { width: 18px; height: 18px; }
  #coaches .coach-filters { border-bottom: 1px solid var(--line-strong); }
  .coach-filter { color: #554F48; }
  .coach-filter[aria-pressed="true"] { color: var(--text); border-bottom-color: var(--accent, #E23A2E); }
  #coaches .coach-grid { grid-auto-columns: 220px; }

  /* ---------- абонементы: светлая тарифная полоса ---------- */
  #prices .price-grid {
    gap: 0; border-top: 1px solid var(--line-strong); border-bottom: 1px solid var(--line-strong);
  }
  #prices .price-card {
    background: transparent; border: 0; border-right: 1px solid var(--line);
    border-radius: 0; padding: 22px 20px 24px; color: var(--text);
  }
  #prices .price-card:last-child { border-right: 0; }
  #prices .price-card.featured {
    background: var(--surface, #EAE5DE); border: 2px solid var(--accent, #E23A2E);
    margin: -1px; color: var(--text);
  }
  #prices .price-card.featured .price-label,
  #prices .price-card.featured .price-per,
  #prices .price-card.featured .price-amount,
  #prices .price-card.featured .price-list li { color: var(--text) !important; }
  #prices .price-card.featured .price-list li::before { color: var(--accent, #E23A2E) !important; }
  #prices .price-card .btn {
    background: transparent; border: 1px solid var(--line-strong); color: var(--text); border-radius: 0;
  }
  #prices .price-card .btn:hover { background: var(--text); color: #F4F1EC; border-color: var(--text); }
  #prices .price-card.featured .btn {
    background: var(--accent, #E23A2E) !important; border-color: var(--accent, #E23A2E) !important;
    color: #F4F1EC !important;
  }
  #prices .price-chip { background: var(--accent, #E23A2E); color: #F4F1EC; }
  #prices .price-extra { background: transparent; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); }

  /* ---------- форма записи: светлый печатный бланк ---------- */
  #lead .lead-form {
    background: var(--surface, #EAE5DE); color: var(--text);
    border: 1px solid var(--line-strong); border-top: 3px solid var(--accent, #E23A2E);
    border-radius: 0; box-shadow: none; padding: 26px 24px;
  }
  #lead .lead-form .field label, #lead .lead-form .field > span { color: #3E3832; }
  #lead .lead-form .field input, #lead .lead-form .field select {
    background: var(--bg); color: var(--text); border: 1px solid var(--line-strong);
    border-radius: 0;
  }
  #lead .lead-form .field input::placeholder { color: #7A7268; opacity: 1; }
  #lead .lead-form .consent, #lead .lead-form .consent span { color: #2E2923; }
  #lead .lead-form .consent a { color: var(--accent-ink, #AC281F); }
  #lead .lead-form .btn { background: var(--accent, #E23A2E); border-color: var(--accent, #E23A2E); color: #F4F1EC; border-radius: 0; }
  #lead .lead-form .btn:hover { background: var(--text); border-color: var(--text); }
  #lead .lead-note { color: #554F48; }
  #lead .lead-trainer { background: var(--surface); color: #3E3832; border-left: 3px solid var(--accent, #E23A2E); }
  #lead .lead-ok b { color: var(--text); }
  #lead .lead-ok p { color: #554F48; }
  #lead .consent-err, #lead .err-msg, #lead .lead-error { color: #A32118; }

  /* ---------- FAQ: единый список ---------- */
  #faq .faq-item { background: transparent; border: 0; border-bottom: 1px solid var(--line); border-radius: 0; }
  #faq .faq-item summary { font-family: var(--font-display); text-transform: uppercase; font-size: 22px; padding: 16px 0; color: var(--text); }
  #faq .faq-item p { color: #3E3832; font-size: 15.5px; }

  /* ---------- контакты: строки вместо плашек ---------- */
  #contacts .contact-grid { grid-template-columns: .8fr 1.2fr; gap: 32px; margin-top: 28px; }
  #contacts .contact-info { gap: 0; }
  #contacts .c-card { background: transparent; border: 0; border-bottom: 1px solid var(--line); border-radius: 0; padding: 16px 0; }
  #contacts .c-card:first-child { border-top: 1px solid var(--line-strong); }
  #contacts .c-label { color: var(--accent-ink, #AC281F); }
  #contacts .chip { border: 1px solid var(--line-strong); border-radius: 0; background: transparent; color: var(--text); }
  #contacts .chip:hover { background: var(--text); color: #F4F1EC; }
  #contacts .map, #contacts .map iframe { border-radius: 0; }
  #contacts .map { border: 1px solid var(--line-strong); background: var(--surface); }

  /* ---------- футер: нижний колонтитул, без чёрной полосы ---------- */
  footer, .footer {
    background: var(--surface-alt, #D7D2CA) !important; color: var(--text) !important;
    border-top: 1px solid var(--text); margin-top: 0; padding: 26px 0;
  }
  footer .footer-logo, footer .footer-note, footer .footer-legal a { color: var(--text) !important; }
  footer .footer-note { color: #554F48 !important; }
  footer .footer-legal a { color: #554F48 !important; }
  footer .footer-legal a:hover { color: var(--accent, #E23A2E) !important; }
  .footer-logo .logo-img { background: transparent !important; border-radius: 0 !important; padding: 0 !important; width: 52px !important; height: 52px !important; object-fit: contain; }

  /* ---------- кнопки и мобильная панель ---------- */
  .btn { border-radius: 0; }
  .btn-primary { background: var(--accent, #E23A2E); border-color: var(--accent, #E23A2E); color: #F4F1EC; }
  .btn-primary:hover { background: var(--text); border-color: var(--text); color: #F4F1EC; }
  .btn-outline { background: transparent; border-color: var(--line-strong); color: var(--text); }
  .btn-outline:hover { background: var(--text); color: #F4F1EC; border-color: var(--text); }
  .mobile-menu { background: var(--bg); color: var(--text); }
  .m-bar { background: var(--surface) !important; color: var(--text) !important; border-top: 1px solid var(--line-strong); border-radius: 0; box-shadow: none; }
  .m-bar .btn { background: var(--accent, #E23A2E); color: #F4F1EC; }
  .cookie { background: var(--surface); color: var(--text); border-top: 1px solid var(--line-strong); box-shadow: none; }
  .cookie__text p { color: #3E3832; }

  /* ---------- мобильная версия ---------- */
  @media (max-width: 980px) {
    #why .why-grid { grid-template-columns: 1fr; }
    #why .why-item + .why-item { border-left: 0; border-top: 1px solid var(--line); }
    #extra .extra-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    #extra .extra-card:nth-child(2) { border-right: 0; }
    #extra .extra-card:nth-child(-n+2) { border-bottom: 1px solid var(--line); }
  }
  @media (max-width: 860px) {
    .container { padding-left: 20px; padding-right: 20px; }
    .header-in { gap: 10px; }
    .head-phone { width: 42px; height: 42px; padding: 0 !important; font-size: 0 !important;
      border: 1px solid var(--line-strong); overflow: hidden; }
    .hero-in { grid-template-columns: 1fr; gap: 28px; align-items: start; }
    #why, #about, #schedule, #extra, #coaches, #prices, #faq, #contacts { padding: 36px 0 !important; }
    .lead { padding: 36px 0; }
    .hero { padding: 92px 0 32px !important; }
    .hero-title { font-size: clamp(44px, 13vw, 76px); }
    .sec-title { font-size: clamp(32px, 9.4vw, 46px); }
    .sec-title::before { width: 20px; height: 3px; margin-right: 10px; }
    .about-grid { grid-template-columns: 1fr; gap: 24px; }
    #prices .price-card, #prices .price-card:last-child { border-right: 0; border-bottom: 1px solid var(--line); padding: 18px 16px; }
    #prices .price-card.featured { border: 2px solid var(--accent, #E23A2E); margin: 0 0 8px; }
    #extra .extra-grid { grid-template-columns: 1fr; }
    #extra .extra-card, #extra .extra-card:nth-child(2), #extra .extra-card:nth-child(-n+2) {
      border-right: 0; border-bottom: 1px solid var(--line); padding: 16px 0 18px;
    }
    #extra .extra-card:last-child { border-bottom: 0; }
    #extra .extra-card--sauna { padding: 0; }
    #extra .extra-card--sauna > div { padding: 14px 0 16px; }
    #contacts .contact-grid { grid-template-columns: 1fr; gap: 22px; }
    #faq .faq-item summary { font-size: 18px; padding: 14px 0; }
    #coaches .coach-grid { grid-auto-columns: 190px; }
    footer, .footer { padding: 22px 0; }
    .footer-logo .logo-img { width: 44px !important; height: 44px !important; }
  }

  /* ---------- POWER EDITORIAL — уточнения после QA GPT-6.3 Astra ---------- */
  .hero::before { background: none !important; inset: auto !important; }
  .hero { padding: 96px 0 44px !important; }
  .hero-in { min-height: 0 !important; padding-block: 0 !important; }
  .hero-sub { font-size: 17px; line-height: 1.5; max-width: 42ch; }
  .hero-facts { font-size: 13px; line-height: 1.6; letter-spacing: .035em; color: #17130F; }
  @media (min-width: 992px) {
    .hero-photo { aspect-ratio: 5 / 4; }
    .hero-photo picture { height: 100%; }
    .hero-photo img { width: 100%; height: 100%; object-fit: cover; }
  }
  #why .why-item, #why .why-item:nth-child(1) { padding: 28px 24px; }
  #why .why-num { font-size: 64px; line-height: 1; margin-bottom: 14px; }
  #why .why-title, #why .why-item:nth-child(1) .why-title { line-height: 1.05; margin-bottom: 10px; }
  .sec-title { line-height: .98; text-wrap: balance; margin-bottom: 32px; }
  #coaches .coach-grid { gap: 24px 14px; align-items: stretch; }
  .coach-card { display: flex; flex-direction: column; box-shadow: none; border-bottom: 1px solid rgba(23,19,15,.4); }
  .coach-body { flex: 1; min-height: 88px; padding-block: 12px !important; }
  #prices .price-grid, #prices .price-card, #lead .lead-form, #faq .faq-item, #contacts .c-card, .extra-card { box-shadow: none !important; }
  #prices .price-card.featured { background: #ECE8E2; }
  #lead .lead-form { background: transparent; }
  #faq .faq-list { border-top: 1px solid rgba(23,19,15,.4); }
  #faq .faq-item { border-bottom: 1px solid rgba(23,19,15,.4); }
  .head-phone svg { color: var(--text) !important; }
  @media (max-width: 600px) {
    #why .why-item, #why .why-item:nth-child(1) { padding: 24px 0; }
    .sec-title { font-size: clamp(28px, 8.2vw, 38px); line-height: 1; margin-bottom: 24px; }
    .coach-grid { grid-auto-columns: calc((100% - 14px) / 2); }
    .head-phone, .burger { border-radius: 0 !important; width: 44px; height: 44px; border: 1px solid var(--text) !important; background: transparent !important; }
    .head-phone { color: var(--text) !important; display: grid; place-items: center; }
    .head-phone::before { color: var(--text) !important; }
    .head-phone svg { color: var(--text) !important; }
  }

  /* ---------- Карта: 2ГИС-предпоказ рядом с Яндексом ---------- */
  .map { position: relative; }
  .map-gis { display: block; position: absolute; inset: 0; width: 100%; height: 100%;
    overflow: hidden; background: var(--surface); color: var(--ink); text-decoration: none;
    opacity: 0; visibility: hidden; pointer-events: none; }
  .map-gis.is-on { opacity: 1; visibility: visible; pointer-events: auto; }
  .map iframe[hidden] { display: none !important; }
  .map-gis img { display: block; width: 100%; height: 100%; object-fit: cover; }
  .map-gis-pin { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -100%);
    background: var(--accent, #E23A2E); color: #F4F1EC; padding: 9px 12px 8px;
    font-family: var(--font-display); font-size: 15px; line-height: 1; text-transform: uppercase;
    letter-spacing: .02em; text-align: left; pointer-events: none; white-space: nowrap; }
  .map-gis-pin::after { content: ''; position: absolute; left: 50%; top: 100%;
    transform: translateX(-50%); border: 7px solid transparent; border-top-color: var(--accent, #E23A2E); }
  .map-gis-pin b { display: block; font-weight: 700; }
  .map-gis-pin small { display: block; margin-top: 5px; font-family: var(--font-text);
    font-size: 10px; font-weight: 500; letter-spacing: 0; text-transform: none; opacity: .9; }
  .map-gis-open { position: absolute; right: 12px; bottom: 12px; padding: 8px 10px;
    background: var(--surface-alt, #D7D2CA); border: 1px solid var(--line-strong);
    font-family: var(--ed-mono); font-size: 10px; letter-spacing: .06em; text-transform: uppercase; }
  .map-gis:hover .map-gis-open { background: var(--ink); color: #F4F1EC; }
  @media (max-width: 600px) {
    .map-gis-pin { font-size: 13px; padding: 7px 9px; max-width: 90%; white-space: normal; }
    .map-gis-pin small { font-size: 9px; }
  }
</style>
</head>
<body>

<!-- ==================== ШАПКА ==================== -->
<header class="header">
  <div class="container header-in">
    <a class="logo" href="#top">
      <!--c:logo:start-->
      <!--c:logo:end-->
    </a>
    <nav class="nav" aria-label="Основная навигация">
      <a href="#about">Зал</a>
      <a href="#extra">Доп услуги</a>
      <a href="#coaches">Тренеры</a>
      <a href="#schedule">Расписание</a>
      <a href="#prices">Цены</a>
      <a href="#contacts">Контакты</a>
    </nav>
    <!--c:telhead:start-->
    <a class="head-phone" href="tel:+79001234567">+7 (900) 123-45-67</a>
<!--c:telhead:end-->
    <a class="head-cta" href="#lead">Записаться</a>
    <button class="theme-toggle" id="themeToggle" aria-label="Переключить светлую или тёмную тему" title="Светлая / тёмная тема">
      <svg class="icon-moon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>
      <svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
    </button>
    <button class="burger" id="burger" aria-label="Открыть меню" aria-expanded="false">
      <span></span><span></span><span></span>
    </button>
  </div>
</header>
<div class="mobile-menu" id="mobileMenu">
  <a href="#about">Зал</a>
  <a href="#extra">Доп услуги</a>
  <a href="#coaches">Тренеры</a>
  <a href="#schedule">Расписание</a>
  <a href="#prices">Цены</a>
  <a href="#contacts">Контакты</a>
  <!--c:telmenu:start-->
  <a class="mm-phone" href="tel:+79001234567">+7 (900) 123-45-67</a>
<!--c:telmenu:end-->
</div>

<!-- ==================== 1. ПЕРВЫЙ ЭКРАН ==================== -->
<section class="hero" id="top">
  <div class="container hero-in">
    <div class="hero-copy" data-stagger>
      <h1 class="hero-title"><span class="kin"><b style="--i:0">{{hero.k1}}</b></span><br /><span class="kin"><b style="--i:1">{{hero.k2}}</b></span> <span class="kin"><b style="--i:2">{{hero.k3}}</b></span> <span class="kin"><b class="hero-accent" style="--i:3">{{hero.k4}}</b></span></h1>
      <p class="hero-sub">{{hero.sub}}</p>
      <div class="hero-cta">
        <a class="btn btn-primary" href="#lead">{{hero.cta}}</a>
        <span class="hero-note">{{hero.note}}</span>
      </div>
      <!--c:heroeyebrow:start-->
      <p class="hero-meta">Казань · Ямашева, 71А</p>
<!--c:heroeyebrow:end-->
      <ul class="hero-facts">
<!--c:facts:start-->        <li>Разовое — 500 ₽</li>
        <li>8 занятий — 3 200 ₽</li>
        <li>Безлимит — 4 500 ₽</li>
<!--c:facts:end-->
      </ul>
    </div>
    <div class="hero-photo">
      <picture>
        <source media="(max-width: 700px)" srcset="assets/hero-390x260.webp" type="image/webp" />
        <img src="assets/gym-hall.webp" alt="Тренажёрный зал «Динамит»: ряды силовых тренажёров с синей обивкой и стойки с гантелями"
             width="900" height="600" loading="eager" fetchpriority="high" decoding="async"
             onerror="this.onerror=null;this.src='assets/gym-hall.jpg'" />
      </picture>
    </div>
  </div>
</section>

<!-- ==================== 2. ПОЧЕМУ МЫ ==================== -->
<section id="why">
  <div class="container">
    <h2 class="sec-title">{{why.title}}</h2>
    <div class="why-grid" data-stagger>
<!--c:whyitems:start-->      <div class="why-item">
        <span class="why-num">01</span>
        <h3 class="why-title">Профессиональное оборудование</h3>
        <p class="why-desc">Силовые станции, свободные веса и кардио рассчитаны на ежедневную нагрузку. Следим за состоянием и постепенно обновляем парк.</p>
      </div>
      <div class="why-item">
        <span class="why-num">02</span>
        <h3 class="why-title">Тренеры-чемпионы</h3>
        <p class="why-desc">Действующие и бывшие спортсмены: показывают движение сами и стоят рядом, пока техника не встанет.</p>
      </div>
      <div class="why-item">
        <span class="why-num">03</span>
        <h3 class="why-title">Атмосфера</h3>
        <p class="why-desc">Зал, куда возвращаются после пауз и приводят детей. Без пафоса и очередей к тренажёрам.</p>
      </div>
      <!--c:whyitems:end-->
    </div>
  </div>
</section>


<!-- ==================== 2. О ЗАЛЕ ==================== -->
<section id="about">
  <div class="container">
    <h2 class="sec-title">{{about.title|nlbr}}</h2>
    <div class="about-grid">
      <div class="about-photos" data-stagger>
        <div class="ph ph-main"><img src="assets/gym-main.webp" alt="Силовая зона зала: тренажёры, стойки и свободные веса" loading="lazy" decoding="async" width="1200" height="750" onerror="this.onerror=null;this.src='assets/gym-main.jpg'"></div>
        <div class="ph ph-small"><img src="assets/gym-weights.webp" alt="Стойки с гантелями и блины в зоне свободных весов" loading="lazy" decoding="async" width="800" height="600" onerror="this.onerror=null;this.src='assets/gym-weights.jpg'"></div>
        <div class="ph ph-small"><img src="assets/gym-cardio.webp" alt="Дорожки кардиозоны у панорамных окон" loading="lazy" decoding="async" width="800" height="600" onerror="this.onerror=null;this.src='assets/gym-cardio.jpg'"></div>
           <div class="ph ph-small"><img src="assets/gym-hall.webp" alt="Общий вид тренажёрного зала" loading="lazy" decoding="async" width="900" height="600" onerror="this.onerror=null;this.src='assets/gym-hall.jpg'"></div>
           <div class="ph ph-small"><img src="assets/sauna.webp" alt="Финская сауна в фитнес-центре" loading="lazy" decoding="async" width="1200" height="750" onerror="this.onerror=null;this.src='assets/sauna.jpg'"></div>
      </div>
      <div>
        <p class="sec-sub" style="margin-bottom: 28px;">{{about.sub}}</p>
        <ul class="about-list" data-stagger>
<!--c:aboutitems:start-->          <li>
            <span class="about-num">01</span>
            <div><b>Силовые тренажёры</b><p>Базовые станции для всех групп мышц — зал выдерживает и утренние, и вечерние пиковые часы.</p></div>
          </li>
          <li>
            <span class="about-num">02</span>
            <div><b>Свободные веса</b><p>Грифы, блины, стойки и скамьи — для приседаний, жима и тяги по-взрослому.</p></div>
          </li>
          <li>
            <span class="about-num">03</span>
            <div><b>Кардиозона</b><p>Бег, работа над выносливостью и разминка перед силовой.</p></div>
          </li>
          <li>
            <span class="about-num">04</span>
            <div><b>Работа с тренером</b><p>Постановка техники, программа под цель, контроль на каждой тренировке.</p></div>
          </li>
<!--c:aboutitems:end-->
        </ul>
      </div>
    </div>
  </div>
</section>

<!-- ==================== 3. РАСПИСАНИЕ ==================== -->
<section id="schedule" style="padding-top:0">
  <div class="container">
    <h2 class="sec-title">{{schedule.title}}</h2>
    <div class="table-wrap" tabindex="0" role="region" aria-label="Расписание занятий, прокручивается по горизонтали">
      <table class="sched">
        <!--c:schedcaption:start-->
        <caption>Расписание групповых занятий</caption>
<!--c:schedcaption:end-->
        <thead>
          <!--c:schedhead:start-->
          <tr><th scope="col">День</th><th scope="col">Утро 7:00–10:00</th><th scope="col">Вечер 18:00–21:00</th><th scope="col">Дети</th></tr>
<!--c:schedhead:end-->
        </thead>
        <tbody>
        <!--c:schedrows:start-->
        <tr><td>ПН</td><td data-col="утро">ОФП 7:30</td><td data-col="вечер">Бокс 19:00</td><td data-col="дети">6–9 лет 17:30</td></tr>
        <tr><td>ВТ</td><td data-col="утро">Свободный зал</td><td data-col="вечер">Кикбоксинг 19:00</td><td data-col="дети">10–14 лет 18:30</td></tr>
        <tr><td>СР</td><td data-col="утро">ОФП 7:30</td><td data-col="вечер">ММА 20:00</td><td data-col="дети">6–9 лет 17:30</td></tr>
        <tr><td>ЧТ</td><td data-col="утро">Свободный зал</td><td data-col="вечер">Бокс 19:00</td><td data-col="дети">10–14 лет 18:30</td></tr>
        <tr><td>ПТ</td><td data-col="утро">ОФП 7:30</td><td data-col="вечер">Спарринги 19:00</td><td data-col="дети">—</td></tr>
        <tr><td>СБ</td><td data-col="утро">Свободный зал</td><td data-col="вечер">Общая тренировка 12:00</td><td data-col="дети">Все группы 11:00</td></tr>
<!--c:schedrows:end-->
        </tbody>
      </table>
    </div>
    <!--c:schednote:start-->
    <p class="sched-foot">Воскресенье — свободный зал по абонементу. Актуальное расписание уточняй по телефону.</p>
<!--c:schednote:end-->
  </div>
</section>

<!-- ==================== 5. ДОП УСЛУГИ ==================== -->
<section id="extra" class="extra">
  <div class="container">
    <h2 class="sec-title">Доп услуги</h2>
    <p class="sec-sub">Бокс, финская сауна, солярий и массажный кабинет — всё рядом с залом.</p>
    <div class="extra-grid">
      <article class="extra-card">
        <span class="extra-num">01</span>
        <h3>Бокс</h3>
        <p>Зона бокса входит в абонемент. Посещать зону бокса можно только с тренером — по купленным персональным тренировкам.</p>
      </article>
      <article class="extra-card extra-card--sauna">
        <img src="assets/sauna.webp" alt="Финская сауна Dynamite Gym" width="1200" height="750"
             loading="lazy" decoding="async"
             onerror="this.onerror=null;this.src='assets/sauna.jpg'">
        <div>
          <span class="extra-num">02</span>
          <h3>Финская сауна</h3>
          <p>Входит в абонемент — прогреться и восстановиться после тренировки.</p>
        </div>
      </article>
      <article class="extra-card">
        <span class="extra-num">03</span>
        <h3>Солярий</h3>
        <p>Ровный загар круглый год — по записи на ресепшене.</p>
      </article>
      <article class="extra-card">
        <span class="extra-num">04</span>
        <h3>Массажный кабинет</h3>
        <p>Восстановление после нагрузок — по записи.</p>
      </article>
    </div>
    </div>
  </div>
</section>

<!-- ==================== 5. ТРЕНЕРЫ ==================== -->
<section id="coaches">
  <div class="container">
    <h2 class="sec-title">{{coaches.title}}</h2>
    <div class="coach-nav">
      <p class="rail-count" id="coachCount" aria-hidden="true">1 / 10</p>
      <div class="coach-arrows">
        <button class="coach-arrow" type="button" data-coach-prev aria-label="Предыдущие тренеры">‹</button>
        <button class="coach-arrow" type="button" data-coach-next aria-label="Следующие тренеры">›</button>
      </div>
    </div>
    <p class="sec-sub">{{coaches.sub}}</p>
    <div class="coach-filters" id="coachFilters" role="group"
      aria-label="Фильтр тренеров по направлению" hidden></div>
    <div class="coach-grid" data-stagger>
      <!--c:coaches:start-->
      <article class="coach-card">
        <a class="coach-link" href="trainer-t-01.html">
        <div class="coach-photo"><img src="assets/trainers/t-01.webp" alt="Айрат Самерханов — тренер зала «Динамит»" loading="lazy" decoding="async" width="480" height="640" onerror="this.onerror=null;this.src='assets/trainers/t-01.jpg'"></div>
        <div class="coach-body">
          <h3 class="coach-name">Айрат Самерханов</h3>
          <p class="coach-tag">Тренер</p>
        </div>
        </a>
      </article>
<!--c:coaches:end-->
    </div>
  </div>
</section>

<!-- ==================== 6. АБОНЕМЕНТЫ ==================== -->
<section id="prices">
  <div class="container">
    <h2 class="sec-title">{{prices.title}}</h2>
    <p class="sec-sub">{{prices.sub}}</p>
    <div class="price-grid" data-stagger>
      <!--c:prices:start-->
      <div class="price-card">
        <span class="price-label">Разовое занятие</span>
        <div class="price-amount">500 ₽</div>
        <p class="price-per">за тренировку</p>
        <ul class="price-list">
          <li>Любое направление</li>
        </ul>
        <a class="btn btn-outline" href="#lead">Выбрать</a>
      </div>
      <div class="price-card featured">
        <span class="price-label">8 занятий</span>
        <div class="price-amount">3 200 ₽</div>
        <p class="price-per"></p>
        <ul class="price-list">
          <li>Все направления</li>
        </ul>
        <a class="btn btn-primary" href="#lead">Записаться</a>
      </div>
<!--c:prices:end-->
    </div>
    <div class="price-extra-wrap">
<!--c:pricesextra:start-->
<!--c:pricesextra:end-->
<!--c:priceskids:start-->
<!--c:priceskids:end-->
    </div>
  </div>
</section>

<!-- ==================== 7. АНКЕТА ==================== -->
<section class="lead" id="lead">
  <div class="container">
    <div class="lead-grid">
      <div>
        <h2 class="sec-title">{{lead.title|nlbr}}</h2>
        <p class="sec-sub">{{lead.sub}}</p>
      </div>
      <form class="lead-form" id="leadForm" novalidate data-endpoint="">
        <div class="field-row">
        <div class="field" id="fName">
          <label for="inName">{{lead.nameLabel}}</label>
          <input id="inName" type="text" placeholder="Как к тебе обращаться" autocomplete="name" required aria-required="true" aria-describedby="fNameErr" />
          <span class="err-msg" id="fNameErr" role="alert">Введите имя</span>
        </div>
        <div class="field" id="fPhone">
          <label for="inPhone">{{lead.phoneLabel}}</label>
          <input id="inPhone" type="tel" inputmode="tel" placeholder="+7 ___ ___-__-__" autocomplete="tel" required aria-required="true" aria-describedby="fPhoneErr" />
          <span class="err-msg" id="fPhoneErr" role="alert">Введите телефон полностью</span>
        </div>
        </div>
        <p class="lead-trainer" id="leadTrainerNote" hidden></p>
        <div class="field">
          <label for="inDir">{{lead.dirLabel}}</label>
          <select id="inDir">
<!--c:dirs:start-->            <option>Тренажёрный зал</option>
            <option>Групповая программа</option>
            <option>Детская группа</option>
<!--c:dirs:end-->
          </select>
        </div>
        <input class="hp" id="inCompany" name="company" type="text" tabindex="-1" autocomplete="off" aria-hidden="true" />
        <div id="fConsent">
          <label class="consent" for="inConsent">
            <input id="inConsent" type="checkbox" required aria-required="true" aria-describedby="fConsentErr" />
            <span>Согласен с <a href="privacy.html" target="_blank" rel="noopener">политикой обработки персональных данных</a>
              и <a href="cookies.html" target="_blank" rel="noopener">политикой cookie</a></span>
          </label>
          <p class="consent-err" id="fConsentErr" role="alert">Поставь галочку согласия — без неё не отправим</p>
        </div>
        <button class="btn btn-primary" type="submit" id="leadSubmit">{{lead.button}}</button>
        <p class="lead-error" id="leadError" role="alert">{{lead.errorLead}}
          <!--c:leadtel:start-->
          <a href="tel:+79001234567">+7 (900) 123-45-67</a>
<!--c:leadtel:end--> {{lead.errorTail}}</p>
        <div class="lead-ok" id="leadOk" tabindex="-1">
          <b id="leadOkTitle">{{lead.okTitle}}</b>
          <!--c:leadok:start-->
          <p id="leadOkText">Перезвоним в течение 30 минут в часы работы зала (8:00–21:00).</p>
<!--c:leadok:end-->
          <p class="lead-ok-manual" id="leadManualWrap" hidden>
            <a id="leadManual" href="#" target="_blank" rel="noopener">{{lead.manual}}</a>
          </p>
          <button class="btn btn-outline lead-copy" type="button" id="leadCopy" hidden>{{lead.copy}}</button>
        </div>
      </form>
    </div>
  </div>
</section>

<!-- ==================== 8. ВОПРОСЫ ==================== -->
<section id="faq" style="padding-top:0">
  <div class="container">
    <h2 class="sec-title">{{faq.title}}</h2>
    <div class="faq-list" data-stagger>
      <!--c:faq:start-->
      <details class="faq-item">
        <summary>Вопрос один?</summary>
        <p>Ответ один.</p>
      </details>
      <details class="faq-item">
        <summary>Вопрос два?</summary>
        <p>Ответ два.</p>
      </details>
<!--c:faq:end-->
    </div>
  </div>
</section>

<!-- ==================== 10. КОНТАКТЫ ==================== -->
<section id="contacts" style="padding-top:96px">
  <div class="container">
    <h2 class="sec-title">{{contacts.title}}</h2>
    <div class="contact-grid">
      <div class="contact-info" data-stagger>
        <!--c:contacts:start-->
        <div class="c-card">
          <p class="c-label">Адрес</p>
          <p class="c-text">Казань, просп. Ямашева, 71А, 3 этаж</p>
          <p class="c-sub">Комбинат «Здоровье», вход с торца здания</p>
        </div>
        <div class="c-card">
          <p class="c-label">Телефон</p>
          <p class="c-text">+7 (900) 123-45-67</p>
          <p class="c-sub">Пробная тренировка — в любое время работы зала</p>
        </div>
        <div class="c-card">
          <p class="c-label">Часы работы</p>
          <p class="c-text">Ежедневно 8:00–21:00</p>
          <p class="c-sub">Мессенджеры — дополнительный способ связи</p>
        </div>
        <div class="messengers">
          <a class="chip" href="https://wa.me/79001234567" target="_blank" rel="noopener">WhatsApp</a>
        </div>
<!--c:contacts:end-->
      </div>
      <div class="map-column">
        <div class="map-switch" role="group" aria-label="Карта">
          <button type="button" class="is-on" data-map="yandex" aria-pressed="true">Яндекс</button>
          <button type="button" data-map="gis" aria-pressed="false">2ГИС</button>
        </div>
        <p class="map-links">
          <a href="https://yandex.ru/maps/?text=%D0%9A%D0%B0%D0%B7%D0%B0%D0%BD%D1%8C%2C%20%D0%BF%D1%80%D0%BE%D1%81%D0%BF.%20%D0%AF%D0%BC%D0%B0%D1%88%D0%B5%D0%B2%D0%B0%2C%2071%D0%90"
             target="_blank" rel="noopener">Открыть в Яндекс.Картах</a>
          <a href="https://2gis.ru/kazan/firm/70000001109866461"
             target="_blank" rel="noopener">Открыть в 2ГИС</a>
        </p>
        <div class="map">
          <iframe id="mapFrame"
            src="https://yandex.ru/map-widget/v1/?ll=49.135447%2C55.826170&mode=search&oid=101072557354&ol=biz&z=16"
            title="Карта: тренажёрный зал Динамит, Казань, проспект Ямашева, 71А"
            loading="lazy" allowfullscreen></iframe>
          <a class="map-gis" id="mapGis" href="https://2gis.ru/kazan/firm/70000001109866461"
             target="_blank" rel="noopener"
             aria-label="Открыть карточку Dynamite Gym в 2ГИС">
            <img src="assets/2gis-map.webp" alt="Карта 2ГИС: Dynamite Gym, просп. Ямашева, 71А"
                 width="960" height="640" loading="lazy" decoding="async"
                 onerror="this.onerror=null;this.src='assets/2gis-map.jpg'">
            <span class="map-gis-pin"><b>Dynamite Gym</b><small>просп. Ямашева, 71А, 3 этаж</small></span>
            <span class="map-gis-open">Открыть в 2ГИС ↗</span>
          </a>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- ==================== МОДАЛКА ЗАПИСИ ==================== -->
<div class="modal" id="leadModal" hidden role="dialog" aria-modal="true"
     aria-labelledby="leadModalTitle">
  <div class="modal-card">
    <button class="modal-close" id="leadModalClose" type="button" aria-label="Закрыть">×</button>
    <h2 id="leadModalTitle">Записаться</h2>
    <p>Оставь имя и телефон — перезвоним и подберём время.</p>
    <form id="leadModalForm" novalidate>
      <label class="field"><span>Имя</span>
        <input id="mName" type="text" autocomplete="name" placeholder="Как к тебе обращаться"></label>
      <label class="field"><span>Телефон</span>
        <input id="mPhone" type="tel" inputmode="tel" autocomplete="tel"
               placeholder="+7 ___ ___-__-__"></label>
      <label class="consent"><input type="checkbox" id="mConsent">
        <span>Согласен с <a href="privacy.html">политикой обработки персональных данных</a>
          и <a href="cookies.html">политикой cookie</a></span></label>
      <p class="modal-error" id="mError" hidden></p>
      <button class="btn btn-primary" type="submit" id="mSubmit">Записаться</button>
    </form>
    <div class="modal-ok" id="mOk">
      <b>Заявка принята</b>
      <p id="mOkText">Перезвоним в течение 30 минут в часы работы.</p>
    </div>
  </div>
</div>

<!-- ==================== ФУТЕР ==================== -->
<footer class="footer">
  <div class="container">
    <div class="footer-logo">
      <!--c:footerlogo:start-->
      <!--c:footerlogo:end-->
    </div>
    <p class="footer-note">{{footer.note}}</p>
    <nav class="footer-legal" aria-label="Документы">
      <a href="privacy.html">Политика обработки персональных данных</a>
      <a href="cookies.html">Политика cookie</a>
    </nav>
  </div>
</footer>

<aside class="cookie" id="cookieBar" hidden aria-label="Уведомление о cookie">
  <div class="cookie__text">
    <p>Мы используем cookie и локальное хранилище: запоминаем тему оформления и вашу
      отметку о согласии. Рекламных трекеров и аналитики нет.</p>
    <a href="cookies.html">Политика cookie</a>
  </div>
  <button class="btn btn-primary" type="button" id="cookieOk">Хорошо, принимаю</button>
</aside>

<script>
  // Тема: по умолчанию — как в системе, клик переключает и запоминает выбор,
  // Shift+клик возвращает следование системе.
  const themeToggle = document.getElementById('themeToggle')
  const root = document.documentElement
  const lightMQ = window.matchMedia('(prefers-color-scheme: light)')
  const themeColorMeta = document.querySelector('meta[name="theme-color"]')

  function applyTheme(theme, manual) {
    root.dataset.theme = theme
    root.dataset.themeSource = manual ? 'manual' : 'system'
    const label = theme === 'light' ? 'Включить тёмную тему' : 'Включить светлую тему'
    const hint = manual
      ? 'Тема выбрана вручную. Shift+клик — как в системе'
      : 'Как в системе. Клик — переключить'
    themeToggle.setAttribute('aria-label', label)
    themeToggle.setAttribute('title', hint)
    if (themeColorMeta) {
      themeColorMeta.setAttribute('content', theme === 'light' ? '#F6F4F0' : '#17130F')
    }
  }

  themeToggle.addEventListener('click', (e) => {
    if (e.shiftKey) {
      try { localStorage.removeItem('dinamit-theme') } catch (err) {}
      applyTheme(lightMQ.matches ? 'light' : 'dark', false)
      return
    }
    const next = root.dataset.theme === 'light' ? 'dark' : 'light'
    try { localStorage.setItem('dinamit-theme', next) } catch (err) {}
    applyTheme(next, true)
  })

  // Система сменила тему — следуем, если пользователь не выбирал вручную
  lightMQ.addEventListener('change', (e) => {
    if (root.dataset.themeSource === 'manual') return
    applyTheme(e.matches ? 'light' : 'dark', false)
  })

  applyTheme(root.dataset.theme === 'light' ? 'light' : 'dark',
    root.dataset.themeSource === 'manual')

  // Мобильное меню
  const burger = document.getElementById('burger')
  const menu = document.getElementById('mobileMenu')
  burger.addEventListener('click', () => {
    const open = menu.classList.toggle('open')
    burger.setAttribute('aria-expanded', open)
  })
  menu.querySelectorAll('a').forEach((a) => a.addEventListener('click', () => menu.classList.remove('open')))

  // Появление блоков: opacity + сдвиг, без библиотек.
  // Класс .reveal вешается только из JS — если скрипт не выполнился, текст виден сразу.
  if ('IntersectionObserver' in window) {
    const autoReveal = document.querySelectorAll('.sec-label, .sec-title, .sec-sub, .lead-form, .map, .table-wrap')
    const staggered = document.querySelectorAll('[data-stagger] > *')
    const all = [...autoReveal, ...staggered]
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return
        const el = entry.target
        const parent = el.parentElement
        const idx = parent && parent.hasAttribute('data-stagger') ? [...parent.children].indexOf(el) : 0
        el.style.transitionDelay = Math.min(idx, 6) * 70 + 'ms'
        el.classList.add('is-in')
        io.unobserve(el)
      })
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 })
    all.forEach((el) => { el.classList.add('reveal'); io.observe(el) })
  }

  // Счётчик ленты тренеров: «3 / 10» при горизонтальном свайпе
  // Фильтр тренеров по направлению (профиль лежит в data-profile карточки)
  const coachGrid = document.querySelector('.coach-grid')
  const filtersBox = document.getElementById('coachFilters')
  if (coachGrid && filtersBox) {
    const cards = [...coachGrid.querySelectorAll('.coach-card')]
    const FILTERS = [
      ['Все', ''],
      ['Тренажёрный зал', 'cat:Тренажёрный зал'],
      ['Функциональный тренинг', 'cat:Функциональный тренинг'],
      ['Групповые программы', 'cat:Групповые программы'],
      ['Бокс', 'cat:Бокс'],
      ['Мужчины', 'gender:male'],
      ['Женщины', 'gender:female'],
    ]
    const apply = (value) => {
      cards.forEach((card) => {
        let show = true
        if (value.startsWith('gender:')) {
          show = card.dataset.gender === value.slice(7)
        } else if (value.startsWith('cat:')) {
          const own = (card.dataset.profile || '').split(',').map((s) => s.trim())
          show = own.includes(value.slice(4))
        }
        card.hidden = !show
      })
      coachGrid.scrollTo({ left: 0, behavior: 'instant' })
      document.dispatchEvent(new Event('coachfilter'))
    }
    FILTERS.forEach(([label, value], index) => {
      const btn = document.createElement('button')
      btn.type = 'button'
      btn.className = 'coach-filter'
      btn.textContent = label
      btn.dataset.filter = value
      btn.setAttribute('aria-pressed', String(index === 0))
      btn.addEventListener('click', () => {
        filtersBox.querySelectorAll('.coach-filter').forEach((b) => {
          b.setAttribute('aria-pressed', String(b === btn))
        })
        apply(value)
      })
      filtersBox.append(btn)
    })
    filtersBox.hidden = false
  }

  const rail = document.querySelector('.coach-grid')
  const railCount = document.getElementById('coachCount')
  if (rail && railCount) {
    let ticking = false
    const update = () => {
      ticking = false
      const visible = [...rail.children].filter((el) => !el.hidden)
      if (!visible.length) { railCount.textContent = '0 / 0'; return }
      const left = rail.scrollLeft - 2
      let idx = visible.findIndex((el) => el.offsetLeft + el.offsetWidth > left)
      idx = idx < 0 ? visible.length : idx + 1
      railCount.textContent = idx + ' / ' + visible.length
    }
    rail.addEventListener('scroll', () => {
      if (!ticking) { ticking = true; requestAnimationFrame(update) }
    }, { passive: true })
    update()
    document.addEventListener('coachfilter', update)

    const navPrev = document.querySelector('[data-coach-prev]')
    const navNext = document.querySelector('[data-coach-next]')
    const stepWidth = () => {
      const card = rail.querySelector(':scope > *')
      return card ? card.getBoundingClientRect().width + 14 : rail.clientWidth * 0.8
    }
    const syncArrows = () => {
      if (!navPrev || !navNext) return
      const max = rail.scrollWidth - rail.clientWidth - 2
      navPrev.disabled = rail.scrollLeft <= 2
      navNext.disabled = rail.scrollLeft >= max
    }
    if (navPrev && navNext) {
      navPrev.addEventListener('click', () => rail.scrollBy({ left: -stepWidth(), behavior: 'smooth' }))
      navNext.addEventListener('click', () => rail.scrollBy({ left: stepWidth(), behavior: 'smooth' }))
      rail.addEventListener('scroll', syncArrows, { passive: true })
      document.addEventListener('coachfilter', syncArrows)
      syncArrows()
    }
  }


  // Расписание на телефоне: вкладки по дням
  const schedTable = document.querySelector('table.sched')
  if (schedTable && window.matchMedia('(max-width: 760px)').matches) {
    const tableWrap = schedTable.closest('.table-wrap')
    const dayNames = [...schedTable.querySelectorAll('thead th')].slice(1)
      .map((th) => th.textContent.trim())
    const rows = [...schedTable.querySelectorAll('tbody tr')].map((tr) => {
      const cells = [...tr.children]
      return {
        time: cells[0].textContent.trim(),
        items: cells.slice(1).map((td) => td.textContent.trim()),
      }
    })
    const box = document.createElement('div')
    box.className = 'sched-mobile'
    const tabs = document.createElement('div')
    tabs.className = 'sched-tabs'
    tabs.setAttribute('role', 'tablist')
    const list = document.createElement('div')
    list.className = 'sched-list'
    const render = (dayIndex) => {
      const items = rows.filter((row) => row.items[dayIndex] && row.items[dayIndex] !== '—')
      list.innerHTML = items.length
        ? items.map((row) => '<div class="sched-row"><b>' + row.time + '</b><span>' +
            row.items[dayIndex] + '</span></div>').join('')
        : '<p class="sched-empty">В этот день занятий нет</p>'
    }
    dayNames.forEach((name, index) => {
      const btn = document.createElement('button')
      btn.type = 'button'
      btn.className = 'sched-tab'
      btn.textContent = name
      btn.setAttribute('role', 'tab')
      btn.addEventListener('click', () => {
        tabs.querySelectorAll('.sched-tab').forEach((b) => {
          b.classList.toggle('is-on', b === btn)
          b.setAttribute('aria-selected', String(b === btn))
        })
        render(index)
      })
      tabs.append(btn)
    })
    box.append(tabs, list)
    if (tableWrap) tableWrap.replaceWith(box)
    const firstWith = rows.findIndex((row) => row.items.some((v) => v && v !== '—'))
    const defaultDay = firstWith >= 0
      ? rows[firstWith].items.findIndex((v) => v && v !== '—') : 0
    tabs.children[defaultDay]?.click()
  }

  // Нижняя панель: видна, пока «Записаться» из первого экрана не в кадре
  // и пока не дошли до анкеты или футера.
  const mBar = document.getElementById('mBar')
  if (mBar && 'IntersectionObserver' in window) {
    const watched = [document.querySelector('.hero'), document.getElementById('lead'), document.querySelector('.footer')]
    const seen = new Map()
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => seen.set(e.target, e.isIntersecting))
      const anyVisible = [...seen.values()].some(Boolean)
      mBar.classList.toggle('is-on', seen.size > 0 && !anyVisible)
    }, { rootMargin: '0px' })
    watched.filter(Boolean).forEach((el) => io.observe(el))
  }

  // Анкета: проверка, отправка на бэкенд или уход заявки в WhatsApp.
  // Если data-endpoint пуст — собираем сообщение и открываем чат;
  // текст дублируем в буфер, на случай если всплывающее окно заблокировано.
  // Cookie-баннер: показываем, пока не нажали «принимаю»
  const cookieBar = document.getElementById('cookieBar')
  try {
    if (cookieBar && !localStorage.getItem('dg_cookie_ok')) {
      cookieBar.hidden = false
      document.body.classList.add('cookie-open')
    }
  } catch (err) {}
  const cookieOk = document.getElementById('cookieOk')
  if (cookieOk) {
    cookieOk.addEventListener('click', () => {
      try { localStorage.setItem('dg_cookie_ok', '1') } catch (err) {}
      cookieBar.hidden = true
      document.body.classList.remove('cookie-open')
    })
  }

  // Переход с страницы тренера: ?trainer=<slug> — подсказываем, к кому запись
  const trainerSlug = new URLSearchParams(location.search).get('trainer')
  let trainerName = ''
  if (trainerSlug) {
    const card = document.querySelector('.coach-card[data-slug="' + trainerSlug + '"]')
    const nameEl = card && card.querySelector('.coach-name')
    trainerName = nameEl ? nameEl.textContent.trim() : ''
    const note = document.getElementById('leadTrainerNote')
    if (note && trainerName) {
      note.hidden = false
      note.textContent = 'Запись к тренеру: ' + trainerName
    }
  }

  const form = document.getElementById('leadForm')
  const submitBtn = document.getElementById('leadSubmit')
  const submitLabel = submitBtn.textContent
  const leadOk = document.getElementById('leadOk')
  const leadOkTitle = document.getElementById('leadOkTitle')
  const leadOkText = document.getElementById('leadOkText')
  const leadManualWrap = document.getElementById('leadManualWrap')
  const leadManual = document.getElementById('leadManual')
  const leadCopy = document.getElementById('leadCopy')
  const leadError = document.getElementById('leadError')
  /*c:jscontact:start*/
  const PHONE = '79001234567'
  const HOURS = { open: '8:00', close: '21:00', range: '8:00–21:00' }
/*c:jscontact:end*/
  let lastText = ''

  function setBusy(busy) {
    submitBtn.disabled = busy
    submitBtn.textContent = busy ? 'Отправляем…' : submitLabel
  }

  function showOk(title, text, waUrl) {
    form.querySelectorAll('.field-row, .field, .btn:not(#leadCopy), .lead-note, #fConsent').forEach((el) => (el.style.display = 'none'))
    leadOkTitle.textContent = title
    leadOkText.textContent = text
    if (waUrl) {
      leadManual.href = waUrl
      leadManualWrap.hidden = false
    } else {
      leadManualWrap.hidden = true
    }
    leadCopy.hidden = !lastText
    leadOk.style.display = 'block'
    leadOk.focus()
  }

  form.addEventListener('submit', async (e) => {
    e.preventDefault()
    const name = document.getElementById('inName')
    const phone = document.getElementById('inPhone')
    const dir = document.getElementById('inDir')
    leadError.style.display = 'none'
    const consent = document.getElementById('inConsent')
    const consentWrap = document.getElementById('fConsent')
    const nameOk = name.value.trim().length >= 2
    const phoneOk = phone.value.replace(/\D/g, '').length === 11
    const consentOk = !consent || consent.checked
    if (consentWrap) {
      consentWrap.classList.toggle('consent-error', !consentOk)
      consent.setAttribute('aria-invalid', String(!consentOk))
    }
    document.getElementById('fName').classList.toggle('error', !nameOk)
    document.getElementById('fPhone').classList.toggle('error', !phoneOk)
    name.setAttribute('aria-invalid', String(!nameOk))
    phone.setAttribute('aria-invalid', String(!phoneOk))
    if (!nameOk || !phoneOk || !consentOk) {
      ;(!nameOk ? name : (!phoneOk ? phone : consent)).focus()
      return
    }
    if (document.getElementById('inCompany').value) return

    // адрес берём на момент отправки: можно поменять без перезагрузки
    const ENDPOINT = (form.dataset.endpoint || '').trim()

    lastText = 'Заявка с сайта «Динамит»\nИмя: ' + name.value.trim() +
      '\nТелефон: ' + phone.value.trim() + '\nНаправление: ' + dir.value +
      (trainerName ? '\nТренер: ' + trainerName : '') +
      '\nСогласие на обработку персональных данных: да'

    if (!ENDPOINT) {
      const waUrl = 'https://wa.me/' + PHONE + '?text=' + encodeURIComponent(lastText)
      if (navigator.clipboard) navigator.clipboard.writeText(lastText).catch(() => {})
      const win = window.open(waUrl, '_blank', 'noopener')
      if (!win) {
        showOk('Чат не открылся', 'Скопируй текст заявки и отправь его в WhatsApp по ссылке ниже.', waUrl)
        return
      }
      showOk('Чат открыт в новой вкладке',
        'Отправь сообщение — ответим в часы работы, с ' + HOURS.open + ' до ' + HOURS.close + '.', waUrl)
      return
    }

    setBusy(true)
    try {
      const res = await fetch(ENDPOINT, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: name.value.trim(),
          phone: phone.value.trim(),
          direction: dir.value,
          page: location.href,
          sentAt: new Date().toISOString(),
        }),
      })
      if (!res.ok) throw new Error('HTTP ' + res.status)
      showOk('Заявка принята', 'Перезвоним в течение 30 минут в часы работы зала (' + HOURS.range + ').')
    } catch (err) {
      leadError.style.display = 'block'
    } finally {
      setBusy(false)
    }
  })

  leadCopy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(lastText)
      leadCopy.textContent = 'Скопировано'
    } catch (err) {
      leadCopy.textContent = 'Не удалось скопировать'
    }
  })

  ;['inName', 'inPhone'].forEach((id) =>
    document.getElementById(id).addEventListener('input', (e) => {
      e.target.closest('.field').classList.remove('error')
      e.target.setAttribute('aria-invalid', 'false')
    }),
  )

</script>
<div class="m-bar" id="mBar">
  <a class="btn btn-primary m-bar__btn" href="#lead">{{bar.cta}}</a>
  <!--c:telbar:start-->
  <a class="m-bar__call" href="tel:+79001234567" aria-label="Позвонить в зал">
<!--c:telbar:end-->
    <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>
  </a>
</div>
<script>
  (function () {
    if (!new URLSearchParams(location.search).has('preview')) return;
    document.documentElement.classList.add('is-preview');
    document.addEventListener('DOMContentLoaded', function () {
      document.querySelectorAll('.cookie, .m-bar').forEach(function (el) { el.hidden = true; });
      document.querySelectorAll('form').forEach(function (f) {
        f.addEventListener('submit', function (e) { e.preventDefault(); });
      });
      document.querySelectorAll('.reveal').forEach(function (el) { el.classList.add('is-in'); });
      var bar = document.getElementById('cookieBar');
      if (bar) bar.hidden = true;
    });
  })();

  // Модалка записи с первого экрана
  const leadModal = document.getElementById('leadModal')
  if (leadModal) {
    const heroLead = document.querySelector('.hero-cta .btn-primary')
    const modalForm = document.getElementById('leadModalForm')
    const mName = document.getElementById('mName')
    const mPhone = document.getElementById('mPhone')
    const mConsent = document.getElementById('mConsent')
    const mError = document.getElementById('mError')
    const mOk = document.getElementById('mOk')
    const mOkText = document.getElementById('mOkText')
    const mSubmit = document.getElementById('mSubmit')

    const openModal = () => {
      modalForm.hidden = false
      mOk.classList.remove('is-on')
      mError.hidden = true
      leadModal.hidden = false
      leadModal.classList.add('open')
      document.body.classList.add('modal-open')
      mName.focus()
    }
    const closeModal = () => {
      leadModal.hidden = true
      leadModal.classList.remove('open')
      document.body.classList.remove('modal-open')
    }
    if (heroLead) {
      heroLead.addEventListener('click', (e) => {
        e.preventDefault()
        openModal()
      })
    }
    document.getElementById('leadModalClose').addEventListener('click', closeModal)
    leadModal.addEventListener('click', (e) => {
      if (e.target === leadModal) closeModal()
    })
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && !leadModal.hidden) closeModal()
    })

    modalForm.addEventListener('submit', async (e) => {
      e.preventDefault()
      const nameOk = mName.value.trim().length >= 2
      const phoneDigits = mPhone.value.replace(/\D/g, '')
      const phoneOk = phoneDigits.length === 11
      const consentOk = mConsent.checked
      let message = ''
      if (!nameOk) message = 'Укажи имя'
      else if (!phoneOk) message = 'Укажи телефон из 11 цифр'
      else if (!consentOk) message = 'Нужно согласие на обработку данных'
      if (message) {
        mError.textContent = message
        mError.hidden = false
        ;(!nameOk ? mName : (!phoneOk ? mPhone : mConsent)).focus()
        return
      }
      mError.hidden = true
      mSubmit.disabled = true
      mSubmit.textContent = 'Отправляем…'

      const text = 'Заявка с сайта «Динамит»\nИмя: ' + mName.value.trim() +
        '\nТелефон: ' + mPhone.value.trim() +
        '\nСогласие на обработку персональных данных: да'
      const endpoint = (document.getElementById('leadForm')?.dataset.endpoint || '').trim()

      try {
        if (endpoint) {
          const res = await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              name: mName.value.trim(), phone: mPhone.value.trim(),
              direction: 'Запись с первого экрана', page: location.href,
              sentAt: new Date().toISOString(),
            }),
          })
          if (!res.ok) throw new Error('HTTP ' + res.status)
        } else {
          const digits = (document.querySelector('.head-phone')?.getAttribute('href') || '')
            .replace(/\D/g, '')
          const win = window.open('https://wa.me/' + digits + '?text=' + encodeURIComponent(text),
            '_blank', 'noopener')
          if (!win) throw new Error('whatsapp')
        }
        modalForm.hidden = true
        mOk.classList.add('is-on')
        mOkText.textContent = 'Перезвоним в течение 30 минут в часы работы.'
      } catch (err) {
        mError.textContent = endpoint
          ? 'Не удалось отправить заявку. Попробуй ещё раз или позвони по телефону.'
          : 'Не удалось открыть WhatsApp. Позвони по телефону в шапке сайта.'
        mError.hidden = false
      } finally {
        mSubmit.disabled = false
        mSubmit.textContent = 'Записаться'
      }
    })
  }

  // Карта: Яндекс / 2ГИС
  const mapFrame = document.getElementById('mapFrame')
  const mapButtons = document.querySelectorAll('[data-map]')
  const mapGis = document.getElementById('mapGis')
  if (mapFrame && mapButtons.length) {
    mapButtons.forEach((btn) => {
      btn.addEventListener('click', () => {
        const key = btn.dataset.map
        if (key === 'gis') {
          mapFrame.hidden = true
          if (mapGis) mapGis.classList.add('is-on')
        } else if (key === 'yandex') {
          if (mapGis) mapGis.classList.remove('is-on')
          mapFrame.hidden = false
        } else {
          return
        }
        mapButtons.forEach((b) => {
          b.classList.toggle('is-on', b === btn)
          b.setAttribute('aria-pressed', String(b === btn))
        })
      })
    })
  }
</script>
</body>
</html>
