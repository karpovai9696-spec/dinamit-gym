# -*- coding: utf-8 -*-
"""Проверка JSON API админки (его зовёт фронтенд с GitHub Pages).

Поднимает admin/server.py на свободном порту с PUSH=0, проходит авторизацию,
CORS, чтение состояния, сохранение, валидацию и загрузку фото. Публикацию не
трогает — она делает настоящий коммит.

Запуск (из корня репозитория):
    python admin/test_api.py
"""
import io
import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid

PY = sys.executable
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASS = 'api-test-pass'
ORIGIN = 'https://karpovai9696-spec.github.io'
passed = failed = 0


def check(name, ok, extra=None):
    global passed, failed
    if ok:
        passed += 1
        print('PASS  ' + name)
    else:
        failed += 1
        print('FAIL  ' + name + ('  -> ' + str(extra)[:400] if extra is not None else ''))


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    port = s.getsockname()[1]
    s.close()
    return port


PORT = free_port()
BASE = 'http://127.0.0.1:%d' % PORT


def request(method, path, data=None, headers=None, ctype=None, origin=ORIGIN):
    h = {}
    if origin:
        h['Origin'] = origin
    h.update(headers or {})
    body = None
    if data is not None:
        h['Content-Type'] = ctype or 'application/json'
        body = data if isinstance(data, bytes) else json.dumps(data).encode('utf-8')
    req = urllib.request.Request(BASE + path, data=body, method=method, headers=h)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read().decode('utf-8')), dict(r.headers)
    except urllib.error.HTTPError as e:
        raw = e.read().decode('utf-8')
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            payload = {'raw': raw}
        return e.code, payload, dict(e.headers)


def multipart(path, fields, filename, content, headers, field='photo'):
    boundary = '----api' + uuid.uuid4().hex
    buf = io.BytesIO()
    for k, v in fields.items():
        buf.write(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n'
                   % (boundary, k, v)).encode())
    buf.write(('--%s\r\nContent-Disposition: form-data; name="%s"; filename="%s"\r\n'
               'Content-Type: image/png\r\n\r\n' % (boundary, field, filename)).encode())
    buf.write(content)
    buf.write(('\r\n--%s--\r\n' % boundary).encode())
    req = urllib.request.Request(BASE + path, data=buf.getvalue(), method='POST',
                                 headers=dict(headers, **{
                                     'Origin': ORIGIN,
                                     'Content-Type': 'multipart/form-data; boundary=' + boundary}))
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode('utf-8'))


def main():
    site_path = os.path.join(REPO, 'content', 'site.json')
    trainers_path = os.path.join(REPO, 'content', 'trainers.json')
    backup = {p: open(p, 'rb').read() for p in (site_path, trainers_path)}
    photos = {p: open(p, 'rb').read()
              for p in (os.path.join(REPO, 'assets', 'trainers', 't-10.webp'),
                        os.path.join(REPO, 'assets', 'trainers', 't-10.jpg'))}
    logos = {}
    for name in ('logo-on-light.png', 'logo-on-dark.png'):
        path = os.path.join(REPO, 'assets', 'brand', name)
        if os.path.exists(path):
            logos[path] = open(path, 'rb').read()

    env = dict(os.environ, ADMIN_PASS=PASS, PUSH='0', REPO_DIR=REPO,
               API_ORIGINS=ORIGIN + ',http://127.0.0.1:8099')
    srv = subprocess.Popen([PY, os.path.join('admin', 'server.py'), '--port', str(PORT)],
                           cwd=REPO, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(40):
            try:
                request('GET', '/api/health')
                break
            except Exception:
                time.sleep(0.25)

        code, payload, _ = request('GET', '/api/health')
        check('health доступен без токена', code == 200 and payload['ok'], payload)

        req = urllib.request.Request(BASE + '/api/state', method='OPTIONS', headers={
            'Origin': ORIGIN, 'Access-Control-Request-Method': 'GET',
            'Access-Control-Request-Headers': 'authorization'})
        with urllib.request.urlopen(req) as r:
            pre, pre_headers = r.status, dict(r.headers)
        check('preflight: 204 и наш origin разрешён',
              pre == 204 and pre_headers.get('Access-Control-Allow-Origin') == ORIGIN,
              pre_headers.get('Access-Control-Allow-Origin'))
        check('preflight: заголовок Authorization разрешён',
              'Authorization' in (pre_headers.get('Access-Control-Allow-Headers') or ''),
              pre_headers.get('Access-Control-Allow-Headers'))

        code, _, _ = request('OPTIONS', '/api/state', origin='https://evil.example')
        check('чужой origin отбит', code == 403, code)

        code, payload, _ = request('GET', '/api/state')
        check('state без токена — 401', code == 401 and not payload['ok'], code)

        code, payload, _ = request('POST', '/api/login', {'password': 'wrong'})
        check('неверный пароль — 401', code == 401, code)
        code, payload, _ = request('POST', '/api/login', {'password': PASS})
        check('вход прошёл, токен выдан', code == 200 and payload.get('token'), code)
        hours = (payload.get('expires', 0) - time.time()) / 3600
        check('токен живёт 72 часа', 71.5 < hours < 72.5, round(hours, 1))
        auth = {'Authorization': 'Bearer ' + payload['token']}

        code, state, headers = request('GET', '/api/state', headers=auth)
        check('state с токеном', code == 200 and len(state['trainers']) >= 10 and state['site']['faq'], code)
        extra = state['site'].get('pricesExtra') or {}
        kids = state['site'].get('pricesKids') or {}
        check('доп. цены в state',
              len(extra.get('items') or []) == 5 and len(kids.get('items') or []) == 3,
              {'extra': len(extra.get('items') or []), 'kids': len(kids.get('items') or [])})
        check('state: CORS на ответе', headers.get('Access-Control-Allow-Origin') == ORIGIN,
              headers.get('Access-Control-Allow-Origin'))
        check('state: фото видны', 't-10' in state['photos'] and state['photos']['t-10'],
              state['photos'].get('t-10'))

        code, payload, _ = request('GET', '/api/state', headers={'Authorization': 'Bearer nonsense'})
        check('битый токен — 401', code == 401, code)

        before = open(site_path, 'rb').read()
        code, payload, _ = request('POST', '/api/site', {'contacts': state['site']['contacts']},
                                   headers=auth)
        check('контакты без изменений: ok и файл не тронут',
              code == 200 and payload['ok'] and open(site_path, 'rb').read() == before,
              payload.get('errors'))

        code, payload, _ = request('POST', '/api/site', {'contacts': {
            'phone': '1', 'city': '', 'address': '', 'hoursOpen': 'x', 'hoursClose': 'y'}},
            headers=auth)
        check('валидация: 400 и список ошибок', code == 400 and len(payload['errors']) >= 3,
              payload.get('errors'))

        code, payload, _ = request('POST', '/api/site', {
            'prices': state['site']['prices'], 'faq': state['site']['faq']}, headers=auth)
        check('цены и вопросы сохраняются', code == 200 and payload['ok'], payload.get('errors'))

        texts = state['site'].get('texts') or {}
        check('тексты в state', len(texts) >= 40 and texts.get('seo.title'),
              len(texts))
        code, payload, _ = request('POST', '/api/site', {'texts': texts}, headers=auth)
        check('тексты сохраняются без изменений', code == 200 and payload['ok'],
              payload.get('errors'))
        token = auth["Authorization"].split(" ", 1)[1]
        # --- безопасность: без токена никуда ---
        guarded = [
            ('GET', '/api/state'), ('GET', '/api/options'), ('GET', '/api/photo/t-10'),
            ('POST', '/api/site'), ('POST', '/api/trainers'), ('POST', '/api/publish'),
            ('POST', '/api/theme'), ('POST', '/api/photo'), ('POST', '/api/logo'),
        ]
        bad = []
        for method, path in guarded:
            code, _, _ = request(method, path, {} if method == 'POST' else None)
            if code != 401:
                bad.append((method, path, code))
        check('без токена все методы API отвечают 401', not bad, bad)

        code, _, _ = request('GET', '/api/state',
                             headers={'Authorization': 'Bearer forged-token-123'})
        check('поддельный токен — 401', code == 401, code)
        code, health, _ = request('GET', '/api/health')
        check('health открыт (нужен фронтенду до входа)', code == 200 and health['ok'])
        code, _, _ = request('GET', '/api/photo/../server.py', headers=auth)
        check('обход каталога в фото — 400', code in (400, 404), code)
        code, _, _ = request('GET', '/api/photo/..%2F..%2Fserver.py', headers=auth)
        check('обход каталога в URL-кодировке — 400', code in (400, 404), code)
        code, _, _ = request('POST', '/api/site', {'texts': {'x': 'y' * 2_000_000}},
                             headers=auth)
        check('огромное тело — 400/413', code in (400, 413), code)
        code, _, _ = request('GET', '/api/state?x=1', headers=auth)
        check('GET /api/state с параметром всё равно работает', code == 200, code)

        photo_req = urllib.request.Request(
            BASE + '/api/photo/t-10?token=' + token, headers={'Origin': ORIGIN})
        with urllib.request.urlopen(photo_req) as photo_res:
            photo_code, photo_ctype = photo_res.status, photo_res.headers.get('Content-Type', '')
        check('фото по токену в query (для <img>)',
              photo_code == 200 and photo_ctype.startswith('image/'), photo_ctype)

        code, options, _ = request('GET', '/api/options', headers=auth)
        check('оформление: 16 палитр и 4 набора шрифтов',
              code == 200 and len(options['palettes']) == 16 and len(options['fonts']) == 4,
              {'palettes': len(options.get('palettes') or []), 'fonts': len(options.get('fonts') or [])})
        check('оформление: у палитр есть цвета для тёмной и светлой темы',
              all(p['dark'].get('bg') and p['light'].get('bg') for p in options['palettes']))

        brand = state['site'].get('brand') or {}
        check('оформление: brand в state',
              (brand.get('paletteDark') or brand.get('palette')) and brand.get('fonts'), brand)
        code, payload, _ = request('POST', '/api/site',
                                   {'brand': dict(brand, paletteDark='graphite',
                                                  paletteLight='contrast')},
                                   headers=auth)
        index_html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        check('оформление: смена палитры пересобирает CSS',
              code == 200 and payload['ok'] and '#171718' in index_html
              and "font-family: 'Russo One'" in index_html, payload.get('errors'))
        custom_brand = {
            'paletteDark': 'custom',
            'paletteLight': 'custom',
            'custom': {'bg': '#101820', 'surface': '#1B2733', 'text': '#F2F5F7',
                       'accent': '#E8432E'},
            'fonts': 'custom', 'displayFont': 'Unbounded', 'textFont': 'Manrope',
            'logoLight': brand.get('logoLight'), 'logoDark': brand.get('logoDark'),
            'logoHeight': 44, 'showName': True,
        }
        code, theme, _ = request('POST', '/api/theme', {'brand': custom_brand}, headers=auth)
        check('предпросмотр: своя палитра и шрифты считаются',
              code == 200 and theme['palette']['dark'] == 'custom'
              and theme['palette']['light'] == 'custom'
              and theme['fonts']['display'] == 'Unbounded' and '#101820' in theme['css'],
              theme.get('errors'))
        code, split, _ = request('POST', '/api/theme',
                                 {'brand': {'paletteDark': 'contrast', 'paletteLight': 'copper'}},
                                 headers=auth)
        check('темы берут разные схемы',
              code == 200 and split['colors']['dark']['bg'] == '#08080A'
              and split['colors']['light']['bg'] == '#F5F0E9',
              [split['colors']['dark']['bg'], split['colors']['light']['bg']])
        check('предпросмотр: светлая тема выводится автоматически',
              theme['colors']['light']['bg'].upper().startswith('#F'),
              theme['colors']['light']['bg'])
        check('предпросмотр: каталог шрифтов — десятки',
              len(options['catalog']) >= 20, len(options['catalog']))
        code, bad, _ = request('POST', '/api/theme',
                               {'brand': dict(custom_brand, custom={'bg': 'красный'})},
                               headers=auth)
        check('предпросмотр: мусор в цвете — 400', code == 400, bad.get('errors'))
        code, bad, _ = request('POST', '/api/theme',
                               {'brand': dict(custom_brand, displayFont='НетТакого')},
                               headers=auth)
        check('предпросмотр: неизвестный шрифт — 400', code == 400, bad.get('errors'))
        preset_custom = {'bg': '#0A0F1A', 'surface': '#121A29',
                         'text': '#F2F5F7', 'accent': '#E8432E'}
        preset_light = {'bg': '#FFF7F0', 'surface': '#FDEDE3',
                        'text': '#241A14', 'accent': '#B3351F'}
        code, theme_light, _ = request('POST', '/api/theme',
                                       {'brand': dict(custom_brand, customLight=preset_light)},
                                       headers=auth)
        check('своя светлая тема: цвета из админки, а не из тёмной',
              code == 200 and theme_light['colors']['light']['bg'] == '#FFF7F0',
              theme_light.get('errors'))
        code, bad, _ = request('POST', '/api/theme',
                               {'brand': dict(custom_brand,
                                              customLight=dict(preset_light, bg='светлый'))},
                               headers=auth)
        check('своя светлая тема: мусор в цвете — 400', code == 400, bad.get('errors'))
        code, pres, _ = request('POST', '/api/presets',
                                {'action': 'add', 'title': 'Тест палитра',
                                 'brand': {'paletteDark': 'graphite',
                                           'paletteLight': 'copper'}}, headers=auth)
        presets = (pres['state']['site']['brand'].get('presets') or []) if code == 200 else []
        saved_brand = pres['state']['site']['brand'] if code == 200 else {}
        check('своя палитра: добавляется и выбирается в обеих темах',
              code == 200 and len(presets) == 1
              and saved_brand.get('paletteDark') == 'preset:' + presets[0]['id']
              and saved_brand.get('paletteLight') == 'preset:' + presets[0]['id'],
              [saved_brand.get('paletteDark'), saved_brand.get('paletteLight')])
        pid = presets[0]['id'] if presets else 'p0'
        code, theme, _ = request('POST', '/api/theme',
                                 {'brand': {'paletteDark': 'preset:' + pid,
                                            'paletteLight': 'preset:' + pid}},
                                 headers=auth)
        check('своя палитра: предпросмотр считает её цвета',
              code == 200 and theme['colors']['dark']['bg'] == (presets[0]['custom']['bg']
                                                                if presets else '#0A0F1A'),
              [theme['colors']['dark']['bg'], presets[0].get('custom') if presets else None])
        preset_row = presets[0] if presets else {}
        check('пресет снимает цвета обеих тем',
              (preset_row.get('custom') or {}).get('bg') == '#141416'
              and (preset_row.get('customLight') or {}).get('bg') == '#F5F0E9',
              [preset_row.get('custom'), preset_row.get('customLight')])
        check('пресет отдаёт светлую тему как есть',
              theme['colors']['dark']['bg'] == '#141416'
              and theme['colors']['light']['bg'] == '#F5F0E9',
              [theme['colors']['dark']['bg'], theme['colors']['light']['bg']])
        code, bad, _ = request('POST', '/api/presets',
                               {'action': 'add', 'title': '', 'custom': preset_custom},
                               headers=auth)
        check('своя палитра: без названия — 400', code == 400, bad.get('errors'))
        code, bad, _ = request('POST', '/api/presets',
                               {'action': 'add', 'title': 'Плохая',
                                'custom': dict(preset_custom, bg='красный')}, headers=auth)
        check('своя палитра: мусор в цвете — 400', code == 400, bad.get('errors'))
        brand_preset = dict(custom_brand, presets=[presets[0]] if presets else [],
                            paletteDark='preset:' + pid, paletteLight='preset:' + pid)
        code, payload, _ = request('POST', '/api/site', {'brand': brand_preset}, headers=auth)
        index_html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        preset_bg = presets[0]['custom']['bg'] if presets else '#0A0F1A'
        check('своя палитра собирается в сайт',
              payload['ok'] and preset_bg in index_html, payload.get('errors'))
        code, deleted, _ = request('POST', '/api/presets', {'action': 'delete', 'id': pid},
                                   headers=auth)
        deleted_brand = deleted['state']['site']['brand'] if code == 200 else {}
        check('своя палитра удаляется и схема откатывается',
              code == 200 and not deleted_brand.get('presets')
              and not str(deleted_brand.get('paletteDark', '')).startswith('preset:')
              and not str(deleted_brand.get('paletteLight', '')).startswith('preset:'),
              [deleted_brand.get('paletteDark'), deleted_brand.get('paletteLight')])
        code, bad, _ = request('POST', '/api/presets', {'action': 'delete', 'id': 'нет'},
                               headers=auth)
        check('удаление несуществующей палитры — 400', code == 400, bad.get('errors'))

        code, payload, _ = request('POST', '/api/site', {'brand': custom_brand}, headers=auth)
        index_html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        check('своя палитра и шрифты собираются в сайт',
              code == 200 and payload['ok'] and '#101820' in index_html
              and "font-family: 'Unbounded'" in index_html, payload.get('errors'))
        code, payload, _ = request('POST', '/api/site', {'brand': brand}, headers=auth)
        state = request('GET', '/api/state', headers=auth)[1]
        saved = state['site']['brand']
        check('после возврата не липнут хвосты прошлой палитры',
              'custom' not in saved
              and (saved.get('paletteDark') or saved.get('palette'))
                  == (brand.get('paletteDark') or brand.get('palette')), saved)

        code, payload, _ = request('POST', '/api/site', {'brand': dict(brand, logoHeight=200)},
                                   headers=auth)
        check('оформление: высота логотипа вне 24–96 — 400', code == 400, payload.get('errors'))
        request('POST', '/api/site', {'brand': brand}, headers=auth)

        # загрузка логотипа
        from PIL import Image as _Image
        logo_buf = io.BytesIO()
        logo_img = _Image.new('RGB', (400, 300), (255, 255, 255))
        for x in range(120, 280):
            for y in range(80, 220):
                logo_img.putpixel((x, y), (200, 30, 20) if (x // 20 + y // 20) % 2 else (20, 20, 20))
        logo_img.save(logo_buf, 'PNG')
        code, payload = multipart('/api/logo', {}, 'logo.png', logo_buf.getvalue(), auth,
                                  field='logo')
        check('логотип: загружен и разложен на два варианта',
              code == 200 and payload['ok'] and payload['logo']['w'] > 0, payload.get('errors'))
        check('логотип: файлы на месте',
              all(os.path.exists(os.path.join(REPO, 'assets', 'brand', n))
                  for n in ('logo-on-light.png', 'logo-on-dark.png')))
        index_html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        check('логотип: попал в шапку', 'logo-img--on-dark' in index_html)

        blocks = state['site'].get('blocks') or {}
        check('блоки в state: строка, факты, карточки',
              len(blocks.get('ticker') or []) == 8 and len(blocks.get('about') or []) == 4
              and len(blocks.get('why') or []) == 4, {k: len(v) for k, v in blocks.items()})
        code, payload, _ = request('POST', '/api/site', {'blocks': blocks}, headers=auth)
        check('блоки сохраняются без изменений', code == 200 and payload['ok'],
              payload.get('errors'))
        broken = json.loads(json.dumps(blocks))
        broken['programs'][0]['title'] = ''
        code, payload, _ = request('POST', '/api/site', {'blocks': broken}, headers=auth)
        check('блоки: карточка без заголовка — 400', code == 400, payload.get('errors'))

        code, payload, _ = request('POST', '/api/site', {'texts': {'seo.title': ''}}, headers=auth)
        check('тексты: пустой текст — 400', code == 400, payload.get('errors'))
        changed = dict(texts)
        changed['seo.title'] = 'Тестовый заголовок страницы'
        code, payload, _ = request('POST', '/api/site', {'texts': changed}, headers=auth)
        index_html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        check('тексты: правка доходит до index.html',
              code == 200 and payload['ok'] and 'Тестовый заголовок страницы' in index_html,
              payload.get('errors'))

        schedule = state['site'].get('schedule') or {}
        check('расписание в state', len(schedule.get('days') or []) == 8
              and len(schedule.get('columns') or []) == 7, schedule)
        code, payload, _ = request('POST', '/api/site', {'schedule': schedule}, headers=auth)
        check('расписание сохраняется без изменений', code == 200 and payload['ok'],
              payload.get('errors'))
        broken = json.loads(json.dumps(schedule))
        broken['days'][0]['cells'] = ['только одно']
        code, payload, _ = request('POST', '/api/site', {'schedule': broken}, headers=auth)
        check('расписание: значений меньше колонок — 400', code == 400, payload.get('errors'))

        off = json.loads(json.dumps(state['trainers']))
        off[1]['published'] = False
        code, payload, _ = request('POST', '/api/trainers', {'trainers': off}, headers=auth)
        check('тренеры: снятие с публикации', code == 200 and payload['ok'], payload.get('errors'))
        check('снятый тренер больше не публикуется',
              [t for t in payload['state']['trainers'] if t['slug'] == off[1]['slug']][0]['published'] is False,
              None)

        code, payload, _ = request('POST', '/api/trainers', {'trainers': []}, headers=auth)
        check('пустой список тренеров — 400', code == 400 and 'Нужен хотя бы один тренер' in payload['errors'][0],
              payload.get('errors'))

        from PIL import Image
        buf = io.BytesIO()
        Image.new('RGB', (700, 1000), (90, 40, 60)).save(buf, 'JPEG', quality=88)
        code, payload = multipart('/api/photo', {'slug': 't-10'}, 'p.jpg', buf.getvalue(), auth)
        check('фото через API принято', code == 200 and payload['ok'] and payload['photo']['webp'] > 0,
              payload.get('errors'))
        check('фото 480x640',
              Image.open(os.path.join(REPO, 'assets', 'trainers', 't-10.webp')).size == (480, 640), None)

        legal_state = state['site'].get('legal') or {}
        code, payload, _ = request('POST', '/api/site', {'legal': {
            'operator': 'ИП Тестов', 'inn': '165000000000',
            'email': 'test@example.com', 'updated': '2026-11-29'}}, headers=auth)
        privacy = open(os.path.join(REPO, 'privacy.html'), encoding='utf-8').read()
        cookies_page = open(os.path.join(REPO, 'cookies.html'), encoding='utf-8').read()
        check('документы: реквизиты попадают в политику',
              payload['ok'] and 'ИП Тестов' in privacy and '165000000000' in privacy
              and 'test@example.com' in privacy, payload.get('errors'))
        check('документы: cookie-политика собрана',
              'dg_cookie_ok' in cookies_page and 'dinamit-theme' in cookies_page)
        sitemap = open(os.path.join(REPO, 'sitemap.xml'), encoding='utf-8').read()
        check('документы: sitemap знает про страницы политик',
              'privacy.html' in sitemap and 'cookies.html' in sitemap)
        code, bad, _ = request('POST', '/api/site',
                               {'legal': {'operator': 'ИП', 'updated': '29.11.2026'}},
                               headers=auth)
        check('документы: не-ISO дата — 400', code == 400, bad.get('errors'))
        code, bad, _ = request('POST', '/api/site',
                               {'legal': {'operator': 'ИП', 'updated': '2026-11-29',
                                          'email': 'не-почта'}}, headers=auth)
        check('документы: плохой e-mail — 400', code == 400, bad.get('errors'))
        code, bad, _ = request('POST', '/api/site',
                               {'legal': {'operator': '', 'updated': '2026-11-29'}},
                               headers=auth)
        check('документы: без оператора — 400', code == 400, bad.get('errors'))
        request('POST', '/api/site', {'legal': legal_state}, headers=auth)

        trainer_extra = {
            'tier': 'Эксперт тренажёрного зала', 'experience': '9 лет',
            'education': 'Высшее, тестовый вуз',
            'profile': ['Тренажёрный зал'], 'specializations': ['Набор массы', 'Жиросжигание'],
            'bio': 'Первый абзац биографии.\n\nВторой абзац биографии.',
            'phone': '79172728896',
        }
        trainers_now = request('GET', '/api/state', headers=auth)[1]['trainers']
        patched = []
        for item in trainers_now:
            copy = dict(item)
            if copy['slug'] == 't-01':
                copy.update(trainer_extra)
            patched.append(copy)
        code, payload, _ = request('POST', '/api/trainers', {'trainers': patched}, headers=auth)
        page = open(os.path.join(REPO, 'trainer-t-01.html'), encoding='utf-8').read()
        check('тренер: новые поля попадают на страницу',
              payload['ok'] and 'Эксперт тренажёрного зала' in page
              and 'Высшее, тестовый вуз' in page and 'Первый абзац биографии' in page
              and 'Набор массы' in page, payload.get('errors'))
        check('тренер: кнопка записи к нему',
              'index.html?trainer=t-01#lead' in page)
        check('тренер: телефон публикуется', 'tel:+79172728896' in page)
        check('тренер: страница следует палитре сайта', '--bg:' in page and '#17130F' in page)
        broken = [dict(x) for x in patched]
        for item in broken:
            if item['slug'] == 't-01':
                item['profile'] = 'Тренажёрный зал'
        code, bad, _ = request('POST', '/api/trainers', {'trainers': broken}, headers=auth)
        check('тренер: profile строкой — 400', code == 400, bad.get('errors'))
        code, payload, _ = request('POST', '/api/trainers', {'trainers': trainers_now}, headers=auth)
        check('тренер: откат к исходным данным', code == 200 and payload['ok'], payload.get('errors'))

        # история оформления: снимок при сохранении и откат
        history_before = request('GET', '/api/brand/history', headers=auth)[1]['items']
        current = request('GET', '/api/state', headers=auth)[1]
        brand = dict(current['site']['brand'])
        brand['logoHeight'] = 52
        code, payload, _ = request('POST', '/api/site', {'brand': brand}, headers=auth)
        history_after = request('GET', '/api/brand/history', headers=auth)[1]['items']
        check('оформление: сохранение добавляет версию в историю',
              code == 200 and len(history_after) == min(20, len(history_before) + 1),
              (len(history_before), len(history_after)))
        code, payload, _ = request('POST', '/api/brand/restore',
                                   {'id': history_after[0]['id']}, headers=auth)
        check('оформление: откат возвращает прошлую высоту логотипа',
              code == 200 and payload['state']['site']['brand'].get('logoHeight') == current['site']['brand'].get('logoHeight'),
              payload.get('errors'))
        brand['logoHeight'] = current['site']['brand'].get('logoHeight')
        request('POST', '/api/site', {'brand': brand}, headers=auth)

        code, payload = multipart('/api/photo', {'slug': '../hack'}, 'p.jpg', buf.getvalue(), auth)
        check('фото: неизвестный тренер — 400', code == 400, code)
    finally:
        srv.terminate()
        srv.wait(timeout=5)
        for path, data in backup.items():
            open(path, 'wb').write(data)
        for path, data in photos.items():
            open(path, 'wb').write(data)
        for path, data in logos.items():
            open(path, 'wb').write(data)
        subprocess.run([PY, 'build.py', '--apply'], cwd=REPO, capture_output=True)

    print('\nИТОГО: %d/%d' % (passed, passed + failed))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
