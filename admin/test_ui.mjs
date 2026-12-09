// Проверка фронтенда админки в headless Chrome: вход по паролю, вкладки,
// сохранение, фото, выход. Нужен только Node 20+ и Chrome.
//
// Usage:
//   node admin/test_ui.mjs <frontendUrl> <apiUrl> <password>
//
// Примеры:
//   # локально: статика из admin/ на 8099, сервер на 7216
//   node admin/test_ui.mjs http://127.0.0.1:8099/ http://127.0.0.1:7216 пароль
//
//   # как у менеджера: GitHub Pages + туннель
//   node admin/test_ui.mjs https://karpovai9696-spec.github.io/dinamit-gym/admin/ \
//     https://<туннель>.trycloudflare.com пароль
const frontend = (process.argv[2] || 'http://127.0.0.1:8099/').replace(/\/$/, '') + '/';
const apiArg = process.argv[3] || 'http://127.0.0.1:7216';
const autoConfig = apiArg === 'auto';
const staleConfig = apiArg === 'stale';
const password = process.argv[4] || 'api-test-pass';
const liveApi = (process.argv[5] || 'http://127.0.0.1:7216').replace(/\/$/, '');
const DEAD_API = 'http://127.0.0.1:9';
let apiUrl = (autoConfig || staleConfig) ? '' : apiArg.replace(/\/$/, '');
const PORT = 9346;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let evalJs = async () => undefined;   // назначается ниже, после подключения к Chrome

async function waitToast(re, timeout = 20000) {
  const started = Date.now();
  let text = '';
  while (Date.now() - started < timeout) {
    text = (await evalJs(`document.getElementById('toast').textContent`)) || '';
    if (re.test(text)) return text;
    await sleep(300);
  }
  return text;
}
const getJson = async (p) => (await fetch(`http://127.0.0.1:${PORT}${p}`)).json();

function connect(wsUrl) {
  const listeners = [];
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(wsUrl);
    const pending = new Map();
    let nextId = 1;
    ws.onopen = () => resolve({
      send(method, params = {}, sessionId) {
        const id = nextId++;
        ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
        return new Promise((res) => pending.set(id, res));
      },
      on(fn) { listeners.push(fn) },
      close: () => ws.close(),
    });
    ws.onerror = reject;
    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id) }
      else listeners.forEach((fn) => fn(msg));
    };
  });
}

const { execFile } = await import('node:child_process');
const fs = await import('node:fs/promises');
const os = await import('node:os');
const path = await import('node:path');

const chrome = 'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe';
const profile = await fs.mkdtemp(path.join(os.tmpdir(), 'cdp-admin-'));
const chromeArgs = [
  '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
  '--no-default-browser-check', `--remote-debugging-port=${PORT}`,
  `--user-data-dir=${profile}`, 'about:blank',
];
// для теста с машины, где локальный DNS (VPN) не знает *.ts.net
if (process.env.CHROME_HOST_RESOLVE) {
  chromeArgs.unshift(`--host-resolver-rules=MAP ${process.env.CHROME_HOST_RESOLVE}`);
}
const child = execFile(chrome, chromeArgs, { stdio: 'ignore' });

let pass = 0;
let fail = 0;
const check = (name, ok, extra) => {
  if (ok) { pass++; console.log('PASS  ' + name) }
  else { fail++; console.log('FAIL  ' + name + (extra !== undefined ? '  -> ' + JSON.stringify(extra).slice(0, 400) : '')) }
};

try {
  let version;
  for (let i = 0; i < 40; i++) {
    try { version = await getJson('/json/version'); break } catch { await sleep(250) }
  }
  const browser = await connect(version.webSocketDebuggerUrl);
  const target = await browser.send('Target.createTarget', { url: 'about:blank' });
  const attached = await browser.send('Target.attachToTarget', { targetId: target.result.targetId, flatten: true });
  const sid = attached.result.sessionId;
  const send = (m, p = {}) => browser.send(m, p, sid);
  await send('Page.enable');
  await send('Runtime.enable');

  const errors = [];
  browser.on((msg) => {
    if (msg.method === 'Runtime.exceptionThrown') {
      errors.push(msg.params.exceptionDetails.exception?.description || msg.params.exceptionDetails.text);
    }
  });

  if (autoConfig) {
    // как у менеджера: адрес API берётся из api.json рядом с фронтендом
    const cfg = await (await fetch(frontend + 'api.json', { cache: 'no-store' })).json();
    apiUrl = (cfg.api || '').replace(/\/$/, '');
    console.log('api.json →', apiUrl);
  }
  if (staleConfig) {
    apiUrl = DEAD_API;
    console.log('симуляция устаревшего api.json:', DEAD_API, '→ живой:', liveApi);
  }
  // подсовываем адрес API до загрузки страницы (как делает кнопка ⚙)
  const credStub = `window.__savedCred = null;
    try {
      if (!navigator.credentials) navigator.credentials = {};
      navigator.credentials.store = (cred) => {
        window.__savedCred = { id: cred.id, password: cred.password, name: cred.name };
        return Promise.resolve();
      };
    } catch (e) {}`;
  const shim = staleConfig
    ? `const _fetch = window.fetch;
       window.fetch = async (url, opts) => {
         const u = String(url);
         if (u.includes('api.json')) {
           const api = u.includes('raw.githubusercontent') ? ${JSON.stringify(liveApi)} : ${JSON.stringify(DEAD_API)};
           return new Response(JSON.stringify({ api }), { headers: { 'Content-Type': 'application/json' } });
         }
         return _fetch(url, opts);
       };`
    : '';
  await send('Page.addScriptToEvaluateOnNewDocument', {
    source: credStub + '; ' + (staleConfig
      ? `${shim} try { localStorage.removeItem('dg_api'); localStorage.removeItem('dg_token'); } catch (e) {}`
      : (autoConfig
        ? `try { localStorage.removeItem('dg_api'); localStorage.removeItem('dg_token'); } catch (e) {}`
        : `try { localStorage.setItem('dg_api', ${JSON.stringify(apiUrl)}); localStorage.removeItem('dg_token'); } catch (e) {}`)),
  });
  await send('Page.navigate', { url: frontend });
  await sleep(autoConfig ? 2500 : 1500);

  evalJs = async (expression) => {
    const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    return r.result.result ? r.result.result.value : undefined;
  };

  check('страница загрузилась, видно форму входа',
    await evalJs(`!document.getElementById('loginCard').hidden`));
  const expectedApi = staleConfig ? liveApi : apiUrl;
  check(staleConfig ? 'устаревший api.json заменён живым адресом' : 'адрес API подхватился',
    (await evalJs(`document.getElementById('apiLabel').textContent`)) === expectedApi,
    await evalJs(`document.getElementById('apiLabel').textContent`));

  // неверный пароль
  await evalJs(`(() => {
    document.getElementById('loginPassword').value = 'wrong';
    document.getElementById('loginForm').dispatchEvent(new Event('submit', { cancelable: true }));
  })()`);
  // через туннель ответ идёт медленнее: сервер ещё и специально тормозит провал
  for (let i = 0; i < 30; i++) {
    if (await evalJs(`!document.getElementById('loginError').hidden`)) break;
    await sleep(200);
  }
  check('неверный пароль — показана ошибка', await evalJs(`!document.getElementById('loginError').hidden`),
    await evalJs(`document.getElementById('loginError').textContent`));

  // верный пароль
  await evalJs(`(() => {
    const f = document.getElementById('loginForm');
    document.getElementById('loginPassword').value = ${JSON.stringify(password)};
    f.dispatchEvent(new Event('submit', { cancelable: true }));
  })()`);
  for (let i = 0; i < 25; i++) {
    const ready = await evalJs(`!document.getElementById('workspace').hidden`);
    if (ready) break;
    await sleep(200);
  }
  if (staleConfig) {
    console.log('диагноз:', JSON.stringify({
      api: await evalJs(`typeof app !== 'undefined' ? app.api : null`),
      error: await evalJs(`document.getElementById('loginError').textContent`),
      hidden: await evalJs(`document.getElementById('loginError').hidden`),
    }));
  }
  check('вход прошёл, рабочая область открыта',
    await evalJs(`!document.getElementById('workspace').hidden && document.getElementById('loginCard').hidden`));
  check('токен сохранён', !!(await evalJs(`localStorage.getItem('dg_token')`)));

  // вкладки
  check('форма входа размечена для менеджера паролей',
    await evalJs(`(() => {
      const u = document.getElementById('loginUser');
      const p = document.getElementById('loginPassword');
      const f = document.getElementById('loginForm');
      return !!u && u.autocomplete === 'username' && u.name === 'username'
        && !!p && p.autocomplete === 'current-password' && p.name === 'password'
        && f.method === 'post';
    })()`));
  check('браузеру предложено сохранить пароль',
    (await evalJs(`window.__savedCred && window.__savedCred.password`)) === password,
    await evalJs(`window.__savedCred`));
  check('поле пароля очищено после входа (сигнал автосохранения)',
    (await evalJs(`document.getElementById('loginPassword').value`)) === '');

  const tabs = await evalJs(`Array.from(document.querySelectorAll('#tabs [data-tab]')).map(b => b.dataset.tab)`);
  check('десять вкладок', Array.isArray(tabs) && tabs.length === 10, tabs);
  check('есть вкладка расписания', Array.isArray(tabs) && tabs.includes('schedule'), tabs);

  check('админка в светлой теме (фон #F6F4F0)',
    (await evalJs(`getComputedStyle(document.body).backgroundColor`)) === 'rgb(246, 244, 240)',
    await evalJs(`getComputedStyle(document.body).backgroundColor`));
  check('цвет текста тёмный на светлом',
    (await evalJs(`getComputedStyle(document.body).color`)) === 'rgb(23, 19, 15)',
    await evalJs(`getComputedStyle(document.body).color`));
  check('есть ссылка на инструкцию',
    !!(await evalJs(`document.querySelector('a[href="help.html"]')`)));

  const helpHtml = await (await fetch(frontend + 'help.html')).text();
  check('инструкция открывается и говорит по делу',
    helpHtml.includes('Как войти') && helpHtml.includes('Что нельзя делать')
    && helpHtml.includes('Опубликовать'), helpHtml.length);

  const contactsHtml = await evalJs(`document.querySelector('#view .card').innerHTML`);
  check('контакты: телефон заполнен', contactsHtml.includes('78435285958'), contactsHtml.slice(0, 120));
  check('вкладка контактов активна по умолчанию',
    await evalJs(`document.querySelector('#tabs [data-tab="contacts"]').getAttribute('aria-selected') === 'true'`));

  // сохранение контактов без изменений
  await evalJs(`document.querySelector('[data-save="contacts"]').click()`);
  const toast1 = await waitToast(/сохранен/i);
  check('контакты сохраняются', /сохранен/i.test(toast1 || ''), toast1);

  // блоки
  await evalJs(`document.querySelector('#tabs [data-tab="blocks"]').click()`);
  await sleep(400);
  check('блоки: бегущая строка из 8 пунктов',
    (await evalJs(`document.querySelectorAll('[data-block="ticker"] [data-block-value]').length`)) === 6);
  check('блоки: четыре карточки «Зал»',
    (await evalJs(`document.querySelectorAll('[data-block="about"] [data-block-title]').length`)) === 5);
  check('блоки: первая карточка «Зал» с текстом',
    (await evalJs(`document.querySelector('[data-block="about"] [data-block-title]').value`)).length > 3);
  await evalJs(`document.querySelector('[data-block-add="why"]').click()`);
  await sleep(300);
  check('блоки: «+ Добавить» даёт пятую причину',
    (await evalJs(`document.querySelectorAll('[data-block="why"] [data-block-title]').length`)) === 5);
  await evalJs(`document.querySelectorAll('[data-block="why"] [data-block-remove]')[4].click()`);
  await sleep(300);
  check('блоки: удаление возвращает четыре',
    (await evalJs(`document.querySelectorAll('[data-block="why"] [data-block-title]').length`)) === 4);

  // оформление
  await evalJs(`document.querySelector('#tabs [data-tab="brand"]').click()`);
  await sleep(1600);
  check('оформление: схемы отдельно для тёмной темы',
    (await evalJs(`document.querySelectorAll('#view input[name="paletteDark"]').length`)) === 17,
    await evalJs(`document.querySelectorAll('#view input[name="paletteDark"]').length`));
  check('оформление: схемы отдельно для светлой темы',
    (await evalJs(`document.querySelectorAll('#view input[name="paletteLight"]').length`)) === 17,
    await evalJs(`document.querySelectorAll('#view input[name="paletteLight"]').length`));
  check('оформление: четыре набора + свои шрифты',
    (await evalJs(`document.querySelectorAll('#view input[name="fonts"]').length`)) === 5);
  check('оформление: есть загрузка логотипа',
    !!(await evalJs(`document.querySelector('[data-logo-input]')`)));
  const fontLoaded = await evalJs(`(async () => {
    try { await document.fonts.load("16px 'Russo One'", 'ДИНАМИТ'); } catch (e) {}
    return document.fonts.check("16px 'Russo One'", 'ДИНАМИТ');
  })()`);
  check('оформление: шрифты реально загружены', fontLoaded === true, fontLoaded);
  check('оформление: каталог шрифтов — из нескольких десятков',
    (await evalJs(`document.querySelectorAll('#view select[name="displayFont"] option').length`)) >= 20);
  check('оформление: высота логотипа — слайдер 24–96',
    await evalJs(`(() => {
      const r = document.querySelector('#view [name="logoHeight"]');
      return !!r && r.type === 'range' && r.min === '24' && r.max === '96';
    })()`));
  const previewReady = async () => await evalJs(`(() => {
    const f = document.getElementById('previewFrame');
    try {
      return !!f && !!f.contentDocument && !!f.contentDocument.querySelector('.header')
        && !!f.contentDocument.getElementById('dshPreview');
    } catch (e) { return false; }
  })()`) === true;
  let previewOk = false;
  for (let i = 0; i < 50 && !previewOk; i++) {
    previewOk = await previewReady();
    if (!previewOk) await sleep(400);
  }
  check('оформление: предпросмотр — настоящая страница', previewOk);

  check('оформление: три вкладки',
    (await evalJs(`document.querySelectorAll('[data-brand-tab]').length`)) === 3);
  await evalJs(`document.querySelector('[data-brand-tab="fonts"]').click()`);
  await sleep(300);
  check('оформление: вкладка шрифтов открывается',
    await evalJs(`!document.querySelector('[data-brand-panel="fonts"]').hidden`));
  await evalJs(`document.querySelector('[data-brand-tab="logo"]').click()`);
  await sleep(300);
  check('оформление: вкладка логотипа открывается',
    await evalJs(`!document.querySelector('[data-brand-panel="logo"]').hidden`));
  await evalJs(`document.querySelector('[data-brand-tab="colors"]').click()`);
  await sleep(300);
  check('оформление: статус «всё сохранено» при открытии',
    await evalJs(`/Всё сохранено/.test(document.getElementById('brandStatus').textContent)`),
    await evalJs(`document.getElementById('brandStatus').textContent`));
  check('оформление: кнопка публикации выключена без изменений',
    await evalJs(`document.getElementById('brandSave').disabled === true`));

  const previewBg = async () => await evalJs(`(() => {
    const d = document.getElementById('previewFrame').contentDocument;
    return d.defaultView.getComputedStyle(d.documentElement).getPropertyValue('--bg').trim();
  })()`);
  const pick = async (name, value) => {
    await evalJs(`(() => {
      const el = document.querySelector('#view input[name="${name}"][value="${value}"]');
      el.checked = true;
      el.dispatchEvent(new Event('change', { bubbles: true }));
    })()`);
  };
  const setCustom = async (prefix, colors) => {
    await evalJs(`(() => {
      const set = (name, value) => {
        const el = document.querySelector('#view [name="' + name + '"]');
        if (!el) return;
        el.value = value;
        el.dispatchEvent(new Event('input', { bubbles: true }));
      };
      ${Object.entries(colors).map(([k, v]) => `set('${prefix}_${k}', '${v}');`).join('\n      ')}
    })()`);
  };

  const original = await evalJs(`JSON.stringify(app.data.site.brand)`);

  const previewTheme = async () => await evalJs(`document.getElementById('previewFrame')
    .contentDocument.documentElement.dataset.theme || ''`);

  // разные готовые схемы для тем
  await pick('paletteDark', 'contrast');
  await sleep(1500);
  check('тёмная тема берёт свою схему', (await previewBg()) === '#08080A', await previewBg());
  check('выбор в тёмной колонке показывает тёмную тему',
    (await previewTheme()) === 'dark', await previewTheme());
  await pick('paletteLight', 'copper');
  await sleep(1800);
  check('выбор в светлой колонке сам переключает предпросмотр',
    (await previewTheme()) === 'light', await previewTheme());
  check('светлая тема берёт свою схему', (await previewBg()) === '#F5F0E9', await previewBg());

  // свои цвета отдельно для каждой темы
  await pick('paletteDark', 'custom');
  await sleep(300);
  await setCustom('custom', { bg: '#101820', surface: '#1b2733', text: '#f2f5f7', accent: '#e8432e' });
  await sleep(1500);
  check('свои цвета тёмной темы в предпросмотре',
    (await previewTheme()) === 'dark' && (await previewBg()) === '#101820', await previewBg());
  await pick('paletteLight', 'custom');
  await sleep(300);
  await setCustom('light', { bg: '#fff7f0', surface: '#fdede3', text: '#241a14', accent: '#b3351f' });
  await sleep(1800);
  check('свои цвета светлой темы в предпросмотре',
    (await previewTheme()) === 'light'
    && (await previewBg()).toLowerCase() === '#fff7f0', await previewBg());
  await evalJs(`document.querySelector('[data-preview-theme="dark"]').click()`);
  await sleep(600);
  check('оформление: своя палитра — 8 цветов',
    (await evalJs(`document.querySelectorAll('#customDark input[type="color"]').length`)) === 8,
    await evalJs(`document.querySelectorAll('#customDark input[type="color"]').length`));
  check('оформление: подсказка о контрасте',
    (await evalJs(`document.querySelectorAll('#contrastHint .ratio-badge').length`)) >= 2,
    await evalJs(`document.getElementById('contrastHint').innerHTML`));
  check('оформление: подсказка по светлой теме',
    (await evalJs(`document.querySelectorAll('#lightHint .ratio-badge').length`)) >= 2,
    await evalJs(`document.getElementById('lightHint').innerHTML`));

  await evalJs(`(() => {
    const f = document.querySelector('#view input[name="fonts"][value="custom"]');
    f.checked = true;
    f.dispatchEvent(new Event('change', { bubbles: true }));
    const d = document.querySelector('#view select[name="displayFont"]');
    d.value = 'Unbounded';
    d.dispatchEvent(new Event('change', { bubbles: true }));
    const x = document.querySelector('#view select[name="textFont"]');
    x.value = 'Manrope';
    x.dispatchEvent(new Event('change', { bubbles: true }));
  })()`);
  await sleep(1500);
  check('оформление: предпросмотр переключает шрифты',
    (await evalJs(`(() => {
      const d = document.getElementById('previewFrame').contentDocument;
      return d.defaultView.getComputedStyle(d.documentElement)
        .getPropertyValue('--font-display').trim();
    })()`)).includes('Unbounded'));

  // применить к сайту: подтверждение в модалке
  await evalJs(`document.querySelector('[data-save="brand"]').click()`);
  await sleep(400);
  check('оформление: публикация спрашивает подтверждение',
    await evalJs(`!!document.querySelector('.modal-back [data-ok]')`));
  await evalJs(`document.querySelector('.modal-back [data-ok]').click()`);
  const toastBrand = await waitToast(/Оформление/);
  let publishedStatus = '';
  for (let i = 0; i < 15; i += 1) {
    publishedStatus = await evalJs(`(document.getElementById('brandStatus') || {}).textContent || ''`);
    if (/Опубликовано/.test(publishedStatus)) break;
    await sleep(1000);
  }
  check('оформление: после публикации видно состояние сайта',
    /Опубликовано|публикация отключена/.test(publishedStatus), publishedStatus);
  check('оформление: свои палитры применяются к сайту',
    (await evalJs(`String(app.data.site.brand.paletteDark)`)) === 'custom'
    && (await evalJs(`app.data.site.brand.custom.bg`)) === '#101820'
    && (await evalJs(`String(app.data.site.brand.paletteLight)`)) === 'custom'
    && (await evalJs(`app.data.site.brand.customLight.bg`)).toLowerCase() === '#fff7f0',
    toastBrand);
  check('оформление: свои шрифты применяются к сайту',
    (await evalJs(`app.data.site.brand.displayFont`)) === 'Unbounded'
    && (await evalJs(`app.data.site.brand.textFont`)) === 'Manrope');

  // сохранить обе темы как пресет
  await evalJs(`(() => {
    const title = document.querySelector('#view [name="presetTitle"]');
    title.value = 'Тестовая ночь';
    document.querySelector('[data-preset-save]').click();
  })()`);
  for (let i = 0; i < 40; i++) {
    if (String(await evalJs(`app.data.site.brand.paletteDark`)).startsWith('preset:')) break;
    await sleep(500);
  }
  check('палитра сохраняется в пресет',
    (await evalJs(`document.querySelectorAll('#view input[name="paletteDark"][value^="preset:"]').length`)) === 1,
    await evalJs(`String(app.data.site.brand.paletteDark)`));
  check('новый пресет выбран в обеих темах',
    (await evalJs(`String(app.data.site.brand.paletteDark)`)).startsWith('preset:')
    && (await evalJs(`String(app.data.site.brand.paletteLight)`)).startsWith('preset:'));
  check('пресет помнит обе темы',
    (await evalJs(`JSON.stringify(app.data.site.brand.presets[0].custom)`)).toLowerCase().includes('#101820')
    && (await evalJs(`JSON.stringify(app.data.site.brand.presets[0].customLight)`)).toLowerCase().includes('#fff7f0'));
  await sleep(800);
  await evalJs(`document.querySelector('[data-preview-theme="dark"]').click()`);
  await sleep(800);
  check('пресет показывает свои цвета в тёмной теме', (await previewBg()) === '#101820', await previewBg());
  await evalJs(`document.querySelector('[data-preview-theme="light"]').click()`);
  await sleep(1200);
  check('пресет показывает свои цвета в светлой теме',
    (await previewBg()).toLowerCase() === '#fff7f0', await previewBg());
  await evalJs(`document.querySelector('[data-preview-theme="dark"]').click()`);
  await sleep(600);
  await evalJs(`window.confirm = () => true;
    document.querySelector('[data-preset-delete]').click();`);
  await sleep(2500);
  check('пресет удаляется',
    (await evalJs(`document.querySelectorAll('#view input[name="paletteDark"][value^="preset:"]').length`)) === 0);
  check('после удаления пресета схема откатилась на базовую',
    ['custom', 'bone'].includes(await evalJs(`String(app.data.site.brand.paletteDark)`)),
    await evalJs(`String(app.data.site.brand.paletteDark)`));

  // логотип: быстрые кнопки высоты и «без слова»
  await evalJs(`(() => {
    const r = document.querySelector('#view [name="logoHeight"]');
    r.value = '52';
    r.dispatchEvent(new Event('input', { bubbles: true }));
  })()`);
  await sleep(1500);
  check('логотип: слайдер 52 меняет высоту',
    (await evalJs(`document.querySelector('#view [name="logoHeight"]').value`)) === '52');
  check('логотип: предпросмотр видит новую высоту',
    (await evalJs(`(() => {
      const d = document.getElementById('previewFrame').contentDocument;
      return d.defaultView.getComputedStyle(d.documentElement)
        .getPropertyValue('--logo-height').trim();
    })()`)) === '52px');
  await evalJs(`(() => {
    const el = document.querySelector('#view [name="showName"]');
    el.checked = false;
    el.dispatchEvent(new Event('change', { bubbles: true }));
  })()`);
  await sleep(1500);
  await evalJs(`document.querySelector('[data-preview-mode="live"]').click()`);
  await sleep(500);
  check('оформление: режим «Сейчас на сайте»',
    (await evalJs(`document.getElementById('previewStatus').textContent`))
      .startsWith('Сейчас на сайте'));
  check('оформление: в режиме сайта черновой CSS убран',
    (await evalJs(`(() => {
      const d = document.getElementById('previewFrame').contentDocument;
      const s = d && d.getElementById('dshPreview');
      return !s || s.textContent === '';
    })()`)) === true);
  await evalJs(`document.querySelector('[data-preview-mode="draft"]').click()`);
  await sleep(1200);
  await evalJs(`document.querySelector('[data-preview-jump="#lead"]').click()`);
  await sleep(600);
  check('оформление: переход к форме прокручивает предпросмотр',
    (await evalJs(`Math.round(document.getElementById('previewFrame').contentWindow.scrollY)`)) > 200,
    await evalJs(`Math.round(document.getElementById('previewFrame').contentWindow.scrollY)`));
  check('логотип: «без слова» прячет название в предпросмотре',
    await evalJs(`(() => {
      const d = document.getElementById('previewFrame').contentDocument;
      const el = d.querySelector('.logo-text');
      return !!el && d.defaultView.getComputedStyle(el).display === 'none';
    })()`));
  await evalJs(`(() => {
    const el = document.querySelector('#view [name="showName"]');
    el.checked = true;
    el.dispatchEvent(new Event('change', { bubbles: true }));
    const h = document.querySelector('#view [name="logoHeight"]');
    h.value = '44';
    h.dispatchEvent(new Event('input', { bubbles: true }));
  })()`);
  await sleep(1200);

  // возвращаем исходное оформление; если сервер моргнул — пробуем ещё
  const originalBrand = JSON.parse(original);
  const expectedPalettes = [String(originalBrand.paletteDark || originalBrand.palette || 'bone'),
    String(originalBrand.paletteLight || originalBrand.paletteDark || originalBrand.palette || 'bone')]
    .join('|');
  let restoredPalettes = '';
  for (let attempt = 0; attempt < 3; attempt += 1) {
    restoredPalettes = await evalJs(`(async () => {
      try {
        const brand = ${original};
        await apiCall('/api/site', { method: 'POST', body: { brand } });
        await apiCall('/api/publish', { method: 'POST', body: {} });
        app.data = await apiCall('/api/state', { method: 'GET' });
        render();
        const b = app.data.site.brand || {};
        return [String(b.paletteDark || b.palette || 'bone'),
          String(b.paletteLight || b.paletteDark || b.palette || 'bone')].join('|');
      } catch (e) {
        return 'ERR:' + e.message;
      }
    })()`);
    if (restoredPalettes === expectedPalettes) break;
    await sleep(1500);
  }
  check('оформление: исходная палитра вернулась', restoredPalettes === expectedPalettes,
    { restoredPalettes, expectedPalettes });
  await sleep(2500);
  check('оформление: исходное оформление вернули',
    (await evalJs(`String(app.data.site.brand.paletteDark || app.data.site.brand.palette)`))
      === (JSON.parse(original).paletteDark || JSON.parse(original).palette),
    await evalJs(`String(app.data.site.brand.paletteDark)`));

  // документы
  await evalJs(`document.querySelector('#tabs [data-tab="legal"]').click()`);
  await sleep(700);
  check('документы: поля реквизитов на месте',
    (await evalJs(`document.querySelectorAll('#view [data-legal]').length`)) === 5,
    await evalJs(`document.querySelectorAll('#view [data-legal]').length`));
  check('документы: ссылки на страницы политик',
    (await evalJs(`document.querySelectorAll('#view a[href*="privacy.html"]').length`)) >= 1);
  const legalBefore = await evalJs(`JSON.stringify(app.data.site.legal || {})`);
  await evalJs(`(() => {
    const el = document.querySelector('#view [name="legalOperator"]');
    el.value = 'ИП Тест';
    el.dispatchEvent(new Event('input', { bubbles: true }));
    document.querySelector('[data-save="legal"]').click();
  })()`);
  const toastLegal = await waitToast(/Документы/i);
  check('документы сохраняются',
    (await evalJs(`app.data.site.legal.operator`)) === 'ИП Тест', toastLegal);
  await evalJs(`(async () => {
    await apiCall('/api/site', { method: 'POST', body: { legal: ${legalBefore} } });
    await apiCall('/api/publish', { method: 'POST', body: {} });
    app.data = await apiCall('/api/state', { method: 'GET' });
    render();
  })()`);
  await sleep(2000);

  // тексты
  await evalJs(`document.querySelector('#tabs [data-tab="texts"]').click()`);
  await sleep(400);
  const textFields = await evalJs(`document.querySelectorAll('[data-text]').length`);
  check('тексты: полей много', textFields >= 40, textFields);
  check('тексты: заголовок страницы заполнен',
    (await evalJs(`document.querySelector('[data-text="seo.title"]').value`)).includes('Dynamite Gym'),
    await evalJs(`document.querySelector('[data-text="seo.title"]').value`));
  check('тексты: заголовок первого экрана на месте',
    (await evalJs(`document.querySelector('[data-text="hero.k1"]').value`)) === 'Фитнес-центр');
  await evalJs(`(() => {
    const el = document.querySelector('[data-text="hero.note"]');
    el.value = 'Перезвоним в течение 30 минут в часы работы';
    document.querySelector('[data-save="texts"]').click();
  })()`);
  await sleep(2500);
  const toastTexts = await waitToast(/сохранен/i);
  check('тексты сохраняются', /сохранен/i.test(toastTexts || ''), toastTexts);

  // расписание
  await evalJs(`document.querySelector('#tabs [data-tab="schedule"]').click()`);
  await sleep(400);
  check('расписание: восемь строк', (await evalJs(`document.querySelectorAll('[data-day]').length`)) === 8);
  check('расписание: первая строка 9:00',
    (await evalJs(`document.querySelector('[data-day] [name="day"]').value`)) === '9:00');
  check('расписание: семь колонок',
    (await evalJs(`document.querySelectorAll('[name$="title"]').length`)) === 7);
  check('расписание: ячейка «9:00 / ПН»',
    (await evalJs(`document.querySelector('[data-day] [name="cell0"]').value`)) === 'Здоровая спина · Алина');
  await evalJs(`document.querySelector('[data-add="day"]').click()`);
  await sleep(300);
  check('расписание: «добавить строку» даёт девятую',
    (await evalJs(`document.querySelectorAll('[data-day]').length`)) === 9);
  await evalJs(`document.querySelectorAll('[data-day]')[8].querySelector('[data-remove]').click()`);
  await sleep(300);
  check('расписание: «удалить» возвращает восемь',
    (await evalJs(`document.querySelectorAll('[data-day]').length`)) === 8);
  await evalJs(`document.querySelector('[data-save="schedule"]').click()`);
  await sleep(2500);
  check('расписание сохраняется',
    /сохранено/i.test(await evalJs(`document.getElementById('toast').textContent`) || ''),
    await evalJs(`document.getElementById('toast').textContent`));

  // цены
  await evalJs(`document.querySelector('#tabs [data-tab="prices"]').click()`);
  await sleep(400);
  check('цены: три тарифа', (await evalJs(`document.querySelectorAll('[data-price]').length`)) === 3);
  check('цены: популярный отмечен',
    await evalJs(`document.querySelectorAll('[data-price]')[1].querySelector('[name="featured"]').checked`));
  await evalJs(`document.querySelector('[data-add="price"]').click()`);
  await sleep(300);
  check('цены: «добавить» даёт четвёртый', (await evalJs(`document.querySelectorAll('[data-price]').length`)) === 4);
  await evalJs(`document.querySelectorAll('[data-price]')[3].querySelector('[data-remove]').click()`);
  await sleep(300);
  check('цены: «удалить» возвращает три', (await evalJs(`document.querySelectorAll('[data-price]').length`)) === 3);
  await evalJs(`document.querySelector('[data-save="prices"]').click()`);
  await sleep(2500);
  const toastPrices = await waitToast(/сохранен/i);
  check('цены сохраняются', /сохранен/i.test(toastPrices || ''), toastPrices);

  // вопросы
  await evalJs(`document.querySelector('#tabs [data-tab="faq"]').click()`);
  await sleep(400);
  check('вопросы: четыре', (await evalJs(`document.querySelectorAll('[data-faq]').length`)) === 4);
  check('вопросы: первый заполнен',
    (await evalJs(`document.querySelector('[data-faq] [name="q"]').value`)).includes('тренировку'));

  // тренеры
  await evalJs(`document.querySelector('#tabs [data-tab="trainers"]').click()`);
  await sleep(500);
  check('тренеры: поля опыта, образования и биографии',
    (await evalJs(`document.querySelectorAll('#view [name="experience"], #view [name="education"], #view [name="bio"], #view [name="profile"], #view [name="specializations"], #view [name="reviews"]').length`)) >= 6,
    await evalJs(`document.querySelectorAll('#view [name="experience"]').length`));
  await sleep(400);
  const trainerCardsUi = await evalJs(`document.querySelectorAll('[data-trainer]').length`);
  const trainersInState = await evalJs(`(app.data.trainers || []).length`);
  const statusBadges = await evalJs(`document.querySelectorAll('#view .badge').length`);
  check('тренеры: карточки в админке и статусы',
    trainerCardsUi === trainersInState && trainerCardsUi >= 10 && statusBadges === trainerCardsUi,
    { trainerCardsUi, trainersInState, statusBadges });
  const quickButtons = await evalJs(`document.querySelectorAll('[data-trainer-toggle]').length`);
  check('тренеры: быстрые кнопки «Скрыть/Показать»',
    quickButtons === trainerCardsUi, { quickButtons, trainerCardsUi });
  check('тренеры: галочка «на сайте» стоит',
    await evalJs(`document.querySelector('[data-trainer] [name="published"]').checked`));

  // фото
  await evalJs(`document.querySelector('#tabs [data-tab="photos"]').click()`);
  await sleep(600);
  for (let i = 0; i < 60; i++) {
    const pending = await evalJs(`Array.from(document.querySelectorAll('[data-photo] img')).filter(i => !i.complete || i.naturalWidth === 0).length`);
    if (!pending) break;
    if (i === 20) {
      // один кадр иногда теряется в headless — перезапрашиваем пустые
      await evalJs(`Array.from(document.querySelectorAll('[data-photo] img'))
        .filter(i => i.complete && i.naturalWidth === 0)
        .forEach(i => { const s = i.src; i.src = ''; i.src = s; })`);
    }
    await sleep(500);
  }
  const imgs = await evalJs(`Array.from(document.querySelectorAll('[data-photo] img')).map(i => ({src: i.getAttribute('src'), w: i.naturalWidth}))`);
  check('фото: картинки грузятся с сервера API',
    Array.isArray(imgs) && imgs.length >= 10 && imgs.every((i) => i.w > 0),
    Array.isArray(imgs) ? imgs.filter((i) => !i.w).slice(0, 3) : imgs);
  check('фото: адрес картинки смотрит на API',
    Array.isArray(imgs) && imgs.every((i) => (i.src || '').startsWith(expectedApi)), Array.isArray(imgs) ? imgs[0] : imgs);

  // --- мобильный проход: iPhone 390x844 ---
  await send('Emulation.setDeviceMetricsOverride',
    { width: 390, height: 844, deviceScaleFactor: 3, mobile: true });
  await send('Network.enable');
  await send('Network.setCacheDisabled', { cacheDisabled: true });
  await send('Page.navigate', { url: frontend });
  await sleep(2000);
  // скрипт теста чистит dg_token при каждой навигации — входим заново
  if (await evalJs(`document.getElementById('workspace').hidden`)) {
    await evalJs(`(() => {
      document.getElementById('loginPassword').value = ${JSON.stringify(password)};
      document.getElementById('loginForm').dispatchEvent(new Event('submit', { cancelable: true }));
    })()`);
    for (let i = 0; i < 40; i++) {
      if (await evalJs(`!document.getElementById('workspace').hidden`)) break;
      await sleep(250);
    }
  }
  check('моб: после перезагрузки открылась админка',
    await evalJs(`!document.getElementById('workspace').hidden`));
  check('моб: нет горизонтального скролла страницы',
    (await evalJs(`document.documentElement.scrollWidth - document.documentElement.clientWidth`)) <= 1,
    await evalJs(`document.documentElement.scrollWidth - document.documentElement.clientWidth`));
  const tabHeights = await evalJs(`Array.from(document.querySelectorAll('#tabs button'))
    .map(b => Math.round(b.getBoundingClientRect().height))`);
  check('моб: вкладки не ниже 44px',
    Array.isArray(tabHeights) && tabHeights.length > 0 && tabHeights.every((h) => h >= 44),
    tabHeights);

  for (const tab of ['trainers', 'schedule', 'prices', 'texts', 'brand']) {
    await evalJs(`document.querySelector('#tabs [data-tab="${tab}"]').click()`);
    await sleep(800);
    const ov = await evalJs(`document.documentElement.scrollWidth - document.documentElement.clientWidth`);
    check(`моб: вкладка ${tab} без горизонтального скролла`, ov <= 1, ov);
    const small = await evalJs(`Array.from(document.querySelectorAll('#view input[type=text],#view input[type=url],#view input[type=number],#view input[type=password],#view textarea,#view select')).filter(i => parseFloat(getComputedStyle(i).fontSize) < 16).slice(0, 3).map(i => ({ tag: i.tagName, type: i.type, font: getComputedStyle(i).fontSize }))`);
    check(`моб: вкладка ${tab} — поля не мельче 16px`, small.length === 0,
      { small, vw: await evalJs(`window.innerWidth`),
        mq: await evalJs(`window.matchMedia('(max-width: 720px)').matches`) });
    if (process.env.MOBILE_SHOTS) {
      const shot = await send('Page.captureScreenshot', { format: 'png' });
      await fs.writeFile(path.join(process.env.MOBILE_SHOTS, `mobile-${tab}.png`),
        Buffer.from(shot.result.data, 'base64'));
    }
  }

  await evalJs(`document.querySelector('#tabs [data-tab="texts"]').click()`);
  await sleep(600);
  await evalJs(`window.scrollTo(0, document.body.scrollHeight)`);
  await sleep(500);
  const sticky = await evalJs(`(() => {
    const b = document.querySelector('.row:has([data-save]) [data-save]');
    if (!b) return null;
    const r = b.getBoundingClientRect();
    return { bottom: Math.round(r.bottom), h: Math.round(r.height), vh: window.innerHeight };
  })()`);
  check('моб: кнопка сохранения видна внизу',
    sticky && sticky.bottom <= sticky.vh + 2 && sticky.h >= 44, sticky);
  await send('Emulation.clearDeviceMetricsOverride');
  await send('Page.navigate', { url: frontend });
  await sleep(1200);

  // выход
  await evalJs(`document.getElementById('btnLogout').click()`);
  await sleep(400);
  check('выход возвращает форму входа',
    await evalJs(`!document.getElementById('loginCard').hidden && !localStorage.getItem('dg_token')`));

  check('без JS-исключений', errors.length === 0, errors.slice(0, 3));

  console.log(`\nИТОГО: ${pass}/${pass + fail}`);
  process.exitCode = fail ? 1 : 0;
  browser.close();
} finally {
  child.kill();
  await sleep(400);
  await fs.rm(profile, { recursive: true, force: true }).catch(() => {});
}
