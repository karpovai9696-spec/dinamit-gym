# -*- coding: utf-8 -*-
"""Самопроверка админки без сервера вручную: поднимает admin/server.py на
свободном порту, проходит формы и проверяет, что JSON и index.html меняются
правильно, а при ошибках валидации ничего не портится.

Запуск (из корня репозитория):
    python admin/test_forms.py
    python admin/test_forms.py --keep     # не восстанавливать файлы после теста

Что делает с репозиторием: меняет content/*.json и index.html, в конце
возвращает их через git checkout. В git ничего не коммитит и не пушит
(PUSH=0). Нужен только Python, git и собранный site (build.py).
"""
import argparse
import base64
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

from PIL import Image, ImageDraw

PY = sys.executable
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASS = 'test-pass'
PUSH = '0'

passed = 0
failed = 0


def check(name, ok, extra=None):
    global passed, failed
    if ok:
        passed += 1
        print('PASS  ' + name)
    else:
        failed += 1
        print('FAIL  ' + name + ('  -> ' + json.dumps(extra, ensure_ascii=False) if extra is not None else ''))


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    port = s.getsockname()[1]
    s.close()
    return port


def read(path):
    with open(os.path.join(REPO, path), encoding='utf-8') as f:
        return f.read()


def git(*args):
    return subprocess.run(['git', *args], cwd=REPO, capture_output=True, text=True)


def build(*args):
    return subprocess.run([PY, 'build.py', *args], cwd=REPO, capture_output=True, text=True)


def restore():
    git('checkout', '--', 'content/site.json', 'content/trainers.json',
        'assets/trainers')
    build('--apply')


def post_file(base, auth, path, fields, filename, content, content_type='image/jpeg'):
    boundary = '----dinamit' + uuid.uuid4().hex
    buf = io.BytesIO()
    for k, v in fields.items():
        buf.write(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n'
                   % (boundary, k, v)).encode())
    buf.write(('--%s\r\nContent-Disposition: form-data; name="photo"; filename="%s"\r\n'
               'Content-Type: %s\r\n\r\n' % (boundary, filename, content_type)).encode())
    buf.write(content)
    buf.write(('\r\n--%s--\r\n' % boundary).encode())
    req = urllib.request.Request(base + path, data=buf.getvalue(),
                                 headers={'Authorization': auth,
                                          'Content-Type': 'multipart/form-data; boundary=' + boundary})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, r.read().decode('utf-8')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8')


def raw_get(base, path, headers):
    req = urllib.request.Request(base + path, headers=headers)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, r.headers
    except urllib.error.HTTPError as e:
        return e.code, e.headers


def make_portrait():
    img = Image.new('RGB', (900, 1400), (40, 60, 90))
    d = ImageDraw.Draw(img)
    d.ellipse((270, 210, 630, 700), fill=(230, 200, 170))
    d.rectangle((180, 770, 720, 1330), fill=(200, 70, 50))
    buf = io.BytesIO()
    img.save(buf, 'JPEG', quality=90)
    return buf.getvalue()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--keep', action='store_true', help='не восстанавливать файлы')
    args = ap.parse_args()

    site_before = read('content/site.json')
    trainers_before = read('content/trainers.json')
    port = free_port()
    base = 'http://127.0.0.1:%d' % port
    auth = 'Basic ' + base64.b64encode(('admin:' + PASS).encode()).decode()
    env = dict(os.environ, ADMIN_PASS=PASS, PUSH=PUSH, REPO_DIR=REPO)
    srv = subprocess.Popen([PY, os.path.join('admin', 'server.py'), '--port', str(port)],
                           cwd=REPO, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def get(path, use_auth=True):
        req = urllib.request.Request(base + path, headers={'Authorization': auth} if use_auth else {})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, r.read().decode('utf-8')
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode('utf-8')

    def post(path, fields):
        data = urllib.parse.urlencode(fields).encode('utf-8')
        req = urllib.request.Request(base + path, data=data,
                                     headers={'Authorization': auth,
                                              'Content-Type': 'application/x-www-form-urlencoded'})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, r.read().decode('utf-8')
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode('utf-8')

    try:
        for _ in range(40):
            try:
                get('/')
                break
            except urllib.error.URLError:
                time.sleep(0.25)

        code, _ = get('/', use_auth=False)
        check('без пароля — 401', code == 401, code)

        # заголовки безопасности на обычной странице
        code, headers = raw_get(base, '/', {'Authorization': auth})
        check('заголовки: no-store, DENY, nosniff',
              code == 200
              and headers.get('Cache-Control') == 'no-store'
              and headers.get('X-Frame-Options') == 'DENY'
              and headers.get('X-Content-Type-Options') == 'nosniff',
              {k: headers.get(k) for k in ('Cache-Control', 'X-Frame-Options')})

        # перебор пароля: 8 провалов -> блокировка с 9-й попытки (свой IP через XFF)
        bad = {'Authorization': 'Basic ' + base64.b64encode(b'admin:wrong').decode(),
               'X-Forwarded-For': '203.0.113.7'}
        codes = [raw_get(base, '/', bad)[0] for _ in range(9)]
        check('перебор: 8 подряд 401, 9-й — 429',
              codes[:8] == [401] * 8 and codes[8] == 429, codes)
        code, headers = raw_get(base, '/', bad)
        check('блокировка возвращает Retry-After', code == 429 and headers.get('Retry-After'),
              {'code': code, 'retry': headers.get('Retry-After')})

        for path, needle in [
            ('/', 'Контакты'),
            ('/contacts', 'Как найти вход'),
            ('/prices', 'Добавить тариф'),
            ('/faq', 'Добавить вопрос'),
            ('/trainers', 'Добавить тренера'),
            ('/edit?file=site.json', 'name="text"'),
        ]:
            code, body = get(path)
            check('GET %s — 200 и форма на месте' % path, code == 200 and needle in body, code)

        # сохранение тех же значений не должно менять ни один байт
        site_now = json.loads(read('content/site.json'))
        same = site_now['contacts']
        path = os.path.join(REPO, 'content', 'site.json')
        before_bytes = open(path, 'rb').read()
        code, body = post('/contacts', {
            'action': 'save', 'phone': same['phone'], 'phoneDisplay': same['phoneDisplay'],
            'city': same['city'], 'address': same['address'],
            'addressShort': same['addressShort'], 'addressNote': same['addressNote'],
            'hoursOpen': same['hoursOpen'], 'hoursClose': same['hoursClose'],
            'since': str(same.get('since', ''))})
        after_bytes = open(path, 'rb').read()
        check('сохранение без изменений не трогает файл', before_bytes == after_bytes,
              None if before_bytes == after_bytes else 'файл переписан')

        # контакты
        code, body = post('/contacts', {
            'action': 'save', 'phone': '79001234567', 'phoneDisplay': '+7 (900) 123-45-67',
            'city': 'Казань', 'address': 'просп. Ямашева, 71А, 3 этаж',
            'addressShort': 'Ямашева, 71А', 'addressNote': 'Комбинат «Здоровье», вход с торца здания',
            'hoursOpen': '8:00', 'hoursClose': '21:00', 'since': '2004'})
        site = json.loads(read('content/site.json'))
        idx = read('index.html')
        check('контакты: сохранено', code == 200 and 'Сохранено' in body, code)
        check('контакты: в JSON новый телефон', site['contacts']['phone'] == '79001234567', site['contacts'])
        check('контакты: since числом', site['contacts']['since'] == 2004, site['contacts'].get('since'))
        check('контакты: index пересобран', 'tel:+79001234567' in idx)
        check('контакты: часы на странице', 'Ежедневно 8:00–21:00' in idx)

        before = read('content/site.json')
        code, body = post('/contacts', {
            'action': 'save', 'phone': '123', 'phoneDisplay': '', 'city': 'Казань',
            'address': '', 'addressShort': '', 'addressNote': '',
            'hoursOpen': '25:00', 'hoursClose': 'абв', 'since': ''})
        check('контакты: при ошибке файл не тронут',
              code == 200 and 'Не сохранил' in body and read('content/site.json') == before, code)

        # цены
        prices_form = {'action': 'save', 'p_count': '3',
                       'p0_label': 'Разовое занятие', 'p0_amount': '500 ₽', 'p0_per': 'за тренировку',
                       'p0_features': 'Любое направление', 'p0_button': 'Выбрать', 'p0_style': 'outline',
                       'p1_label': '8 занятий', 'p1_amount': '3 200 ₽', 'p1_per': '',
                       'p1_features': 'Все направления', 'p1_featured': '1',
                       'p1_button': 'Записаться', 'p1_style': 'primary',
                       'p2_label': 'Безлимит', 'p2_amount': '4 500 ₽', 'p2_per': '',
                       'p2_features': 'Всё', 'p2_button': 'Выбрать', 'p2_style': 'outline'}
        code, body = post('/prices', prices_form)
        check('цены: сохранено 3', json.loads(read('content/site.json'))['prices'][1]['featured'] is True)
        add = dict(prices_form, action='add')
        code, body = post('/prices', add)
        check('цены: «добавить» показал 4-й', code == 200 and 'value="4"' in body, code)
        delete = dict(prices_form, p2_del='1')
        code, body = post('/prices', delete)
        check('цены: удаление работает', len(json.loads(read('content/site.json'))['prices']) == 2)
        code, body = post('/prices', {'action': 'save', 'p_count': '1', 'p0_label': '',
                                      'p0_amount': 'дорого', 'p0_per': '', 'p0_features': '',
                                      'p0_button': '', 'p0_style': 'outline'})
        check('цены: пустое название и цена без цифр — ошибка',
              'пустое название' in body and 'нет цифр' in body)

        # вопросы
        code, body = post('/faq', {'action': 'save', 'q_count': '2',
                                   'q0_q': 'Вопрос один?', 'q0_a': 'Ответ один.',
                                   'q1_q': 'Вопрос два?', 'q1_a': 'Ответ два.'})
        site = json.loads(read('content/site.json'))
        check('вопросы: сохранено 2', len(site['faq']) == 2 and site['faq'][1]['a'] == 'Ответ два.')
        check('вопросы: FAQPage обновился', read('index.html').count('Вопрос два?') == 2)
        code, body = post('/faq', {'action': 'save', 'q_count': '0'})
        check('вопросы: пустой список — ошибка', 'Нужен хотя бы один вопрос' in body)

        # расписание: страница и сохранение без изменений
        code, body = get('/schedule')
        check('GET /schedule — 200 и дни на месте',
              code == 200 and 'Примечание под таблицей' in body and 'ПН' in body, code)
        site_now = json.loads(read('content/site.json'))
        sch = site_now['schedule']
        fields = {'action': 'save', 's_cols': str(len(sch['columns'])),
                  's_rows': str(len(sch['days'])),
                  's_caption': sch['caption'], 's_note': sch['note']}
        for i, col in enumerate(sch['columns']):
            fields['c%d_key' % i] = col['key']
            fields['c%d_title' % i] = col['title']
        for i, row in enumerate(sch['days']):
            fields['d%d_day' % i] = row['day']
            for c, value in enumerate(row['cells']):
                fields['d%d_c%d' % (i, c)] = value
        path = os.path.join(REPO, 'content', 'site.json')
        before_bytes = open(path, 'rb').read()
        code, body = post('/schedule', fields)
        after_bytes = open(path, 'rb').read()
        check('расписание: сохранение без изменений не трогает файл',
              code == 200 and before_bytes == after_bytes, code)
        bad = dict(fields, s_rows='1', d0_day='', d0_c0='ОФП', d0_c1='—', d0_c2='—')
        code, body = post('/schedule', bad)
        check('расписание: пустой день — ошибка и файл цел',
              'пустое название дня' in body
              and open(path, 'rb').read() == before_bytes, body[:200])

        # фото тренеров
        code, body = get('/photos')
        check('GET /photos — список тренеров', code == 200 and 'Фото тренеров' in body, code)
        raw = make_portrait()
        photo_files = [os.path.join(REPO, 'assets', 'trainers', 't-10' + ext)
                       for ext in ('.webp', '.jpg')]
        before_photo = {p: open(p, 'rb').read() for p in photo_files}
        code, body = post_file(base, auth, '/upload', {'slug': 't-10'}, 'portrait.jpg', raw)
        check('фото: загрузка принята', code == 200 and 'Фото обновлено' in body, code)
        check('фото: при успехе нет ложного «сборка не прошла»',
              'не прошла' not in body and 'предупреждение' not in body, None)
        check('фото: webp 480x640',
              Image.open(photo_files[0]).size == (480, 640), Image.open(photo_files[0]).size)
        check('фото: jpg 480x640',
              Image.open(photo_files[1]).size == (480, 640), Image.open(photo_files[1]).size)
        check('фото: каждый файл меньше 80 КБ',
              all(os.path.getsize(p) < 80 * 1024 for p in photo_files),
              [os.path.getsize(p) // 1024 for p in photo_files])
        code, body = post_file(base, auth, '/upload', {'slug': 't-10'}, 'note.txt',
                               b'privet', 'text/plain')
        check('фото: не картинка — отказ', 'не картинка' in body, None)
        code, body = post_file(base, auth, '/upload', {'slug': '../hack'}, 'x.jpg', raw)
        check('фото: неизвестный тренер — отказ', 'нет такого тренера' in body, None)
        for p, data in before_photo.items():
            open(p, 'wb').write(data)

        # тренеры
        code, body = post('/trainers', {'action': 'save', 't_count': '2',
                                        't0_slug': 't-01', 't0_name': 'Айрат Самерханов',
                                        't0_role': 'Тренер', 't0_order': '1', 't0_published': '1',
                                        't1_slug': 't-02', 't1_name': 'Александр Садовников',
                                        't1_role': 'Тренер', 't1_order': '2'})
        trainers = json.loads(read('content/trainers.json'))
        check('тренеры: второй снят с публикации', len(trainers) == 2 and trainers[1]['published'] is False)
        check('тренеры: карточка исчезла', 'trainer-t-02.html' not in read('index.html'))
        check('тренеры: страница удалена', not os.path.exists(os.path.join(REPO, 'trainer-t-02.html')))
        code, body = post('/trainers', {'action': 'save', 't_count': '1', 't0_slug': 'Т-01',
                                        't0_name': 'Кто-то', 't0_role': 'Тренер',
                                        't0_order': '1', 't0_published': '1'})
        check('тренеры: нелатинский адрес — ошибка', 'только латиница' in body)
        code, body = post('/trainers', {'action': 'save', 't_count': '0'})
        check('тренеры: пустой список — ошибка', 'Нужен хотя бы один тренер' in body)
    finally:
        srv.terminate()
        srv.wait(timeout=5)
        if not args.keep:
            restore()
            check('site.json восстановлен', read('content/site.json') == site_before)
            check('trainers.json восстановлен', read('content/trainers.json') == trainers_before)
            t02 = os.path.join(REPO, 'trainer-t-02.html')
    check('страница t-02 создана: есть фото, описания пока нет', os.path.exists(t02))
    check('страница t-02: заглушка «О тренере»',
          os.path.exists(t02) and 'О тренере' in open(t02, encoding='utf-8').read())
    check('страница с описанием на месте',
          os.path.exists(os.path.join(REPO, 'trainer-t-11.html')))

    print('\nИТОГО: %d/%d' % (passed, passed + failed))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
