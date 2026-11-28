# -*- coding: utf-8 -*-
"""Сборка страниц из content/*.json по маркерам.

Запуск:  python build.py            # показать, что изменится
         python build.py --apply    # записать index.html и страницы тренеров

Маркеры в index.html:
    <!--c:coaches:start-->  …  <!--c:coaches:end-->

Внутри маркеров build.py заменяет карточки тренеров на сгенерированные
из content/trainers.json. Всё остальное в файле не трогается.
"""
import argparse
import html
import json
import os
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


def load(name):
    with open(os.path.join(CONTENT, name), encoding='utf-8') as f:
        return json.load(f)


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


def replace_block(src, key, payload):
    start = f'<!--c:{key}:start-->'
    end = f'<!--c:{key}:end-->'
    if start not in src or end not in src:
        raise SystemExit(f'НЕТ МАРКЕРОВ {key}: {start} / {end}')
    head, rest = src.split(start, 1)
    _, tail = rest.split(end, 1)
    return head + start + '\n' + payload + '\n' + end + tail


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()

    trainers = load('trainers.json')
    src = open(INDEX, encoding='utf-8').read()
    out = replace_block(src, 'coaches', render_cards(trainers))

    changed = out != src
    print(f'тренеров в JSON: {len(trainers)}')
    print(f'index.html: {"изменится" if changed else "без изменений"}')
    if args.apply and changed:
        with open(INDEX, 'w', encoding='utf-8') as f:
            f.write(out)
        print('index.html записан')

    if not args.apply:
        print('dry run. Для записи добавь --apply')
        return 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
