'use strict';

/* Админка Dynamite Gym: статический фронтенд (GitHub Pages), вся логика — на
   сервере .227 по JSON API. Токен хранится в localStorage, пароль не хранится. */

const LS_API = 'dg_api';
const LS_TOKEN = 'dg_token';

const app = {
  api: '',
  apiSource: 'file',
  token: '',
  data: null,
  tab: 'contacts',
  busy: false,
  preview: { theme: 'dark', size: 'desktop', css: '' },
};

const $ = (sel) => document.querySelector(sel);
const esc = (value) => String(value === undefined || value === null ? '' : value)
  .replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const TABS = [
  ['contacts', 'Контакты'],
  ['texts', 'Тексты'],
  ['blocks', 'Блоки'],
  ['brand', 'Оформление'],
  ['legal', 'Документы'],
  ['schedule', 'Расписание'],
  ['prices', 'Цены'],
  ['faq', 'Вопросы'],
  ['trainers', 'Тренеры'],
  ['photos', 'Фото'],
];

/* ---------- связь с сервером ---------- */

const RAW_API_JSON = 'https://raw.githubusercontent.com/karpovai9696-spec/dinamit-gym/main/admin/api.json';

// Возвращает все найденные адреса: сначала api.json с Pages, потом raw из GitHub
// (raw обновляется сразу после пуша, Pages может отдавать кеш до минуты).
async function readApiConfig(fresh) {
  const stamp = fresh ? '?_=' + Date.now() : '';
  const found = [];
  for (const url of ['./api.json' + stamp, RAW_API_JSON + stamp]) {
    try {
      const res = await fetch(url, { cache: 'no-store' });
      if (!res.ok) continue;
      const data = await res.json();
      const api = (data.api || '').replace(/\/+$/, '');
      if (api && !found.includes(api)) found.push(api);
    } catch (e) { /* пробуем следующий источник */ }
  }
  return found;
}

async function pickWorkingApi(candidates) {
  for (const api of candidates) {
    try {
      const res = await fetch(api + '/api/health', { cache: 'no-store' });
      if (res.ok) return api;
    } catch (e) { /* адрес не отвечает, пробуем следующий */ }
  }
  return '';
}

async function switchToFreshApi() {
  if (app.apiSource === 'manual') return false;
  const working = await pickWorkingApi(await readApiConfig(true));
  if (!working || working === app.api) return false;
  app.api = working;  // не пишем в localStorage: это автоподхват, а не ручной выбор
  const label = document.getElementById('apiLabel');
  if (label) label.textContent = working;
  return true;
}

class ApiError extends Error {
  constructor(message, status, payload) {
    super(message);
    this.status = status;
    this.payload = payload || {};
  }
}

async function apiCall(path, options = {}) {
  if (!app.api) throw new ApiError('Не задан адрес сервера', 0, {});
  const { method = 'GET', body = null, form = null, auth = true, retried = false } = options;
  const headers = {};
  if (auth && app.token) headers.Authorization = 'Bearer ' + app.token;
  let payload = null;
  if (form) {
    payload = form;
  } else if (body !== null) {
    headers['Content-Type'] = 'application/json';
    payload = JSON.stringify(body);
  }
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 40000);
  let res;
  try {
    res = await fetch(app.api + path, { method, headers, body: payload, signal: controller.signal });
  } catch (e) {
    clearTimeout(timer);
    // адрес мог устареть: туннель перезапустился и api.json уже другой
    if (!retried && await switchToFreshApi()) {
      return apiCall(path, { ...options, retried: true });
    }
    const hint = e.name === 'AbortError' ? 'сервер не ответил за 40 секунд' : 'сервер недоступен';
    throw new ApiError(hint + ' — проверь адрес API (⚙) и туннель', 0, {});
  }
  clearTimeout(timer);

  let data = {};
  try { data = await res.json(); } catch (e) { /* пустой ответ */ }
  if (res.status === 401 && auth) {
    logout('Сессия истекла, войди заново');
  }
  if (!res.ok) {
    const errors = data.errors || ['ошибка ' + res.status];
    throw new ApiError(errors.join('\n'), res.status, data);
  }
  return data;
}

/* ---------- интерфейс ---------- */

function toast(message, bad) {
  const el = $('#toast');
  el.textContent = message;
  el.className = 'toast' + (bad ? ' bad' : '');
  el.hidden = false;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => { el.hidden = true; }, bad ? 9000 : 4000);
}

function setBusy(busy) {
  app.busy = busy;
  document.querySelectorAll('[data-save], #btnPublish').forEach((btn) => { btn.disabled = busy; });
}

function showLogin(message) {
  $('#loginCard').hidden = false;
  $('#workspace').hidden = true;
  $('#btnPublish').hidden = true;
  $('#btnLogout').hidden = true;
  $('#repoInfo').hidden = true;
  $('#apiLabel').textContent = app.api || 'не задан';
  const err = $('#loginError');
  if (message) { err.textContent = message; err.hidden = false; } else { err.hidden = true; }
  $('#loginPassword').focus();
}

function showWorkspace() {
  $('#loginCard').hidden = true;
  $('#workspace').hidden = false;
  $('#btnPublish').hidden = false;
  $('#btnLogout').hidden = false;
  renderTabs();
  render();
}

function logout(message) {
  app.token = '';
  localStorage.removeItem(LS_TOKEN);
  app.data = null;
  showLogin(message);
}

function renderTabs() {
  $('#tabs').innerHTML = TABS.map(([key, title]) => (
    `<button data-tab="${key}" aria-selected="${key === app.tab}">${esc(title)}</button>`
  )).join('');
  // на телефоне активная вкладка может уехать за край — подкручиваем к ней
  const active = $('#tabs').querySelector('[aria-selected="true"]');
  if (active && active.scrollIntoView) {
    active.scrollIntoView({ block: 'nearest', inline: 'center' });
  }
}

function render() {
  if (!app.data) return;
  const renderers = {
    contacts: renderContacts,
    texts: renderTexts,
    blocks: renderBlocks,
    brand: renderBrand,
    legal: renderLegal,
    schedule: renderSchedule,
    prices: renderPrices,
    faq: renderFaq,
    trainers: renderTrainers,
    photos: renderPhotos,
  };
  $('#view').innerHTML = renderers[app.tab](app.data);
  $('#workspace').classList.toggle('is-wide', app.tab === 'brand');
  $('#btnPublish').hidden = app.tab === 'brand';
  if (app.tab === 'brand') bindPreview();
  const repo = app.data.repo || {};
  const info = $('#repoInfo');
  info.textContent = repo.head ? 'git ' + repo.head + (repo.dirty ? ' · есть несохранённые' : '') : '';
  info.hidden = !repo.head;
}

/* ---------- контакты ---------- */

function renderContacts(data) {
  const c = data.site.contacts || {};
  return `<div class="card">
    <h1>Контакты</h1>
    <p class="hint">Отсюда телефон, адрес и часы попадают в шапку сайта, первый экран,
      карточки контактов, анкету, страницы тренеров и разметку для поисковиков.</p>
    <div class="grid2">
      ${field('Телефон, только цифры', 'phone', c.phone, 'text', 'например 78435285958')}
      ${field('Как показывать телефон', 'phoneDisplay', c.phoneDisplay, 'text', 'например +7 (843) 528-59-58')}
      ${field('Город', 'city', c.city)}
      ${field('Год открытия', 'since', c.since, 'number')}
    </div>
    ${field('Адрес', 'address', c.address, 'text', 'например просп. Ямашева, 71А, 3 этаж')}
    ${field('Короткий адрес для первого экрана', 'addressShort', c.addressShort, 'text', 'например Ямашева, 71А')}
    ${field('Как найти вход', 'addressNote', c.addressNote)}
    <div class="grid2">
      ${field('Открываемся', 'hoursOpen', c.hoursOpen, 'text', 'например 7:00')}
      ${field('Закрываемся', 'hoursClose', c.hoursClose, 'text', 'например 22:00')}
    </div>
    <div class="row end"><button class="btn accent" data-save="contacts">Сохранить и опубликовать</button></div>
    <div id="out-contacts"></div>
  </div>`;
}

/* ---------- тексты ---------- */

const TEXT_GROUPS = [
  {
    title: 'Поиск и соцсети',
    hint: 'Заголовок вкладки и описание, которые видит поисковик. Первое — до 60 символов, второе — до 160.',
    fields: [
      ['seo.title', 'Заголовок страницы'],
      ['seo.description', 'Описание для поиска', 'area'],
      ['seo.ogTitle', 'Заголовок для соцсетей'],
      ['seo.ogDescription', 'Описание для соцсетей', 'area'],
      ['seo.ogImageAlt', 'Подпись картинки для соцсетей'],
    ],
  },
  {
    title: 'Первый экран',
    hint: 'Заголовок собран из четырёх слов — они подставляются в анимацию по одному.',
    fields: [
      ['hero.k1', 'Заголовок, слово 1'],
      ['hero.k2', 'Слово 2'],
      ['hero.k3', 'Слово 3'],
      ['hero.k4', 'Слово 4'],
      ['hero.sub', 'Подзаголовок', 'area'],
      ['hero.cta', 'Текст кнопки'],
      ['hero.note', 'Подпись под кнопкой'],
    ],
  },
  {
    title: 'Блок «Зал»',
    hint: 'В заголовке перенос строки означает новую строку на сайте.',
    fields: [
      ['about.label', 'Метка над заголовком'],
      ['about.title', 'Заголовок', 'area'],
      ['about.sub', 'Абзац под заголовком', 'area'],
    ],
  },
  {
    title: 'Блок «Программы»',
    fields: [
      ['programs.label', 'Метка над заголовком'],
      ['programs.title', 'Заголовок', 'area'],
      ['programs.sub', 'Подзаголовок', 'area'],
    ],
  },
  {
    title: 'Блок «Тренеры»',
    fields: [
      ['coaches.label', 'Метка над заголовком'],
      ['coaches.title', 'Заголовок'],
      ['coaches.sub', 'Подзаголовок', 'area'],
    ],
  },
  {
    title: 'Блок «Расписание»',
    fields: [
      ['schedule.label', 'Метка над заголовком'],
      ['schedule.title', 'Заголовок'],
      ['schedule.sub', 'Подзаголовок', 'area'],
    ],
  },
  {
    title: 'Блок «Цены»',
    fields: [
      ['prices.label', 'Метка над заголовком'],
      ['prices.title', 'Заголовок'],
      ['prices.sub', 'Подзаголовок', 'area'],
    ],
  },
  {
    title: 'Блок «Почему мы»',
    fields: [
      ['why.label', 'Метка над заголовком'],
      ['why.title', 'Заголовок'],
    ],
  },
  {
    title: 'Блок «Вопросы»',
    fields: [
      ['faq.label', 'Метка над заголовком'],
      ['faq.title', 'Заголовок'],
    ],
  },
  {
    title: 'Форма записи',
    fields: [
      ['lead.label', 'Метка над заголовком'],
      ['lead.title', 'Заголовок', 'area'],
      ['lead.sub', 'Подзаголовок', 'area'],
      ['lead.nameLabel', 'Подпись поля «Имя»'],
      ['lead.phoneLabel', 'Подпись поля «Телефон»'],
      ['lead.dirLabel', 'Подпись поля «Направление»'],
      ['lead.button', 'Текст кнопки'],
      ['lead.note', 'Мелкий текст под кнопкой', 'area'],
      ['lead.okTitle', 'Заголовок после отправки'],
      ['lead.errorLead', 'Начало сообщения об ошибке'],
      ['lead.errorTail', 'Конец сообщения об ошибке'],
      ['lead.manual', 'Ссылка «открыть WhatsApp»'],
      ['lead.copy', 'Кнопка «скопировать заявку»'],
    ],
  },
  {
    title: 'Контакты',
    fields: [
      ['contacts.label', 'Метка над заголовком'],
      ['contacts.title', 'Заголовок'],
      ['contacts.cardAddress', 'Подпись «Адрес»'],
      ['contacts.cardPhone', 'Подпись «Телефон»'],
      ['contacts.cardHours', 'Подпись «Часы работы»'],
      ['contacts.phoneSub', 'Пояснение под телефоном', 'area'],
      ['contacts.hoursSub', 'Пояснение под часами', 'area'],
      ['contacts.waLabel', 'Текст кнопки WhatsApp'],
    ],
  },
  {
    title: 'Футер и нижняя панель',
    fields: [
      ['footer.note', 'Строка в футере'],
      ['bar.cta', 'Кнопка на нижней панели (телефон)'],
    ],
  },
];

function renderTexts(data) {
  const texts = (data.site.texts) || {};
  const groupsHtml = TEXT_GROUPS.map((group) => `<div class="item">
    <div class="item-head"><h3>${esc(group.title)}</h3></div>
    ${group.hint ? `<p class="hint small">${esc(group.hint)}</p>` : ''}
    ${group.fields.map(([key, label, kind]) => (kind === 'area'
      ? `<label class="field"><span>${esc(label)}</span>
          <textarea data-text="${esc(key)}">${esc(texts[key] || '')}</textarea></label>`
      : `<label class="field"><span>${esc(label)}</span>
          <input type="text" data-text="${esc(key)}" value="${esc(texts[key] || '')}"></label>`)).join('')}
  </div>`).join('');
  return `<div class="card">
    <h1>Тексты</h1>
    <p class="hint">Всё, что написано на странице: заголовки, подписи, абзацы, кнопки.
      В заголовках перенос строки — это новая строка на сайте. Цены, вопросы и
      расписание правятся в своих вкладках.</p>
    ${groupsHtml}
    <div class="row"><button class="btn accent" data-save="texts">Сохранить и опубликовать</button></div>
    <div id="out-texts"></div>
  </div>`;
}

/* ---------- блоки ---------- */

const BLOCK_SECTIONS = [
  {
    key: 'ticker', title: 'Бегущая строка',
    hint: 'Слова, которые бегут под первым экраном. Строка повторяется дважды сама.',
    simple: true,
  },
  {
    key: 'facts', title: 'Факты под кнопкой первого экрана',
    hint: 'Три короткие строки, например «Разовое — 500 ₽».',
    simple: true,
  },
  {
    key: 'dirs', title: 'Направления в анкете',
    hint: 'Варианты в поле «Направление» формы записи.',
    simple: true,
  },
  {
    key: 'about', title: 'Карточки «Зал»',
    hint: 'Список под первым абзацем блока «Зал»: номер, название, описание.',
  },
  {
    key: 'programs', title: 'Карточки «Программы»',
    hint: 'Направления клуба: номер, название, описание.',
  },
  {
    key: 'why', title: 'Пункты «Почему мы»',
    hint: 'Четыре причины: номер, заголовок, текст.',
  },
];

function renderBlocks(data) {
  const blocks = data.site.blocks || {};
  const sections = BLOCK_SECTIONS.map((section) => {
    const items = blocks[section.key] || [];
    const rows = section.simple
      ? items.map((value, i) => `<div class="item" data-block="${section.key}" data-simple>
          <div class="item-head"><h3>Пункт ${i + 1}</h3>
            <button class="btn small danger del" data-block-remove="${section.key}" data-index="${i}">Удалить</button></div>
          <input type="text" data-block-value value="${esc(value)}">
        </div>`).join('')
      : items.map((item, i) => `<div class="item" data-block="${section.key}">
          <div class="item-head"><h3>Карточка ${i + 1}</h3>
            <button class="btn small danger del" data-block-remove="${section.key}" data-index="${i}">Удалить</button></div>
          <div class="grid2">
            <label class="field"><span>Номер</span><input type="text" data-block-num value="${esc(item.num || '')}"></label>
            <label class="field"><span>Заголовок</span><input type="text" data-block-title value="${esc(item.title || '')}"></label>
          </div>
          <label class="field"><span>Текст</span><textarea data-block-desc>${esc(item.desc || '')}</textarea></label>
        </div>`).join('');
    return `<div class="item">
      <div class="item-head"><h3>${esc(section.title)}</h3></div>
      <p class="hint small">${esc(section.hint)}</p>
      ${rows}
      <button class="btn ghost small" data-block-add="${section.key}">+ Добавить</button>
    </div>`;
  }).join('');
  return `<div class="card">
    <h1>Блоки</h1>
    <p class="hint">Списки на странице: бегущая строка, факты первого экрана, карточки
      «Зал» и «Программы», причины «Почему мы», варианты направления в анкете.</p>
    ${sections}
    <div class="row"><button class="btn accent" data-save="blocks">Сохранить и опубликовать</button></div>
    <div id="out-blocks"></div>
  </div>`;
}

/* ---------- документы: реквизиты оператора для политик ---------- */

function renderLegal(data) {
  const l = data.site.legal || {};
  const updated = l.updated || new Date().toISOString().slice(0, 10);
  return `<div class="card">
    <h1>Документы</h1>
    <p class="hint">Эти данные подставляются в политику обработки персональных данных и
      политику cookie. Без названия оператора и даты политика выглядит недоделанной —
      заполни то, что знаешь; ИНН, ОГРН и почту можно оставить пустыми, пока их нет.</p>

    <div class="grid2">
      <label class="field"><span>Оператор (ИП или ООО)</span>
        <input type="text" name="legalOperator" data-legal maxlength="120"
          value="${esc(l.operator || 'Dynamite Gym')}"></label>
      <label class="field"><span>Дата редакции политики</span>
        <input type="date" name="legalUpdated" data-legal value="${esc(updated)}"></label>
      <label class="field"><span>ИНН</span>
        <input type="text" name="legalInn" data-legal inputmode="numeric" maxlength="15"
          placeholder="необязательно" value="${esc(l.inn || '')}"></label>
      <label class="field"><span>ОГРН / ОГРНИП</span>
        <input type="text" name="legalOgrn" data-legal inputmode="numeric" maxlength="15"
          placeholder="необязательно" value="${esc(l.ogrn || '')}"></label>
      <label class="field"><span>E-mail для обращений по данным</span>
        <input type="email" name="legalEmail" data-legal maxlength="120"
          placeholder="необязательно" value="${esc(l.email || '')}"></label>
    </div>

    <p class="hint small">Страницы, куда это попадает:
      <a href="../privacy.html" target="_blank" rel="noopener">политика обработки данных</a> ·
      <a href="../cookies.html" target="_blank" rel="noopener">политика cookie</a>.
      После сохранения сайт пересоберётся и страницы обновятся.</p>
    <p class="hint small">Адрес и телефон берутся из раздела «Контакты», поэтому
      менять их здесь не нужно.</p>

    <div class="row"><button class="btn accent" data-save="legal">Сохранить и опубликовать</button></div>
    <div id="out-legal"></div>
  </div>`;
}

function collectLegal() {
  const card = document.querySelector('#view .card');
  const get = (name) => (card.querySelector(`[name="${name}"]`) || {}).value || '';
  return {
    operator: get('legalOperator').trim(),
    inn: get('legalInn').trim(),
    ogrn: get('legalOgrn').trim(),
    email: get('legalEmail').trim(),
    updated: get('legalUpdated').trim(),
  };
}

async function saveLegal() {
  const legal = collectLegal();
  if (!legal.operator) return toast('Укажи оператора: ИП или ООО', true);
  setBusy(true);
  try {
    const res = await apiCall('/api/site', { method: 'POST', body: { legal } });
    app.data = res.state;
    render();
    await publishAfterSave('Документы', '#out-legal', res);
  } catch (e) { toast(e.message, true); } finally { setBusy(false); }
}

/* ---------- оформление: палитры, шрифты, логотип, предпросмотр ---------- */

const CUSTOM_KEYS = ['bg', 'surface', 'raised', 'text', 'muted', 'accent',
  'accent-ink', 'hairline'];
const CUSTOM_LABELS = {
  bg: 'Фон страницы', surface: 'Карточки', raised: 'Выступающие блоки',
  text: 'Текст', muted: 'Приглушённый текст', accent: 'Акцент и кнопки',
  'accent-ink': 'Акцент на светлом', hairline: 'Линии и рамки',
};

function hexToRgb(hex) {
  const clean = String(hex || '').replace('#', '');
  if (clean.length !== 6) return [0, 0, 0];
  return [0, 2, 4].map((i) => parseInt(clean.slice(i, i + 2), 16));
}

function mixHex(a, b, amount) {
  const ca = hexToRgb(a);
  const cb = hexToRgb(b);
  const t = Math.max(0, Math.min(1, Number(amount) || 0));
  return '#' + ca.map((v, i) => Math.round(v + (cb[i] - v) * t)
    .toString(16).padStart(2, '0')).join('').toUpperCase();
}

function customWithExtras(base, light) {
  const c = base || {};
  const bg = c.bg || (light ? '#F4F2EF' : '#171718');
  const surface = c.surface || (light ? '#FFFFFF' : '#212124');
  const text = c.text || (light ? '#1A1A1B' : '#F3F1EF');
  const accent = c.accent || (light ? '#B8241C' : '#FF5C4B');
  return {
    bg, surface, text, accent,
    raised: c.raised || mixHex(surface, text, light ? 0.06 : 0.10),
    muted: c.muted || mixHex(text, bg, 0.42),
    'accent-ink': c['accent-ink'] || accent,
    hairline: c.hairline || mixHex(bg, text, light ? 0.14 : 0.20),
    ...c,
  };
}

function contrastRatio(a, b) {
  const lum = (hex) => {
    const v = hex.replace('#', '');
    const rgb = [0, 2, 4].map((i) => parseInt(v.slice(i, i + 2), 16) / 255);
    const lin = rgb.map((c) => (c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4)));
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2];
  };
  try {
    const [la, lb] = [lum(a), lum(b)];
    return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
  } catch (e) { return 0; }
}

function renderBrand(data) {
  const b = data.site.brand || {};
  const options = app.options || { palettes: [], fonts: [], catalog: [] };
  const catalog = options.catalog || [];
  const presets = b.presets || [];

  const custom = customWithExtras(b.custom, false);
  const LIGHT_DEFAULTS = customWithExtras({
    bg: '#F4F2EF', surface: '#FFFFFF', text: '#1A1A1B', accent: '#B8241C',
  }, true);
  const customLight = customWithExtras(b.customLight || LIGHT_DEFAULTS, true);

  const darkKey = b.paletteDark || b.palette || 'bone';
  const lightKey = b.paletteLight || darkKey;
  const isCustomFonts = b.fonts === 'custom';

  const accentInk = (accent) => (contrastRatio('#17130F', accent) >=
    contrastRatio('#FFFFFF', accent) ? '#17130F' : '#FFFFFF');

  const approx = (base, light) => {
    const bg = (base && base.bg) || (light ? '#F4F2EF' : '#171718');
    const surface = (base && base.surface) || bg;
    const text = (base && base.text) || (light ? '#1A1A1B' : '#F3F1EF');
    const accent = (base && base.accent) || '#E8432E';
    return {
      bg, surface, text, accent,
      raised: (base && base.raised) || surface,
      hairline: (base && base.hairline) || surface,
      muted: (base && base.muted) || surface,
      'on-accent': accentInk(accent),
    };
  };

  const themeMock = (tokens) => `
    <span class="palette-mock" style="background:${esc(tokens.bg)};border-color:${esc(tokens.hairline)}">
      <span class="palette-mock__card" style="background:${esc(tokens.surface)};border-color:${esc(tokens.hairline)}">
        <span class="palette-mock__line" style="background:${esc(tokens.text)}"></span>
        <span class="palette-mock__line palette-mock__line--short" style="background:${esc(tokens.muted)}"></span>
        <span class="palette-mock__btn" style="background:${esc(tokens.accent)};color:${esc(tokens['on-accent'])}">Записаться</span>
      </span>
    </span>`;

  const titleOf = (key) => {
    if (key === 'custom') return 'Своя палитра';
    if (key.startsWith('preset:')) {
      const found = presets.find((p) => 'preset:' + p.id === key);
      return found ? found.title : 'Пресет';
    }
    const found = options.palettes.find((p) => p.key === key);
    return found ? found.title : key;
  };

  const cardsFor = (target, current, isLight) => {
    const card = (value, title, tokens, removable, id) => `
      <label class="brand-card${current === value ? ' is-on' : ''}${removable ? ' brand-card--preset' : ''}">
        <input type="radio" name="${target}" value="${esc(value)}" data-brand
          ${current === value ? 'checked' : ''}>
        ${removable ? `<button class="preset-remove" type="button" data-preset-delete="${esc(id)}"
          title="Удалить набор" aria-label="Удалить набор">×</button>` : ''}
        ${themeMock(tokens)}
        <b>${esc(title)}</b>
      </label>`;

    const builtins = options.palettes.map((p) => card(
      p.key, p.title, isLight ? (p.light || {}) : (p.dark || {}))).join('');
    const saved = presets.map((preset) => {
      const tokens = isLight
        ? (preset.light || approx(preset.customLight || preset.custom, true))
        : approx(preset.custom, false);
      return card('preset:' + preset.id, preset.title, tokens, true, preset.id);
    }).join('');
    const customTokens = isLight ? approx(customLight, true) : approx(custom, false);
    const own = card('custom', 'Своя палитра', customTokens);
    return builtins + saved + own;
  };

  const customPanel = (id, hintId, target, key) => `
    <div class="custom-panel" id="${id}" ${(key === 'custom') ? '' : 'hidden'}>
      <div class="grid2">
        ${CUSTOM_KEYS.map((k) => `
          <label class="field"><span>${esc(CUSTOM_LABELS[k] || k)}</span>
            <input type="color" name="${id === 'customDark' ? 'custom_' : 'light_'}${k}" data-brand
              value="${esc(id === 'customDark' ? (custom[k] || '#000000')
                                            : (customLight[k] || LIGHT_DEFAULTS[k] || '#000000'))}">
          </label>`).join('')}
      </div>
      <p class="hint small" id="${hintId}"></p>
      <p class="hint small">Четыре верхних цвета задают тему, остальные оттенки
        можно не трогать — они считаются из них.</p>
    </div>`;

  const fontCards = options.fonts.map((f) => `
    <label class="brand-card${b.fonts === f.key ? ' is-on' : ''}">
      <input type="radio" name="fonts" value="${esc(f.key)}" data-brand
        ${b.fonts === f.key ? 'checked' : ''}>
      <span class="font-sample" style="font-family:'${esc(f.display)}',sans-serif">ДИНАМИТ</span>
      <span class="font-sample-text" style="font-family:'${esc(f.text)}',sans-serif">
        Фитнес-центр на Ямашева, 71А — первая тренировка бесплатно</span>
      <b>${esc(f.title)}</b>
    </label>`).join('');

  const displayFont = b.displayFont || (b.fonts === 'custom' ? '' : (options.fonts.find((f) => f.key === b.fonts) || {}).display || 'Russo One');
  const textFont = b.textFont || (b.fonts === 'custom' ? '' : (options.fonts.find((f) => f.key === b.fonts) || {}).text || 'Golos Text');
  const optionsFor = (selected) => catalog.map((item) => `
    <option value="${esc(item.family)}"${item.family === selected ? ' selected' : ''}>
      ${esc(item.family)}${item.role === 'display' ? ' · заголовочный' : ''}</option>`).join('');

  const customFonts = `
    <label class="brand-card${isCustomFonts ? ' is-on' : ''}">
      <input type="radio" name="fonts" value="custom" data-brand
        ${isCustomFonts ? 'checked' : ''}>
      <b>Свои шрифты</b>
      <span class="hint small">Пара из каталога, ${catalog.length} семейств</span>
    </label>`;

  const customFontsPanel = `
    <div class="custom-panel" id="customFonts" ${isCustomFonts ? '' : 'hidden'}>
      <div class="grid2">
        <label class="field"><span>Заголовки</span>
          <select name="displayFont" data-brand>${optionsFor(displayFont)}</select></label>
        <label class="field"><span>Текст</span>
          <select name="textFont" data-brand>${optionsFor(textFont)}</select></label>
      </div>
      <p class="hint small" id="fontPreview" style="font-size:18px"></p>
    </div>`;

  const hasLogo = !!(b.logoLight || b.logoDark);
  const logoBlock = hasLogo ? `
    <div class="logo-preview">
      <figure><img src="../${esc(b.logoDark || b.logoLight)}" alt=""><figcaption>на тёмной теме</figcaption></figure>
      <figure class="on-light"><img src="../${esc(b.logoLight || b.logoDark)}" alt=""><figcaption>на светлой теме</figcaption></figure>
    </div>` : `<p class="hint">Сейчас в шапке текстовое название. Загрузите файл — появится логотип.</p>`;

  const summary = `Тёмная: ${esc(titleOf(darkKey))} · Светлая: ${esc(titleOf(lightKey))}`;

  return `<div class="card brand-card-page">
    <div class="brand-head">
      <h1>Оформление</h1>
      <p class="brand-status is-clean" id="brandStatus">Всё сохранено</p>
      <div class="brand-actions">
        <button class="btn ghost small" type="button" id="brandCancel">Отменить изменения</button>
        <button class="btn ghost small" type="button" id="brandHistory">Откатить к предыдущей</button>
        <a class="btn ghost small" id="brandOpenSite" href="../" target="_blank" rel="noopener">Открыть сайт</a>
        <button class="btn accent" data-save="brand" id="brandSave" disabled>Опубликовать оформление</button>
      </div>
    </div>
    <p class="hint">Меняйте справа видно сразу. На сайте появится только после
      «Опубликовать оформление».</p>

    <div class="brand-layout">
      <div class="brand-controls">
        <div class="brand-tabs" role="tablist">
          <button type="button" class="brand-tab" data-brand-tab="logo">Логотип</button>
          <button type="button" class="brand-tab is-on" data-brand-tab="colors">Цвета</button>
          <button type="button" class="brand-tab" data-brand-tab="fonts">Шрифты</button>
        </div>

        <section class="brand-panel" data-brand-panel="logo" hidden>
          <h2>Логотип</h2>
          ${logoBlock}
          <label class="field"><span>Файл логотипа (PNG, JPG или WebP)</span>
            <input type="file" accept="image/png,image/jpeg,image/webp" data-logo-input></label>
          <div class="row">
            <button class="btn" data-logo-upload>Загрузить логотип</button>
            <button class="btn ghost" data-logo-remove ${hasLogo ? '' : 'disabled'}>Убрать</button>
          </div>
          <p class="hint small logo-warn" id="logoWarning" hidden></p>
          <label class="field" style="margin-top:16px"><span>Высота в шапке: <b id="logoHeightOut">${esc(b.logoHeight || 44)}</b> px</span>
            <input type="range" name="logoHeight" min="24" max="96" step="4" data-brand
              value="${esc(b.logoHeight || 44)}"></label>
          <label class="check"><input type="checkbox" name="showName" data-brand ${b.showName === false ? '' : 'checked'}>
            Показывать название рядом с логотипом</label>
        </section>

        <section class="brand-panel" data-brand-panel="colors">
          <div class="theme-switch" role="tablist" aria-label="Тема">
            <button type="button" class="theme-pill is-on" data-theme-col="dark">Тёмная тема</button>
            <button type="button" class="theme-pill" data-theme-col="light">Светлая тема</button>
          </div>
          <p class="hint small" id="paletteSummary">${summary}</p>
          <div class="row" style="margin:6px 0 12px">
            <button class="btn small ghost" type="button" data-custom-open="dark">Перекрасить тёмную</button>
            <button class="btn small ghost" type="button" data-custom-open="light">Перекрасить светлую</button>
          </div>

          <div data-palette-grid="dark">
            <div class="brand-grid brand-grid--compact">${cardsFor('paletteDark', darkKey, false)}</div>
            ${customPanel('customDark', 'contrastHint', 'paletteDark', darkKey)}
          </div>
          <div data-palette-grid="light" hidden>
            <div class="brand-grid brand-grid--compact">${cardsFor('paletteLight', lightKey, true)}</div>
            ${customPanel('customLight', 'lightHint', 'paletteLight', lightKey)}
          </div>

          <div class="preset-row">
            <input type="text" name="presetTitle" maxlength="40" placeholder="Название набора, например «Ночь и красный»">
            <button class="btn" type="button" data-preset-save>Сохранить как пресет</button>
          </div>
          <p class="hint small">Пресет сохраняет обе темы как отдельный набор.
            Сайт при этом не меняется, пока не нажмёте «Опубликовать оформление».</p>
        </section>

        <section class="brand-panel" data-brand-panel="fonts" hidden>
          <h2>Шрифты</h2>
          <label class="field"><span>Найти шрифт в каталоге</span>
            <input type="search" data-font-search placeholder="Например, Unbounded или Golos"></label>
          <div class="brand-grid brand-grid--fonts">${fontCards}${customFonts}</div>
          ${customFontsPanel}
        </section>
      </div>

      <aside class="brand-preview">
        <div class="preview-bar">
          <button class="btn small" data-preview-mode="draft">Черновик</button>
          <button class="btn small ghost" data-preview-mode="live">Сейчас на сайте</button>
        </div>
        <div class="preview-bar preview-bar--jumps">
          <button class="btn small ghost" data-preview-jump=".header">Шапка</button>
          <button class="btn small ghost" data-preview-jump=".hero">Первый экран</button>
          <button class="btn small ghost" data-preview-jump="#lead">Форма</button>
        </div>
        <div class="preview-bar">
          <button class="btn small" data-preview-theme="dark">Тёмная</button>
          <button class="btn small ghost" data-preview-theme="light">Светлая</button>
          <button class="btn small ghost" data-preview-size="desktop">Компьютер</button>
          <button class="btn small ghost" data-preview-size="mobile">Телефон</button>
        </div>
        <div class="preview-stage">
          <iframe id="previewFrame" class="preview-frame" src="../?preview=1" title="Предпросмотр сайта"></iframe>
        </div>
        <p class="hint small" id="previewStatus">Предпросмотр черновика. На сайте — после «Опубликовать оформление».</p>
      </aside>
    </div>
    <div id="out-brand"></div>
  </div>`;
}


function collectBrand() {
  const card = document.querySelector('#view .card');
  if (!card) return {};
  const checked = (name) => {
    const el = card.querySelector(`input[name="${name}"]:checked`);
    return el ? el.value : '';
  };
  const height = parseInt((card.querySelector('[name="logoHeight"]') || {}).value, 10);
  const brand = app.data.site.brand || {};
  const custom = {};
  CUSTOM_KEYS.forEach((key) => {
    const el = card.querySelector(`[name="custom_${key}"]`);
    custom[key] = el ? el.value : (brand.custom || {})[key];
  });
  const customLight = {};
  CUSTOM_KEYS.forEach((key) => {
    const el = card.querySelector(`[name="light_${key}"]`);
    customLight[key] = el ? el.value : (brand.customLight || {})[key];
  });
  const paletteDark = checked('paletteDark') || brand.paletteDark || brand.palette || 'bone';
  return {
    paletteDark,
    paletteLight: checked('paletteLight') || brand.paletteLight || paletteDark,
    custom,
    customLight,
    fonts: checked('fonts') || brand.fonts || '',
    displayFont: (card.querySelector('[name="displayFont"]') || {}).value || '',
    textFont: (card.querySelector('[name="textFont"]') || {}).value || '',
    logoHeight: Number.isFinite(height) ? height : 44,
    showName: !!(card.querySelector('[name="showName"]') || {}).checked,
    logoLight: brand.logoLight || '',
    logoDark: brand.logoDark || '',
    // brand сохраняется целиком: без этого сохранение оформления стёрло бы
    // свои палитры, сохранённые в админке
    presets: brand.presets || [],
  };
}

function confirmDialog(title, lines, okText) {
  return new Promise((resolve) => {
    const back = document.createElement('div');
    back.className = 'modal-back';
    back.innerHTML = `<div class="modal-card" role="dialog" aria-modal="true" aria-label="${esc(title)}">
      <h3>${esc(title)}</h3>
      <ul>${lines.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>
      <div class="row">
        <button class="btn ghost" type="button" data-cancel>Отмена</button>
        <button class="btn accent" type="button" data-ok>${esc(okText || 'Опубликовать')}</button>
      </div>
    </div>`;
    document.body.appendChild(back);
    const close = (val) => { back.remove(); resolve(val); };
    back.addEventListener('click', (event) => {
      if (event.target === back || event.target.closest('[data-cancel]')) close(false);
      if (event.target.closest('[data-ok]')) close(true);
    });
    document.addEventListener('keydown', function onKey(event) {
      if (event.key !== 'Escape') return;
      document.removeEventListener('keydown', onKey);
      close(false);
    });
  });
}

function setPreviewMode(mode) {
  app.preview = app.preview || {};
  app.preview.mode = mode;
  document.querySelectorAll('[data-preview-mode]').forEach((btn) => {
    btn.className = 'btn small' + (btn.dataset.previewMode === mode ? '' : ' ghost');
  });
  const status = document.getElementById('previewStatus');
  if (mode === 'live') {
    const frame = document.getElementById('previewFrame');
    if (frame && frame.contentDocument) {
      const style = frame.contentDocument.getElementById('dshPreview');
      if (style) style.textContent = '';
      frame.contentDocument.documentElement.setAttribute('data-theme', 'dark');
    }
    if (status) status.textContent = 'Сейчас на сайте: опубликованная версия.';
  } else {
    refreshPreview();
    if (status) status.textContent = previewStatusText();
  }
}

function jumpPreview(selector) {
  const frame = document.getElementById('previewFrame');
  if (!frame || !frame.contentDocument) return;
  const doc = frame.contentDocument;
  const el = doc.querySelector(selector);
  if (el) el.scrollIntoView({ block: 'start' });
}

function filterFontCatalog(query) {
  const catalog = (app.options && app.options.catalog) || [];
  const needle = String(query || '').trim().toLowerCase();
  const list = needle
    ? catalog.filter((item) => item.family.toLowerCase().includes(needle))
    : catalog;
  document.querySelectorAll('#view select[name="displayFont"], #view select[name="textFont"]').forEach((select) => {
    const current = select.value;
    select.innerHTML = list.map((item) => `<option value="${esc(item.family)}"${item.family === current ? ' selected' : ''}>`
      + `${esc(item.family)}${item.role === 'display' ? ' · заголовочный' : ''}</option>`).join('');
  });
  updateContrastHint();
}

function checkLogoBackground() {
  const warn = document.getElementById('logoWarning');
  if (!warn) return;
  const img = document.querySelector('.logo-preview img');
  if (!img) { warn.hidden = true; return; }
  const probe = () => {
    try {
      const canvas = document.createElement('canvas');
      canvas.width = 24; canvas.height = 24;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(img, 0, 0, 24, 24);
      const px = (x, y) => ctx.getImageData(x, y, 1, 1).data;
      const corners = [[1, 1], [22, 1], [1, 22], [22, 22]].map(([x, y]) => px(x, y));
      const white = corners.filter((c) => c[3] > 240 && c[0] > 235 && c[1] > 235 && c[2] > 235).length;
      const transparent = corners.filter((c) => c[3] < 30).length;
      if (white >= 3 && transparent === 0) {
        warn.hidden = false;
        warn.textContent = 'Похоже, у логотипа непрозрачный белый фон. На тёмной теме он будет '
          + 'белым прямоугольником — лучше загрузить PNG с прозрачностью.';
      } else {
        warn.hidden = true;
      }
    } catch (e) { warn.hidden = true; }
  };
  if (img.complete) probe();
  else img.addEventListener('load', probe, { once: true });
}

function brandExpectedBg(brand) {
  const key = brand.paletteDark || brand.palette || 'bone';
  if (key === 'custom') return ((brand.custom || {}).bg || '').toLowerCase();
  if (key.startsWith('preset:')) {
    const preset = ((app.data.site.brand.presets) || [])
      .find((p) => 'preset:' + p.id === key);
    return preset && preset.custom ? String(preset.custom.bg || '').toLowerCase() : '';
  }
  const found = ((app.options && app.options.palettes) || []).find((p) => p.key === key);
  return found && found.dark ? String(found.dark.bg || '').toLowerCase() : '';
}

async function waitForSiteUpdate(expectedBg) {
  const status = document.getElementById('brandStatus');
  if (!expectedBg) return;
  if (status) {
    status.className = 'brand-status is-dirty';
    status.textContent = 'Опубликовано · сайт обновляется, обычно 30–60 секунд';
  }
  for (let i = 0; i < 20; i += 1) {
    await new Promise((r) => setTimeout(r, 4000));
    try {
      const res = await fetch('../index.html?_=' + Date.now(), { cache: 'no-store' });
      const html = (await res.text()).toLowerCase();
      if (html.includes(expectedBg)) {
        if (status) {
          status.className = 'brand-status is-clean';
          status.textContent = 'Опубликовано · сайт уже обновился';
        }
        toast('Сайт обновился — можно проверять');
        return true;
      }
    } catch (e) { /* сеть мигнула — пробуем ещё */ }
  }
  if (status) {
    status.textContent = 'Опубликовано · если сайт ещё старый, обновите страницу через минуту';
  }
  return false;
}

function brandPaletteTitle(key) {
  if (!key) return '';
  if (key === 'custom') return 'Своя палитра';
  if (key.startsWith('preset:')) {
    const found = ((app.data && app.data.site.brand.presets) || [])
      .find((p) => 'preset:' + p.id === key);
    return found ? found.title : 'Пресет';
  }
  const found = ((app.options && app.options.palettes) || []).find((p) => p.key === key);
  return found ? found.title : key;
}

function brandChanges() {
  const card = document.querySelector('#view .card');
  if (!card || !app.data) return [];
  const cur = collectBrand();
  const orig = app.data.site.brand || {};
  const list = [];
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const DEF = { bg: '#171718', surface: '#212124', text: '#F3F1EF', accent: '#FF5C4B' };
  const DEFL = { bg: '#F4F2EF', surface: '#FFFFFF', text: '#1A1A1B', accent: '#B8241C' };
  const sameColors = (a, b) => CUSTOM_KEYS.every(
    (k) => String(a[k] || '').toLowerCase() === String(b[k] || '').toLowerCase());
  if (cur.paletteDark !== (orig.paletteDark || orig.palette || 'bone')) list.push('тёмная палитра');
  if (cur.paletteLight !== (orig.paletteLight || orig.paletteDark || orig.palette || 'bone')) list.push('светлая палитра');
  if (!sameColors(cur.custom, customWithExtras(orig.custom || DEF, false))
      || !sameColors(cur.customLight, customWithExtras(orig.customLight || DEFL, true))) {
    list.push('свои цвета');
  }
  if (cur.fonts !== orig.fonts) list.push('шрифты');
  if (cur.fonts === 'custom'
    && (cur.displayFont !== (orig.displayFont || '') || cur.textFont !== (orig.textFont || ''))) {
    list.push('свои шрифты');
  }
  if (cur.logoHeight !== (orig.logoHeight || 44)) list.push('высота логотипа');
  if (!!cur.showName !== (orig.showName !== false)) list.push('название в шапке');
  return list;
}

function updateBrandStatus() {
  const status = document.getElementById('brandStatus');
  const save = document.getElementById('brandSave');
  const summary = document.getElementById('paletteSummary');
  if (!status || !app.data) return;
  const changes = brandChanges();
  status.textContent = changes.length
    ? 'Не опубликовано: ' + changes.join(', ')
    : 'Всё сохранено, сайт не менялся';
  status.className = 'brand-status ' + (changes.length ? 'is-dirty' : 'is-clean');
  if (save) save.disabled = !changes.length;
  if (summary) {
    const cur = collectBrand();
    summary.textContent = 'Тёмная: ' + brandPaletteTitle(cur.paletteDark)
      + ' · Светлая: ' + brandPaletteTitle(cur.paletteLight);
  }
}

function fitPreview() {
  const frame = document.getElementById('previewFrame');
  const stage = frame && frame.closest('.preview-stage');
  if (!frame || !stage) return;
  const mobile = frame.classList.contains('preview-frame--mobile');
  const baseW = mobile ? 390 : 1280;
  const baseH = mobile ? 844 : 900;
  const scale = Math.min(1, (stage.clientWidth || baseW) / baseW);
  frame.style.width = baseW + 'px';
  frame.style.height = baseH + 'px';
  frame.style.transform = 'scale(' + scale + ')';
  stage.style.height = Math.round(baseH * scale) + 'px';
}

let previewTimer = null;
let previewSeq = 0;

function schedulePreview() {
  clearTimeout(previewTimer);
  const status = document.getElementById('previewStatus');
  if (status) status.textContent = 'Обновляю предпросмотр…';
  previewTimer = setTimeout(refreshPreview, 150);
}

async function refreshPreview() {
  const frame = document.getElementById('previewFrame');
  if (!frame || !app.data) return;
  const seq = ++previewSeq;
  let payload;
  try {
    payload = await apiCall('/api/theme', { method: 'POST', body: { brand: collectBrand() } });
  } catch (e) {
    const status = document.getElementById('previewStatus');
    if (status) status.textContent = 'Предпросмотр: ' + e.message;
    return;
  }
  if (seq !== previewSeq) return;
  app.preview = app.preview || {};
  const showName = collectBrand().showName;
  const hasLogo = !!(app.data.site.brand && (app.data.site.brand.logoLight
    || app.data.site.brand.logoDark));
  app.preview.css = payload.css
    + (showName ? '' : '\n  .logo-text { display: none !important; }')
    + (hasLogo ? '' : '\n  .logo-img { display: none !important; }');
  injectPreview(app.preview.css);
  if (app.preview.mode === 'live') {
    app.preview.mode = 'draft';
    document.querySelectorAll('[data-preview-mode]').forEach((btn) => {
      btn.className = 'btn small' + (btn.dataset.previewMode === 'draft' ? '' : ' ghost');
    });
  }
  const status = document.getElementById('previewStatus');
  if (status) status.textContent = previewStatusText();
}

function injectPreview(css) {
  const frame = document.getElementById('previewFrame');
  if (!frame) return;
  let doc = null;
  try { doc = frame.contentDocument } catch (e) { doc = null; }
  if (!doc || !doc.head) return;
  if (!doc.getElementById('dshPreviewFonts')) {
    const fonts = doc.createElement('link');
    fonts.rel = 'stylesheet';
    fonts.href = 'admin/fonts-admin.css';
    fonts.id = 'dshPreviewFonts';
    doc.head.appendChild(fonts);
  }
  let style = doc.getElementById('dshPreview');
  if (!style) {
    style = doc.createElement('style');
    style.id = 'dshPreview';
    doc.head.appendChild(style);
  }
  style.textContent = css || '';
  doc.documentElement.setAttribute('data-theme',
    (app.preview && app.preview.theme === 'light') ? 'light' : 'dark');
}

function previewStatusText() {
  const theme = app.preview && app.preview.theme === 'light' ? 'светлая' : 'тёмная';
  const size = app.preview && app.preview.size === 'mobile' ? 'телефон' : 'десктоп';
  return 'Предпросмотр: ' + theme + ' тема, ' + size
    + '. Это черновик, сайт не изменён.';
}

// Только переключить тему в iframe: CSS с обеими темами уже вставлен,
// перезапрашивать сервер не нужно
function switchPreviewTheme(theme) {
  app.preview = app.preview || {};
  app.preview.theme = theme;
  const frame = document.getElementById('previewFrame');
  if (frame && frame.contentDocument) {
    frame.contentDocument.documentElement.setAttribute('data-theme', theme);
  }
  document.querySelectorAll('[data-preview-theme]').forEach((btn) => {
    btn.className = 'btn small' + (btn.dataset.previewTheme === theme ? '' : ' ghost');
  });
  const status = document.getElementById('previewStatus');
  if (status) status.textContent = previewStatusText();
}

function setPreviewTheme(theme) {
  switchPreviewTheme(theme);
  refreshPreview();
}

function setPreviewSize(size) {
  app.preview = app.preview || {};
  app.preview.size = size;
  const frame = document.getElementById('previewFrame');
  if (frame) frame.classList.toggle('preview-frame--mobile', size === 'mobile');
  fitPreview();
  document.querySelectorAll('[data-preview-size]').forEach((btn) => {
    btn.className = 'btn small' + (btn.dataset.previewSize === size ? '' : ' ghost');
  });
}

function bindPreview() {
  const frame = document.getElementById('previewFrame');
  if (frame) {
    frame.addEventListener('load', () => {
      if (app.preview && app.preview.css) injectPreview(app.preview.css);
    });
  }
  const card = document.querySelector('#view .card');
  if (!card) return;
  card.addEventListener('change', (event) => {
    const target = event.target;
    if (!target.matches('[data-brand], [data-preview-theme], [data-preview-size]')) return;
    if (target.dataset.previewTheme) return setPreviewTheme(target.dataset.previewTheme);
    if (target.dataset.previewSize) return setPreviewSize(target.dataset.previewSize);
    if (target.name === 'paletteDark' || target.name === 'paletteLight') {
      const isDark = target.name === 'paletteDark';
      const panel = card.querySelector(isDark ? '#customDark' : '#customLight');
      const own = card.querySelector(`input[name="${target.name}"][value="custom"]`);
      if (panel && own) panel.hidden = !own.checked;
      card.querySelectorAll(`input[name="${target.name}"]`).forEach((el) => {
        el.closest('.brand-card').classList.toggle('is-on', el.checked);
      });
      // правишь светлую тему — предпросмотр показывает светлую, и наоборот
      switchPreviewTheme(isDark ? 'dark' : 'light');
    }
    if (target.name === 'fonts') {
      const isCustomFonts = card.querySelector('input[name="fonts"][value="custom"]').checked;
      card.querySelector('#customFonts').hidden = !isCustomFonts;
      card.querySelectorAll('input[name="fonts"]').forEach((el) => {
        el.closest('.brand-card').classList.toggle('is-on', el.checked);
      });
    }
    updateBrandStatus();
    updateContrastHint();
    schedulePreview();
  });
  card.addEventListener('input', (event) => {
    if (event.target.matches('[data-font-search]')) {
      filterFontCatalog(event.target.value);
      return;
    }
    if (!event.target.matches('[data-brand]')) return;
    const name = event.target.name || '';
    if (name.startsWith('light_')) switchPreviewTheme('light');
    else if (name.startsWith('custom_')) switchPreviewTheme('dark');
    if (name === 'logoHeight') {
      const out = document.getElementById('logoHeightOut');
      if (out) out.textContent = event.target.value;
    }
    updateBrandStatus();
    updateContrastHint();
    schedulePreview();
  });
  card.addEventListener('click', (event) => {
    const heightBtn = event.target.closest('[data-logo-height]');
    if (heightBtn) {
      const input = document.querySelector('#view [name="logoHeight"]');
      if (input) {
        input.value = heightBtn.dataset.logoHeight;
        input.dispatchEvent(new Event('input', { bubbles: true }));
      }
      return;
    }
    const presetSave = event.target.closest('[data-preset-save]');
    if (presetSave) {
      savePreset();
      return;
    }
    const presetDelete = event.target.closest('[data-preset-delete]');
    if (presetDelete) {
      deletePreset(presetDelete.dataset.presetDelete);
      return;
    }
    const openSite = event.target.closest('#brandOpenSite');
    if (openSite) {
      openSite.setAttribute('href', '../?v=' + Date.now());
      return;
    }
    const customOpen = event.target.closest('[data-custom-open]');
    if (customOpen) {
      const dark = customOpen.dataset.customOpen === 'dark';
      const radio = card.querySelector(`input[name="${dark ? 'paletteDark' : 'paletteLight'}"][value="custom"]`);
      if (radio) {
        radio.checked = true;
        radio.dispatchEvent(new Event('change', { bubbles: true }));
        const panel = card.querySelector(dark ? '#customDark' : '#customLight');
        if (panel) panel.scrollIntoView({ block: 'center', behavior: 'smooth' });
      }
      return;
    }
    const modeBtn = event.target.closest('[data-preview-mode]');
    if (modeBtn) return setPreviewMode(modeBtn.dataset.previewMode);
    const jumpBtn = event.target.closest('[data-preview-jump]');
    if (jumpBtn) return jumpPreview(jumpBtn.dataset.previewJump);
    const cancelBtn = event.target.closest('#brandCancel');
    if (cancelBtn) {
      apiCall('/api/state').then((state) => {
        app.data = state;
        render();
        toast('Изменения отменены');
      }).catch((e) => toast(e.message, true));
      return;
    }
    const historyBtn = event.target.closest('#brandHistory');
    if (historyBtn) {
      (async () => {
        try {
          const res = await apiCall('/api/brand/history');
          const items = res.items || [];
          if (!items.length) return toast('Истории пока нет — оформление ещё не меняли');
          const when = new Date(items[0].ts * 1000).toLocaleString('ru-RU');
          const ok = await confirmDialog('Вернуть предыдущее оформление?',
            ['Версия от ' + when + ' загрузится в черновик',
             'На сайте она появится только после «Опубликовать оформление»'],
            'Загрузить в черновик');
          if (!ok) return;
          const restored = await apiCall('/api/brand/restore',
            { method: 'POST', body: { id: items[0].id } });
          app.data = restored.state;
          render();
          toast('Предыдущая версия в черновике — проверьте и опубликуйте');
        } catch (e) {
          toast(e.message, true);
        }
      })();
      return;
    }
    const brandTab = event.target.closest('[data-brand-tab]');
    if (brandTab) {
      card.querySelectorAll('[data-brand-tab]').forEach((b) => {
        b.classList.toggle('is-on', b === brandTab);
      });
      card.querySelectorAll('[data-brand-panel]').forEach((p) => {
        p.hidden = p.dataset.brandPanel !== brandTab.dataset.brandTab;
      });
      fitPreview();
      return;
    }
    const themeCol = event.target.closest('[data-theme-col]');
    if (themeCol) {
      card.querySelectorAll('[data-theme-col]').forEach((b) => {
        b.classList.toggle('is-on', b === themeCol);
      });
      card.querySelectorAll('[data-palette-grid]').forEach((g) => {
        g.hidden = g.dataset.paletteGrid !== themeCol.dataset.themeCol;
      });
      switchPreviewTheme(themeCol.dataset.themeCol);
      fitPreview();
      return;
    }
    const themeBtn = event.target.closest('[data-preview-theme]');
    if (themeBtn) return setPreviewTheme(themeBtn.dataset.previewTheme);
    const sizeBtn = event.target.closest('[data-preview-size]');
    if (sizeBtn) return setPreviewSize(sizeBtn.dataset.previewSize);
    return undefined;
  });
  frame && frame.addEventListener('load', fitPreview);
  updateBrandStatus();
  updateContrastHint();
  checkLogoBackground();
  fitPreview();
  window.addEventListener('resize', fitPreview);
  window.onbeforeunload = () => (app.tab === 'brand' && brandChanges().length)
    ? 'Есть неопубликованные изменения оформления'
    : null;
  refreshPreview();
}

function updateContrastHint() {
  const card = document.querySelector('#view .card');
  if (!card) return;
  const get = (name) => (card.querySelector(`[name="${name}"]`) || {}).value;
  const badge = (label, ratio, need) => {
    const ok = ratio >= need;
    return `<span class="ratio-badge ${ok ? 'is-ok' : 'is-warn'}">`
      + `${esc(label)} ${ratio.toFixed(1)}:1 ${ok ? '✓' : '< ' + need}</span>`;
  };
  const fill = (hint, bg, text, accent) => {
    if (!hint || !bg || !text || !accent) return;
    const rText = contrastRatio(text, bg);
    const rAccent = contrastRatio(accent, bg);
    hint.innerHTML = badge('Текст на фоне', rText, 4.5) + badge('Кнопки на фоне', rAccent, 3);
  };
  fill(card.querySelector('#contrastHint'), get('custom_bg'), get('custom_text'), get('custom_accent'));
  fill(card.querySelector('#lightHint'), get('light_bg'), get('light_text'), get('light_accent'));

  const fontPreview = card.querySelector('#fontPreview');
  if (fontPreview) {
    const display = get('displayFont');
    const text = get('textFont');
    if (display && text) {
      fontPreview.innerHTML = `<span style="font-family:'${esc(display)}',sans-serif;font-size:26px">ДИНАМИТ</span>`
        + `<br><span style="font-family:'${esc(text)}',sans-serif">Фитнес-центр на Ямашева, 71А</span>`;
    }
  }
}

async function savePreset() {
  const card = document.querySelector('#view .card');
  const titleInput = card.querySelector('[name="presetTitle"]');
  const title = (titleInput && titleInput.value || '').trim();
  if (!title) {
    if (titleInput) titleInput.focus();
    return toast('Придумай название палитре', true);
  }
  const custom = {};
  CUSTOM_KEYS.forEach((key) => {
    const el = card.querySelector(`[name="custom_${key}"]`);
    custom[key] = el ? el.value : '';
  });
  setBusy(true);
  try {
    const res = await apiCall('/api/presets', {
      method: 'POST', body: { action: 'add', title, brand: collectBrand() },
    });
    app.data = res.state;
    toast(`Палитра «${title}» сохранена — выбирается одним кликом`);
    render();
  } catch (e) { toast(e.message, true); } finally { setBusy(false); }
}

async function deletePreset(id) {
  if (!window.confirm('Удалить эту палитру из списка?')) return;
  setBusy(true);
  try {
    const res = await apiCall('/api/presets', { method: 'POST', body: { action: 'delete', id } });
    app.data = res.state;
    toast('Палитра удалена');
    render();
  } catch (e) { toast(e.message, true); } finally { setBusy(false); }
}

async function saveBrand() {
  const changes = brandChanges();
  if (!changes.length) return toast('Изменений нет');
  const ok = await confirmDialog('Опубликовать оформление?',
    changes.map((c) => 'Изменено: ' + c), 'Опубликовать на сайте');
  if (!ok) return;
  const brand = collectBrand();
  setBusy(true);
  try {
    const res = await apiCall('/api/site', { method: 'POST', body: { brand } });
    app.data = res.state;
    render();
    const pub = await publishAfterSave('Оформление', '#out-brand', res);
    if (pub && pub.pushed !== false) {
      await waitForSiteUpdate(brandExpectedBg(brand));
    } else {
      const status = document.getElementById('brandStatus');
      if (status) {
        status.className = 'brand-status is-clean';
        status.textContent = 'Сохранено · публикация отключена на этом сервере';
      }
    }
  } catch (e) { toast(e.message, true); } finally { setBusy(false); }
}

async function uploadLogo(input) {
  const file = input && input.files && input.files[0];
  if (!file) return toast('Сначала выбери файл', true);
  if (file.size > 8 * 1024 * 1024) return toast('Файл больше 8 МБ', true);
  const form = new FormData();
  form.append('logo', file);
  setBusy(true);
  try {
    const res = await apiCall('/api/logo', { method: 'POST', form });
    app.data = res.state;
    toast('Логотип обновлён');
    render();
  } catch (e) { toast(e.message, true); } finally { setBusy(false); }
}

async function removeLogo() {
  const brand = collectBrand();
  brand.logoLight = '';
  brand.logoDark = '';
  setBusy(true);
  try {
    const res = await apiCall('/api/site', { method: 'POST', body: { brand } });
    app.data = res.state;
    toast('Логотип убран, в шапке снова текст');
    render();
  } catch (e) { toast(e.message, true); } finally { setBusy(false); }
}

/* ---------- расписание ---------- */

function renderSchedule(data) {
  const sch = data.site.schedule || {};
  const columns = sch.columns || [];
  const days = sch.days || [];
  const columnsHtml = columns.map((col, i) => `<div class="item">
    <div class="item-head"><h3>Колонка ${i + 1}</h3></div>
    <div class="grid2">
      ${field('Заголовок в таблице', 'c' + i + 'title', col.title, 'text', '', true)}
      ${field('Ключ для карточек на телефоне', 'c' + i + 'key', col.key, 'text', 'коротко: утро, вечер, дети', true)}
    </div>
  </div>`).join('');

  const daysHtml = days.map((row, i) => `<div class="item" data-day>
    <div class="item-head"><h3>Строка ${i + 1}</h3>
      <button class="btn small danger del" data-remove="day" data-index="${i}">Удалить</button></div>
    ${field('Строка', 'day', row.day, 'text', 'день (ПН) или время (9:00)', true)}
    ${columns.map((col, c) => field(col.title || col.key || ('колонка ' + (c + 1)),
      'cell' + c, (row.cells || [])[c], 'text', '«—» если занятия нет', true)).join('')}
  </div>`).join('');

  return `<div class="card">
    <h1>Расписание</h1>
    <p class="hint">Таблица на сайте и карточки на телефоне собираются из этих данных.
      Строки — дни или время; колонки — дни. Ключ колонки — подпись в карточке на телефоне.</p>
    ${field('Подпись таблицы', 'caption', sch.caption, 'text')}
    <details class="output"${''}><summary>Колонки (${columns.length})</summary>
      <div style="margin-top:10px">${columnsHtml}</div></details>
    ${daysHtml}
    ${area('Примечание под таблицей', 'note', sch.note)}
    <div class="row"><button class="btn ghost" data-add="day">+ Добавить день</button>
      <button class="btn accent" data-save="schedule">Сохранить и опубликовать</button></div>
    <div id="out-schedule"></div>
  </div>`;
}

/* ---------- цены ---------- */

function renderPrices(data) {
  const prices = data.site.prices || [];
  const items = prices.map((p, i) => `<div class="item" data-price>
    <div class="item-head"><h3>Тариф ${i + 1}</h3>
      <button class="btn small danger del" data-remove="price" data-index="${i}">Удалить</button></div>
    <div class="grid2">
      ${field('Название', 'label', p.label, 'text', '', true)}
      ${field('Цена', 'amount', p.amount, 'text', '', true)}
    </div>
    ${field('Подпись под ценой', 'per', p.per, 'text', '', true)}
    ${area('Что входит — по строке на пункт', 'features', (p.features || []).join('\n'), true)}
    <div class="grid2">
      ${field('Плашка (можно пусто)', 'chip', p.chip, 'text', '', true)}
      ${field('Текст кнопки', 'button', p.button, 'text', '', true)}
    </div>
    <div class="grid2">
      <label class="field"><span>Кнопка</span>
        <select name="buttonStyle" data-item>
          <option value="outline"${p.buttonStyle === 'primary' ? '' : ' selected'}>обычная</option>
          <option value="primary"${p.buttonStyle === 'primary' ? ' selected' : ''}>яркая</option>
        </select></label>
      <label class="check"><input type="checkbox" name="featured" data-item${p.featured ? ' checked' : ''}>
        Выделить как популярный</label>
    </div>
  </div>`).join('');
  return `<div class="card">
    <h1>Цены</h1>
    <p class="hint">Первый экран и блок «Абонементы» берут тарифы отсюда.
      Плашка «Популярный» показывается на карточке.</p>
    ${items}
    <h2>Другие сроки</h2>
    <p class="hint">По строке: Название | Цена. Сюда — длинные абонементы и варианты с заморозкой.</p>
    ${area('Строки', 'pricesExtra',
      ((data.site.pricesExtra || {}).items || []).map((x) => `${x.label} | ${x.amount}`).join('\n'))}
    ${field('Примечание под списком', 'pricesExtraNote', (data.site.pricesExtra || {}).note)}
    <h2>Детские абонементы</h2>
    ${area('Строки', 'pricesKids',
      ((data.site.pricesKids || {}).items || []).map((x) => `${x.label} | ${x.amount}`).join('\n'))}
    ${field('Примечание', 'pricesKidsNote', (data.site.pricesKids || {}).note)}
    <div class="row"><button class="btn ghost" data-add="price">+ Добавить тариф</button>
      <button class="btn accent" data-save="prices">Сохранить и опубликовать</button></div>
    <div id="out-prices"></div>
  </div>`;
}

/* ---------- вопросы ---------- */

function renderFaq(data) {
  const faq = data.site.faq || [];
  const items = faq.map((item, i) => `<div class="item" data-faq>
    <div class="item-head"><h3>Вопрос ${i + 1}</h3>
      <button class="btn small danger del" data-remove="faq" data-index="${i}">Удалить</button></div>
    ${field('Вопрос', 'q', item.q, 'text', '', true)}
    ${area('Ответ', 'a', item.a, true)}
  </div>`).join('');
  return `<div class="card">
    <h1>Частые вопросы</h1>
    <p class="hint">Эти вопросы видит посетитель и поисковик — разметка обновляется сама.</p>
    ${items}
    <div class="row"><button class="btn ghost" data-add="faq">+ Добавить вопрос</button>
      <button class="btn accent" data-save="faq">Сохранить и опубликовать</button></div>
    <div id="out-faq"></div>
  </div>`;
}

/* ---------- тренеры ---------- */

function renderTrainers(data) {
  const trainers = data.trainers || [];
  const photos = data.photos || {};
  const hasDesc = (t) => !!String(t.bio || '').trim()
    || (t.specializations || []).length > 0
    || String(t.education || '').trim().length > 0;
  const hasPhoto = (t) => !!(photos[t.slug] && photos[t.slug].webp);
  const statusOf = (t) => {
    if (t.published === false) return { cls: 'off', text: 'скрыт вручную' };
    if (!hasPhoto(t)) return { cls: 'warn', text: 'нет фото — не показывается' };
    if (!hasDesc(t)) return { cls: 'warn', text: 'нет описания — не показывается' };
    return { cls: 'on', text: 'на сайте' };
  };
  const published = trainers.filter((t) => t.published !== false
    && hasPhoto(t) && hasDesc(t)).length;
  const items = trainers.map((t, i) => {
    const st = statusOf(t);
    return `<div class="item" data-trainer>
    <div class="item-head"><h3>${esc(t.name || 'Новый тренер')}</h3>
      <span class="badge badge--${st.cls}">${esc(st.text)}</span>
      <button class="btn small ghost" data-trainer-toggle="${i}">${t.published === false ? 'Показать' : 'Скрыть'}</button>
      <button class="btn small danger del" data-remove="trainer" data-index="${i}">Удалить</button></div>
    <div class="grid2">
      ${field('Имя', 'name', t.name, 'text', '', true)}
      ${field('Роль', 'role', t.role, 'text', '', true)}
    </div>
    <div class="grid2">
      ${field('Порядок', 'order', t.order, 'number', '', true)}
      ${field('Адрес страницы', 'slug', t.slug, 'text', 'латиница, например t-11', true)}
    </div>
    <p class="hint small">Ниже — то, что видно на странице тренера. Пустые поля
      просто не показываются: можно заполнять постепенно.</p>
    <div class="grid2">
      ${field('Телефон', 'phone', t.phone, 'text', 'например 79872132255 — покажется на странице')}
      ${field('Опыт работы', 'experience', t.experience, 'text', 'например «7 лет»')}
    </div>
    <div class="grid2">
      ${field('Подпись над именем', 'tier', t.tier, 'text', 'например «Эксперт тренажёрного зала»')}
    </div>
    ${field('Образование', 'education', t.education, 'text', 'например «Высшее, КФУ»')}
    ${field('Направления', 'profile', (t.profile || []).join(', '), 'text',
      'через запятую, например: Тренажёрный зал, Бокс — по ним работает фильтр на главной')}
    ${field('Специализации', 'specializations', (t.specializations || []).join('\n'),
      'area', 'по одной на строку: набор массы, жиросжигание, реабилитация')}
    ${field('Биография', 'bio', t.bio, 'area',
      '2–4 абзаца через пустую строку: опыт, подход, с чем работаете')}
    <p class="hint small">Отзывы: по одному на строку, формат
      <code>Имя | дата | оценка | текст</code>. Оценку можно не указывать — будет 5.</p>
    ${field('Отзывы', 'reviews', (t.reviews || []).map((r) =>
      [r.name, r.date, r.rating, r.text].filter((x) => x !== undefined && x !== '').join(' | ')).join('\n'),
      'area', 'Имя | 12.11.2026 | 5 | Тренировки дают результат')}
    <label class="check"><input type="checkbox" name="published" data-item${t.published === false ? '' : ' checked'}>
      Показывать на сайте</label>
  </div>`;
  }).join('');
  return `<div class="card">
    <h1>Тренеры</h1>
    <p class="hint">На сайте ${published} из ${trainers.length}. Тренер попадает на сайт,
      когда стоит галочка «Показывать на сайте», есть фото (вкладка «Фото») и хотя бы
      один блок описания: биография, специализации или образование. Сними галочку,
      чтобы скрыть совсем — карточка и страница исчезнут.</p>
    ${items}
    <div class="row"><button class="btn ghost" data-add="trainer">+ Добавить тренера</button>
      <button class="btn accent" data-save="trainers">Сохранить и опубликовать</button></div>
    <div id="out-trainers"></div>
  </div>`;
}

/* ---------- фото ---------- */

function renderPhotos(data) {
  const trainers = data.trainers || [];
  const photos = data.photos || {};
  const cards = trainers.map((t) => {
    const state = photos[t.slug] || {};
    const webp = state.webp;
    const version = webp ? webp.version : 0;
    const img = webp
      ? `<img src="${esc(app.api)}/api/photo/${esc(t.slug)}?v=${version}`
          + `&token=${encodeURIComponent(app.token)}" alt="${esc(t.name)}">`
      : '<div class="noimg">фото нет</div>';
    const sizes = webp
      ? `WebP ${Math.round(webp.size / 1024)} КБ${state.jpg ? ', JPG ' + Math.round(state.jpg.size / 1024) + ' КБ' : ''}`
      : 'карточка на сайте будет без картинки';
    return `<div class="item" data-photo="${esc(t.slug)}">
      <div class="photos">${img}
        <div>
          <div class="item-head" style="margin-bottom:6px"><h3>${esc(t.name)}</h3></div>
          <p class="hint small">${esc(t.slug)} · ${esc(sizes)}</p>
          <label class="field"><span>Новое фото (JPG или PNG, до 12 МБ)</span>
            <input type="file" accept="image/jpeg,image/png,image/webp" data-photo-input></label>
          <div class="row" style="margin-top:8px"><button class="btn" data-upload="${esc(t.slug)}">Загрузить</button></div>
        </div>
      </div>
    </div>`;
  }).join('');
  return `<div class="card">
    <h1>Фото тренеров</h1>
    <p class="hint">Фото режется до 480×640 (лицо лучше в верхней трети кадра) и сохраняется
      в двух форматах: WebP для сайта и JPG как запасной.</p>
    ${cards}
    <div class="row"><button class="btn ghost" data-reload>Обновить</button></div>
  </div>`;
}

/* ---------- мелкие помощники разметки ---------- */

function field(label, name, value, type, note, item) {
  return `<label class="field"><span>${esc(label)}</span>
    <input type="${type || 'text'}" name="${name}" data-field${item ? ' data-item' : ''}
      value="${esc(value === undefined || value === null ? '' : value)}">
    ${note ? `<span class="note">${esc(note)}</span>` : ''}</label>`;
}

function area(label, name, value, item) {
  return `<label class="field"><span>${esc(label)}</span>
    <textarea name="${name}"${item ? ' data-item' : ''}>${esc(value || '')}</textarea></label>`;
}

function readItem(item) {
  item.querySelectorAll('[data-item]').forEach((el) => {});
  const out = {};
  item.querySelectorAll('input[name], textarea[name], select[name]').forEach((el) => {
    out[el.name] = el.type === 'checkbox' ? el.checked : el.value.trim();
  });
  return out;
}

/* ---------- сбор данных из DOM ---------- */

function collectContacts() {
  const card = document.querySelector('#view .card');
  const out = {};
  ['phone', 'phoneDisplay', 'city', 'since', 'address', 'addressShort', 'addressNote',
    'hoursOpen', 'hoursClose'].forEach((name) => {
    const el = card.querySelector(`[name="${name}"]`);
    out[name] = el ? el.value.trim() : '';
  });
  return out;
}

function collectBlocks() {
  const result = {};
  BLOCK_SECTIONS.forEach(({ key, simple }) => {
    const nodes = Array.from(document.querySelectorAll(`[data-block="${key}"]`));
    result[key] = nodes.map((node) => {
      if (simple) return node.querySelector('[data-block-value]').value.trim();
      return {
        num: node.querySelector('[data-block-num]').value.trim(),
        title: node.querySelector('[data-block-title]').value.trim(),
        desc: node.querySelector('[data-block-desc]').value.trim(),
      };
    });
  });
  return result;
}

function collectTexts() {
  const out = {};
  document.querySelectorAll('[data-text]').forEach((el) => {
    out[el.dataset.text] = el.value;
  });
  return out;
}

function collectSchedule() {
  const card = document.querySelector('#view .card');
  const columns = [];
  let i = 0;
  while (card.querySelector(`[name="c${i}title"]`)) {
    columns.push({
      key: card.querySelector(`[name="c${i}key"]`).value.trim(),
      title: card.querySelector(`[name="c${i}title"]`).value.trim(),
    });
    i += 1;
  }
  const days = Array.from(document.querySelectorAll('[data-day]')).map((item) => {
    const day = item.querySelector('[name="day"]').value.trim();
    const cells = columns.map((col, c) => {
      const el = item.querySelector(`[name="cell${c}"]`);
      return el ? el.value.trim() : '';
    });
    return { day, cells };
  });
  return {
    caption: card.querySelector('[name="caption"]').value.trim(),
    columns,
    days,
    note: (() => {
      const el = card.querySelector('[name="note"]');
      return el ? el.value.trim() : '';
    })(),
  };
}

function collectPrices() {
  return Array.from(document.querySelectorAll('[data-price]')).map((item) => {
    const v = readItem(item);
    return {
      label: v.label || '',
      amount: v.amount || '',
      per: v.per || '',
      features: (v.features || '').split('\n').map((s) => s.trim()).filter(Boolean),
      featured: !!v.featured,
      chip: v.chip || '',
      button: v.button || 'Выбрать',
      buttonStyle: v.buttonStyle === 'primary' ? 'primary' : 'outline',
    };
  });
}

function collectPriceList(name, title, noteName) {
  const areaEl = document.querySelector(`[name="${name}"]`);
  const noteEl = document.querySelector(`[name="${noteName}"]`);
  const items = String(areaEl ? areaEl.value : '').split('\n')
    .map((line) => line.trim()).filter(Boolean)
    .map((line) => {
      const parts = line.split('|').map((s) => s.trim());
      return { label: parts[0] || '', amount: parts.slice(1).join(' | ') || '' };
    })
    .filter((item) => item.label && item.amount);
  return { title, note: noteEl ? noteEl.value.trim() : '', items };
}

function collectFaq() {
  return Array.from(document.querySelectorAll('[data-faq]')).map((item) => {
    const v = readItem(item);
    return { q: v.q || '', a: v.a || '' };
  });
}

function collectTrainers() {
  return Array.from(document.querySelectorAll('[data-trainer]')).map((item) => {
    const v = readItem(item);
    const order = parseInt(v.order, 10);
    const asList = (raw) => String(raw || '')
      .split(/[,\n]/).map((s) => s.trim()).filter(Boolean);
    const reviews = String(v.reviews || '').split('\n')
      .map((line) => line.trim()).filter(Boolean)
      .map((line) => {
        const parts = line.split('|').map((s) => s.trim());
        const rating = Number.parseInt(parts[2], 10);
        return {
          name: parts[0] || 'Клиент',
          date: parts[1] || '',
          rating: Number.isFinite(rating) ? rating : 5,
          text: parts.slice(3).join(' | ') || (parts[2] && !Number.isFinite(rating) ? parts[2] : ''),
        };
      })
      .filter((r) => r.text && r.text.length > 2);
    return {
      slug: v.slug || '',
      name: v.name || '',
      role: v.role || 'Тренер',
      phone: String(v.phone || '').replace(/\D/g, ''),
      tier: String(v.tier || '').trim(),
      experience: String(v.experience || '').trim(),
      education: String(v.education || '').trim(),
      profile: asList(v.profile),
      specializations: String(v.specializations || '').split('\n')
        .map((s) => s.trim()).filter(Boolean),
      bio: String(v.bio || '').trim(),
      reviews,
      order: Number.isFinite(order) ? order : 999,
      published: !!v.published,
    };
  });
}

/* ---------- действия ---------- */

function showOutput(slotId, ok, output) {
  const slot = document.querySelector(slotId);
  if (!slot) return;
  if (!output) { slot.innerHTML = ''; return; }
  slot.innerHTML = `<div class="${ok ? 'ok-box' : 'err'}">${ok ? 'Готово' : 'Не сохранилось'}</div>
    <details class="output"><summary>Что сделала сборка</summary><pre>${esc(output)}</pre></details>`;
}

// Сохранить и сразу опубликовать: одна кнопка вместо «Сохранить» + «Опубликовать».
async function publishAfterSave(label, outputSel, saveResult) {
  const pub = await apiCall('/api/publish', { method: 'POST', body: {} });
  app.data = pub.state || app.data;
  const pushed = pub.pushed !== false;
  toast(pushed
    ? `${label}: сохранено и опубликовано — сайт обновится через минуту`
    : `${label}: сохранено (публикация отключена на этом сервере)`);
  if (outputSel && saveResult) {
    showOutput(outputSel, saveResult.ok,
      (saveResult.output || '') + '\n\n' + (pub.output || ''));
  }
  return pub;
}

async function saveContacts() {
  const contacts = collectContacts();
  if (!/^\d{11}$/.test(contacts.phone)) return toast('Телефон: нужно 11 цифр', true);
  setBusy(true);
  try {
    const res = await apiCall('/api/site', { method: 'POST', body: { contacts } });
    app.data = res.state;
    render();
    await publishAfterSave('Контакты', '#out-contacts', res);
  } catch (e) {
    toast(e.message, true);
  } finally { setBusy(false); }
}

async function saveBlocks() {
  const blocks = collectBlocks();
  setBusy(true);
  try {
    const res = await apiCall('/api/site', { method: 'POST', body: { blocks } });
    app.data = res.state;
    render();
    await publishAfterSave('Блоки', '#out-blocks', res);
  } catch (e) { toast(e.message, true); } finally { setBusy(false); }
}

async function saveTexts() {
  const texts = collectTexts();
  setBusy(true);
  try {
    const res = await apiCall('/api/site', { method: 'POST', body: { texts } });
    app.data = res.state;
    render();
    await publishAfterSave('Тексты', '#out-texts', res);
  } catch (e) { toast(e.message, true); } finally { setBusy(false); }
}

async function saveSchedule() {
  const schedule = collectSchedule();
  setBusy(true);
  try {
    const res = await apiCall('/api/site', { method: 'POST', body: { schedule } });
    app.data = res.state;
    render();
    await publishAfterSave('Расписание', '#out-schedule', res);
  } catch (e) { toast(e.message, true); } finally { setBusy(false); }
}

async function savePrices() {
  const prices = collectPrices();
  if (!prices.length) return toast('Нужен хотя бы один тариф', true);
  const body = {
    prices,
    pricesExtra: collectPriceList('pricesExtra', 'Другие сроки', 'pricesExtraNote'),
    pricesKids: collectPriceList('pricesKids', 'Детские абонементы', 'pricesKidsNote'),
  };
  setBusy(true);
  try {
    const res = await apiCall('/api/site', { method: 'POST', body });
    app.data = res.state;
    render();
    await publishAfterSave('Цены', '#out-prices', res);
  } catch (e) { toast(e.message, true); } finally { setBusy(false); }
}

async function saveFaq() {
  const faq = collectFaq();
  if (!faq.length) return toast('Нужен хотя бы один вопрос', true);
  setBusy(true);
  try {
    const res = await apiCall('/api/site', { method: 'POST', body: { faq } });
    app.data = res.state;
    render();
    await publishAfterSave('Вопросы', '#out-faq', res);
  } catch (e) { toast(e.message, true); } finally { setBusy(false); }
}

async function saveTrainers() {
  const trainers = collectTrainers();
  if (!trainers.length) return toast('Нужен хотя бы один тренер', true);
  setBusy(true);
  try {
    const res = await apiCall('/api/trainers', { method: 'POST', body: { trainers } });
    app.data = res.state;
    render();
    await publishAfterSave('Тренеры', '#out-trainers', res);
  } catch (e) { toast(e.message, true); } finally { setBusy(false); }
}

async function uploadPhoto(slug, input) {
  const file = input && input.files && input.files[0];
  if (!file) return toast('Сначала выбери файл', true);
  if (file.size > 12 * 1024 * 1024) return toast('Файл больше 12 МБ', true);
  const form = new FormData();
  form.append('slug', slug);
  form.append('photo', file);
  setBusy(true);
  try {
    const res = await apiCall('/api/photo', { method: 'POST', form });
    app.data = res.state;
    toast(`Фото ${slug} обновлено`);
    render();
  } catch (e) { toast(e.message, true); } finally { setBusy(false); }
}

async function publish() {
  setBusy(true);
  try {
    const res = await apiCall('/api/publish', { method: 'POST', body: {} });
    toast('Изменения отправлены в GitHub, сайт обновится через минуту');
    app.data = res.state;
    render();
    showOutput('#view .card:last-child', true, res.output);
  } catch (e) {
    toast(e.message + (e.payload && e.payload.output ? '\n' + e.payload.output.slice(-400) : ''), true);
  } finally { setBusy(false); }
}

async function refresh() {
  const data = await apiCall('/api/state');
  app.data = data;
}

/* ---------- события ---------- */

// Браузер предлагает сохранить пароль: сначала Credential Management API
// (Chrome/Edge показывают своё окно), потом срабатывает очистка поля.
async function offerToSavePassword(login, password) {
  try {
    if (window.PasswordCredential && navigator.credentials && navigator.credentials.store) {
      const cred = new window.PasswordCredential({ id: login, password, name: login });
      await navigator.credentials.store(cred);
    }
  } catch (e) {
    // Safari/Firefox/старые браузеры — молча, там работает автосохранение
  }
}

function bind() {
  $('#loginForm').addEventListener('submit', async (event) => {
    event.preventDefault();
    const login = ($('#loginUser') || {}).value || 'admin';
    const passwordField = $('#loginPassword');
    const password = passwordField.value;
    const btn = event.target.querySelector('button');
    btn.disabled = true;
    try {
      const res = await apiCall('/api/login', { method: 'POST', body: { password }, auth: false });
      app.token = res.token;
      localStorage.setItem(LS_TOKEN, res.token);
      await offerToSavePassword(login, password);
      // очистка поля после успешного входа — сигнал «пароль сработал»
      // для менеджеров паролей, которые не умеют Credential Management API
      passwordField.value = '';
      await refresh();
      showWorkspace();
      toast('Вошёл');
    } catch (e) {
      const err = $('#loginError');
      err.textContent = e.status === 429
        ? 'Слишком много попыток. Подожди 15 минут или проверь адрес API.'
        : e.message;
      err.hidden = false;
    } finally { btn.disabled = false; }
  });

  $('#btnLogout').addEventListener('click', () => logout());

  $('#btnPublish').addEventListener('click', () => {
    if (confirm('Отправить изменения в GitHub? Сайт обновится примерно через минуту.')) publish();
  });

  $('#tabs').addEventListener('click', async (event) => {
    const btn = event.target.closest('[data-tab]');
    if (!btn) return;
    app.tab = btn.dataset.tab;
    renderTabs();
    if (app.tab === 'brand' && !app.options) {
      try {
        app.options = await apiCall('/api/options');
      } catch (e) {
        toast('Не получил список схем: ' + e.message, true);
      }
    }
    render();
  });

  $('#view').addEventListener('click', (event) => {
    const saveBtn = event.target.closest('[data-save]');
    if (saveBtn) {
      const kind = saveBtn.dataset.save;
      if (kind === 'contacts') saveContacts();
      if (kind === 'schedule') saveSchedule();
      if (kind === 'texts') saveTexts();
      if (kind === 'blocks') saveBlocks();
      if (kind === 'brand') saveBrand();
      if (kind === 'legal') saveLegal();
      if (kind === 'prices') savePrices();
      if (kind === 'faq') saveFaq();
      if (kind === 'trainers') saveTrainers();
      if (kind === 'preview') setPreviewTheme('dark');
      return;
    }
    const addBtn = event.target.closest('[data-add]');
    if (addBtn) {
      const kind = addBtn.dataset.add;
      if (kind === 'day') {
        const schedule = collectSchedule();
        schedule.days.push({ day: '', cells: schedule.columns.map(() => '') });
        app.data.site.schedule = schedule;
        render();
      }
      if (kind === 'price') {
        const prices = collectPrices();
        prices.push({ label: '', amount: '', per: '', features: [], featured: false,
          chip: '', button: 'Выбрать', buttonStyle: 'outline' });
        app.data.site.prices = prices;
        render();
      }
      if (kind === 'faq') {
        const faq = collectFaq();
        faq.push({ q: '', a: '' });
        app.data.site.faq = faq;
        render();
      }
      if (kind === 'trainer') {
        const trainers = collectTrainers();
        const maxOrder = trainers.reduce((max, t) => Math.max(max, t.order || 0), 0);
        const numbers = trainers.map((t) => {
          const m = /^t-(\d+)$/.exec(t.slug || '');
          return m ? parseInt(m[1], 10) : 0;
        });
        const next = Math.max(0, ...numbers) + 1;
        trainers.push({ slug: 't-' + String(next).padStart(2, '0'), name: 'Новый тренер',
          role: 'Тренер', order: maxOrder + 1, published: false });
        app.data.trainers = trainers;
        render();
      }
      return;
    }
    const delBtn = event.target.closest('[data-remove]');
    if (delBtn) {
      const index = parseInt(delBtn.dataset.index, 10);
      const kind = delBtn.dataset.remove;
      if (kind === 'day') {
        const schedule = collectSchedule();
        schedule.days.splice(index, 1);
        app.data.site.schedule = schedule;
        render();
      }
      if (kind === 'price') {
        const prices = collectPrices();
        prices.splice(index, 1);
        app.data.site.prices = prices;
        render();
      }
      if (kind === 'faq') {
        const faq = collectFaq();
        faq.splice(index, 1);
        app.data.site.faq = faq;
        render();
      }
      if (kind === 'trainer') {
        const trainers = collectTrainers();
        trainers.splice(index, 1);
        app.data.trainers = trainers;
        render();
      }
      return;
    }
    if (event.target.closest('[data-preview-reset]')) {
      app.preview = { theme: 'dark', size: 'desktop', css: '' };
      render();
      toast('Предпросмотр сброшен, на сайте ничего не менялось');
      return;
    }
    const trainerToggle = event.target.closest('[data-trainer-toggle]');
    if (trainerToggle) {
      const item = trainerToggle.closest('[data-trainer]');
      const box = item && item.querySelector('[name="published"]');
      if (box) {
        box.checked = !box.checked;
        saveTrainers();
      }
      return;
    }
    const logoUpload = event.target.closest('[data-logo-upload]');
    if (logoUpload) {
      const input = document.querySelector('[data-logo-input]');
      uploadLogo(input);
      return;
    }
    if (event.target.closest('[data-logo-remove]')) {
      removeLogo();
      return;
    }
    const blockAdd = event.target.closest('[data-block-add]');
    if (blockAdd) {
      const key = blockAdd.dataset.blockAdd;
      const blocks = collectBlocks();
      const section = BLOCK_SECTIONS.find((s) => s.key === key);
      blocks[key].push(section && section.simple
        ? ''
        : { num: '', title: '', desc: '' });
      app.data.site.blocks = blocks;
      render();
      return;
    }
    const blockRemove = event.target.closest('[data-block-remove]');
    if (blockRemove) {
      const key = blockRemove.dataset.blockRemove;
      const index = parseInt(blockRemove.dataset.index, 10);
      const blocks = collectBlocks();
      blocks[key].splice(index, 1);
      app.data.site.blocks = blocks;
      render();
      return;
    }
    const uploadBtn = event.target.closest('[data-upload]');
    if (uploadBtn) {
      const slug = uploadBtn.dataset.upload;
      const item = uploadBtn.closest('[data-photo]');
      uploadPhoto(slug, item.querySelector('[data-photo-input]'));
      return;
    }
    if (event.target.closest('[data-reload]')) {
      refresh().then(render).catch((e) => toast(e.message, true));
    }
  });

  $('#btnSettings').addEventListener('click', () => {
    $('#apiInput').value = app.api;
    $('#apiError').hidden = true;
    $('#settings').hidden = false;
  });
  $('#btnApiClose').addEventListener('click', () => { $('#settings').hidden = true; });
  $('#btnApiSave').addEventListener('click', async () => {
    const value = $('#apiInput').value.trim().replace(/\/+$/, '');
    if (!/^https?:\/\//.test(value)) {
      $('#apiError').textContent = 'Нужен адрес вида https://…';
      $('#apiError').hidden = false;
      return;
    }
    app.api = value;
    app.apiSource = 'manual';
    localStorage.setItem(LS_API, value);
    $('#settings').hidden = true;
    $('#apiLabel').textContent = app.api;
    if (app.token) {
      try { await refresh(); showWorkspace(); toast('Адрес сохранён'); }
      catch (e) { showLogin('Сервер по этому адресу не ответил: ' + e.message); }
    } else {
      showLogin();
    }
  });
  $('#btnApiReset').addEventListener('click', async () => {
    localStorage.removeItem(LS_API);
    app.apiSource = 'file';
    const fromFile = (await readApiConfig(true))[0] || '';
    $('#apiInput').value = fromFile;
    $('#apiError').textContent = fromFile ? 'Взял адрес из api.json, нажми «Сохранить»'
      : 'api.json не найден — впиши адрес вручную';
    $('#apiError').hidden = false;
  });
}

/* ---------- старт ---------- */

(async function boot() {
  bind();
  const savedApi = localStorage.getItem(LS_API);
  app.apiSource = savedApi ? 'manual' : 'file';
  if (savedApi) {
    app.api = savedApi.replace(/\/+$/, '');
  } else {
    const candidates = await readApiConfig(false);
    app.api = (await pickWorkingApi(candidates)) || candidates[0] || '';
  }
  app.token = localStorage.getItem(LS_TOKEN) || '';
  $('#apiLabel').textContent = app.api || 'не задан';
  if (!app.api) {
    showLogin('Не знаю адрес сервера. Нажми ⚙ и укажи его.');
    return;
  }
  if (!app.token) {
    showLogin();
    return;
  }
  try {
    await refresh();
    showWorkspace();
  } catch (e) {
    logout(e.status === 401 ? 'Сессия истекла, войди заново' : e.message);
  }
})();
