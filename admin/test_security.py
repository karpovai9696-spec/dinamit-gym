# -*- coding: utf-8 -*-
"""Проверки экранирования в сборке: инъекции в тексты, контакты, FAQ и тренеров.

Запуск: python admin/test_security.py (из корня сайта). Ничего не пишет на диск.
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import build  # noqa: E402

checks = []


def check(name, ok, detail=None):
    checks.append((name, bool(ok), detail))
    mark = 'PASS' if ok else 'FAIL'
    extra = '' if ok or detail is None else ' -> ' + str(detail)
    print('> %s  %s%s' % (mark, name, extra))


site = json.load(io.open(os.path.join(ROOT, 'content', 'site.json'), encoding='utf-8'))
tpl = io.open(os.path.join(ROOT, 'content', 'index.tpl'), encoding='utf-8').read()

XSS = '<script>alert(1)</script>'
PAYLOAD = '</script><img src=x onerror=alert(1)>'

# 1. контакты: адрес/город/примечание попадают в HTML экранированными
evil = json.loads(json.dumps(site))
evil['contacts']['city'] = XSS
evil['contacts']['address'] = 'ул. Тестовая, 1' + XSS
evil['contacts']['addressNote'] = '" onmouseover="alert(1)'
evil['contacts']['phoneDisplay'] = '+7 (843) 000-00-00' + XSS
html = build.apply_contacts(build.render_index_template(evil), evil)
check('контакты: <script> в городе/адресе экранирован', XSS not in html)
check('контакты: спецсимволы в виде сущностей', '&lt;script&gt;' in html)
check('контакты: кавычки не рвут атрибут', 'onmouseover="alert(1)' not in html)

# 2. тексты страницы экранируются при подстановке в шаблон
evil = json.loads(json.dumps(site))
evil['texts']['hero.k1'] = XSS
evil['texts']['hero.sub'] = '" onload="alert(1)'
out = build.render_index_template(evil)
check('тексты: <script> в тексте экранирован', '<script>alert(1)</script>' not in out)
check('тексты: кавычки в атрибутах безопасны', 'onload="alert(1)' not in out)

# 3. FAQ: HTML экранируется, JSON-LD не вылетает из <script>
evil = json.loads(json.dumps(site))
evil['faq'] = [{'q': 'Вопрос?' + XSS, 'a': 'Ответ ' + PAYLOAD}]
out = build.render_index_template(evil)
out = build.sync_faq_ld(out, evil['faq'])
check('FAQ: <img onerror> не попадает в HTML', '<img src=x onerror' not in out)
check('FAQ: JSON-LD без закрывающего тега внутри строки', '</script><img' not in out)
check('FAQ: угловые скобки в JSON-LD как юникод', '\\u003c/script' in out)
ld = build.json_ld({'x': PAYLOAD})
check('json_ld экранирует <, >, &', '<' not in ld and '>' not in ld and '&' not in ld, ld)

# 4. тренеры: имя и роль экранируются на страницах
x = build.contact_ctx(site)
values = build.trainer_values({'name': XSS, 'role': '" onmouseover="x', 'slug': 't-01'}, x, site)
check('тренер: имя экранировано', '&lt;script&gt;' in values['name'])
check('тренер: роль не рвёт атрибут', 'onmouseover="x' not in values['tierLine'])

# 5. логотип: путь и высота не ломают разметку
evil = json.loads(json.dumps(site))
evil['brand']['logoLight'] = 'assets/brand/x.png" onerror="alert(1)'
logo = build.render_logo(evil, 'header')
check('логотип: кавычка в пути экранируется', 'onerror="alert(1)' not in logo)

failed = [name for name, ok, _ in checks if not ok]
print('')
print('ИТОГО: %d/%d' % (len(checks) - len(failed), len(checks)))
if failed:
    print('ПРОВАЛЫ:', failed)
    sys.exit(1)
