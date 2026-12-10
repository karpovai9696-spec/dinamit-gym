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

CARD = '''      <article class="coach-card" data-slug="{slug}" data-profile="{profile}" data-gender="{gender}">
        <a class="coach-link" href="trainer-{slug}.html" aria-label="Тренер {name} — подробнее и запись">
        {photo}
        {badge}
        <div class="coach-body">
          <h3 class="coach-name">{name}</h3>
          <p class="coach-spec">{spec}</p>
          <span class="coach-go" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span>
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
          {telegramChip}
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
    """Экранировать для HTML, включая кавычки: значения часто попадают в атрибуты."""
    return html.escape(str(value if value is not None else ''), quote=True)


def trainer_has_photo(t):
    slug = str(t.get('slug') or '')
    return os.path.isfile(os.path.join(ROOT, 'assets', 'trainers', slug + '.webp'))


def trainer_photo_inner(t, eager=False, alt=None):
    """Внутренность фото: картинка или инициалы заглушки."""
    slug = str(t.get('slug') or '')
    if trainer_has_photo(t):
        loading = 'eager' if eager else 'lazy'
        priority = ' fetchpriority="high"' if eager else ''
        alt_text = ('%s — тренер зала «Динамит»' % esc(t.get('name') or '')) if alt is None else alt
        return ('<img src="assets/trainers/%s.webp" alt="%s" '
                'loading="%s"%s decoding="async" width="480" height="640" '
                'onerror="this.onerror=null;this.src=\'assets/trainers/%s.jpg\'">'
                % (slug, alt_text, loading, priority, slug))
    initials = ''.join(part[0] for part in str(t.get('name') or '').split()[:2]).upper() or 'DG'
    return '<span class="coach-initials" aria-hidden="true">%s</span>' % esc(initials)


def trainer_has_description(t):
    """Описание — биография, специализации или образование. Без него карточка пустая."""
    return bool(str(t.get('bio') or '').strip()
                or (t.get('specializations') or [])
                or str(t.get('education') or '').strip())


def trainer_visible(t):
    """На сайте: галочка «на сайте» + фото или описание.

    Тренеры без описания уже показываются карточкой с фото и именем —
    описание менеджер присылает позже.
    """
    return bool(t.get('published', True)) and (
        trainer_has_photo(t) or trainer_has_description(t))


def trainer_photo_card(t, eager=True):
    """Фото для карточки на главной — всегда в обёртке .coach-photo."""
    extra = '' if trainer_has_photo(t) else ' coach-photo--empty'
    return '<div class="coach-photo%s">%s</div>' % (extra, trainer_photo_inner(t, eager=eager, alt=''))


def trainer_photo(t, eager=False):
    """Совместимость: фото без обёртки (для страниц, где обёртка своя)."""
    return trainer_photo_inner(t, eager)


def trainer_card_spec(t):
    """Подпись карточки: чем тренер полезен, а не регалии."""
    specs = [str(s).strip() for s in (t.get('specializations') or []) if str(s).strip()]
    if specs:
        return ' · '.join(specs[:3])
    profile = [str(p).strip() for p in (t.get('profile') or []) if str(p).strip()]
    if profile:
        return ' · '.join(profile[:3])
    return str(t.get('tier') or t.get('role') or 'Тренер')


def trainer_card_badge(t):
    exp = str(t.get('experience') or '').strip()
    if exp:
        return '<span class="coach-badge">Стаж %s</span>' % esc(exp)
    tier = str(t.get('tier') or '')
    if 'Чемпион' in tier or 'чемпион' in tier:
        return '<span class="coach-badge">Чемпион мира</span>'
    return ''


def trainer_filter_categories(t):
    """Категории для фильтра тренеров: четыре направления."""
    cats = []
    for value in (t.get('profile') or []):
        text = str(value)
        mapping = (
            ('Тренаж', 'Тренажёрный зал'),
            ('Функциональн', 'Функциональный тренинг'),
            ('Группов', 'Групповые программы'),
            ('Бокс', 'Бокс'),
            ('Кикбокс', 'Бокс'),
            ('ММА', 'Бокс'),
        )
        for marker, label in mapping:
            if marker in text and label not in cats:
                cats.append(label)
    return cats or ['Тренажёрный зал']


def render_cards(trainers):
    items = [t for t in trainers if trainer_visible(t)]
    items.sort(key=lambda t: (t.get('order', 999), t.get('name', '')))
    return '\n'.join(
        CARD.format(
            slug=html.escape(t['slug'], quote=True),
            name=html.escape(t['name']),
            spec=html.escape(trainer_card_spec(t)),
            badge=trainer_card_badge(t),
            profile=html.escape(', '.join(trainer_filter_categories(t)), quote=True),
            gender=html.escape(str(t.get('gender') or ''), quote=True),
            photo=trainer_photo_card(t, eager=i < 2),
        )
        for i, t in enumerate(items)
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


def price_list_html(data, fallback_title):
    data = data or {}
    items = [item for item in (data.get('items') or [])
             if isinstance(item, dict) and str(item.get('label') or '').strip()]
    if not items:
        return ''
    rows = ''.join(
        '        <div class="price-row"><span>%s</span><b>%s</b></div>\n'
        % (esc(item.get('label')), esc(item.get('amount')))
        for item in items)
    note = data.get('note') or ''
    note_html = ('      <p class="price-extra-note">%s</p>\n' % esc(note)) if note else ''
    return ('    <section class="price-extra">\n'
            '      <h3>%s</h3>\n'
            '      <div class="price-extra-list">\n%s'
            '      </div>\n%s'
            '    </section>' % (esc(data.get('title') or fallback_title), rows, note_html))


def render_prices_extra(site):
    return price_list_html(site.get('pricesExtra'), 'Другие сроки')


def render_prices_kids(site):
    return price_list_html(site.get('pricesKids'), 'Детские абонементы')


def render_faq(faq):
    if not faq:
        raise SystemExit('faq в site.json пустой — так сайт останется без вопросов')
    return '\n'.join(FAQ_ITEM.format(q=esc(i['q']), a=esc(i['a'])) for i in faq)


# ---------- брендинг: палитры, шрифты, логотип ----------

PALETTES = {
    'bone': {
        'title': 'Тёплый уголь',
        'note': 'Текущая база: тёплый графит и костяной, красный логотипа',
        'dark': {
            'bg': '#17130F', 'surface': '#241E1A', 'raised': '#3A322C', 'hairline': '#453C35',
            'text': '#F6F4F0', 'muted': '#B3ABA4', 'accent': '#FF6A58', 'accent-ink': '#FF6A58',
            'accent-hover': '#FF8676', 'accent-active': '#FFA396', 'on-accent': '#17130F',
            'error': '#FF8A7A', 'text-soft': '#D8D1C9', 'placeholder': '#8A8580',
            'field-border': '#7A736C', 'focus-ring': 'rgba(255, 106, 88, 0.22)',
        },
        'light': {
            'bg': '#F6F4F0', 'surface': '#E2DED7', 'raised': '#D3CDC4', 'hairline': '#D3CDC4',
            'text': '#17130F', 'muted': '#5A5652', 'accent': '#B01F18', 'accent-ink': '#A81F18',
            'accent-hover': '#8E1B14', 'accent-active': '#74140F', 'on-accent': '#FFFFFF',
            'error': '#A81F18', 'text-soft': '#3A322C', 'placeholder': '#5A5652',
            'field-border': '#7A736C', 'focus-ring': 'rgba(192, 36, 28, 0.16)',
        },
    },
    'graphite': {
        'title': 'Графит',
        'note': 'Нейтральный графит, без тёплого оттенка',
        'dark': {
            'bg': '#141416', 'surface': '#1E1E21', 'raised': '#2C2C31', 'hairline': '#3A3A40',
            'text': '#F3F1EF', 'muted': '#A9A6A3', 'accent': '#FF5C4B', 'accent-ink': '#FF5C4B',
            'accent-hover': '#FF7A6C', 'accent-active': '#FF9A8E', 'on-accent': '#171718',
            'error': '#FF8A7A', 'text-soft': '#D5D1CD', 'placeholder': '#8A8784',
            'field-border': '#6E6B68', 'focus-ring': 'rgba(255, 92, 75, 0.22)',
        },
        'light': {
            'bg': '#F4F2EF', 'surface': '#FFFFFF', 'raised': '#E8E4DE', 'hairline': '#DAD5CE',
            'text': '#1A1A1B', 'muted': '#57544F', 'accent': '#B8241C', 'accent-ink': '#9E1F18',
            'accent-hover': '#8E1B14', 'accent-active': '#74140F', 'on-accent': '#FFFFFF',
            'error': '#9E1F18', 'text-soft': '#3A3733', 'placeholder': '#57544F',
            'field-border': '#7A736C', 'focus-ring': 'rgba(184, 36, 28, 0.16)',
        },
    },
    'steel': {
        'title': 'Сталь',
        'note': 'Холодная синевато-стальная база, красный акцент',
        'dark': {
            'bg': '#0F1A24', 'surface': '#16232F', 'raised': '#1F3040', 'hairline': '#2A3F52',
            'text': '#EEF2F4', 'muted': '#9BA7AE', 'accent': '#FF5340', 'accent-ink': '#FF5340',
            'accent-hover': '#FF7566', 'accent-active': '#FF978A', 'on-accent': '#12161A',
            'error': '#FF8A7A', 'text-soft': '#CED6DB', 'placeholder': '#7F8A91',
            'field-border': '#63707A', 'focus-ring': 'rgba(255, 83, 64, 0.22)',
        },
        'light': {
            'bg': '#E9EFF4', 'surface': '#FFFFFF', 'raised': '#D6E1EA', 'hairline': '#C6D4E0',
            'text': '#12171B', 'muted': '#4E5960', 'accent': '#B3251C', 'accent-ink': '#99201A',
            'accent-hover': '#8E1B14', 'accent-active': '#74140F', 'on-accent': '#FFFFFF',
            'error': '#99201A', 'text-soft': '#333B41', 'placeholder': '#4E5960',
            'field-border': '#7A8288', 'focus-ring': 'rgba(179, 37, 28, 0.16)',
        },
    },
    'copper': {
        'title': 'Медь',
        'note': 'Тёплая коричневая база, оранжево-терракотовый акцент',
        'dark': {
            'bg': '#1F1710', 'surface': '#2A2018', 'raised': '#3A2C21', 'hairline': '#49382B',
            'text': '#F6EFE8', 'muted': '#B3A498', 'accent': '#FF7A3D', 'accent-ink': '#FF7A3D',
            'accent-hover': '#F5805F', 'accent-active': '#F89B80', 'on-accent': '#1A1512',
            'error': '#FF8A6F', 'text-soft': '#DCD1C6', 'placeholder': '#8A7A6C',
            'field-border': '#6E5D4F', 'focus-ring': 'rgba(240, 101, 63, 0.22)',
        },
        'light': {
            'bg': '#F5F0E9', 'surface': '#FFFFFF', 'raised': '#E9DFD3', 'hairline': '#D9CCBC',
            'text': '#1F1914', 'muted': '#5C5046', 'accent': '#B94A26', 'accent-ink': '#9E3E1F',
            'accent-hover': '#9E3E1F', 'accent-active': '#83331A', 'on-accent': '#FFFFFF',
            'error': '#9E3E1F', 'text-soft': '#3B322B', 'placeholder': '#5C5046',
            'field-border': '#8A7867', 'focus-ring': 'rgba(185, 74, 38, 0.16)',
        },
    },
    'contrast': {
        'title': 'Контраст',
        'note': 'Почти чёрный фон, самый яркий красный',
        'dark': {
            'bg': '#08080A', 'surface': '#121214', 'raised': '#1E1E21', 'hairline': '#2A2A2E',
            'text': '#FFFFFF', 'muted': '#B4B4B6', 'accent': '#FF2E1F', 'accent-ink': '#FF2E1F',
            'accent-hover': '#FF5A4E', 'accent-active': '#FF7A6F', 'on-accent': '#0E0E0F',
            'error': '#FF5A4E', 'text-soft': '#DCDCDE', 'placeholder': '#8A8A8D',
            'field-border': '#5C5C60', 'focus-ring': 'rgba(255, 59, 46, 0.24)',
        },
        'light': {
            'bg': '#FFFFFF', 'surface': '#F4F4F4', 'raised': '#EBEBEB', 'hairline': '#DCDCDC',
            'text': '#0E0E0F', 'muted': '#55555A', 'accent': '#CC1F15', 'accent-ink': '#B01A12',
            'accent-hover': '#A81610', 'accent-active': '#8C120D', 'on-accent': '#FFFFFF',
            'error': '#B01A12', 'text-soft': '#333338', 'placeholder': '#55555A',
            'field-border': '#8A8A8D', 'focus-ring': 'rgba(204, 31, 21, 0.16)',
        },
    },
    'graphite-scarlet': {
        'title': 'Графит и алый',
        'note': 'Глубокий нейтральный графит, алый логотипа без розового оттенка',
        'base': {
            'dark': {'bg': '#121417', 'surface': '#1B1E22', 'text': '#F2F3F4', 'accent': '#C03328'},
            'light': {'bg': '#F2F2F0', 'surface': '#FFFFFF', 'text': '#16181A', 'accent': '#A8251B'},
        },
    },
    'steel-north': {
        'title': 'Стальной север',
        'note': 'Синий графит как холодная сталь, тёплый красный акцент',
        'base': {
            'dark': {'bg': '#0E1620', 'surface': '#16202B', 'text': '#EDF1F5', 'accent': '#D03F29'},
            'light': {'bg': '#EAF0F5', 'surface': '#FFFFFF', 'text': '#10171E', 'accent': '#A6291D'},
        },
    },
    'khaki-brick': {
        'title': 'Хаки и кирпич',
        'note': 'Оливковый уголь, кирпичный акцент — характер бокс-клуба',
        'base': {
            'dark': {'bg': '#141710', 'surface': '#1D2118', 'text': '#F0F2EA', 'accent': '#C04C31'},
            'light': {'bg': '#F2F1E8', 'surface': '#FFFFFF', 'text': '#181A13', 'accent': '#9E3A24'},
        },
    },
    'bone-light': {
        'title': 'Костяная база',
        'note': 'Светлая тема как основная: бумажный фон, тёплый красный',
        'base': {
            'dark': {'bg': '#1A1714', 'surface': '#241F1B', 'text': '#F5F1EC', 'accent': '#C9482F'},
            'light': {'bg': '#FAF7F2', 'surface': '#FFFFFF', 'text': '#1B1714', 'accent': '#A93220'},
        },
    },
    'charcoal-copper': {
        'title': 'Уголь и медь',
        'note': 'Тёплый уголь и медный акцент — спокойнее и дороже',
        'base': {
            'dark': {'bg': '#17140F', 'surface': '#211C16', 'text': '#F4EFE7', 'accent': '#C8621F'},
            'light': {'bg': '#F6F1E8', 'surface': '#FFFFFF', 'text': '#1C1710', 'accent': '#9C4A12'},
        },
    },
    'contrast-plus': {
        'title': 'Контраст плюс',
        'note': 'Почти чёрная база, чистый красный, максимум контраста',
        'base': {
            'dark': {'bg': '#0B0B0C', 'surface': '#141416', 'text': '#FFFFFF', 'accent': '#D62A20'},
            'light': {'bg': '#FFFFFF', 'surface': '#F5F5F5', 'text': '#0B0B0C', 'accent': '#C41B10'},
        },
    },
    'hot-steel': {
        'title': 'Жаркая сталь',
        'note': 'Уголь и терракота — теплее и дороже коралла',
        'base': {
            'dark': {'bg': '#1A1410', 'surface': '#261E18', 'text': '#F5EDE6', 'accent': '#E87A4A'},
            'light': {'bg': '#FDF6F0', 'surface': '#FFFFFF', 'text': '#1A1410', 'accent': '#D65A2E'},
        },
    },
    'ice-sweat': {
        'title': 'Лёд и пот',
        'note': 'Холодная база с бирюзовым акцентом — кардио и функционал',
        'base': {
            'dark': {'bg': '#0D141A', 'surface': '#141E2A', 'text': '#E8F0F8', 'accent': '#00C2A8'},
            'light': {'bg': '#F0F7FA', 'surface': '#FFFFFF', 'text': '#0D141A', 'accent': '#00967A'},
        },
    },
    'mono-graphite': {
        'title': 'Графит',
        'note': 'Монохром: главное — типографика и фото, акцент серый',
        'base': {
            'dark': {'bg': '#121212', 'surface': '#1E1E1E', 'text': '#EAEAEA', 'accent': '#A0A0A0'},
            'light': {'bg': '#F2F2F2', 'surface': '#FFFFFF', 'text': '#121212', 'accent': '#606060'},
        },
    },
    'high-voltage': {
        'title': 'Высокое напряжение',
        'note': 'Неоновая маджента для молодой аудитории',
        'base': {
            'dark': {'bg': '#0A0A0F', 'surface': '#13131F', 'text': '#F8F8FF', 'accent': '#FF2D75'},
            'light': {'bg': '#FAF8FF', 'surface': '#FFFFFF', 'text': '#0A0A0F', 'accent': '#E6005C'},
        },
    },
    'black-gold': {
        'title': 'Чёрное золото',
        'note': 'Шампань на угле — взрослый зал с историей',
        'base': {
            'dark': {'bg': '#0F0D08', 'surface': '#1A160F', 'text': '#F5F0E6', 'accent': '#D4A843'},
            'light': {'bg': '#FAF6EE', 'surface': '#FFFFFF', 'text': '#0F0D08', 'accent': '#B88A2E'},
        },
    },
}

FONT_PRESETS = {
    'sport': {'title': 'Спорт', 'display': 'Russo One', 'text': 'Golos Text',
              'note': 'Заголовки — тяжёлый спортивный гротеск, текст — нейтральный'},
    'strict': {'title': 'Строгий', 'display': 'Oswald', 'text': 'Inter',
               'note': 'Узкий плакатный заголовок, современный текстовый'},
    'geo': {'title': 'Геометрия', 'display': 'Unbounded', 'text': 'Manrope',
            'note': 'Широкие геометричные заголовки, мягкий текст'},
    'techno': {'title': 'Техно', 'display': 'Exo 2', 'text': 'Rubik',
               'note': 'Футуристичные заголовки, плотный гротеск в тексте'},
}

MONO_FONT = 'JetBrains Mono'
FONTS_MANIFEST = os.path.join(ROOT, 'assets', 'fonts', 'manifest.json')
UNICODE_RANGES = {
    'cyrillic': ('U+0301, U+0400-045F, U+0490-0491, U+04B0-04B1, U+2116'),
    'latin': ('U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, '
              'U+0304, U+0308, U+0329, U+2000-206F, U+2074, U+20AC, U+2122, U+2191, '
              'U+2193, U+2212, U+2215, U+FEFF, U+FFFD'),
}


def load_fonts_manifest():
    with open(FONTS_MANIFEST, encoding='utf-8') as f:
        return json.load(f)


def font_catalog():
    """Все шрифты, из которых можно выбирать в админке.

    Возвращает список словарей: family, role (display/text/both/mono), weights.
    """
    manifest = load_fonts_manifest()
    catalog = []
    for family, data in manifest.items():
        ranges = sorted({f['weights'] for f in data['files']})
        catalog.append({
            'family': family,
            'role': data.get('role', 'text'),
            'weights': ', '.join(ranges),
        })
    catalog.sort(key=lambda item: (item['role'] != 'display', item['family']))
    return catalog


def font_catalog_names():
    return {item['family'] for item in font_catalog()}


# ---------- цвет: утилиты для своих палитр ----------

def hex_to_rgb(value):
    h = str(value or '').strip().lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    if len(h) != 6:
        raise SystemExit('цвет %r — нужен формат #RRGGBB' % value)
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        raise SystemExit('цвет %r — нужен формат #RRGGBB' % value)


def rgb_to_hex(rgb):
    r, g, b = (max(0, min(255, int(round(v)))) for v in rgb)
    return '#%02X%02X%02X' % (r, g, b)


def mix(color_a, color_b, t):
    """Смешать два цвета: t=0 -> a, t=1 -> b."""
    a, b = hex_to_rgb(color_a), hex_to_rgb(color_b)
    return rgb_to_hex(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))


def luminance(hex_color):
    r, g, b = (v / 255 for v in hex_to_rgb(hex_color))
    def lin(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(color_a, color_b):
    la, lb = luminance(color_a), luminance(color_b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def rgb_to_hsl(hex_color):
    r, g, b = (v / 255 for v in hex_to_rgb(hex_color))
    mx, mn = max(r, g, b), min(r, g, b)
    l = (mx + mn) / 2
    if mx == mn:
        return 0.0, 0.0, l
    d = mx - mn
    s = d / (2 - mx - mn) if l > 0.5 else d / (mx + mn)
    if mx == r:
        h = ((g - b) / d) % 6
    elif mx == g:
        h = (b - r) / d + 2
    else:
        h = (r - g) / d + 4
    return h / 6, s, l


def hsl_to_hex(h, s, l):
    if s == 0:
        r = g = b = l
    else:
        def hue(p, q, t):
            t %= 1
            if t < 1 / 6:
                return p + (q - p) * 6 * t
            if t < 1 / 2:
                return q
            if t < 2 / 3:
                return p + (q - p) * (2 / 3 - t) * 6
            return p

        q = l * (1 + s) if l < 0.5 else l + s - l * s
        p = 2 * l - q
        r, g, b = hue(p, q, h + 1 / 3), hue(p, q, h), hue(p, q, h - 1 / 3)
    return rgb_to_hex((r * 255, g * 255, b * 255))


def ensure_contrast(fg, bg, target=4.5):
    """Подтянуть цвет по светлоте, пока он не даст нужный контраст с фоном."""
    if contrast_ratio(fg, bg) >= target:
        return fg
    h, s, l = rgb_to_hsl(fg)
    bg_l = rgb_to_hsl(bg)[2]
    for step in range(1, 21):
        new_l = min(1.0, l + step * 0.04) if bg_l < 0.5 else max(0.0, l - step * 0.04)
        candidate = hsl_to_hex(h, s, new_l)
        if contrast_ratio(candidate, bg) >= target:
            return candidate
    return fg if bg_l >= 0.5 else '#FFFFFF'


def best_on(color):
    """Текст на цветной плашке: чёрный или белый, что контрастнее."""
    dark, light = '#17130F', '#FFFFFF'
    return dark if contrast_ratio(dark, color) >= contrast_ratio(light, color) else light


def tokens_from_base(base, scheme='dark', min_accent=4.5):
    """Собрать полный набор токенов из четырёх базовых цветов темы.

    base: {bg, surface, text, accent}. Производные оттенки считаются смешением,
    контраст текста и акцента подтягивается до читаемого.
    """
    base = base or {}
    bg = str(base.get('bg') or ('#171718' if scheme == 'dark' else '#F4F2EF'))
    surface = str(base.get('surface') or mix(bg, '#FFFFFF', 0.07))
    text = str(base.get('text') or ('#F3F1EF' if scheme == 'dark' else '#1A1A1B'))
    accent = str(base.get('accent') or '#FF5C4B')
    bg, surface, text, accent = (str(v).upper() for v in (bg, surface, text, accent))
    for value in (bg, surface, text, accent):
        hex_to_rgb(value)

    is_dark = luminance(bg) < 0.35
    accent = ensure_contrast(accent, bg, min_accent)
    text = ensure_contrast(text, bg, 7.0)
    on_accent = best_on(accent)
    accent_ink = ensure_contrast(accent, surface, 4.5)
    muted = mix(text, bg, 0.42)
    tokens = {
        'bg': bg,
        'surface': surface,
        'raised': mix(surface, text, 0.10 if is_dark else 0.06),
        'hairline': mix(bg, text, 0.20 if is_dark else 0.14),
        'text': text,
        'muted': muted,
        'accent': accent,
        'accent-ink': accent_ink,
        'accent-hover': mix(accent, text, 0.18 if is_dark else 0.15),
        'accent-active': mix(accent, text, 0.32 if is_dark else 0.30),
        'on-accent': on_accent,
        'error': mix(accent, text, 0.25),
        'text-soft': mix(text, bg, 0.14),
        'placeholder': mix(muted, bg, 0.25 if is_dark else 0.30),
        'field-border': mix(bg, text, 0.38 if is_dark else 0.35),
        'focus-ring': 'rgba(%d, %d, %d, %s)' % (hex_to_rgb(accent) + (0.22 if is_dark else 0.16,)),
    }
    # Необязательные тонкие оттенки: если владелец задал их вручную —
    # используем как есть, иначе оставляем вычисленные.
    for key in ('raised', 'hairline', 'muted', 'text-soft', 'accent-ink',
                'on-accent', 'field-border'):
        raw = base.get(key)
        if isinstance(raw, str) and re.match(r'^#[0-9A-Fa-f]{6}$', raw.strip()):
            tokens[key] = raw.strip().upper()
    return tokens


def derive_light_from_custom(custom):
    """Светлая тема из тёмных цветов — когда своих цветов для неё не задали.

    Тот же оттенок фона, инвертированная светлота; акцент сохраняет оттенок.
    """
    custom = custom or {}
    bg = str(custom.get('bg') or '#171718')
    text = str(custom.get('text') or '#F3F1EF')
    accent = str(custom.get('accent') or '#FF5C4B')
    for value in (bg, text, accent):
        hex_to_rgb(value)
    h, s, _ = rgb_to_hsl(bg)
    light_bg = hsl_to_hex(h, max(0.04, s * 0.35), 0.96)
    light_surface = hsl_to_hex(h, max(0.04, s * 0.35), 0.92)
    acc_h, acc_s, _ = rgb_to_hsl(accent)
    light_accent = ensure_contrast(hsl_to_hex(acc_h, max(0.45, min(1.0, acc_s)), 0.38),
                                   light_bg, 4.5)
    light_text = hsl_to_hex(h, min(s * 0.6, 0.25), 0.10)
    return {
        'bg': light_bg,
        'surface': light_surface,
        'raised': hsl_to_hex(h, max(0.04, s * 0.35), 0.86),
        'hairline': hsl_to_hex(h, max(0.04, s * 0.30), 0.82),
        'text': light_text,
        'muted': hsl_to_hex(h, min(s * 0.4, 0.18), 0.38),
        'accent': light_accent,
        'accent-ink': ensure_contrast(hsl_to_hex(acc_h, rgb_to_hsl(light_accent)[1], 0.32),
                                      light_surface, 4.5),
        'accent-hover': hsl_to_hex(acc_h, rgb_to_hsl(light_accent)[1], 0.30),
        'accent-active': hsl_to_hex(acc_h, rgb_to_hsl(light_accent)[1], 0.24),
        'on-accent': best_on(light_accent),
        'error': hsl_to_hex(acc_h, 0.65, 0.36),
        'text-soft': hsl_to_hex(h, min(s * 0.5, 0.2), 0.22),
        'placeholder': hsl_to_hex(h, min(s * 0.4, 0.18), 0.44),
        'field-border': hsl_to_hex(h, max(0.05, s * 0.3), 0.52),
        'focus-ring': 'rgba(%d, %d, %d, 0.16)' % hex_to_rgb(light_accent),
    }


def palette_from_custom(custom, custom_light=None):
    """Своя палитра: тёмная из custom, светлая — из custom_light или авто."""
    dark = tokens_from_base(custom, 'dark')
    if custom_light:
        light = tokens_from_base(custom_light, 'light')
    else:
        light = derive_light_from_custom(custom)
    return {'dark': dark, 'light': light}


def find_preset(site, preset_id):
    """Свои палитры, сохранённые в админке: brand.presets -> запись по id."""
    for item in (site.get('brand') or {}).get('presets') or []:
        if isinstance(item, dict) and str(item.get('id')) == str(preset_id):
            return item
    return None


def palette_key_valid(key):
    return key == 'custom' or key in PALETTES or str(key).startswith('preset:')


def tokens_for(site, key, scheme):
    """Токены темы `scheme` по ключу палитры: встроенная, своя или пресет."""
    brand = site.get('brand') or {}
    key = str(key or '').strip()
    if key == 'custom':
        if scheme == 'dark':
            return tokens_from_base(brand.get('custom') or {}, 'dark')
        if brand.get('customLight'):
            return tokens_from_base(brand.get('customLight'), 'light')
        return derive_light_from_custom(brand.get('custom') or {})
    if key.startswith('preset:'):
        preset = find_preset(site, key.split(':', 1)[1])
        if not preset:
            raise SystemExit('brand: палитра %r не найдена в brand.presets' % key)
        if scheme == 'dark':
            dark_tokens = tokens_from_base(preset.get('custom') or {}, 'dark')
            snapshot = preset.get('tokens')
            if isinstance(snapshot, dict):
                dark_tokens.update({k: str(snapshot[k]) for k in TOKEN_ORDER
                                    if snapshot.get(k)})
            return dark_tokens
        light_tokens = preset.get('light')
        if isinstance(light_tokens, dict) and all(light_tokens.get(k) for k in TOKEN_ORDER):
            return {k: str(light_tokens[k]) for k in TOKEN_ORDER}
        if preset.get('customLight'):
            return tokens_from_base(preset['customLight'], 'light')
        return palette_from_custom(preset.get('custom') or {})['light']
    if key not in PALETTES:
        raise SystemExit('brand: неизвестная палитра %r (есть: %s, custom, preset:<id>)'
                         % (key, ', '.join(PALETTES)))
    data = PALETTES[key]
    if 'base' in data:
        # Схема задана четырьмя цветами: акцент держим глубоким (3:1), текст
        # на кнопке подбираем по контрасту
        return tokens_from_base(data['base'][scheme], scheme, min_accent=3.0)
    return {k: data[scheme][k] for k in TOKEN_ORDER}


def resolve_palette(site):
    """Тёмная и светлая темы выбираются отдельно.

    brand.paletteDark / brand.paletteLight — ключи (bone, graphite, …, custom,
    preset:<id>). Для старых данных без новых полей работает brand.palette,
    а если светлая не задана — считается из тёмной, как раньше.
    """
    b = site.get('brand') or {}
    legacy = b.get('palette') or 'bone'
    dark_key = b.get('paletteDark') or legacy
    light_key = b.get('paletteLight') or ''
    dark = tokens_for(site, dark_key, 'dark')
    if light_key:
        light = tokens_for(site, light_key, 'light')
    else:
        light = tokens_for(site, dark_key, 'light')
    return {'dark': dark, 'light': light}


def resolve_palette_keys(site):
    b = site.get('brand') or {}
    legacy = b.get('palette') or 'bone'
    return (b.get('paletteDark') or legacy), (b.get('paletteLight') or '')


def brand_ctx(site):
    b = site.get('brand') or {}
    validate_presets(b)
    palette = resolve_palette(site)
    dark_key, light_key = resolve_palette_keys(site)
    fonts = resolve_fonts(site)
    try:
        height = int(b.get('logoHeight') or 40)
    except (TypeError, ValueError):
        raise SystemExit('brand.logoHeight: нужно число')
    height = max(24, min(96, height))
    return {
        'palette': {'dark': dark_key, 'light': light_key or dark_key},
        'palette_data': palette,
        'fonts': fonts,
        'logo_light': str(b.get('logoLight') or ''),
        'logo_dark': str(b.get('logoDark') or ''),
        'logo_w': int(b.get('logoW') or 0),
        'logo_h': int(b.get('logoH') or 0),
        'logo_height': height,
        'show_name': bool(b.get('showName', True)),
    }


def resolve_fonts(site):
    b = site.get('brand') or {}
    key = b.get('fonts') or 'sport'
    catalog = font_catalog_names()
    if key == 'custom':
        display = str(b.get('displayFont') or '')
        text = str(b.get('textFont') or '')
        for name, role in ((display, 'заголовков'), (text, 'текста')):
            if name not in catalog:
                raise SystemExit('brand: шрифт %s "%s" не найден в assets/fonts'
                                 % (role, name))
        return {'key': 'custom', 'display': display, 'text': text}
    if key not in FONT_PRESETS:
        raise SystemExit('brand.fonts: неизвестный набор шрифтов %r (есть: %s, custom)'
                         % (key, ', '.join(FONT_PRESETS)))
    preset = FONT_PRESETS[key]
    for name in (preset['display'], preset['text']):
        if name not in catalog:
            raise SystemExit('brand: шрифт "%s" не найден в assets/fonts' % name)
    return {'key': key, 'display': preset['display'], 'text': preset['text']}


def validate_presets(brand):
    """Проверить свои палитры: id уникален, название не пустое, цвета hex."""
    presets = brand.get('presets') or []
    if not isinstance(presets, list):
        raise SystemExit('brand.presets: нужен список')
    seen = set()
    for item in presets:
        if not isinstance(item, dict):
            raise SystemExit('brand.presets: каждая палитра — объект')
        pid = str(item.get('id') or '').strip()
        if not pid or pid in seen:
            raise SystemExit('brand.presets: пустой или повторяющийся id %r' % pid)
        seen.add(pid)
        if not str(item.get('title') or '').strip():
            raise SystemExit('brand.presets: у пресета %s нет названия' % pid)
        custom = item.get('custom') or {}
        for key in ('bg', 'surface', 'text', 'accent'):
            hex_to_rgb(custom.get(key))
        custom_light = item.get('customLight')
        if custom_light is not None:
            for key in ('bg', 'surface', 'text', 'accent'):
                hex_to_rgb((custom_light or {}).get(key))
        light_tokens = item.get('light')
        if light_tokens is not None:
            if not isinstance(light_tokens, dict):
                raise SystemExit('brand.presets: light у %s должен быть объектом' % pid)
            for key in TOKEN_ORDER:
                if not light_tokens.get(key):
                    raise SystemExit('brand.presets: у %s в light нет %s' % (pid, key))


def validate_brand_colors(brand):
    """Цвета своих палитр: обе темы — по четыре hex."""
    for field, label in (('custom', 'своя палитра'), ('customLight', 'своя светлая тема')):
        value = brand.get(field)
        if value is None:
            continue
        if not isinstance(value, dict):
            raise SystemExit('brand.%s: нужен объект из четырёх цветов' % field)
        for key in ('bg', 'surface', 'text', 'accent'):
            hex_to_rgb(value.get(key))
    for field, label in (('paletteDark', 'тёмная тема'), ('paletteLight', 'светлая тема')):
        value = brand.get(field)
        if value and not palette_key_valid(value):
            raise SystemExit('brand.%s: неизвестная палитра %r' % (field, value))


def rgba(hex_color, alpha):
    r, g, b = hex_to_rgb(hex_color)
    return 'rgba(%d, %d, %d, %s)' % (r, g, b, alpha)


TOKEN_ORDER = ['bg', 'surface', 'raised', 'hairline', 'text', 'muted', 'accent',
               'accent-ink', 'accent-hover', 'accent-active', 'on-accent', 'error',
               'text-soft', 'placeholder', 'field-border', 'focus-ring']


def theme_css(site):
    """CSS-переменные темы (без @font-face) — общий для сборки и предпросмотра."""
    x = brand_ctx(site)
    dark = x['palette_data']['dark']
    light = x['palette_data']['light']

    def block(tokens, selector, scheme):
        lines = ['  %s {' % selector, '    color-scheme: %s;' % scheme]
        for key in TOKEN_ORDER:
            lines.append('    --%s: %s;' % (key, tokens[key]))
        lines.append('  }')
        return '\n'.join(lines)

    extra = [
        '  :root {',
        "    --font-display: '%s', 'Arial Narrow', sans-serif;" % x['fonts']['display'],
        "    --font-text: '%s', 'Segoe UI', sans-serif;" % x['fonts']['text'],
        "    --font-mono: '%s', 'Consolas', monospace;" % MONO_FONT,
        '    --container: 1200px;',
        '    --radius-sm: 2px; --radius: 12px; --radius-pill: 2px;',
        '    --logo-height: %dpx;' % x['logo_height'],
        '  }',
        '  [data-theme="light"] .header { background: %s; }' % rgba(light['bg'], '0.92'),
    ]
    return '\n'.join([block(dark, ':root', 'dark'), '', block(light, '[data-theme="light"]', 'light'),
                       ''] + extra)


def render_themecss(site):
    return theme_css(site)


def font_faces_css(families):
    """@font-face для указанных семейств из манифеста."""
    manifest = load_fonts_manifest()
    out = []
    for family in families:
        data = manifest.get(family)
        if not data:
            raise SystemExit('нет файлов шрифта %r в assets/fonts/manifest.json' % family)
        for item in data['files']:
            rng = UNICODE_RANGES.get(item['subset'], '')
            out.append(
                "  @font-face {\n"
                "    font-family: '%s';\n"
                "    src: url('assets/fonts/%s') format('woff2');\n"
                "    font-weight: %s;\n"
                "    font-style: normal;\n"
                "    font-display: swap;\n"
                "    unicode-range: %s;\n"
                "  }" % (family, item['file'], item['weights'], rng))
    return '\n'.join(out)


def render_font_faces(site):
    x = brand_ctx(site)
    families = []
    for family in (x['fonts']['display'], x['fonts']['text'], MONO_FONT):
        if family not in families:
            families.append(family)
    return font_faces_css(families)


def render_admin_fonts():
    """Все шрифты для предпросмотра в админке (admin/fonts-admin.css)."""
    manifest = load_fonts_manifest()
    out = ['/* Админка: все шрифты для выбора. Сгенерировано build.py. */']
    for family, data in manifest.items():
        for item in data['files']:
            rng = UNICODE_RANGES.get(item['subset'], '')
            out.append(
                "@font-face {\n"
                "  font-family: '%s';\n"
                "  src: url('../assets/fonts/%s') format('woff2');\n"
                "  font-weight: %s;\n"
                "  font-style: normal;\n"
                "  font-display: swap;\n"
                "  unicode-range: %s;\n"
                "}" % (family, item['file'], item['weights'], rng))
    return '\n'.join(out)


def render_font_preload(site):
    x = brand_ctx(site)
    manifest = load_fonts_manifest()
    links = []
    for family in (x['fonts']['display'], x['fonts']['text']):
        data = manifest.get(family)
        if not data:
            continue
        cyr = next((f for f in data['files'] if f['subset'] == 'cyrillic'), data['files'][0])
        links.append('  <link rel="preload" href="assets/fonts/%s" as="font" '
                     'type="font/woff2" crossorigin />' % cyr['file'])
    return '\n'.join(links)


def render_logo(site, where='header'):
    x = brand_ctx(site)
    name = 'DYNAMITE GYM'
    if not (x['logo_light'] or x['logo_dark']):
        return '      <span class="logo-mark" aria-hidden="true"></span>\n' \
               '      <span class="logo-text">%s</span>' % name
    attrs = ''
    if x['logo_w'] and x['logo_h']:
        attrs = ' width="%d" height="%d"' % (x['logo_w'], x['logo_h'])
    parts = []
    if x['logo_dark']:
        parts.append('<img class="logo-img logo-img--on-dark" src="%s" alt="%s"%s>'
                     % (html.escape(x['logo_dark'], quote=True), name, attrs))
    if x['logo_light']:
        hidden = ' aria-hidden="true"' if x['logo_dark'] else ''
        parts.append('<img class="logo-img logo-img--on-light" src="%s" alt="%s"%s%s>'
                     % (html.escape(x['logo_light'], quote=True), name, attrs, hidden))
    if x['show_name'] and where == 'header':
        parts.append('<span class="logo-text">%s</span>' % name)
    indent = '      '
    return '\n'.join(indent + p for p in parts)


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
    divider_done = False
    for item in need('about', 'карточки «Зал»'):
        if item.get('title') == 'Бокс' and not divider_done:
            about.append('          <li class="about-divider"><span>Доп услуги</span></li>')
            divider_done = True
        about.append('          <li>\n'
                     '            <span class="about-num">' + esc(item.get('num', '')) + '</span>\n'
                     '            <div><b>' + esc(item.get('title', '')) + '</b><p>'
                     + esc(item.get('desc', '')) + '</p></div>\n'
                     '          </li>')

    programs = '\n'.join(card('program', item, '      ') for item in need('programs', 'программы'))
    why = '\n'.join(card('why', item, '      ') for item in need('why', 'почему мы'))
    dirs = '\n'.join('            <option>%s</option>' % esc(x) for x in need('dirs', 'направления'))

    return {
        'ticker': ticker_line,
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
        value = html.escape(str(texts[key]), quote=True)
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
    first = esc((site.get('schedule') or {}).get('firstColumn') or 'День')
    head = '          <tr><th scope="col">%s</th>%s</tr>' % (first, ''.join(
        '<th scope="col">%s</th>' % esc(col['title']) for col in columns))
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
    hours_text = str(c.get('hoursText') or '').strip()
    hours_short = hours_text or ('Ежедневно ' + hours)
    specs = [{
        '@type': 'OpeningHoursSpecification',
        'dayOfWeek': spec.get('days') or [],
        'opens': str(spec.get('opens') or '').strip(),
        'closes': str(spec.get('closes') or '').strip(),
    } for spec in (c.get('openingHours') or []) if spec.get('days')]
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
        'noteLower': (note if note[:2].isupper() else note[:1].lower() + note[1:]) if note else '',
        'hours': hours,
        'hoursShort': hours_short,
        'specs': specs,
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


def json_ld(data):
    """JSON для <script type="application/ld+json"> без вылета из тега.

    json.dumps не трогает '<', '>' и '&' — строка '</script>' в тексте вопроса
    закрыла бы тег и открыла дорогу XSS. Поэтому экранируем угловые скобки как юникод.
    """
    text = json.dumps(data, ensure_ascii=False, indent=2)
    return (text.replace('<', '\\u003c').replace('>', '\\u003e')
                .replace('&', '\\u0026')
                .replace('\u2028', '\\u2028').replace('\u2029', '\\u2029'))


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
        return m.group(1) + json_ld(data) + m.group(3)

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
        if x.get('specs'):
            specs = x['specs']
        else:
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
    """Разложить данные контактов по маркерам index.html.

    В HTML подставляем только экранированные значения: город, адрес, примечание
    и подпись телефона приходят из админки, и голый '<' в них — это XSS.
    В JS-блок значения кладём через json.dumps, чтобы кавычки не рвали скрипт.
    """
    x = contact_ctx(site)
    hx = {key: esc(value) for key, value in x.items()}
    jsx = {
        'digits': json.dumps(x['digits']),
        'open': json.dumps(x['open']),
        'close': json.dumps(x['close']),
        'hours': json.dumps(x['hours']),
    }
    blocks = [
        ('telhead', '    <a class="head-phone" href="tel:{href}">{display}</a>'.format(**hx), 'html'),
        ('telmenu', '  <a class="mm-phone" href="tel:{href}">{display}</a>'.format(**hx), 'html'),
        ('telbar', '  <a class="m-bar__call" href="tel:{href}" aria-label="Позвонить в зал">'.format(**hx), 'html'),
        ('heroeyebrow', '      <p class="hero-meta">{addressFull} · {hoursShort}</p>'.format(**hx), 'html'),
                ('contacts', CONTACTS_INFO.format(**dict(hx, **_contact_texts(site),
                                                          telegramChip=_telegram_chip(site))), 'html'),
        ('leadtel', '          <a href="tel:{href}">{display}</a>'.format(**hx), 'html'),
        ('leadok', '          <p id="leadOkText">Перезвоним в течение 30 минут в часы работы зала ({hours}).</p>'.format(**hx), 'html'),
        ('jscontact', "  const PHONE = {digits}\n"
                      "  const HOURS = {{ open: {open}, close: {close}, range: {hours} }}".format(**jsx), 'js'),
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


def _telegram_chip(site):
    tg = str((site.get('contacts') or {}).get('telegram') or '').strip().lstrip('@')
    if not tg:
        return ''
    return ('<a class="chip" href="https://t.me/%s" target="_blank" rel="noopener">Telegram</a>'
            % esc(tg))


def schema_street(x):
    """Улица для JSON-LD: адрес плюс примечание со строчной буквы."""
    return x['address'] if not x['noteLower'] else '%s, %s' % (x['address'], x['noteLower'])


def js_string(value):
    """Строка для вставки внутрь JSON/JS без выхода из кавычек и из <script>."""
    text = json.dumps(str(value), ensure_ascii=False)[1:-1]
    return (text.replace('<', '\\u003c').replace('>', '\\u003e')
                .replace('&', '\\u0026'))


def trainer_extra(t):
    """Необязательные поля карточки тренера: списки и текст с проверкой."""
    def as_list(value, label):
        if value in (None, ''):
            return []
        if not isinstance(value, list):
            raise SystemExit('trainers.json: %s у %r должен быть списком'
                             % (label, t.get('slug')))
        items = []
        for item in value:
            text = str(item).strip()
            if not text:
                continue
            if len(text) > 120:
                raise SystemExit('trainers.json: %s у %r — строка длиннее 120 символов'
                                 % (label, t.get('slug')))
            items.append(text)
        return items

    profile = as_list(t.get('profile'), 'profile')
    specs = as_list(t.get('specializations'), 'specializations')
    bio = str(t.get('bio') or '').strip()
    if len(bio) > 4000:
        raise SystemExit('trainers.json: bio у %r длиннее 4000 символов' % t.get('slug'))
    def handle(value, label):
        text = str(value or '').strip()
        if not text:
            return ''
        text = re.sub(r'^https?://(www\.)?(t\.me|instagram\.com|inst\.)/?', '', text)
        text = text.strip().lstrip('@').strip('/')
        if not re.match(r'^[A-Za-z0-9_.]{2,40}$', text):
            raise SystemExit('trainers.json: %s у %r — только латиница, цифры, точка и _'
                             % (label, t.get('slug')))
        return text

    telegram = handle(t.get('telegram'), 'telegram')
    instagram = handle(t.get('instagram'), 'instagram')
    phone = re.sub(r'\D', '', str(t.get('phone') or ''))
    if phone:
        if len(phone) == 11 and phone[0] in '78':
            phone = '7' + phone[1:]
        elif len(phone) == 10:
            phone = '7' + phone
        if len(phone) != 11 or not phone.startswith('7'):
            raise SystemExit('trainers.json: телефон у %r — 10 или 11 цифр'
                             % t.get('slug'))
    reviews = []
    for item in t.get('reviews') or []:
        if not isinstance(item, dict):
            raise SystemExit('trainers.json: отзыв у %r должен быть объектом' % t.get('slug'))
        text = str(item.get('text') or '').strip()
        if not text:
            continue
        rating = item.get('rating') or 5
        try:
            rating = int(rating)
        except (TypeError, ValueError):
            raise SystemExit('trainers.json: оценка отзыва у %r — число 1..5' % t.get('slug'))
        if not 1 <= rating <= 5:
            raise SystemExit('trainers.json: оценка отзыва у %r вне 1..5' % t.get('slug'))
        reviews.append({
            'name': str(item.get('name') or 'Клиент').strip()[:60],
            'date': str(item.get('date') or '').strip()[:20],
            'rating': rating,
            'text': text[:1500],
        })
    return {
        'profile': profile,
        'specs': specs,
        'bio': bio,
        'tier': str(t.get('tier') or '').strip()[:80],
        'experience': str(t.get('experience') or '').strip()[:60],
        'education': str(t.get('education') or '').strip()[:600],
        'reviews': reviews,
        'telegram': telegram,
        'instagram': instagram,
        'phone': phone,
    }


def trainer_sections(t, x):
    """HTML-блоки страницы тренера: только заполненные."""
    extra = trainer_extra(t)
    facts = []
    if extra['experience']:
        facts.append(('Опыт работы', esc(extra['experience'])))
    if extra['education']:
        lines = [line.strip() for line in extra['education'].split('\n') if line.strip()]
        edu = ''.join('<span class="fact-line">%s</span>' % esc(line) for line in lines) \
            if lines else esc(extra['education'])
        facts.append(('Образование', edu))
    facts.append(('Клуб', '%s · %s' % (esc(x['city']), esc(x['address']))))
    facts_html = '<dl class="facts">' + ''.join(
        '<div class="fact"><dt>%s</dt><dd>%s</dd></div>' % item for item in facts) + '</dl>'

    bio_html = ''
    if extra['bio']:
        paragraphs = [p.strip() for p in re.split(r'\n\s*\n', extra['bio']) if p.strip()]
        body = ''.join('<p>%s</p>' % esc(p).replace('\n', '<br />') for p in paragraphs)
        bio_html = '<section class="bio"><h2>Биография</h2>%s</section>' % body

    profile_html = ''
    spec_html = ''
    if extra['profile'] or extra['specs']:
        chips = ('<div class="chips">'
                 + ''.join('<span class="chip">%s</span>' % esc(p) for p in extra['profile'])
                 + '</div>') if extra['profile'] else ''
        specs = ('<ul class="list">'
                 + ''.join('<li>%s</li>' % esc(s) for s in extra['specs'])
                 + '</ul>') if extra['specs'] else ''
        profile_html = ('<section class="specialties"><h2>Специализация и направления</h2>'
                        '<div class="specialties-grid">' + chips + specs + '</div></section>')

    if not (bio_html or profile_html or spec_html):
        bio_html = ('<section class="soon"><h2>О тренере</h2>'
                    '<p>Подробное описание скоро появится — уточните у администратора '
                    'или по телефону ниже.</p></section>')

    socials_html = ''
    links = []
    if extra.get('telegram'):
        links.append('<a class="btn btn-outline" href="https://t.me/%s" target="_blank" '
                     'rel="noopener">Telegram</a>' % extra['telegram'])
    if extra.get('instagram'):
        links.append('<a class="btn btn-outline" href="https://www.instagram.com/%s/" '
                     'target="_blank" rel="noopener">Instagram</a>' % extra['instagram'])
    phone = extra.get('phone') or ''
    if phone:
        shown = '+7 (%s) %s-%s-%s' % (phone[1:4], phone[4:7], phone[7:9], phone[9:11])
        links.insert(0, '<a class="btn btn-outline" href="tel:+%s">%s</a>' % (phone, shown))
    if links:
        socials_html = ('<section class="socials"><h2>Связаться с тренером</h2>'
                        '<div class="actions">' + ''.join(links) + '</div></section>')

    reviews_html = ''
    if extra['reviews']:
        cards = []
        for item in extra['reviews']:
            stars = '<span class="stars" aria-label="Оценка %d из 5">%s</span>' % (
                item['rating'], '★' * item['rating'])
            date = ('<span class="review-date">%s</span>' % esc(item['date'])) if item['date'] else ''
            cards.append('<div class="review"><div class="review-head">'
                         '<span class="review-name">%s</span>%s%s</div><p>%s</p></div>'
                         % (esc(item['name']), stars, date, esc(item['text'])))
        reviews_html = ('<section class="reviews-block"><h2>Отзывы о тренере</h2>'
                        '<div class="reviews">' + ''.join(cards) + '</div></section>')
    return extra, {
        'factsHtml': facts_html,
        'bioSection': bio_html,
        'profileSection': profile_html,
        'specSection': spec_html,
        'reviewsSection': reviews_html,
        'socialsSection': socials_html,
    }


def trainer_values(t, x, site):
    """Значения для content/trainer-page.tpl: тренер + контакты + тема."""
    extra, sections = trainer_sections(t, x)
    brand = brand_ctx(site)
    role = extra['tier'] or str(t.get('role') or 'Тренер')
    bio_short = re.sub(r'\s+', ' ', extra['bio'])[:160].strip()
    meta = ('%s — тренер Dynamite Gym на Ямашева, 71А в Казани. %s'
            % (t['name'], bio_short or 'Записаться на тренировку: ' + x['display']))
    if extra['profile']:
        meta = '%s · %s' % (meta, ', '.join(extra['profile']))
    person = {
        '@context': 'https://schema.org',
        '@type': 'Person',
        'name': t['name'],
        'jobTitle': role,
        'image': 'https://karpovai9696-spec.github.io/dinamit-gym/assets/trainers/%s.webp' % t['slug'],
        'url': 'https://karpovai9696-spec.github.io/dinamit-gym/trainer-%s.html' % t['slug'],
        'worksFor': {
            '@type': 'HealthClub',
            'name': 'Dynamite Gym',
            'telephone': x['schemaPhone'],
            'address': {'@type': 'PostalAddress', 'streetAddress': schema_street(x),
                        'addressLocality': 'Казань', 'addressCountry': 'RU'},
        },
    }
    if extra['experience']:
        person['description'] = 'Опыт работы: %s' % extra['experience']
    if extra['specs']:
        person['knowsAbout'] = extra['specs']
    breadcrumbs = {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Главная',
             'item': 'https://karpovai9696-spec.github.io/dinamit-gym/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Тренеры',
             'item': 'https://karpovai9696-spec.github.io/dinamit-gym/#coaches'},
            {'@type': 'ListItem', 'position': 3, 'name': t['name'],
             'item': 'https://karpovai9696-spec.github.io/dinamit-gym/trainer-%s.html' % t['slug']},
        ],
    }
    photo_extra = '' if trainer_has_photo(t) else ' photo--empty'
    values = {
        'photoHtml': '<div class="photo%s">%s</div>' % (
            photo_extra, trainer_photo_inner(t, eager=True)),
        'socialsSection': sections.get('socialsSection', ''),
        'name': esc(t['name']),
        'slug': html.escape(t['slug'], quote=True),
        'tierLine': esc(role),
        'metaDescription': esc(meta),
        'ogDescription': esc(meta[:190]),
        'phoneDisplay': esc(x['display']),
        'phoneHref': x['href'],
        'whatsapp': x['wa'],
        'addressFull': '%s, %s' % (esc(x['city']), esc(x['address'])),
        'hoursLine': esc(x['hoursShort'].lower()),
        'footer': esc('Dynamite Gym · %s, %s · %s' % (x['city'], x['address'], x['hoursShort'])),
        'logo': render_logo(site, 'header'),
        'fontpreload': render_font_preload(site),
        'fontfaces': render_font_faces(site),
        'themecss': render_themecss(site),
        'personLd': json_ld(person),
        'breadcrumbsLd': json_ld(breadcrumbs),
    }
    values.update(sections)
    return values


def render_trainer_pages(trainers, site):
    """Страницы тренеров: {имя файла: содержимое} только для published."""
    x = contact_ctx(site)
    with open(TRAINER_TPL, encoding='utf-8') as f:
        tpl = string.Template(f.read())
    pages = {}
    for t in trainers:
        if not trainer_visible(t):
            continue
        slug = str(t.get('slug', '')).strip()
        if not SLUG_RE.match(slug):
            raise SystemExit('trainers.json: slug %r не годится для имени файла' % slug)
        text = tpl.substitute(trainer_values(t, x, site))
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


# ---------- юридические страницы ----------

LEGAL_BASE = 'https://karpovai9696-spec.github.io/dinamit-gym'
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')


def legal_ctx(site):
    """Реквизиты оператора и контакты для политик. Проверяет формат даты."""
    L = site.get('legal') or {}
    operator = str(L.get('operator') or '').strip() or 'Dynamite Gym'
    email = str(L.get('email') or '').strip()
    inn = str(L.get('inn') or '').strip()
    ogrn = str(L.get('ogrn') or '').strip()
    updated = str(L.get('updated') or '').strip()
    if not DATE_RE.match(updated):
        raise SystemExit('legal.updated: нужна дата вида 2026-11-29, получили %r' % updated)
    year, month, day = updated.split('-')
    updated_human = '%s.%s.%s' % (day, month, year)
    if email and '@' not in email:
        raise SystemExit('legal.email: не похоже на адрес — %r' % email)
    x = contact_ctx(site)
    digits = x['digits']
    phone = '+%s (%s) %s-%s-%s' % (digits[0], digits[1:4], digits[4:7], digits[7:9], digits[9:11])
    parts = ['Оператор: <b>%s</b>' % esc(operator)]
    if inn:
        parts.append('ИНН %s' % esc(inn))
    if ogrn:
        parts.append('ОГРН %s' % esc(ogrn))
    parts.append('адрес: г. %s, %s' % (esc(x['city']), esc(x['address'])))
    contacts = [phone]
    if email:
        contacts.append(esc(email))
    return {
        'operator': esc(operator),
        'operatorPlain': operator,
        'email': esc(email),
        'emailPlain': email,
        'inn': esc(inn),
        'ogrn': esc(ogrn),
        'updated': updated_human,
        'operatorLine': ', '.join(parts),
        'contactsLine': 'Связаться: ' + ' · '.join(contacts) + ' · ' + esc(x['hoursShort'].lower()),
        'phone': phone,
        'phoneHref': 'tel:+%s' % digits,
        'whatsapp': x['wa'],
        'city': esc(x['city']),
        'address': esc(x['address']),
        'addressFull': '%s, %s' % (esc(x['city']), esc(x['address'])),
    }


def privacy_body(ctx):
    return f"""
    <p>Эта Политика объясняет, какие персональные данные собирает сайт фитнес-центра
      «Dynamite Gym», зачем они нужны, кому передаются и как их удалить. Мы обрабатываем
      данные в соответствии с Федеральным законом № 152-ФЗ «О персональных данных».</p>

    <h2>1. Кто обрабатывает данные</h2>
    <p>Оператор: <b>{ctx['operatorPlain']}</b>, адрес: {ctx['addressFull']}.
      Телефон: <a href="{ctx['phoneHref']}">{ctx['phone']}</a>.
      {' Почта: <a href="mailto:' + ctx['emailPlain'] + '">' + ctx['emailPlain'] + '</a>.' if ctx['emailPlain'] else ''}</p>

    <h2>2. Какие данные мы получаем</h2>
    <ul>
      <li><b>Из формы записи:</b> имя, телефон, выбранное направление, отметка о согласии
        и время отправки. Без имени и телефона мы не сможем записать вас на тренировку.</li>
      <li><b>Из переписки в WhatsApp:</b> данные, которые вы сами сообщаете (имя, телефон,
        удобное время, вопросы).</li>
      <li><b>Технические данные:</b> IP-адрес, тип браузера, время обращения — в журналах
        сервера, чтобы сайт работал и был защищён от атак.</li>
      <li><b>Cookie и локальное хранилище браузера:</b> выбранная тема оформления и отметка
        о согласии с этим уведомлением. Подробнее — в <a href="cookies.html">политике cookie</a>.</li>
    </ul>

    <h2>3. Зачем мы обрабатываем данные</h2>
    <ul>
      <li>записать вас на тренировку и перезвонить, чтобы подтвердить время;</li>
      <li>ответить на вопрос, который вы задали через форму, телефон или WhatsApp;</li>
      <li>обеспечить работу сайта: запомнить тему оформления, защитить от спама и атак;</li>
      <li>выполнить требования закона, если они к нам применятся.</li>
    </ul>
    <p>Мы не используем данные для рекламных рассылок без отдельного согласия, не продаём
      их и не передаём третьим лицам для их собственных целей.</p>

    <h2>4. На каком основании</h2>
    <p>Основание обработки — ваше согласие (п. 1 ч. 1 ст. 6 152-ФЗ), которое вы даёте,
      отправляя форму с отметкой «Согласен с политикой», и обращение к нам по телефону
      или в WhatsApp. Согласие можно отозвать в любой момент — контакты в разделе 7.</p>

    <h2>5. Кому и куда передаются данные</h2>
    <ul>
      <li><b>WhatsApp (Meta):</b> если вы отправляете заявку через WhatsApp, данные идут
        через этот сервис и подчиняются его правилам.</li>
      <li><b>Хостинг сайта (GitHub Pages):</b> страницы сайта размещены там; при открытии
        страницы сервис видит обычные технические данные запроса.</li>
      <li><b>Собственный сервер:</b> заявка с сайта попадает на наш сервер, доступ к ней
        есть только у администратора.</li>
    </ul>
    <p>За пределы России данные могут передаваться только в объёме, необходимом для работы
      этих сервисов; мы не размещаем базы клиентов за рубежом.</p>

    <h2>6. Сколько храним</h2>
    <ul>
      <li>заявки — пока они нужны для записи и не дольше 12 месяцев с последнего контакта;</li>
      <li>технические журналы — не дольше 3 месяцев;</li>
      <li>cookie и локальное хранилище — до очистки в браузере или до отзыва согласия.</li>
    </ul>

    <h2>7. Ваши права</h2>
    <p>Вы можете узнать, какие данные о вас есть, потребовать их уточнить, заблокировать
      или удалить, отозвать согласие. Напишите{' на почту <a href="mailto:' + ctx['emailPlain'] + '">' + ctx['emailPlain'] + '</a> или' if ctx['emailPlain'] else ''}
      позвоните по номеру <a href="{ctx['phoneHref']}">{ctx['phone']}</a>, либо напишите
      в <a href="{ctx['whatsapp']}" target="_blank" rel="noopener">WhatsApp</a>.
      Ответим в течение 10 рабочих дней. После отзыва согласия мы удаляем данные, если
      нет законных оснований их хранить.</p>

    <h2>8. Как защищаем</h2>
    <p>Сайт работает по HTTPS, панель управления закрыта паролем и токеном, сервер не
      кэширует ответы с данными. Доступ к заявкам есть только у сотрудника, который
      записывает на тренировки.</p>

    <h2>9. Изменения политики</h2>
    <p>Если меняется состав данных или сервисы, обновляем эту страницу и дату в начале.
      Новая редакция действует с момента публикации.</p>"""


def cookies_body(ctx):
    return f"""
    <p>Здесь — что сайт «Dynamite Gym» хранит в вашем браузере и зачем. Мы не ставим
      рекламные трекеры и не используем системы веб-аналитики.</p>

    <h2>1. Что такое cookie и localStorage</h2>
    <p>Cookie — небольшие файлы, которые сайт сохраняет в браузере. LocalStorage — похожее
      хранилище внутри браузера. Они нужны, чтобы сайт помнил ваши настройки.</p>

    <h2>2. Что сохраняет этот сайт</h2>
    <table>
      <tr><th>Имя</th><th>Где</th><th>Зачем</th><th>Срок</th></tr>
      <tr><td><code>dinamit-theme</code></td><td>localStorage</td>
          <td>Запоминает тёмную или светлую тему</td><td>до очистки браузера</td></tr>
      <tr><td><code>dg_cookie_ok</code></td><td>localStorage</td>
          <td>Отметка, что вы согласились с уведомлением о cookie</td><td>до очистки браузера</td></tr>
    </table>
    <p>В админке сайта есть технические записи (<code>dg_token</code>, <code>dg_api</code>) —
      они нужны только сотрудникам для входа и на страницах сайта не используются.</p>

    <h2>3. Сторонние сервисы</h2>
    <ul>
      <li><b>Карта на странице контактов</b> — встроена рамкой, сервис карт может ставить
        свои cookie. Если не хотите, заблокируйте сторонние фреймы или откройте адрес
        отдельно.</li>
      <li><b>WhatsApp</b> — открывается по ссылке в новой вкладке, свои cookie ставит уже
        сам сервис WhatsApp.</li>
    </ul>
    <p>Других внешних сервисов (аналитика, реклама, соцсети) на сайте нет. Шрифты и все
      файлы загружаются с нашего же сайта.</p>

    <h2>4. Как отказаться</h2>
    <p>Cookie можно удалить и запретить в настройках браузера (раздел «Конфиденциальность»).
      Сайт продолжит работать, но перестанет запоминать тему оформления и вашу отметку о
      согласии — уведомление появится снова.</p>

    <h2>5. Вопросы</h2>
    <p>Напишите{' на почту <a href="mailto:' + ctx['emailPlain'] + '">' + ctx['emailPlain'] + '</a> или' if ctx['emailPlain'] else ''}
      позвоните: <a href="{ctx['phoneHref']}">{ctx['phone']}</a>.</p>"""


def render_legal_pages(site):
    """privacy.html и cookies.html из одного шаблона."""
    ctx = legal_ctx(site)
    with open(os.path.join(ROOT, 'content', 'legal-page.tpl'), encoding='utf-8') as f:
        tpl = string.Template(f.read())
    pages = {}
    for slug, title, description, body in (
        ('privacy.html', 'Политика обработки персональных данных',
         'Какие данные собирает сайт Dynamite Gym, зачем, кому передаются и как отозвать согласие.',
         privacy_body(ctx)),
        ('cookies.html', 'Политика cookie',
         'Какие cookie и данные браузера использует сайт Dynamite Gym и как от них отказаться.',
         cookies_body(ctx)),
    ):
        pages[slug] = tpl.substitute({
            'title': title,
            'description': description,
            'canonical': LEGAL_BASE + '/' + slug,
            'updated': ctx['updated'],
            'body': body,
            'operatorLine': ctx['operatorLine'],
            'contactsLine': ctx['contactsLine'],
        })
    return pages


def render_sitemap(site, trainers):
    """sitemap.xml: главная, страницы тренеров, юридические."""
    ctx = legal_ctx(site)
    legal_date = '-'.join(reversed(ctx['updated'].split('.')))
    urls = [(LEGAL_BASE + '/', '')]
    for t in trainers:
        if trainer_visible(t):
            urls.append((LEGAL_BASE + '/trainer-%s.html' % t['slug'], ''))
    urls.append((LEGAL_BASE + '/privacy.html', legal_date))
    urls.append((LEGAL_BASE + '/cookies.html', legal_date))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod in urls:
        lines.append('  <url>')
        lines.append('    <loc>%s</loc>' % loc)
        if lastmod:
            lines.append('    <lastmod>%s</lastmod>' % lastmod)
        lines.append('  </url>')
    lines.append('</urlset>')
    return '\n'.join(lines) + '\n'


def render_robots():
    return ('User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % LEGAL_BASE)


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
    out = replace_block(out, 'pricesextra', render_prices_extra(site))
    out = replace_block(out, 'priceskids', render_prices_kids(site))
    out = replace_block(out, 'faq', render_faq(site.get('faq', [])))
    out = replace_block(out, 'fontpreload', render_font_preload(site))
    out = replace_block(out, 'fontfaces', render_font_faces(site), style='js')
    out = replace_block(out, 'themecss', render_themecss(site), style='js')
    out = replace_block(out, 'logo', render_logo(site, 'header'))
    out = replace_block(out, 'footerlogo', render_logo(site, 'footer'))
    blocks = render_blocks(site)
    blocks.pop('ticker', None)   # бегущую строку убрали из макета
    blocks.pop('programitems', None)  # блок «программы» заменён расписанием
    for key, payload in blocks.items():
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

    legal_pages = render_legal_pages(site)
    legal_diff = sorted(n for n, text in legal_pages.items() if read_page(n) != text)
    sitemap = render_sitemap(site, trainers)
    sitemap_diff = read_page('sitemap.xml') != sitemap
    robots = render_robots()
    robots_diff = read_page('robots.txt') != robots

    visible = [t for t in trainers if trainer_visible(t)]
    print(f'тренеров: {len(visible)} на сайте из {len(trainers)}, '
          f'страниц тренеров: {len(pages)}, '
          f'тарифов: {len(site.get("prices", []))}, вопросов: {len(site.get("faq", []))}')
    print(f'index.html: {"расходится с JSON" if index_changed else "совпадает с JSON"}')
    print('юридические страницы: ' + ('расходятся: ' + ', '.join(legal_diff) if legal_diff
                                     else 'совпадают'))
    print('sitemap.xml/robots.txt: ' + ('расходятся' if (sitemap_diff or robots_diff)
                                        else 'совпадают'))
    for name in page_diff:
        print('  страница изменится:', name)
    for name in stale:
        print('  лишняя страница (тренер снят с публикации?):', name)

    if args.check:
        return 1 if (index_changed or page_diff or stale or legal_diff
                     or sitemap_diff or robots_diff) else 0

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
        for name in legal_diff:
            with open(os.path.join(ROOT, name), 'w', encoding='utf-8') as f:
                f.write(legal_pages[name])
            print('записана страница:', name)
        if sitemap_diff:
            with open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8') as f:
                f.write(sitemap)
            print('sitemap.xml записан')
        if robots_diff:
            with open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8') as f:
                f.write(robots)
            print('robots.txt записан')
    else:
        print('dry run. Для записи добавь --apply')
    if args.apply:
        admin_css = os.path.join(ROOT, 'admin', 'fonts-admin.css')
        content = render_admin_fonts() + '\n'
        old_css = ''
        if os.path.isfile(admin_css):
            with open(admin_css, encoding='utf-8') as f:
                old_css = f.read()
        if old_css != content:
            with open(admin_css, 'w', encoding='utf-8') as f:
                f.write(content)
            print('admin/fonts-admin.css записан')
        print('итого страниц записано:', wrote)
    return 0


if __name__ == '__main__':
    sys.exit(main())
