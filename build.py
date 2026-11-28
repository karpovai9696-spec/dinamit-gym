# -*- coding: utf-8 -*-
"""Сборка страниц из content/*.json по маркерам.

Запуск:  python build.py            # показать, что изменится
         python build.py --apply    # записать index.html и страницы тренеров
         python build.py --check    # только проверить (exit 1, если есть диффы)

Страницы тренеров собираются из content/trainer-page.tpl: подстановка имени,
роли, телефона и футера из trainers.json + site.json. Шаблон не правится
руками в HTML — правки данных идут в JSON.

Маркеры в index.html:
    <!--c:coaches:start-->  …  <!--c:coaches:end-->   (тренеры)
    <!--c:prices:start-->   …  <!--c:prices:end-->    (цены)
    <!--c:faq:start-->      …  <!--c:faq:end-->      (вопросы)
    <!--c:tel*:start-->     …  (телефон в шапке, меню, нижней панели, анкете)
    <!--c:heroeyebrow:start--> / <!--c:herofoot:start-->   (адрес и часы)
    <!--c:contacts:start-->    (карточки адреса/телефона/часов + WhatsApp)
    /*c:jscontact:start*/      (PHONE и часы для скриптов, маркер внутри JS)

Внутри маркеров build.py заменяет блок на сгенерированный из JSON, обёртку
(`.price-grid`, `.faq-list`, `.coach-grid`) не трогает. JSON-LD `FAQPage`
и телефон/адрес/часы в `HealthClub` берутся из тех же данных, чтобы разметка
для поисковиков не расходилась со страницей. Остальное в файле не трогается.
"""
import argparse
import html
import json
import os
import re
import string
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, 'content')
INDEX = os.path.join(ROOT, 'index.html')
INDEX_TPL = os.path.join(CONTENT, 'index.tpl')
TRAINER_TPL = os.path.join(CONTENT, 'trainer-page.tpl')
TRAINER_PAGE_RE = re.compile(r'^trainer-([a-z0-9]+(?:-[a-z0-9]+)*)\.html$')
SLUG_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')

CARD = '''      <article class="coach-card">
        <a class="coach-link" href="trainer-{slug}.html">
        <div class="coach-photo"><img src="assets/trainers/{slug}.webp" alt="{name} — тренер зала «Динамит»" loading="lazy" decoding="async" width="480" height="640" onerror="this.onerror=null;this.src='assets/trainers/{slug}.jpg'"></div>
        <div class="coach-body">
          <h3 class="coach-name">{name}</h3>
          <p class="coach-tag">{role}</p>
        </div>
        </a>
      </article>'''

PRICE = '''      <div class="price-card{featured}">{chip}
        <span class="price-label">{label}</span>
        <div class="price-amount">{amount}</div>
        <p class="price-per">{per}</p>
        <ul class="price-list">{features}
        </ul>
        <a class="btn btn-{style}" href="#lead">{button}</a>
      </div>'''

FAQ_ITEM = '''      <details class="faq-item">
        <summary>{q}</summary>
        <p>{a}</p>
      </details>'''

CONTACTS_INFO = '''        <div class="c-card">
          <p class="c-label">{cardAddress}</p>
          <p class="c-text">{addressFull}</p>
          <p class="c-sub">{note}</p>
        </div>
        <div class="c-card">
          <p class="c-label">{cardPhone}</p>
          <p class="c-text">{display}</p>
          <p class="c-sub">{phoneSub}</p>
        </div>
        <div class="c-card">
          <p class="c-label">{cardHours}</p>
          <p class="c-text">{hoursShort}</p>
          <p class="c-sub">{hoursSub}</p>
        </div>
        <div class="messengers">
          <a class="chip" href="{wa}" target="_blank" rel="noopener">{waLabel}</a>
        </div>'''

# Часы работы приходят как '7:00' / '22:00', в schema.org нужен '07:00' / '22:00'
CLOCK_RE = re.compile(r'^(\d{1,2}):(\d{2})$')
LD_RE = re.compile(r'(<script type="application/ld\+json">\n)(.*?)(\n</script>)', re.S)
RAW_TOKEN_RE = re.compile(r'\{\{\{\s*([\w.]+)\s*\}\}\}')
TOKEN_RE = re.compile(r'\{\{\s*([\w.]+)(?:\|(\w+))?\s*\}\}')


def load(name):
    with open(os.path.join(CONTENT, name), encoding='utf-8') as f:
        return json.load(f)


def esc(value):
    return html.escape(str(value or ''), quote=False)


def render_cards(trainers):
    items = [t for t in trainers if t.get('published', True)]
    items.sort(key=lambda t: (t.get('order', 999), t.get('name', '')))
    return '\n'.join(
        CARD.format(
            slug=html.escape(t['slug'], quote=True),
            name=html.escape(t['name']),
            role=html.escape(t.get('role', 'Тренер')),
        )
        for t in items
    )


def render_prices(prices):
    if not prices:
        raise SystemExit('prices в site.json пустой — так сайт останется без цен')
    out = []
    for p in prices:
        features = ''.join('\n          <li>%s</li>' % esc(f) for f in p.get('features', []))
        chip = p.get('chip') or ''
        # .price-chip — отдельная плашка над названием; без него строки нет
        out.append(PRICE.format(
            featured=' featured' if p.get('featured') else '',
            chip=('\n        <span class="price-chip">%s</span>' % esc(chip)) if chip else '',
            label=esc(p['label']),
            amount=esc(p['amount']),
            per=esc(p.get('per', '')),
            features=features,
            style='primary' if p.get('buttonStyle') == 'primary' else 'outline',
            button=esc(p.get('button', 'Выбрать')),
        ))
    return '\n'.join(out)


def render_faq(faq):
    if not faq:
        raise SystemExit('faq в site.json пустой — так сайт останется без вопросов')
    return '\n'.join(FAQ_ITEM.format(q=esc(i['q']), a=esc(i['a'])) for i in faq)


def render_blocks(site):
    """Блоки-списки из site.json -> разметка для маркеров."""
    b = site.get('blocks') or {}

    def need(key, label):
        items = b.get(key) or []
        if not items:
            raise SystemExit('blocks.%s в site.json пустой — блок «%s» останется без '
                             'содержимого' % (key, label))
        return items

    def card(kind, item, pad):
        num = esc(item.get('num', ''))
        title = esc(item.get('title', ''))
        desc = esc(item.get('desc', ''))
        if kind == 'program':
            return (pad + '<article class="dir-card">\n'
                    + pad + '  <div class="dir-body">\n'
                    + pad + '    <span class="dir-num">' + num + '</span>\n'
                    + pad + '    <h3 class="dir-title">' + title + '</h3>\n'
                    + pad + '    <p class="dir-desc">' + desc + '</p>\n'
                    + pad + '  </div>\n'
                    + pad + '</article>')
        return (pad + '<div class="why-item">\n'
                + pad + '  <span class="why-num">' + num + '</span>\n'
                + pad + '  <h3 class="why-title">' + title + '</h3>\n'
                + pad + '  <p class="why-desc">' + desc + '</p>\n'
                + pad + '</div>')

    ticker = need('ticker', 'бегущая строка')
    ticker_line = '    ' + ''.join('<span>%s</span>' % esc(x) for x in ticker)
    facts = '\n'.join('        <li>%s</li>' % esc(x) for x in need('facts', 'факты первого экрана'))

    about = []
    for item in need('about', 'карточки «Зал»'):
        about.append('          <li>\n'
                     '            <span class="about-num">' + esc(item.get('num', '')) + '</span>\n'
                     '            <div><b>' + esc(item.get('title', '')) + '</b><p>'
                     + esc(item.get('desc', '')) + '</p></div>\n'
                     '          </li>')

    programs = '\n'.join(card('program', item, '      ') for item in need('programs', 'программы'))
    why = '\n'.join(card('why', item, '      ') for item in need('why', 'почему мы'))
    dirs = '\n'.join('            <option>%s</option>' % esc(x) for x in need('dirs', 'направления'))

    return {
        'ticker': ticker_line + '\n' + ticker_line,
        'facts': facts,
        'aboutitems': '\n'.join(about),
        'programitems': programs,
        'whyitems': why,
        'dirs': dirs,
    }


def render_index_template(site):
    """index.tpl + site.json -> HTML. Тексты: {{key}}, {{key|nlbr}}, {{{key}}}."""
    texts = site.get('texts') or {}
    if not texts:
        raise SystemExit('texts в site.json пустой — шаблону нечего подставлять')
    tpl = open(INDEX_TPL, encoding='utf-8').read()
    missing = []

    def raw(m):
        key = m.group(1)
        if key not in texts:
            missing.append(key)
            return ''
        return str(texts[key])

    def text_token(m):
        key, mode = m.group(1), m.group(2)
        if key not in texts:
            missing.append(key)
            return ''
        value = html.escape(str(texts[key]), quote=False)
        if mode == 'nlbr':
            value = value.replace('\n', '<br />')
        return value

    out = RAW_TOKEN_RE.sub(raw, tpl)
    out = TOKEN_RE.sub(text_token, out)
    if missing:
        raise SystemExit('в site.json нет текстов для шаблона: %s'
                         % ', '.join(sorted(set(missing))))
    return out


def schedule_ctx(site):
    """Расписание: колонки и дни. Возвращает (caption, columns, days, note)."""
    s = site.get('schedule') or {}
    columns = s.get('columns') or []
    days = s.get('days') or []
    if not columns:
        raise SystemExit('schedule.columns в site.json пустой — таблице нечего выводить')
    if not days:
        raise SystemExit('schedule.days в site.json пустой — в таблице не будет строк')
    keys = []
    for col in columns:
        key = str(col.get('key') or '').strip()
        if not key or key in keys:
            raise SystemExit('schedule.columns: пустой или повторяющийся key %r' % key)
        keys.append(key)
    for row in days:
        cells = row.get('cells') or []
        if len(cells) != len(columns):
            raise SystemExit('schedule.days: у дня %r %d значений, а колонок %d'
                             % (row.get('day'), len(cells), len(columns)))
    return (str(s.get('caption') or 'Расписание групповых занятий'),
            columns, days, str(s.get('note') or ''))


def render_schedule(site):
    caption, columns, days, note = schedule_ctx(site)
    head = '          <tr><th scope="col">День</th>%s</tr>' % ''.join(
        '<th scope="col">%s</th>' % esc(col['title']) for col in columns)
    rows = []
    for row in days:
        cells = ''.join(
            '<td data-col="%s">%s</td>' % (html.escape(str(col['key']), quote=True), esc(value))
            for col, value in zip(columns, row['cells'])
        )
        rows.append('        <tr><td>%s</td>%s</tr>' % (esc(row['day']), cells))
    return {
        'schedcaption': '        <caption>%s</caption>' % esc(caption),
        'schedhead': head,
        'schedrows': '\n'.join(rows),
        'schednote': '    <p class="sched-foot">%s</p>' % esc(note),
    }


def contact_ctx(site):
    """Один блок contacts в site.json → все формы, которые нужны странице.

    Телефон хранится цифрами: из него собираются href="tel:", wa.me и
    schema.org-формат. Часы — '7:00'/'22:00': из них собираются тексты
    «Ежедневно 7:00–22:00» и машинный '07:00' для JSON-LD.
    """
    c = site.get('contacts') or {}
    digits = ''.join(ch for ch in str(c.get('phone', '')) if ch.isdigit())
    if len(digits) != 11:
        raise SystemExit('contacts.phone: нужно 11 цифр, получилось %r' % (c.get('phone'),))

    def clock(value, field):
        m = CLOCK_RE.match(str(value or '').strip())
        if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
            raise SystemExit('contacts.%s: нужен формат 7:00, получилось %r' % (field, value))
        hour, minute = int(m.group(1)), m.group(2)
        return '%d:%s' % (hour, minute), '%02d:%s' % (hour, minute)

    open_short, open_24 = clock(c.get('hoursOpen'), 'hoursOpen')
    close_short, close_24 = clock(c.get('hoursClose'), 'hoursClose')
    if open_24 >= close_24:
        raise SystemExit('contacts.hoursOpen должен быть раньше hoursClose')

    city = str(c.get('city', '')).strip()
    address = str(c.get('address', '')).strip()
    note = str(c.get('addressNote', '')).strip()
    if not city or not address:
        raise SystemExit('contacts.city и contacts.address обязательны')
    display = str(c.get('phoneDisplay', '')).strip() or '+%s (%s) %s-%s-%s' % (
        digits[0], digits[1:4], digits[4:7], digits[7:9], digits[9:11])

    hours = '%s–%s' % (open_short, close_short)
    return {
        'href': '+' + digits,
        'digits': digits,
        'display': display,
        'wa': 'https://wa.me/' + digits,
        'schemaPhone': '+%s-%s-%s-%s-%s' % (digits[0], digits[1:4], digits[4:7], digits[7:9], digits[9:11]),
        'city': city,
        'address': address,
        'addressFull': '%s, %s' % (city, address),
        'addressShort': str(c.get('addressShort') or address).strip(),
        'note': note,
        'noteLower': (note[:1].lower() + note[1:]) if note else '',
        'hours': hours,
        'hoursShort': 'Ежедневно ' + hours,
        'open': open_short,
        'close': close_short,
        'open24': open_24,
        'close24': close_24,
        'since': str(c.get('since', '')),
    }


def replace_block(src, key, payload, style='html'):
    if style == 'js':
        start, end = f'/*c:{key}:start*/', f'/*c:{key}:end*/'
    else:
        start, end = f'<!--c:{key}:start-->', f'<!--c:{key}:end-->'
    if start not in src or end not in src:
        raise SystemExit(f'НЕТ МАРКЕРОВ {key}: {start} / {end}')
    head, rest = src.split(start, 1)
    _, tail = rest.split(end, 1)
    return head + start + '\n' + payload + '\n' + end + tail


def sync_faq_ld(src, faq):
    """Обновить mainEntity у JSON-LD FAQPage теми же вопросами, что в JSON."""
    def sub(m):
        try:
            data = json.loads(m.group(2))
        except json.JSONDecodeError:
            return m.group(0)
        if data.get('@type') != 'FAQPage':
            return m.group(0)
        data['mainEntity'] = [
            {
                '@type': 'Question',
                'name': item['q'],
                'acceptedAnswer': {'@type': 'Answer', 'text': item['a']},
            }
            for item in faq
        ]
        return m.group(1) + json.dumps(data, ensure_ascii=False, indent=2) + m.group(3)

    if '"FAQPage"' not in src:
        return src
    return LD_RE.sub(sub, src)


def sync_club_ld(src, site):
    """Телефон, адрес и часы в JSON-LD HealthClub — из contacts."""
    x = contact_ctx(site)

    def sub(m):
        try:
            data = json.loads(m.group(2))
        except json.JSONDecodeError:
            return m.group(0)
        if data.get('@type') != 'HealthClub':
            return m.group(0)
        data['telephone'] = x['schemaPhone']
        address = data.get('address') or {'@type': 'PostalAddress'}
        address['streetAddress'] = schema_street(x)
        address.setdefault('addressLocality', 'Казань')
        data['address'] = address
        specs = data.get('openingHoursSpecification') or []
        if specs:
            specs[0]['opens'] = x['open24']
            specs[0]['closes'] = x['close24']
        else:
            specs = [{
                '@type': 'OpeningHoursSpecification',
                'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday',
                              'Friday', 'Saturday', 'Sunday'],
                'opens': x['open24'],
                'closes': x['close24'],
            }]
        data['openingHoursSpecification'] = specs
        return m.group(1) + json.dumps(data, ensure_ascii=False, indent=2) + m.group(3)

    if '"HealthClub"' not in src:
        return src
    return LD_RE.sub(sub, src)


def apply_contacts(src, site):
    """Разложить данные контактов по маркерам index.html."""
    x = contact_ctx(site)
    blocks = [
        ('telhead', '    <a class="head-phone" href="tel:{href}">{display}</a>'.format(**x), 'html'),
        ('telmenu', '  <a class="mm-phone" href="tel:{href}">{display}</a>'.format(**x), 'html'),
        ('telbar', '  <a class="m-bar__call" href="tel:{href}" aria-label="Позвонить в зал">'.format(**x), 'html'),
        ('heroeyebrow', '      <p class="hero-eyebrow">{city} · {addressShort} · с {since} года</p>'.format(**x), 'html'),
        ('herofoot', '      <span>{addressFull}</span>\n      <span>{hoursShort}</span>'.format(**x), 'html'),
        ('contacts', CONTACTS_INFO.format(**dict(x, **_contact_texts(site))), 'html'),
        ('leadtel', '          <a href="tel:{href}">{display}</a>'.format(**x), 'html'),
        ('leadok', '          <p id="leadOkText">Перезвоним в течение 30 минут в часы работы зала ({hours}).</p>'.format(**x), 'html'),
        ('jscontact', "  const PHONE = '{digits}'\n"
                      "  const HOURS = {{ open: '{open}', close: '{close}', range: '{hours}' }}".format(**x), 'js'),
    ]
    out = src
    for key, payload, style in blocks:
        out = replace_block(out, key, payload, style)
    return out


def _contact_texts(site):
    """Подписи в карточках контактов берутся из texts, с разумными умолчаниями."""
    t = site.get('texts') or {}

    def get(key, default):
        return str(t.get(key) or default)

    return {
        'cardAddress': esc(get('contacts.cardAddress', 'Адрес')),
        'cardPhone': esc(get('contacts.cardPhone', 'Телефон')),
        'cardHours': esc(get('contacts.cardHours', 'Часы работы')),
        'phoneSub': esc(get('contacts.phoneSub', 'Пробная тренировка — в любое время работы зала')),
        'hoursSub': esc(get('contacts.hoursSub', 'Мессенджеры — дополнительный способ связи')),
        'waLabel': esc(get('contacts.waLabel', 'WhatsApp')),
    }


def schema_street(x):
    """Улица для JSON-LD: адрес плюс примечание со строчной буквы."""
    return x['address'] if not x['noteLower'] else '%s, %s' % (x['address'], x['noteLower'])


def trainer_values(t, x):
    """Значения для content/trainer-page.tpl: тренер + контакты."""
    values = {
        'name': esc(t['name']),
        'role': esc(t.get('role', 'Тренер')),
        'slug': html.escape(t['slug'], quote=True),
        'phoneDisplay': esc(x['display']),
        'phoneHref': x['href'],
        'schemaPhone': x['schemaPhone'],
        'street': esc(schema_street(x)),
        'footer': esc('Dynamite Gym · %s, %s · ежедневно %s' % (x['city'], x['address'], x['hours'])),
    }
    for key, value in values.items():
        # JSON-LD в шаблоне подставляется строкой: кавычки и обратный слэш его порвут
        if '"' in value or '\\' in value:
            raise SystemExit('в значении %s есть кавычка или слэш: %r' % (key, value))
    return values


def render_trainer_pages(trainers, site):
    """Страницы тренеров: {имя файла: содержимое} только для published."""
    x = contact_ctx(site)
    with open(TRAINER_TPL, encoding='utf-8') as f:
        tpl = string.Template(f.read())
    pages = {}
    for t in trainers:
        if not t.get('published', True):
            continue
        slug = str(t.get('slug', '')).strip()
        if not SLUG_RE.match(slug):
            raise SystemExit('trainers.json: slug %r не годится для имени файла' % slug)
        text = tpl.substitute(trainer_values(t, x))
        m = re.search(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)
        if m:
            try:
                json.loads(m.group(1))
            except json.JSONDecodeError as e:
                raise SystemExit('страница тренера %s: JSON-LD сломался (%s)' % (slug, e))
        pages['trainer-%s.html' % slug] = text
    return pages


def trainer_files_on_disk():
    return sorted(n for n in os.listdir(ROOT)
                  if TRAINER_PAGE_RE.match(n) and os.path.isfile(os.path.join(ROOT, n)))


def read_page(name):
    path = os.path.join(ROOT, name)
    if not os.path.isfile(path):
        return None
    with open(path, encoding='utf-8') as f:
        return f.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--check', action='store_true', help='exit 1, если HTML расходится с JSON')
    args = ap.parse_args()

    trainers = load('trainers.json')
    site = load('site.json')
    src = render_index_template(site)
    current = open(INDEX, encoding='utf-8').read()

    out = replace_block(src, 'coaches', render_cards(trainers))
    out = replace_block(out, 'prices', render_prices(site.get('prices', [])))
    out = replace_block(out, 'faq', render_faq(site.get('faq', [])))
    for key, payload in render_blocks(site).items():
        out = replace_block(out, key, payload)
    for key, payload in render_schedule(site).items():
        out = replace_block(out, key, payload)
    out = apply_contacts(out, site)
    out = sync_faq_ld(out, site.get('faq', []))
    out = sync_club_ld(out, site)
    index_changed = out != current

    pages = render_trainer_pages(trainers, site)
    page_diff = sorted(n for n, text in pages.items() if read_page(n) != text)
    stale = sorted(n for n in trainer_files_on_disk() if n not in pages)

    print(f'тренеров: {len(trainers)}, страниц тренеров: {len(pages)}, '
          f'тарифов: {len(site.get("prices", []))}, вопросов: {len(site.get("faq", []))}')
    print(f'index.html: {"расходится с JSON" if index_changed else "совпадает с JSON"}')
    for name in page_diff:
        print('  страница изменится:', name)
    for name in stale:
        print('  лишняя страница (тренер снят с публикации?):', name)

    if args.check:
        return 1 if (index_changed or page_diff or stale) else 0

    wrote = 0
    if args.apply:
        if index_changed:
            with open(INDEX, 'w', encoding='utf-8') as f:
                f.write(out)
            print('index.html записан')
        for name in page_diff:
            with open(os.path.join(ROOT, name), 'w', encoding='utf-8') as f:
                f.write(pages[name])
            wrote += 1
            print('записана страница:', name)
        for name in stale:
            os.remove(os.path.join(ROOT, name))
            print('удалена страница:', name)
    else:
        print('dry run. Для записи добавь --apply')
    if args.apply:
        print('итого страниц записано:', wrote)
    return 0


if __name__ == '__main__':
    sys.exit(main())
