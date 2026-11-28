# -*- coding: utf-8 -*-
"""Сборка страниц из content/*.json по маркерам.

Запуск:  python build.py            # показать, что изменится
         python build.py --apply    # записать index.html
         python build.py --check    # только проверить (exit 1, если есть диффы)

Маркеры в index.html:
    <!--c:coaches:start-->  …  <!--c:coaches:end-->   (тренеры)
    <!--c:prices:start-->   …  <!--c:prices:end-->    (цены)
    <!--c:faq:start-->      …  <!--c:faq:end-->      (вопросы)

Внутри маркеров build.py заменяет карточки на сгенерированные из JSON,
обёртку (`.price-grid`, `.faq-list`, `.coach-grid`) не трогает. JSON-LD
`FAQPage` берётся из того же site.json, чтобы тексты на странице и в разметке
для поисковиков не расходились. Всё остальное в файле не трогается.
"""
import argparse
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, 'content')
INDEX = os.path.join(ROOT, 'index.html')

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

LD_RE = re.compile(r'(<script type="application/ld\+json">\n)(.*?)(\n</script>)', re.S)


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


def replace_block(src, key, payload):
    start = f'<!--c:{key}:start-->'
    end = f'<!--c:{key}:end-->'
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--check', action='store_true', help='exit 1, если HTML расходится с JSON')
    args = ap.parse_args()

    trainers = load('trainers.json')
    site = load('site.json')
    src = open(INDEX, encoding='utf-8').read()

    out = replace_block(src, 'coaches', render_cards(trainers))
    out = replace_block(out, 'prices', render_prices(site.get('prices', [])))
    out = replace_block(out, 'faq', render_faq(site.get('faq', [])))
    out = sync_faq_ld(out, site.get('faq', []))

    changed = out != src
    print(f'тренеров: {len(trainers)}, тарифов: {len(site.get("prices", []))}, '
          f'вопросов: {len(site.get("faq", []))}')
    print(f'index.html: {"расходится с JSON" if changed else "совпадает с JSON"}')

    if args.check:
        return 1 if changed else 0

    if args.apply and changed:
        with open(INDEX, 'w', encoding='utf-8') as f:
            f.write(out)
        print('index.html записан')

    if not args.apply:
        print('dry run. Для записи добавь --apply')
    return 0


if __name__ == '__main__':
    sys.exit(main())
