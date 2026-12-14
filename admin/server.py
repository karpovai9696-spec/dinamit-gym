# -*- coding: utf-8 -*-
"""Админка Dynamite Gym. Запуск на .227.

Что делает: даёт менеджеру править цены, вопросы, контакты и тренеров в
обычных формах (без JSON), по кнопке «Опубликовать» запускает build.py и
коммитит результат в git.

Почему так, а не через GitHub API: сервер держит рабочий клон, у него уже есть
доступ к origin. Токен в браузере не нужен, пароль — обычный Basic Auth.

Запуск:
    set ADMIN_USER=admin
    set ADMIN_PASS=...         (обязательно, иначе сервер не стартует)
    python admin/server.py --port 7200

Переменные:
    ADMIN_USER, ADMIN_PASS     логин и пароль (обязательны)
    REPO_DIR                   путь к клону, по умолчанию родительская папка
    PUSH=0                     не пушить в git (для отладки)

Правила:
    - формы читают content/*.json и пишут их же каноническим JSON (2 пробела);
    - после сохранения сразу запускается build.py --apply; если он упал,
      файл откатывается к предыдущей версии и менеджер видит причину;
    - публикация в GitHub — отдельной кнопкой, чтобы можно было посмотреть.
"""
import argparse
import base64
import hmac
import html
import io
import json
import os
import re
import secrets
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlparse

try:
    from PIL import Image, ImageChops, ImageOps
except ImportError:  # на сервере Pillow есть; без него формы работают, фото — нет
    Image = ImageOps = None

ADMIN_USER = os.environ.get('ADMIN_USER', 'admin')
ADMIN_PASS = os.environ.get('ADMIN_PASS', '')
REPO_DIR = os.environ.get('REPO_DIR') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUSH = os.environ.get('PUSH', '1') != '0'
CONTENT_DIR = os.path.join(REPO_DIR, 'content')
BRAND_DIR = os.path.join(REPO_DIR, 'assets', 'brand')
HISTORY_DIR = os.path.join(REPO_DIR, '.admin')
HISTORY_PATH = os.path.join(HISTORY_DIR, 'brand-history.json')
HISTORY_LIMIT = 20
FILES = ('trainers.json', 'site.json')
SLUG_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
CLOCK_RE = re.compile(r'^(\d{1,2}):(\d{2})$')
PHOTO_DIR = os.path.join(REPO_DIR, 'assets', 'trainers')
PHOTO_SIZE = (480, 640)        # совпадает с width/height у <img> в разметке
PHOTO_MAX_BYTES = 12 * 1024 * 1024
PHOTO_WEBP_QUALITY = 82
PHOTO_JPG_QUALITY = 86

# защита от перебора пароля: админка может смотреть в интернет через туннель
MAX_JSON_BYTES = 1_000_000      # JSON от админки
MAX_BODY_BYTES = 13_000_000     # файлы: фото до 12 МБ + запас на multipart
AUTH_FAIL_DELAY = 0.35      # секунд задержки на каждый провал
AUTH_LOCK_AFTER = 8         # провалов подряд до блокировки
AUTH_LOCK_SECONDS = 900     # блокировка IP на 15 минут
AUTH_TABLE = {}             # ip -> [провалов, блокировка до]
AUTH_LOCK = threading.Lock()

# внешний фронтенд может жить на GitHub Pages — API открываем только ему
API_ORIGINS = [o.strip().rstrip('/') for o in
               os.environ.get('API_ORIGINS',
                              'https://karpovai9696-spec.github.io,'
                              'http://127.0.0.1:8099,http://localhost:8099').split(',')
               if o.strip()]
API_TOKEN_TTL = 72 * 3600
API_TOKENS = {}          # token -> срок
API_LOCK = threading.Lock()

SECURITY_HEADERS = {
    'Cache-Control': 'no-store',
    'X-Frame-Options': 'DENY',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer',
    'Strict-Transport-Security': 'max-age=31536000',
}

PAGE = '''<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dynamite Gym — админка</title>
<style>
 html{-webkit-text-size-adjust:100%}
 body{margin:0;background:#F6F4F0;color:#17130F;font:15px/1.5 "Segoe UI",sans-serif}
 header{display:flex;align-items:center;gap:16px;padding:14px 20px;border-bottom:1px solid #D3CDC4;background:#FFFFFF}
 header b{font-size:15px;letter-spacing:.06em}
 header .who{color:#5A5652;font-size:13px}
 header form{margin-left:auto}
 main{max-width:820px;margin:0 auto;padding:20px 20px 80px}
 h1{font-size:20px;margin:0 0 6px}
 h2{font-size:16px;margin:28px 0 10px}
 p.hint{color:#5A5652;font-size:13px;margin:0 0 18px}
 .msg{margin:0 0 18px;padding:12px 14px;border-radius:2px;font-size:14px;white-space:pre-wrap}
 .ok{background:#E9F2E6;border:1px solid #4E7D47;color:#2C5227}
 .err{background:#FBEAE8;border:1px solid #B03A2E;color:#8E1B14}
 .err ul{margin:6px 0 0;padding-left:20px}
 .cards{display:grid;grid-template-columns:1fr;gap:12px}
 .card{display:block;padding:16px 18px;border:1px solid #D3CDC4;border-radius:2px;
   background:#FFFFFF;color:#17130F;text-decoration:none}
 .card b{display:block;font-size:16px;margin-bottom:4px}
 .card span{color:#5A5652;font-size:13px}
 .card:hover{border-color:#C0241C}
 .item{border:1px solid #D3CDC4;border-radius:2px;padding:14px;margin:0 0 14px;background:#F6F4F0}
 .item h3{margin:0 0 12px;font-size:14px;color:#5A5652;font-weight:600}
 .field{margin:0 0 12px}
 .field label{display:block;font-size:13px;color:#5A5652;margin-bottom:4px}
 .field .inline{display:flex;gap:10px;align-items:center}
 input[type=text],input[type=number],textarea,select{
   width:100%;box-sizing:border-box;background:#FFFFFF;color:#17130F;border:2px solid #B3ABA4;
   border-radius:2px;padding:10px 12px;font:15px/1.45 "Segoe UI",sans-serif;min-height:44px}
 textarea{min-height:88px;resize:vertical}
 input[type=checkbox]{width:20px;height:20px;accent-color:#C0241C}
 .check{display:flex;gap:10px;align-items:center;font-size:14px;margin:0 0 12px}
 .check label{color:#17130F}
 .row{display:flex;gap:10px;align-items:center;margin:16px 0 0;flex-wrap:wrap}
 button{min-height:48px;padding:12px 22px;border:2px solid transparent;border-radius:2px;
   background:#C0241C;color:#FFFFFF;font:600 15px "Segoe UI",sans-serif;cursor:pointer}
 button.ghost{background:none;border-color:#B3ABA4;color:#17130F}
 button.danger{background:none;border-color:#B03A2E;color:#8E1B14}
 a{color:#A81F18}
 .grid2{display:grid;grid-template-columns:1fr 1fr;gap:0 14px}
 @media (max-width:560px){.grid2{grid-template-columns:1fr}}
 code{background:#E2DED7;padding:2px 6px;border-radius:2px;font-size:13px}
</style></head><body>
<header><b>DYNAMITE GYM</b><span class="who">админка контента</span>
<form method="post" action="/logout"><button class="ghost" style="min-height:36px;padding:6px 14px">Выйти</button></form></header>
<main>__BODY__</main></body></html>'''


# ---------- файлы и сборка ----------

def content_path(name):
    return os.path.join(CONTENT_DIR, name)


def load_json(name, empty):
    try:
        with open(content_path(name), encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return empty
    except json.JSONDecodeError as e:
        raise SystemExit('%s: JSON сломан (%s) — правьте через «Расширенно»' % (name, e))


def save_json(name, data):
    """Записать JSON и сразу собрать сайт. При падении сборки — откат."""
    path = content_path(name)
    old = None
    old_bytes = b''
    if os.path.isfile(path):
        with open(path, encoding='utf-8') as f:
            old = f.read()
        with open(path, 'rb') as f:
            old_bytes = f.read()
    # переводы строк — как в файле: иначе каждое сохранение меняет все байты
    # (на Windows text-mode превращает \n в \r\n) и даёт ложный diff
    crlf = b'\r\n' in old_bytes
    text = json.dumps(data, ensure_ascii=False, indent=2)
    if old is not None and old.endswith('\n'):
        text += '\r\n' if crlf else '\n'
    if crlf:
        text = text.replace('\n', '\r\n')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    code, out = run([sys.executable, 'build.py', '--apply'])
    if code != 0 and old is not None:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(old)
        run([sys.executable, 'build.py', '--apply'])
        return False, out
    return code == 0, out


def run(cmd):
    r = subprocess.run(cmd, cwd=REPO_DIR, capture_output=True, text=True, shell=False)
    return r.returncode, (r.stdout or '') + (r.stderr or '')


def parse_multipart(body, boundary):
    """Разбор multipart/form-data без cgi (в Python 3.13+ модуль удалён).

    Возвращает (поля, файлы): поля — {имя: строка}, файлы — {имя: (имя, байты)}.
    """
    fields, files = {}, {}
    delimiter = b'--' + boundary
    for chunk in body.split(delimiter):
        if not chunk or chunk.startswith(b'--'):
            continue
        chunk = chunk[2:] if chunk.startswith(b'\r\n') else chunk
        head, sep, data = chunk.partition(b'\r\n\r\n')
        if not sep:
            continue
        if data.endswith(b'\r\n'):
            data = data[:-2]
        head_text = head.decode('utf-8', 'replace')
        name_m = re.search(r'name="([^"]*)"', head_text)
        if not name_m:
            continue
        file_m = re.search(r'filename="([^"]*)"', head_text)
        if file_m:
            files[name_m.group(1)] = (file_m.group(1), data)
        else:
            fields[name_m.group(1)] = data.decode('utf-8', 'replace')
    return fields, files


def fmt_size(size):
    if size >= 1024 * 1024:
        return '%.1f МБ' % (size / (1024 * 1024))
    if size >= 1024:
        return '%d КБ' % round(size / 1024)
    return '%d байт' % size


def photo_paths(slug):
    base = os.path.join(PHOTO_DIR, slug)
    return base + '.webp', base + '.jpg'


def load_brand_history():
    try:
        with open(HISTORY_PATH, encoding='utf-8') as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def add_brand_snapshot(brand):
    """Сохранить копию оформления перед публикацией новой версии."""
    if not isinstance(brand, dict) or not brand:
        return
    items = load_brand_history()
    items.append({'ts': int(time.time()), 'brand': brand})
    items = items[-HISTORY_LIMIT:]
    try:
        os.makedirs(HISTORY_DIR, exist_ok=True)
        tmp = HISTORY_PATH + '.new'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(items, f, ensure_ascii=False, indent=1)
        os.replace(tmp, HISTORY_PATH)
    except OSError:
        pass


def photo_state(slug):
    webp, jpg = photo_paths(slug)
    state = {}
    for kind, path in (('webp', webp), ('jpg', jpg)):
        if os.path.isfile(path):
            state[kind] = {
                'size': os.path.getsize(path),
                'version': int(os.path.getmtime(path)),
            }
    return state


def save_logo(raw):
    """Логотип: прозрачный фон, обрезка, два варианта под тёмную и светлую тему.

    Красное оставляем как есть, тёмные части перекрашиваем: для тёмной темы —
    в светлый, для светлой — в графит. Белый фон исходника становится прозрачным.
    """
    if Image is None:
        return None, 'на сервере нет Pillow — логотип не обработать'
    if not raw:
        return None, 'файл не выбран'
    if len(raw) > 8 * 1024 * 1024:
        return None, 'файл больше 8 МБ'
    try:
        img = Image.open(io.BytesIO(raw))
        img.load()
    except Exception as e:
        return None, 'это не картинка (%s)' % e
    img = ImageOps.exif_transpose(img).convert('RGBA')

    # белый/светлый фон -> прозрачность, если прозрачности в файле нет
    if img.getchannel('A').getextrema()[0] == 255:
        hsv = img.convert('RGB').convert('HSV')
        sat = hsv.getchannel('S')
        lum = img.convert('L')
        colored = sat.point(lambda v: 255 if v > 40 else 0)
        ink = ImageOps.invert(lum)
        img.putalpha(ImageChops.lighter(colored, ink))

    bbox = img.getchannel('A').getbbox()
    if not bbox:
        return None, 'на картинке только пустой фон'
    img = img.crop(bbox)

    if img.height > 240:
        scale = 240 / img.height
        img = img.resize((max(1, round(img.width * scale)), 240), Image.LANCZOS)

    # маска «тёмные серые» части: их перекрашиваем
    sat = img.convert('RGB').convert('HSV').getchannel('S')
    lum = img.convert('L')
    grey = sat.point(lambda v: 255 if v <= 45 else 0)
    dark = lum.point(lambda v: 255 if v < 120 else 0)
    mask = ImageChops.multiply(grey, dark)

    os.makedirs(BRAND_DIR, exist_ok=True)

    def variant(color, name):
        out = img.copy()
        paint = Image.new('RGBA', out.size, color + (255,))
        out.paste(paint, mask=mask)
        path = os.path.join(BRAND_DIR, name)
        out.save(path, 'PNG')
        return path

    variant((23, 19, 15), 'logo-on-light.png')      # для светлой темы
    variant((246, 244, 240), 'logo-on-dark.png')    # для тёмной темы
    return {'w': img.width, 'h': img.height,
            'light': 'assets/brand/logo-on-light.png',
            'dark': 'assets/brand/logo-on-dark.png'}, None


def save_photo(slug, raw):
    """Принять картинку и положить её как <slug>.webp + <slug>.jpg 480x640.

    Кадрируем по центру с запасом вверх (0.35) — лица обычно в верхней части.
    """
    if Image is None:
        return None, 'на сервере нет Pillow — фото не обработать'
    if not raw:
        return None, 'файл не выбран'
    if len(raw) > PHOTO_MAX_BYTES:
        return None, 'файл больше %d МБ' % (PHOTO_MAX_BYTES // (1024 * 1024))
    try:
        img = Image.open(io.BytesIO(raw))
        img.load()
    except Exception as e:
        return None, 'это не картинка (%s)' % e
    if img.width < 240 or img.height < 240:
        return None, 'картинка совсем маленькая: %dx%d' % img.size
    img = ImageOps.exif_transpose(img).convert('RGB')
    resample = getattr(getattr(Image, 'Resampling', Image), 'LANCZOS')
    img = ImageOps.fit(img, PHOTO_SIZE, method=resample, centering=(0.5, 0.35))
    webp, jpg = photo_paths(slug)
    os.makedirs(PHOTO_DIR, exist_ok=True)
    tmp_webp, tmp_jpg = webp + '.new', jpg + '.new'
    img.save(tmp_webp, 'WEBP', quality=PHOTO_WEBP_QUALITY, method=6)
    img.save(tmp_jpg, 'JPEG', quality=PHOTO_JPG_QUALITY, optimize=True, progressive=True)
    os.replace(tmp_webp, webp)
    os.replace(tmp_jpg, jpg)
    return {
        'webp': os.path.getsize(webp),
        'jpg': os.path.getsize(jpg),
        'from': '%dx%d' % (img.width, img.height),
    }, None


# ---------- разбор форм ----------

def fget(form, key, default=''):
    return (form.get(key) or [default])[0].strip()


def fbool(form, key):
    return bool(fget(form, key))


def lines(value):
    return [ln.strip() for ln in value.splitlines() if ln.strip()]


def read_contacts(form):
    return {
        'phone': re.sub(r'\D', '', fget(form, 'phone')),
        'phoneDisplay': fget(form, 'phoneDisplay'),
        'city': fget(form, 'city'),
        'address': fget(form, 'address'),
        'addressShort': fget(form, 'addressShort'),
        'addressNote': fget(form, 'addressNote'),
        'hoursOpen': fget(form, 'hoursOpen'),
        'hoursClose': fget(form, 'hoursClose'),
        'since': fget(form, 'since'),
    }


def validate_contacts(c):
    errors = []
    if len(c['phone']) != 11:
        errors.append('Телефон: нужно 11 цифр, сейчас %d' % len(c['phone']))
    if not c['city']:
        errors.append('Город не может быть пустым')
    if not c['address']:
        errors.append('Адрес не может быть пустым')
    for key, title in (('hoursOpen', 'Открытие'), ('hoursClose', 'Закрытие')):
        m = CLOCK_RE.match(c[key])
        if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
            errors.append('%s: нужен формат 7:00, сейчас «%s»' % (title, c[key]))
    return errors


def apply_contacts(site, c):
    old = site.get('contacts') or {}
    contacts = dict(old)
    contacts.update({k: v for k, v in c.items() if v != ''})
    # если меняли часы, сбрасываем текстовое расписание будни/выходные
    if (c.get('hoursOpen') and c.get('hoursClose')
            and (old.get('hoursOpen') != c['hoursOpen'] or old.get('hoursClose') != c['hoursClose'])):
        contacts.pop('hoursText', None)
        contacts.pop('openingHours', None)
    contacts['phone'] = c['phone']
    since = str(c.get('since') or '')
    if since.isdigit():
        contacts['since'] = int(since)
    else:
        contacts.pop('since', None)
    site['contacts'] = contacts


def read_prices(form):
    total = int(fget(form, 'p_count', '0') or 0)
    items = []
    for i in range(total):
        if fbool(form, 'p%d_del' % i):
            continue
        items.append({
            'label': fget(form, 'p%d_label' % i),
            'amount': fget(form, 'p%d_amount' % i),
            'per': fget(form, 'p%d_per' % i),
            'features': lines(fget(form, 'p%d_features' % i)),
            'featured': fbool(form, 'p%d_featured' % i),
            'chip': fget(form, 'p%d_chip' % i),
            'button': fget(form, 'p%d_button' % i) or 'Выбрать',
            'buttonStyle': fget(form, 'p%d_style' % i) or 'outline',
        })
    return items


def validate_price_list(data, label):
    errors = []
    if data is None:
        return errors
    if not isinstance(data, dict):
        return ['%s: нужен объект с title, note и items' % label]
    title = str(data.get('title') or '').strip()
    if not title:
        errors.append('%s: нужен заголовок' % label)
    elif len(title) > 60:
        errors.append('%s: заголовок длиннее 60 символов' % label)
    note = data.get('note')
    if note is not None and not isinstance(note, str):
        errors.append('%s: примечание должно быть текстом' % label)
    elif isinstance(note, str) and len(note) > 300:
        errors.append('%s: примечание длиннее 300 символов' % label)
    items = data.get('items')
    if items is None:
        return errors
    if not isinstance(items, list):
        return ['%s: items — список' % label]
    if len(items) > 12:
        errors.append('%s: больше 12 строк' % label)
    for i, item in enumerate(items, 1):
        if not isinstance(item, dict):
            errors.append('%s: строка %d не объект' % (label, i))
            continue
        if not str(item.get('label') or '').strip():
            errors.append('%s: строка %d без названия' % (label, i))
        elif len(str(item['label'])) > 80:
            errors.append('%s: строка %d — название длиннее 80' % (label, i))
        if not str(item.get('amount') or '').strip():
            errors.append('%s: строка %d без цены' % (label, i))
        elif len(str(item['amount'])) > 40:
            errors.append('%s: строка %d — цена длиннее 40' % (label, i))
    return errors


def validate_prices(prices):
    errors = []
    if not prices:
        errors.append('Нужен хотя бы один тариф')
    for i, p in enumerate(prices, 1):
        if not p['label']:
            errors.append('Тариф %d: пустое название' % i)
        if not p['amount']:
            errors.append('Тариф %d: пустая цена' % i)
        elif not any(ch.isdigit() for ch in p['amount']):
            errors.append('Тариф %d: в цене нет цифр («%s»)' % (i, p['amount']))
        if p['buttonStyle'] not in ('outline', 'primary'):
            errors.append('Тариф %d: непонятный стиль кнопки' % i)
    return errors


def read_schedule(form):
    cols = int(fget(form, 's_cols', '0') or 0)
    columns = [{'key': fget(form, 'c%d_key' % i), 'title': fget(form, 'c%d_title' % i)}
               for i in range(cols)]
    rows = int(fget(form, 's_rows', '0') or 0)
    days = []
    for i in range(rows):
        if fbool(form, 'd%d_del' % i):
            continue
        cells = [fget(form, 'd%d_c%d' % (i, c)) for c in range(cols)]
        days.append({'day': fget(form, 'd%d_day' % i), 'cells': cells})
    return {
        'caption': fget(form, 's_caption'),
        'firstColumn': fget(form, 's_first'),
        'columns': columns,
        'days': days,
        'note': fget(form, 's_note'),
    }


def read_faq(form):
    total = int(fget(form, 'q_count', '0') or 0)
    items = []
    for i in range(total):
        if fbool(form, 'q%d_del' % i):
            continue
        items.append({'q': fget(form, 'q%d_q' % i), 'a': fget(form, 'q%d_a' % i)})
    return items


def validate_faq(faq):
    errors = []
    if not faq:
        errors.append('Нужен хотя бы один вопрос')
    for i, item in enumerate(faq, 1):
        if not item['q']:
            errors.append('Вопрос %d: пустой текст' % i)
        if not item['a']:
            errors.append('Вопрос %d: пустой ответ' % i)
    return errors


def read_trainers(form):
    total = int(fget(form, 't_count', '0') or 0)
    items = []
    for i in range(total):
        if fbool(form, 't%d_del' % i):
            continue
        order = fget(form, 't%d_order' % i)
        items.append({
            'slug': fget(form, 't%d_slug' % i),
            'name': fget(form, 't%d_name' % i),
            'role': fget(form, 't%d_role' % i) or 'Тренер',
            'order': int(order) if order.isdigit() else 999,
            'published': fbool(form, 't%d_published' % i),
        })
    return items


BLOCK_LABELS = {
    'ticker': 'бегущая строка',
    'facts': 'факты первого экрана',
    'about': 'карточки «Зал»',
    'programs': 'карточки «Программы»',
    'why': 'пункты «Почему мы»',
    'dirs': 'направления в анкете',
}
BLOCK_SIMPLE = ('ticker', 'facts', 'dirs')
BLOCK_CARDS = ('about', 'programs', 'why')


def validate_blocks(blocks):
    errors = []
    if not isinstance(blocks, dict) or not blocks:
        return ['Нет блоков для сохранения']
    for key in BLOCK_SIMPLE:
        items = blocks.get(key)
        if not isinstance(items, list) or not items:
            errors.append('%s: нужен хотя бы один пункт' % BLOCK_LABELS[key])
            continue
        for i, value in enumerate(items, 1):
            if not isinstance(value, str) or not value.strip():
                errors.append('%s: пустой пункт %d' % (BLOCK_LABELS[key], i))
    for key in BLOCK_CARDS:
        items = blocks.get(key)
        if not isinstance(items, list) or not items:
            errors.append('%s: нужна хотя бы одна карточка' % BLOCK_LABELS[key])
            continue
        for i, item in enumerate(items, 1):
            if not isinstance(item, dict):
                errors.append('%s: карточка %d не объект' % (BLOCK_LABELS[key], i))
                continue
            if not str(item.get('title') or '').strip():
                errors.append('%s: карточка %d без заголовка' % (BLOCK_LABELS[key], i))
            if not str(item.get('desc') or '').strip():
                errors.append('%s: карточка %d без текста' % (BLOCK_LABELS[key], i))
    return errors


HEX_RE = re.compile(r'^#[0-9A-Fa-f]{6}$')


def validate_brand(brand):
    errors = []
    if not isinstance(brand, dict):
        return ['Нет настроек оформления']
    try:
        build = _build_module()
        known = set(build.PALETTES)
    except Exception:
        known = set()
    preset_ids = {str(item.get('id')) for item in (brand.get('presets') or [])
                  if isinstance(item, dict)}
    for field, label in (('palette', 'Палитра'),
                         ('paletteDark', 'Палитра тёмной темы'),
                         ('paletteLight', 'Палитра светлой темы')):
        value = brand.get(field)
        if value is None:
            if field == 'palette' and not brand.get('paletteDark'):
                errors.append('Палитра: выбери схему или свою')
            continue
        if not isinstance(value, str) or not value:
            errors.append('%s: выбери схему или свою' % label)
            continue
        if value == 'custom':
            continue
        if value.startswith('preset:'):
            if value.split(':', 1)[1] not in preset_ids:
                errors.append('%s: своей палитры больше нет — выбери другую' % label)
            continue
        if known and value not in known:
            errors.append('%s: неизвестная схема %r' % (label, value))
    for field, label in (('custom', 'Своя палитра'), ('customLight', 'Своя светлая тема')):
        custom = brand.get(field)
        if custom is None:
            continue
        if not isinstance(custom, dict):
            errors.append('%s: нужен набор четырёх цветов' % label)
            continue
        for key, name in (('bg', 'Фон'), ('surface', 'Поверхность'),
                          ('text', 'Текст'), ('accent', 'Акцент')):
            value = custom.get(key)
            if value and not HEX_RE.match(str(value)):
                errors.append('%s, %s: нужен цвет вида #1A1A1B' % (label, name))
    presets = brand.get('presets')
    if presets is not None:
        if not isinstance(presets, list):
            errors.append('Свои палитры: нужен список')
        else:
            if len(presets) > 12:
                errors.append('Своих палитр больше 12 — удали лишние')
            ids = set()
            for item in presets:
                if not isinstance(item, dict):
                    errors.append('Своя палитра: каждая запись — объект')
                    continue
                pid = str(item.get('id') or '').strip()
                if not pid or pid in ids:
                    errors.append('Своя палитра: пустой или повторяющийся id')
                ids.add(pid)
                if not str(item.get('title') or '').strip():
                    errors.append('Своя палитра: нужно название')
                for key, label in (('bg', 'Фон'), ('surface', 'Поверхность'),
                                   ('text', 'Текст'), ('accent', 'Акцент')):
                    value = (item.get('custom') or {}).get(key)
                    if not value or not HEX_RE.match(str(value)):
                        errors.append('Своя палитра «%s», %s: нужен цвет #RRGGBB'
                                      % (item.get('title') or pid, label))
                light_base = item.get('customLight')
                if light_base is not None:
                    if not isinstance(light_base, dict):
                        errors.append('Своя палитра «%s»: светлая тема должна быть набором'
                                      % (item.get('title') or pid))
                    else:
                        for key, label in (('bg', 'Фон'), ('surface', 'Поверхность'),
                                           ('text', 'Текст'), ('accent', 'Акцент')):
                            value = light_base.get(key)
                            if value and not HEX_RE.match(str(value)):
                                errors.append('Своя палитра «%s», светлая тема, %s: '
                                              'нужен цвет #RRGGBB'
                                              % (item.get('title') or pid, label))
    if isinstance(brand.get('palette'), str) and brand['palette'].startswith('preset:'):
        pid = brand['palette'].split(':', 1)[1]
        known = {str(item.get('id')) for item in (presets or []) if isinstance(item, dict)}
        if pid not in known:
            errors.append('Выбрана своя палитра, которой больше нет — выбери другую')
    if not isinstance(brand.get('fonts'), str) or not brand['fonts']:
        errors.append('Шрифты: выбери набор или свои')
    if brand.get('fonts') == 'custom':
        try:
            catalog = {item['family'] for item in _build_module().font_catalog()}
        except Exception:
            catalog = set()
        for key, label in (('displayFont', 'заголовков'), ('textFont', 'текста')):
            value = brand.get(key)
            if not value:
                errors.append('Свой шрифт %s: выбери из списка' % label)
            elif catalog and value not in catalog:
                errors.append('Свой шрифт %s: «%s» нет в каталоге' % (label, value))
    height = brand.get('logoHeight')
    if not isinstance(height, int) or not 24 <= height <= 96:
        errors.append('Высота логотипа: число от 24 до 96')
    for key in ('logoLight', 'logoDark'):
        value = brand.get(key, '')
        if value and not str(value).startswith('assets/brand/'):
            errors.append('%s: путь должен быть в assets/brand/' % key)
    return errors


def validate_legal(legal):
    errors = []
    if not isinstance(legal, dict):
        return ['Нет юридических данных']
    operator = str(legal.get('operator') or '').strip()
    if not operator:
        errors.append('Оператор: укажи название (ИП или ООО)')
    updated = str(legal.get('updated') or '').strip()
    if not re.match(r'^\d{4}-\d{2}-\d{2}$', updated):
        errors.append('Дата редакции: нужен формат 2026-11-29')
    else:
        try:
            time.strptime(updated, '%Y-%m-%d')
        except ValueError:
            errors.append('Дата редакции: такой даты нет')
    email = str(legal.get('email') or '').strip()
    if email and not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
        errors.append('E-mail: не похоже на адрес')
    for key, label in (('inn', 'ИНН'), ('ogrn', 'ОГРН')):
        value = str(legal.get(key) or '').strip()
        if value and not re.match(r'^\d{10,15}$', value):
            errors.append('%s: только цифры (10–15 знаков)' % label)
    return errors


def validate_texts(texts):
    errors = []
    if not isinstance(texts, dict) or not texts:
        return ['Нет текстов для сохранения']
    for key, value in texts.items():
        if not isinstance(value, str):
            errors.append('%s: должен быть текстом' % key)
        elif not value.strip():
            errors.append('%s: пустой текст' % key)
    return errors


def normalize_schedule(schedule):
    """Канонический порядок ключей: иначе no-op сохранение даёт ложный дифф."""
    if not isinstance(schedule, dict):
        return schedule
    out = dict(schedule)
    if isinstance(schedule.get('columns'), list):
        out['columns'] = [
            {'key': col.get('key', ''), 'title': col.get('title', '')}
            if isinstance(col, dict) else col
            for col in schedule['columns']
        ]
    if isinstance(schedule.get('days'), list):
        out['days'] = [
            {'day': day.get('day', ''), 'cells': list(day.get('cells') or [])}
            if isinstance(day, dict) else day
            for day in schedule['days']
        ]
    return out


def validate_schedule(schedule):
    errors = []
    columns = (schedule or {}).get('columns') or []
    days = (schedule or {}).get('days') or []
    if not columns:
        errors.append('Нужна хотя бы одна колонка расписания')
    if not days:
        errors.append('Нужен хотя бы один день')
    keys = []
    for i, col in enumerate(columns, 1):
        key = str(col.get('key') or '').strip()
        if not key:
            errors.append('Колонка %d: пустой ключ (он же подпись в карточках на телефоне)' % i)
        elif key in keys:
            errors.append('Колонка %d: ключ «%s» повторяется' % (i, key))
        keys.append(key)
        if not str(col.get('title') or '').strip():
            errors.append('Колонка %d: пустой заголовок' % i)
    for i, row in enumerate(days, 1):
        if not str(row.get('day') or '').strip():
            errors.append('Строка %d: пустое название дня' % i)
        cells = row.get('cells') or []
        if len(cells) != len(columns):
            errors.append('Строка %d (%s): значений %d, а колонок %d'
                          % (i, row.get('day') or '—', len(cells), len(columns)))
    return errors


def validate_trainers(items):
    errors = []
    if not items:
        errors.append('Нужен хотя бы один тренер')
    seen = set()
    for i, t in enumerate(items, 1):
        if not t['name']:
            errors.append('Тренер %d: пустое имя' % i)
        if not SLUG_RE.match(t['slug']):
            errors.append('Тренер %d: адрес страницы «%s» — только латиница, цифры и дефис'
                          % (i, t['slug']))
        elif t['slug'] in seen:
            errors.append('Адрес страницы «%s» повторяется' % t['slug'])
        seen.add(t['slug'])
        for key, label in (('tier', 'Подпись над именем'), ('experience', 'Опыт работы'),
                           ('education', 'Образование')):
            value = t.get(key)
            if value is not None and not isinstance(value, str):
                errors.append('Тренер %d: «%s» должен быть строкой' % (i, label))
            elif isinstance(value, str) and len(value) > 600:
                errors.append('Тренер %d: «%s» длиннее 200 символов' % (i, label))
        for key, label in (('profile', 'Направления'), ('specializations', 'Специализации')):
            value = t.get(key)
            if value is None:
                continue
            if not isinstance(value, list):
                errors.append('Тренер %d: «%s» — список' % (i, label))
                continue
            for item in value:
                if not isinstance(item, str) or not item.strip():
                    errors.append('Тренер %d: «%s» — непустые строки' % (i, label))
                elif len(item) > 120:
                    errors.append('Тренер %d: «%s» — строка длиннее 120 символов' % (i, label))
        phone = t.get('phone')
        if phone:
            digits = re.sub(r'\D', '', str(phone))
            if len(digits) not in (10, 11):
                errors.append('Тренер %d: телефон — 10 или 11 цифр' % i)
        bio = t.get('bio')
        if bio is not None:
            if not isinstance(bio, str):
                errors.append('Тренер %d: биография должна быть текстом' % i)
            elif len(bio) > 4000:
                errors.append('Тренер %d: биография длиннее 4000 символов' % i)
        reviews = t.get('reviews')
        if reviews is not None:
            if not isinstance(reviews, list):
                errors.append('Тренер %d: отзывы — список' % i)
            else:
                for item in reviews:
                    if not isinstance(item, dict) or not str(item.get('text') or '').strip():
                        errors.append('Тренер %d: у отзыва нет текста' % i)
                        break
                    rating = item.get('rating')
                    if rating is not None and (not isinstance(rating, int) or not 1 <= rating <= 5):
                        errors.append('Тренер %d: оценка отзыва — целое 1..5' % i)
                        break
    return errors


def next_slug(items):
    numbers = [int(m.group(1)) for m in
               (re.match(r't-(\d+)$', t.get('slug', '')) for t in items) if m]
    return 't-%02d' % ((max(numbers) if numbers else 0) + 1)


# ---------- HTML-помощники ----------

def esc(value):
    return html.escape('' if value is None else str(value), quote=True)


def field(label, name, value, kind='text', hint=''):
    hint_html = '<span class="who">%s</span>' % esc(hint) if hint else ''
    return ('<div class="field"><label for="%s">%s</label>'
            '<input id="%s" name="%s" type="%s" value="%s" />%s</div>'
            % (esc(name), esc(label), esc(name), esc(name), esc(kind), esc(value), hint_html))


def area(label, name, value, rows=3):
    return ('<div class="field"><label for="%s">%s</label>'
            '<textarea id="%s" name="%s" rows="%d">%s</textarea></div>'
            % (esc(name), esc(label), esc(name), esc(name), rows, esc(value)))


def check(label, name, checked):
    return ('<div class="check"><input id="%s" name="%s" type="checkbox" value="1"%s />'
            '<label for="%s">%s</label></div>'
            % (esc(name), esc(name), ' checked' if checked else '', esc(name), esc(label)))


def select_field(label, name, value, options):
    opts = ''.join('<option value="%s"%s>%s</option>'
                   % (esc(v), ' selected' if v == value else '', esc(text))
                   for v, text in options)
    return ('<div class="field"><label for="%s">%s</label>'
            '<select id="%s" name="%s">%s</select></div>'
            % (esc(name), esc(label), esc(name), esc(name), opts))


def errors_block(errors):
    if not errors:
        return ''
    return ('<div class="msg err"><b>Не сохранил, поправь:</b><ul>%s</ul></div>'
            % ''.join('<li>%s</li>' % esc(e) for e in errors))


def saved_block(ok, out):
    tail = (out or '').strip()
    if len(tail) > 600:
        tail = '…' + tail[-600:]
    cls = 'ok' if ok else 'err'
    title = 'Сохранено, сайт пересобран.' if ok else 'Сохранено, но сборка упала — файл откатил.'
    return '<div class="msg %s">%s\n%s</div>' % (cls, esc(title), esc(tail))


def item_header(index, title, prefix, deletable=True):
    delete = ('<label class="check" style="margin:0 0 0 auto"><input type="checkbox" '
              'name="%s%d_del" value="1" /> удалить</label>' % (prefix, index)) if deletable else ''
    return '<div class="row" style="margin:0 0 10px"><h3 style="margin:0">%s</h3>%s</div>' % (esc(title), delete)


# ---------- страницы ----------

def page_dashboard():
    trainers = load_json('trainers.json', [])
    site = load_json('site.json', {})
    published = len([t for t in trainers if t.get('published', True)])
    c = site.get('contacts') or {}
    return '''<h1>Контент сайта</h1>
<p class="hint">Правь данные, потом нажми «Опубликовать» — сайт обновится через минуту.</p>
<div class="cards">
  <a class="card" href="/contacts"><b>Контакты</b>
    <span>%s · %s · ежедневно %s–%s</span></a>
  <a class="card" href="/prices"><b>Цены</b>
    <span>тарифов: %d</span></a>
  <a class="card" href="/faq"><b>Частые вопросы</b>
    <span>вопросов: %d</span></a>
  <a class="card" href="/schedule"><b>Расписание</b>
    <span>%d дней, %d колонки</span></a>
  <a class="card" href="/trainers"><b>Тренеры</b>
    <span>на сайте: %d</span></a>
  <a class="card" href="/photos"><b>Фото тренеров</b>
    <span>загрузить или заменить портрет</span></a>
</div>
<h2>Публикация</h2>
<p class="hint">Сборка уже прошла при сохранении. Кнопка ниже отправляет изменения в GitHub.</p>
<form method="post" action="/publish"><button>Опубликовать изменения</button></form>
<h2>Расширенно</h2>
<p class="hint">Исходные файлы данных. Нужны, только если формы чего-то не умеют.</p>
<p><a href="/edit?file=trainers.json">trainers.json</a> · <a href="/edit?file=site.json">site.json</a></p>
''' % (esc(c.get('phoneDisplay') or c.get('phone') or '—'),
       esc(c.get('address') or '—'),
       esc(c.get('hoursOpen') or '—'), esc(c.get('hoursClose') or '—'),
       len(site.get('prices') or []), len(site.get('faq') or []),
       len((site.get('schedule') or {}).get('days') or []),
       len((site.get('schedule') or {}).get('columns') or []), published)


def page_contacts(errors=(), values=None, saved=''):
    site = load_json('site.json', {})
    c = dict(site.get('contacts') or {})
    if values:
        c.update(values)
    body = ['<h1>Контакты</h1>',
            '<p class="hint">Эти данные подставляются в шапку, первый экран, карточки контактов,'
            ' анкету, страницы тренеров и разметку для поисковиков.</p>',
            saved, errors_block(errors),
            '<form method="post" action="/contacts">',
            '<div class="grid2">',
            field('Телефон, только цифры', 'phone', c.get('phone', '')),
            field('Как показывать телефон', 'phoneDisplay', c.get('phoneDisplay', '')),
            field('Город', 'city', c.get('city', '')),
            field('Год открытия', 'since', c.get('since', ''), kind='number'),
            '</div>',
            field('Адрес', 'address', c.get('address', ''), hint='например: просп. Ямашева, 71А, 3 этаж'),
            field('Короткий адрес для первого экрана', 'addressShort', c.get('addressShort', ''), hint='например: Ямашева, 71А'),
            field('Как найти вход', 'addressNote', c.get('addressNote', '')),
            '<div class="grid2">',
            field('Открываемся', 'hoursOpen', c.get('hoursOpen', ''), hint='например: 7:00'),
            field('Закрываемся', 'hoursClose', c.get('hoursClose', ''), hint='например: 22:00'),
            '</div>',
            '<div class="row"><button name="action" value="save">Сохранить</button>'
            '<a href="/">← назад</a></div></form>']
    return ''.join(body)


def page_prices(prices, errors=(), saved=''):
    body = ['<h1>Цены</h1>',
            '<p class="hint">Первый экран сайта и блок «Абонементы» берут тарифы отсюда.'
            ' «Популярный» показывает плашку на карточке.</p>',
            saved, errors_block(errors),
            '<form method="post" action="/prices">',
            '<input type="hidden" name="p_count" value="%d" />' % len(prices)]
    for i, p in enumerate(prices):
        body.append('<div class="item">')
        body.append(item_header(i, 'Тариф %d' % (i + 1), 'p'))
        body.append('<div class="grid2">')
        body.append(field('Название', 'p%d_label' % i, p.get('label', '')))
        body.append(field('Цена', 'p%d_amount' % i, p.get('amount', '')))
        body.append('</div>')
        body.append(field('Подпись под ценой', 'p%d_per' % i, p.get('per', '')))
        body.append('<div class="grid2">')
        body.append(field('Плашка (можно пусто)', 'p%d_chip' % i, p.get('chip', '')))
        body.append(field('Текст кнопки', 'p%d_button' % i, p.get('button', 'Выбрать')))
        body.append('</div>')
        body.append(area('Что входит — по строке на пункт', 'p%d_features' % i,
                         '\n'.join(p.get('features') or []), rows=4))
        body.append('<div class="grid2">')
        body.append(select_field('Кнопка', 'p%d_style' % i, p.get('buttonStyle', 'outline'),
                                 [('outline', 'обычная'), ('primary', 'яркая')]))
        body.append(check('Выделить как популярный', 'p%d_featured' % i, p.get('featured')))
        body.append('</div>')
        body.append('</div>')
    body.append('<div class="row"><button name="action" value="save">Сохранить</button>'
                '<button class="ghost" name="action" value="add">+ Добавить тариф</button>'
                '<a href="/">← назад</a></div></form>')
    return ''.join(body)


def page_schedule(schedule, errors=(), saved=''):
    schedule = schedule or {}
    columns = schedule.get('columns') or []
    days = schedule.get('days') or []
    body = ['<h1>Расписание</h1>',
            '<p class="hint">Таблица на сайте и карточки по дням на телефоне берутся отсюда. '
            'В карточках подпись колонки — «ключ», коротко: утро, вечер, дети.</p>',
            saved, errors_block(errors),
            '<form method="post" action="/schedule">',
            '<input type="hidden" name="s_cols" value="%d" />' % len(columns),
            '<input type="hidden" name="s_rows" value="%d" />' % len(days),
            field('Подпись таблицы', 's_caption', schedule.get('caption', 'Расписание групповых занятий')),
        field('Первая колонка', 's_first', schedule.get('firstColumn', 'День')),
            '<h2>Колонки</h2>']
    for i, col in enumerate(columns):
        body.append('<div class="item">')
        body.append(item_header(i, 'Колонка %d' % (i + 1), 'c', deletable=False))
        body.append('<div class="grid2">')
        body.append(field('Заголовок', 'c%d_title' % i, col.get('title', '')))
        body.append(field('Ключ для телефона', 'c%d_key' % i, col.get('key', ''), hint='например утро'))
        body.append('</div></div>')
    body.append('<h2>Дни</h2>')
    for i, row in enumerate(days):
        body.append('<div class="item">')
        body.append(item_header(i, 'День %d' % (i + 1), 'd'))
        body.append(field('День', 'd%d_day' % i, row.get('day', ''), hint='например ПН'))
        cells = row.get('cells') or []
        for c, col in enumerate(columns):
            body.append(field(col.get('title') or col.get('key') or ('колонка %d' % (c + 1)),
                              'd%d_c%d' % (i, c), cells[c] if c < len(cells) else '',
                              hint='«—» если занятия нет'))
        body.append('</div>')
    body.append(area('Примечание под таблицей', 's_note', schedule.get('note', ''), rows=2))
    body.append('<div class="row"><button name="action" value="save">Сохранить</button>'
                '</div></form>')
    return ''.join(body)


def page_faq(faq, errors=(), saved=''):
    body = ['<h1>Частые вопросы</h1>',
            '<p class="hint">Вопросы из этого списка показываются на сайте и попадают'
            ' в разметку для поисковиков.</p>',
            saved, errors_block(errors),
            '<form method="post" action="/faq">',
            '<input type="hidden" name="q_count" value="%d" />' % len(faq)]
    for i, item in enumerate(faq):
        body.append('<div class="item">')
        body.append(item_header(i, 'Вопрос %d' % (i + 1), 'q'))
        body.append(field('Вопрос', 'q%d_q' % i, item.get('q', '')))
        body.append(area('Ответ', 'q%d_a' % i, item.get('a', ''), rows=4))
        body.append('</div>')
    body.append('<div class="row"><button name="action" value="save">Сохранить</button>'
                '<button class="ghost" name="action" value="add">+ Добавить вопрос</button>'
                '<a href="/">← назад</a></div></form>')
    return ''.join(body)


def page_trainers(items, errors=(), saved=''):
    published = len([t for t in items if t.get('published', True)])
    body = ['<h1>Тренеры</h1>',
            '<p class="hint">На сайте %d %s. Снятая галочка «На сайте» убирает карточку'
            ' и страницу тренера. Фото пока кладутся вручную — файл <code>assets/trainers/&lt;адрес&gt;.webp</code>'
            ' и такой же <code>.jpg</code>.</p>' % (published, plural(published, 'тренер', 'тренера', 'тренеров')),
            saved, errors_block(errors),
            '<form method="post" action="/trainers">',
            '<input type="hidden" name="t_count" value="%d" />' % len(items)]
    for i, t in enumerate(items):
        body.append('<div class="item">')
        body.append(item_header(i, t.get('name') or 'Новый тренер', 't'))
        body.append('<div class="grid2">')
        body.append(field('Имя', 't%d_name' % i, t.get('name', '')))
        body.append(field('Роль', 't%d_role' % i, t.get('role', 'Тренер')))
        body.append('</div>')
        body.append('<div class="grid2">')
        body.append(field('Порядок', 't%d_order' % i, t.get('order', 999), kind='number'))
        body.append(field('Адрес страницы', 't%d_slug' % i, t.get('slug', ''), hint='латиница, например t-11'))
        body.append('</div>')
        body.append(check('На сайте', 't%d_published' % i, t.get('published', True)))
        body.append('</div>')
    body.append('<div class="row"><button name="action" value="save">Сохранить</button>'
                '<button class="ghost" name="action" value="add">+ Добавить тренера</button>'
                '<a href="/">← назад</a></div></form>')
    return ''.join(body)


def page_photos(items, saved='', errors=()):
    rows = []
    for t in items:
        state = photo_state(t['slug'])
        version = state.get('webp', {}).get('version', 0)
        preview = ('<img src="../assets/trainers/%s.webp?v=%d" alt="" '
                   'style="width:96px;height:128px;object-fit:cover;border-radius:2px;'
                   'border:1px solid #D3CDC4;background:#E2DED7" />' % (esc(t['slug']), version))
        if state:
            sizes = ' · '.join('%s %d КБ' % (k.upper(), v['size'] // 1024)
                               for k, v in sorted(state.items()))
            note = sizes
        else:
            note = 'фото нет — карточка на сайте будет битой'
        rows.append('''<div class="item">
  <div class="row" style="margin:0 0 10px;align-items:flex-start;gap:14px">
    %s
    <div>
      <h3 style="margin:0">%s</h3>
      <div class="who">%s</div>
      <div class="who">%s</div>
    </div>
  </div>
  <form method="post" action="/upload" enctype="multipart/form-data">
    <input type="hidden" name="slug" value="%s" />
    <div class="field"><label for="file-%s">Новое фото (JPG или PNG, до 12 МБ)</label>
      <input id="file-%s" name="photo" type="file" accept="image/jpeg,image/png,image/webp" />
    </div>
    <div class="row"><button>Загрузить фото</button></div>
  </form>
</div>''' % (preview, esc(t.get('name', '')), esc(t['slug']), esc(note),
            esc(t['slug']), esc(t['slug']), esc(t['slug'])))
    return ('<h1>Фото тренеров</h1>'
            '<p class="hint">Фото режется до 480×640 (как в разметке) и сохраняется в двух '
            'форматах: WebP для сайта и JPG как запасной. Картинку лучше давать '
            'вертикальную, лицо в верхней трети.</p>'
            '%s%s<div class="cards">%s</div>'
            '<div class="row"><a href="/">← назад</a></div>'
            % (saved, errors_block(errors), ''.join(rows)))


def plural(n, one, few, many):
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


def page_raw(name, text, errors=()):
    return ('<h1>%s</h1><p class="hint">Исходный JSON. Сохрани файл, потом нажми'
            ' «Опубликовать» на главной.</p>%s'
            '<form method="post" action="/save">'
            '<input type="hidden" name="file" value="%s" />'
            '<textarea name="text" spellcheck="false" rows="24">%s</textarea>'
            '<div class="row"><button>Сохранить файл</button><a href="/">← назад</a></div></form>'
            % (esc(name), errors_block(errors), esc(name), esc(text)))


# ---------- HTTP ----------

class Handler(BaseHTTPRequestHandler):
    server_version = 'dynamite-admin'

    def log_message(self, fmt, *args):
        sys.stdout.write('%s - %s\n' % (self.address_string(), fmt % args))

    def client_ip(self):
        # За туннелем настоящий адрес в X-Forwarded-For. Берём ПОСЛЕДНИЙ хоп —
        # его добавляет наш прокси; первые мог подставить сам клиент, и тогда
        # блокировку после неудачных паролей легко обойти сменой заголовка.
        parts = [p.strip() for p in (self.headers.get('X-Forwarded-For') or '').split(',')]
        parts = [p for p in parts if p]
        candidate = parts[-1] if parts else ''
        if candidate and not candidate.startswith(('127.', '10.', '192.168.', '::1')):
            return candidate
        return self.client_address[0]

    def password_ok(self):
        head = self.headers.get('Authorization', '')
        if not head.startswith('Basic '):
            return False
        try:
            user, _, pwd = base64.b64decode(head[6:]).decode('utf-8').partition(':')
        except Exception:
            return False
        return (hmac.compare_digest(user, ADMIN_USER)
                and hmac.compare_digest(pwd, ADMIN_PASS))

    def auth_state(self):
        """'ok' | 'denied' | 'locked' — с задержкой и блокировкой по IP."""
        ip = self.client_ip()
        now = time.time()
        with AUTH_LOCK:
            fails, until = AUTH_TABLE.get(ip, [0, 0])
            if until > now:
                self.lock_left = int(until - now)
                return 'locked'
            if self.password_ok():
                AUTH_TABLE.pop(ip, None)
                return 'ok'
            fails += 1
            if fails >= AUTH_LOCK_AFTER:
                AUTH_TABLE[ip] = [0, now + AUTH_LOCK_SECONDS]
            else:
                AUTH_TABLE[ip] = [fails, 0]
        time.sleep(AUTH_FAIL_DELAY)
        return 'denied'

    def authed(self):
        """Совместимость: True только при успешной проверке."""
        return self.auth_state() == 'ok'

    def query_token(self):
        query = parse_qs(urlparse(self.path).query)
        return (query.get('token') or [''])[0].strip()

    def bearer_token(self):
        head = self.headers.get('Authorization', '')
        if head.startswith('Bearer '):
            return head[7:].strip()
        return ''

    def token_ok(self, token):
        now = time.time()
        with API_LOCK:
            expires = API_TOKENS.get(token)
            if not expires:
                return False
            if expires < now:
                API_TOKENS.pop(token, None)
                return False
            return True

    def issue_token(self):
        token = secrets.token_urlsafe(32)
        with API_LOCK:
            API_TOKENS[token] = time.time() + API_TOKEN_TTL
        return token

    def api_origin(self):
        origin = self.headers.get('Origin') or ''
        return origin if origin in API_ORIGINS else ''

    def api_cors(self):
        origin = self.api_origin()
        if not origin:
            return {}
        return {
            'Access-Control-Allow-Origin': origin,
            'Vary': 'Origin',
            'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
            'Access-Control-Allow-Headers': 'Authorization, Content-Type',
            'Access-Control-Max-Age': '600',
        }

    def api_send(self, code, payload):
        data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        extra = self.api_cors()
        extra['Content-Security-Policy'] = "default-src 'none'; frame-ancestors 'none'"
        self._start(code, 'application/json; charset=utf-8', len(data), extra)
        self.wfile.write(data)

    def login_attempt(self, password):
        ip = self.client_ip()
        now = time.time()
        with AUTH_LOCK:
            fails, until = AUTH_TABLE.get(ip, [0, 0])
            if until > now:
                return 'locked', int(until - now)
            if hmac.compare_digest(password, ADMIN_PASS):
                AUTH_TABLE.pop(ip, None)
                return 'ok', 0
            fails += 1
            if fails >= AUTH_LOCK_AFTER:
                AUTH_TABLE[ip] = [0, now + AUTH_LOCK_SECONDS]
            else:
                AUTH_TABLE[ip] = [fails, 0]
        time.sleep(AUTH_FAIL_DELAY)
        return 'denied', 0

    def api_state(self):
        site = load_json('site.json', {})
        trainers = load_json('trainers.json', [])
        photos = {t['slug']: photo_state(t['slug']) for t in trainers}
        code, head = run(['git', 'rev-parse', '--short', 'HEAD'])
        _, dirty = run(['git', 'status', '--porcelain'])
        return {
            'ok': True,
            'site': {
                'contacts': site.get('contacts') or {},
                'texts': site.get('texts') or {},
                'brand': site.get('brand') or {},
                'legal': site.get('legal') or {},
                'blocks': site.get('blocks') or {},
                'schedule': site.get('schedule') or {},
                'prices': site.get('prices') or [],
                'pricesExtra': site.get('pricesExtra') or {},
                'pricesKids': site.get('pricesKids') or {},
                'faq': site.get('faq') or [],
            },
            'trainers': trainers,
            'photos': photos,
            'repo': {
                'head': head.strip(),
                'dirty': bool(dirty.strip()),
            },
        }

    def read_json_body(self, length):
        if length > MAX_JSON_BYTES:
            # Тело читаем и выбрасываем: если ответить, не дочитав, клиент
            # получает сброс соединения вместо внятной ошибки.
            remaining = length
            while remaining > 0:
                chunk = self.rfile.read(min(65536, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)
            self._too_big = True
            return None, 'слишком большое тело запроса (максимум %d КБ)' % (MAX_JSON_BYTES // 1024)
        raw = self.rfile.read(length) if length else b'{}'
        try:
            return json.loads(raw.decode('utf-8') or '{}'), None
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            return None, 'тело запроса не JSON: %s' % e

    def api_options(self):
        try:
            build = _build_module()
        except Exception as e:  # pragma: no cover
            return self.api_send(500, {'ok': False, 'errors': ['не читаются настройки: %s' % e]})
        def palette_tokens_l(data, scheme):
            if 'base' in data:
                return build.tokens_from_base(data['base'][scheme], scheme, min_accent=3.0)
            return data[scheme]

        palettes = [
            {'key': key, 'title': data['title'], 'note': data['note'],
             'dark': palette_tokens_l(data, 'dark'),
             'light': palette_tokens_l(data, 'light')}
            for key, data in build.PALETTES.items()
        ]
        fonts = [
            {'key': key, 'title': data['title'], 'note': data['note'],
             'display': data['display'], 'text': data['text']}
            for key, data in build.FONT_PRESETS.items()
        ]
        return self.api_send(200, {'ok': True, 'palettes': palettes, 'fonts': fonts,
                                   'catalog': build.font_catalog(),
                                   'logoHeight': [24, 96]})

    def api_presets(self, length):
        """Свои палитры: добавить (из текущих цветов) или удалить."""
        body, err = self.read_json_body(length)
        if err:
            return self.api_send(400, {'ok': False, 'errors': [err]})
        site = load_json('site.json', {})
        brand = dict(site.get('brand') or {})
        presets = [item for item in (brand.get('presets') or []) if isinstance(item, dict)]
        action = str(body.get('action') or 'add')
        errors = []
        if action == 'delete':
            pid = str(body.get('id') or '')
            if not any(str(item.get('id')) == pid for item in presets):
                errors.append('такой палитры нет')
            if not errors:
                presets = [item for item in presets if str(item.get('id')) != pid]
                fallback = 'custom' if brand.get('custom') else 'bone'
                if str(brand.get('palette')) == 'preset:' + pid:
                    brand['palette'] = fallback
                for key in ('paletteDark', 'paletteLight'):
                    if str(brand.get(key)) == 'preset:' + pid:
                        brand[key] = fallback
        else:
            title = str(body.get('title') or '').strip()[:40]
            custom = body.get('custom') or {}
            custom_light = body.get('customLight') or None
            if not title:
                errors.append('Название палитры не пустое')
            if len(presets) >= 12:
                errors.append('Уже 12 своих палитр — удали лишнюю')
            clean = {}
            clean_light = None
            if not isinstance(body.get('brand'), dict):
                # Старый формат: цвета передаются отдельно. Новый — снимок
                # текущих тем (body.brand), его проверяет сборка.
                for key, label in (('bg', 'Фон'), ('surface', 'Поверхность'),
                                   ('text', 'Текст'), ('accent', 'Акцент')):
                    value = str(custom.get(key) or '')
                    if not HEX_RE.match(value):
                        errors.append('Цвет «%s»: нужен #RRGGBB' % label)
                    clean[key] = value.upper()
                if custom_light:
                    clean_light = {}
                    for key, label in (('bg', 'Фон светлой'), ('surface', 'Поверхность светлой'),
                                       ('text', 'Текст светлой'), ('accent', 'Акцент светлой')):
                        value = str(custom_light.get(key) or '')
                        if not HEX_RE.match(value):
                            errors.append('Цвет «%s»: нужен #RRGGBB' % label)
                        clean_light[key] = value.upper()
            brand_body = body.get('brand') if isinstance(body.get('brand'), dict) else None
            if not errors:
                try:
                    build = _build_module()
                    if brand_body:
                        # Берём цвета так, как их видит сборка: и встроенные
                        # схемы, и свои, и сохранённые палитры
                        probe_brand = dict(brand)
                        for key in ('paletteDark', 'paletteLight', 'custom', 'customLight'):
                            if key in brand_body:
                                probe_brand[key] = brand_body[key]
                    else:
                        probe_brand = dict(brand, paletteDark='custom', paletteLight='custom',
                                           custom=clean, customLight=clean_light)
                    probe = dict(site)
                    probe['brand'] = probe_brand
                    resolved = build.brand_ctx(probe)['palette_data']
                    dark_base = {k: resolved['dark'][k] for k in ('bg', 'surface', 'text', 'accent')}
                    light_base = {k: resolved['light'][k] for k in ('bg', 'surface', 'text', 'accent')}
                    dark_snapshot = {k: resolved['dark'][k] for k in build.TOKEN_ORDER}
                    light_snapshot = {k: resolved['light'][k] for k in build.TOKEN_ORDER}
                except Exception as e:  # noqa: BLE001
                    return self.api_send(400, {'ok': False,
                                               'errors': ['не посчитать палитру: %s' % e]})
                pid = 'p%d' % int(time.time())
                presets.append({'id': pid, 'title': title, 'custom': dark_base,
                                'customLight': light_base, 'tokens': dark_snapshot,
                                'light': light_snapshot})
                brand['palette'] = 'preset:' + pid
                brand['paletteDark'] = 'preset:' + pid
                brand['paletteLight'] = 'preset:' + pid

        if errors:
            return self.api_send(400, {'ok': False, 'errors': errors})
        brand['presets'] = presets
        site['brand'] = brand
        ok, out = save_json('site.json', site)
        if not ok:
            return self.api_send(500, {'ok': False, 'errors': ['сборка не прошла'],
                                       'output': out.strip()[-800:]})
        return self.api_send(200, {'ok': True, 'output': out.strip()[-800:],
                                   'state': self.api_state()})

    def api_theme(self, length):
        """CSS темы для предпросмотра: та же функция, что в сборке, но без записи."""
        body, err = self.read_json_body(length)
        if err:
            return self.api_send(400, {'ok': False, 'errors': [err]})
        brand = body.get('brand') or {}
        site = load_json('site.json', {})
        candidate = dict(site.get('brand') or {}, **brand)
        errors = validate_brand(candidate)
        if errors:
            return self.api_send(400, {'ok': False, 'errors': errors})
        try:
            build = _build_module()
            site['brand'] = candidate
            css = build.theme_css(site)
            resolved = build.brand_ctx(site)
        except SystemExit as e:
            return self.api_send(400, {'ok': False, 'errors': [str(e)]})
        return self.api_send(200, {
            'ok': True,
            'css': css,
            'palette': resolved['palette'],
            'fonts': resolved['fonts'],
            'colors': resolved['palette_data'],
        })

    def api_get(self, path):
        if path == '/api/health':
            # единственный публичный метод: нужен фронтенду, чтобы до входа
            # выбрать рабочий адрес API. Ничего, кроме «жив я», не отдаёт.
            return self.api_send(200, {'ok': True, 'time': int(time.time()),
                                       'port': self.server.server_address[1]})
        if not self.token_ok(self.bearer_token() or self.query_token()):
            return self.api_send(401, {'ok': False, 'errors': ['нужен вход']})
        if path == '/api/options':
            return self.api_options()
        if path.startswith('/api/photo/'):
            return self.api_photo_get(path[len('/api/photo/'):])
        if path == '/api/state':
            return self.api_send(200, self.api_state())
        if path == '/api/brand/history':
            items = load_brand_history()
            return self.api_send(200, {'ok': True, 'items': [
                {'id': str(i), 'ts': item.get('ts', 0)}
                for i, item in enumerate(items)
            ][::-1]})
        return self.api_send(404, {'ok': False, 'errors': ['нет такого метода']})

    def api_photo_get(self, slug):
        """Фото тренера как есть. Оно и так публичное — лежит на сайте и в git."""
        if not SLUG_RE.match(slug):
            return self.api_send(400, {'ok': False, 'errors': ['плохой адрес тренера']})
        webp, jpg = photo_paths(slug)
        for path in (webp, jpg):
            if os.path.isfile(path):
                with open(path, 'rb') as f:
                    data = f.read()
                ctype = 'image/webp' if path.endswith('.webp') else 'image/jpeg'
                self._start(200, ctype, len(data), self.api_cors())
                self.wfile.write(data)
                return
        return self.api_send(404, {'ok': False, 'errors': ['фото нет']})

    def api_logo(self, length, ctype):
        body = self.rfile.read(length)
        m = re.search(r'boundary=([^;]+)', ctype)
        if 'multipart/form-data' not in ctype or not m:
            return self.api_send(400, {'ok': False, 'errors': ['нужен multipart/form-data']})
        boundary = m.group(1).strip().strip('"').encode()
        _, files = parse_multipart(body, boundary)
        if 'logo' not in files or not files['logo'][1]:
            return self.api_send(400, {'ok': False, 'errors': ['файл не выбран']})
        info, err = save_logo(files['logo'][1])
        if err:
            return self.api_send(400, {'ok': False, 'errors': [err]})
        site = load_json('site.json', {})
        brand = dict(site.get('brand') or {})
        brand.update({
            'logoLight': 'assets/brand/logo-on-light.png',
            'logoDark': 'assets/brand/logo-on-dark.png',
            'logoW': info['w'],
            'logoH': info['h'],
        })
        brand.setdefault('logoHeight', 44)
        site['brand'] = brand
        ok, out = save_json('site.json', site)
        return self.api_send(200 if ok else 500, {
            'ok': ok, 'logo': info, 'output': out.strip()[-800:],
            'state': self.api_state() if ok else None,
        })

    def api_post(self, path, length, ctype):
        if path == '/api/login':
            body, err = self.read_json_body(length)
            if err:
                return self.api_send(400, {'ok': False, 'errors': [err]})
            state, left = self.login_attempt(str(body.get('password') or ''))
            if state == 'locked':
                return self.api_send(429, {'ok': False, 'retry_after': left,
                                           'errors': ['слишком много попыток, подожди %d мин'
                                                      % max(1, left // 60)]})
            if state != 'ok':
                return self.api_send(401, {'ok': False, 'errors': ['неверный пароль']})
            return self.api_send(200, {'ok': True, 'token': self.issue_token(),
                                       'expires': int(time.time() + API_TOKEN_TTL)})

        if not self.token_ok(self.bearer_token()):
            return self.api_send(401, {'ok': False, 'errors': ['нужен вход']})

        if path == '/api/site':
            body, err = self.read_json_body(length)
            if err:
                return self.api_send(400, {'ok': False, 'errors': [err]})
            return self.api_save_site(body)
        if path == '/api/brand/history':
            items = load_brand_history()
            return self.api_send(200, {'ok': True, 'items': [
                {'id': str(i), 'ts': item.get('ts', 0)}
                for i, item in enumerate(items)
            ][::-1]})
        if path == '/api/brand/restore':
            body, err = self.read_json_body(length)
            if err:
                return self.api_send(400, {'ok': False, 'errors': [err]})
            return self.api_brand_restore(body)
        if path == '/api/theme':
            return self.api_theme(length)
        if path == '/api/presets':
            return self.api_presets(length)
        if path == '/api/trainers':
            body, err = self.read_json_body(length)
            if err:
                return self.api_send(400, {'ok': False, 'errors': [err]})
            items = body.get('trainers') if isinstance(body, dict) else body
            return self.api_save_trainers(items or [])
        if path == '/api/logo':
            return self.api_logo(length, ctype)
        if path == '/api/photo':
            return self.api_photo(length, ctype)
        if path == '/api/publish':
            return self.api_publish()
        return self.api_send(404, {'ok': False, 'errors': ['нет такого метода']})

    def api_brand_restore(self, body):
        items = load_brand_history()
        raw = str((body or {}).get('id', ''))
        if not raw.isdigit() or int(raw) >= len(items):
            return self.api_send(400, {'ok': False, 'errors': ['нет такой версии']})
        snapshot = items[int(raw)].get('brand')
        if not isinstance(snapshot, dict) or not snapshot:
            return self.api_send(400, {'ok': False, 'errors': ['пустая версия']})
        site = load_json('site.json', {})
        site['brand'] = snapshot
        ok, out = save_json('site.json', site)
        if not ok:
            return self.api_send(500, {'ok': False, 'errors': [out]})
        return self.api_send(200, {'ok': True, 'output': out.strip()[-1200:],
                                   'state': self.api_state()})

    def api_save_site(self, body):
        site = load_json('site.json', {})
        errors = []
        if 'contacts' in body:
            c = dict(site.get('contacts') or {})
            for key, value in (body.get('contacts') or {}).items():
                if key == 'openingHours' and isinstance(value, list):
                    c[key] = value
                else:
                    c[key] = value if isinstance(value, str) else str(value)
            errors += validate_contacts(c)
            if not errors:
                apply_contacts(site, c)
        if 'prices' in body:
            prices = body.get('prices') or []
            errors += validate_prices(prices)
            if not errors:
                site['prices'] = prices
        if 'pricesExtra' in body:
            extra = body.get('pricesExtra') or {}
            errors += validate_price_list(extra, 'Другие сроки')
            if not errors:
                site['pricesExtra'] = {
                    'title': str(extra.get('title') or 'Другие сроки').strip(),
                    'note': str(extra.get('note') or '').strip(),
                    'items': [{'label': str(x.get('label')).strip(),
                               'amount': str(x.get('amount')).strip()}
                              for x in (extra.get('items') or [])],
                }
        if 'pricesKids' in body:
            kids = body.get('pricesKids') or {}
            errors += validate_price_list(kids, 'Детские абонементы')
            if not errors:
                site['pricesKids'] = {
                    'title': str(kids.get('title') or 'Детские абонементы').strip(),
                    'note': str(kids.get('note') or '').strip(),
                    'items': [{'label': str(x.get('label')).strip(),
                               'amount': str(x.get('amount')).strip()}
                              for x in (kids.get('items') or [])],
                }
        if 'legal' in body:
            legal = dict(site.get('legal') or {})
            for key, value in (body.get('legal') or {}).items():
                legal[key] = str(value) if value is not None else ''
            errors += validate_legal(legal)
            if not errors:
                site['legal'] = legal
        if 'brand' in body:
            # brand приходит целиком из админки: заменяем, чтобы не оставались
            # хвосты прошлых настроек (custom-цвета, выбранные шрифты и т.п.)
            brand = {key: value for key, value in (body.get('brand') or {}).items()}
            errors += validate_brand(brand)
            if not errors:
                add_brand_snapshot(site.get('brand') or {})
                site['brand'] = brand
        if 'blocks' in body:
            blocks = body.get('blocks') or {}
            errors += validate_blocks(blocks)
            if not errors:
                site['blocks'] = blocks
        if 'texts' in body:
            texts = body.get('texts') or {}
            errors += validate_texts(texts)
            if not errors:
                site['texts'] = dict(site.get('texts') or {}, **texts)
        if 'schedule' in body:
            schedule = normalize_schedule(body.get('schedule') or {})
            if not schedule.get('firstColumn'):
                schedule['firstColumn'] = (site.get('schedule') or {}).get('firstColumn') or 'Время'
            schedule = {k: schedule[k] for k in
                        ('caption', 'firstColumn', 'columns', 'days', 'note') if k in schedule}
            errors += validate_schedule(schedule)
            if not errors:
                site['schedule'] = schedule
        if 'faq' in body:
            faq = body.get('faq') or []
            errors += validate_faq(faq)
            if not errors:
                site['faq'] = faq
        if errors:
            return self.api_send(400, {'ok': False, 'errors': errors})
        ok, out = save_json('site.json', site)
        return self.api_send(200, {'ok': ok, 'output': out.strip()[-1200:], 'state': self.api_state()})

    def api_save_trainers(self, items):
        errors = validate_trainers(items)
        if errors:
            return self.api_send(400, {'ok': False, 'errors': errors})
        ok, out = save_json('trainers.json', items)
        return self.api_send(200, {'ok': ok, 'output': out.strip()[-1200:], 'state': self.api_state()})

    def api_photo(self, length, ctype):
        body = self.rfile.read(length)
        m = re.search(r'boundary=([^;]+)', ctype)
        if 'multipart/form-data' not in ctype or not m:
            return self.api_send(400, {'ok': False, 'errors': ['нужен multipart/form-data']})
        boundary = m.group(1).strip().strip('"').encode()
        fields, files = parse_multipart(body, boundary)
        trainers = load_json('trainers.json', [])
        slug = (fields.get('slug') or '').strip()
        if slug not in [t['slug'] for t in trainers]:
            return self.api_send(400, {'ok': False, 'errors': ['нет такого тренера: %s' % slug]})
        if 'photo' not in files or not files['photo'][1]:
            return self.api_send(400, {'ok': False, 'errors': ['файл не выбран']})
        info, err = save_photo(slug, files['photo'][1])
        if err:
            return self.api_send(400, {'ok': False, 'errors': [err]})
        code, out = run([sys.executable, 'build.py', '--apply'])
        payload = {
            'ok': code == 0,
            'photo': {'slug': slug, 'webp': info['webp'], 'jpg': info['jpg'], 'from': info['from']},
            'output': out.strip()[-800:],
            'state': self.api_state(),
        }
        return self.api_send(200, payload)

    def api_publish(self):
        cmds = publish_commands()
        log = []
        if not cmds:
            return self.api_send(200, {'ok': True, 'pushed': False,
                                       'output': 'Публикация отключена (PUSH=0)',
                                       'state': self.api_state()})
        for cmd in cmds:
            code, out = run(cmd)
            log.append('$ ' + ' '.join(cmd) + '\n' + out.strip())
            # commit/pull могут ничего не сделать (нечего коммитить, нет новых
            # коммитов) — это не ошибка публикации. Важен только push.
            if code != 0 and cmd[1] not in ('commit', 'pull'):
                return self.api_send(500, {'ok': False, 'errors': ['публикация не прошла'],
                                           'output': '\n'.join(log)})
        if not PUSH:
            log.append('PUSH=0 — в origin не отправляли')
        return self.api_send(200, {'ok': True, 'output': '\n'.join(log),
                                   'state': self.api_state()})

    def check_auth(self):
        """Проверить доступ и, если нельзя, ответить 401/429. True — можно."""
        state = self.auth_state()
        if state == 'locked':
            self.send_text(429, 'Слишком много попыток входа. Подожди и попробуй снова.',
                           extra={'Retry-After': str(max(self.lock_left, 1))})
            return False
        if state != 'ok':
            self.need_auth()
            return False
        return True

    def _start(self, code, ctype, size, extra):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(size))
        for key, value in SECURITY_HEADERS.items():
            self.send_header(key, value)
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()

    def send_html(self, code, body, extra=None):
        data = (PAGE.replace('__BODY__', body)).encode('utf-8')
        self._start(code, 'text/html; charset=utf-8', len(data), extra)
        self.wfile.write(data)

    def send_text(self, code, text, extra=None):
        data = text.encode('utf-8')
        self._start(code, 'text/plain; charset=utf-8', len(data), extra)
        self.wfile.write(data)

    lock_left = 0

    def need_auth(self):
        self.send_text(401, 'Нужен пароль', extra={'WWW-Authenticate': 'Basic realm="Dynamite"'})

    def page(self, body, code=200):
        self.send_html(code, body)

    # --- GET ---

    def do_OPTIONS(self):
        if not self.api_origin():
            return self.send_text(403, 'origin не разрешён')
        self.send_response(204)
        for key, value in self.api_cors().items():
            self.send_header(key, value)
        self.send_header('Content-Length', '0')
        self.end_headers()

    def do_GET(self):
        url = urlparse(self.path)
        if url.path.startswith('/api/'):
            return self.api_get(url.path.rstrip('/'))
        if not self.check_auth():
            return
        path = url.path.rstrip('/') or '/'
        if path == '/logout':
            return self.need_auth()
        if path == '/':
            return self.page(page_dashboard())
        if path == '/contacts':
            return self.page(page_contacts())
        if path == '/prices':
            return self.page(page_prices(load_json('site.json', {}).get('prices') or []))
        if path == '/faq':
            return self.page(page_faq(load_json('site.json', {}).get('faq') or []))
        if path == '/schedule':
            return self.page(page_schedule(load_json('site.json', {}).get('schedule') or {}))
        if path == '/trainers':
            return self.page(page_trainers(load_json('trainers.json', [])))
        if path == '/photos':
            return self.page(page_photos(load_json('trainers.json', [])))
        if path == '/edit':
            name = parse_qs(url.query).get('file', [''])[0]
            if name not in FILES:
                return self.send_text(404, 'нет такого файла')
            return self.page(page_raw(name, load_json_text(name)))
        return self.send_text(404, 'нет страницы')

    # --- POST ---

    def do_POST(self):
        length = int(self.headers.get('Content-Length') or 0)
        path = urlparse(self.path).path.rstrip('/') or '/'
        ctype = self.headers.get('Content-Type') or ''
        if length > MAX_BODY_BYTES:
            return self.api_send(413, {'ok': False, 'errors': ['тело запроса больше %d МБ'
                                                               % (MAX_BODY_BYTES // 1024 // 1024)]})
        if path.startswith('/api/'):
            return self.api_post(path, length, ctype)
        if not self.check_auth():
            return
        if path == '/upload':
            return self.post_upload(length, ctype)
        form = parse_qs(self.rfile.read(length).decode('utf-8'), keep_blank_values=True)
        action = fget(form, 'action') or 'save'

        if path == '/logout':
            return self.need_auth()
        if path == '/publish':
            return self.publish()
        if path == '/save':
            return self.save_raw(form)
        if path == '/contacts':
            return self.post_contacts(form)
        if path == '/prices':
            return self.post_prices(form, action)
        if path == '/schedule':
            return self.post_schedule(form)
        if path == '/faq':
            return self.post_faq(form, action)
        if path == '/trainers':
            return self.post_trainers(form, action)
        return self.send_text(404, 'нет действия')

    def post_contacts(self, form):
        site = load_json('site.json', {})
        c = read_contacts(form)
        if action_is_save(form):
            errors = validate_contacts(c)
            if errors:
                return self.page(page_contacts(errors=errors, values=c))
            apply_contacts(site, c)
            ok, out = save_json('site.json', site)
            return self.page(page_contacts(saved=saved_block(ok, out)))
        return self.page(page_contacts(values=c))

    def post_prices(self, form, action):
        site = load_json('site.json', {})
        prices = read_prices(form)
        if action == 'add':
            prices.append({'label': '', 'amount': '', 'per': '', 'features': [],
                           'featured': False, 'chip': '', 'button': 'Выбрать',
                           'buttonStyle': 'outline'})
            return self.page(page_prices(prices))
        errors = validate_prices(prices)
        if errors:
            return self.page(page_prices(prices, errors=errors))
        site['prices'] = prices
        ok, out = save_json('site.json', site)
        return self.page(page_prices(prices, saved=saved_block(ok, out)))

    def post_faq(self, form, action):
        site = load_json('site.json', {})
        faq = read_faq(form)
        if action == 'add':
            faq.append({'q': '', 'a': ''})
            return self.page(page_faq(faq))
        errors = validate_faq(faq)
        if errors:
            return self.page(page_faq(faq, errors=errors))
        site['faq'] = faq
        ok, out = save_json('site.json', site)
        return self.page(page_faq(faq, saved=saved_block(ok, out)))

    def post_schedule(self, form):
        site = load_json('site.json', {})
        schedule = normalize_schedule(read_schedule(form))
        if not schedule.get('firstColumn'):
            schedule['firstColumn'] = (site.get('schedule') or {}).get('firstColumn') or 'День'
        errors = validate_schedule(schedule)
        if errors:
            return self.page(page_schedule(schedule, errors=errors))
        site['schedule'] = schedule
        ok, out = save_json('site.json', site)
        return self.page(page_schedule(schedule, saved=saved_block(ok, out)))

    def post_trainers(self, form, action):
        items = read_trainers(form)
        if action == 'add':
            items.append({'slug': next_slug(items), 'name': 'Новый тренер', 'role': 'Тренер',
                          'order': (max([t['order'] for t in items]) + 1) if items else 1,
                          'published': False})
            return self.page(page_trainers(items))
        errors = validate_trainers(items)
        if errors:
            return self.page(page_trainers(items, errors=errors))
        ok, out = save_json('trainers.json', items)
        return self.page(page_trainers(items, saved=saved_block(ok, out)))

    def save_raw(self, form):
        name = fget(form, 'file')
        text = (form.get('text') or [''])[0]
        if name not in FILES:
            return self.send_text(400, 'нет такого файла')
        try:
            data = json.loads(text)
        except json.JSONDecodeError as e:
            return self.page(page_raw(name, text, errors=['JSON невалиден: %s' % e]))
        ok, out = save_json(name, data)
        return self.page(page_raw(name, load_json_text(name), errors=[] if ok else [out[-800:]]))

    def post_upload(self, length, ctype):
        body = self.rfile.read(length)
        m = re.search(r'boundary=([^;]+)', ctype)
        if 'multipart/form-data' not in ctype or not m:
            return self.page(page_photos(load_json('trainers.json', []),
                                         errors=['форма должна отправлять файл (multipart)']))
        boundary = m.group(1).strip().strip('"').encode()
        fields, files = parse_multipart(body, boundary)
        trainers = load_json('trainers.json', [])
        slug = (fields.get('slug') or '').strip()
        known = [t['slug'] for t in trainers]
        if slug not in known:
            return self.page(page_photos(trainers, errors=['нет такого тренера: %s' % slug]))
        if 'photo' not in files or not files['photo'][1]:
            return self.page(page_photos(trainers, errors=['файл не выбран']))
        info, err = save_photo(slug, files['photo'][1])
        if err:
            return self.page(page_photos(trainers, errors=[err]))
        code, out = run([sys.executable, 'build.py', '--apply'])
        msg = ('Фото обновлено: WebP %s, JPG %s (кроп 480×640 из %s).'
               % (fmt_size(info['webp']), fmt_size(info['jpg']), info['from']))
        if code != 0:
            msg += '\nСборка не прошла — проверь вывод ниже.'
            return self.page(page_photos(trainers, saved=saved_block(False, msg + '\n' + out)))
        return self.page(page_photos(trainers, saved=saved_block(True, msg)))

    def publish(self):
        cmds = publish_commands()
        log = []
        for cmd in cmds:
            code, out = run(cmd)
            log.append('$ ' + ' '.join(cmd) + '\n' + out.strip())
            if code != 0 and cmd[1] != 'commit':
                return self.page('<h1>Опубликовать</h1><div class="msg err">Ошибка:\n\n%s</div>'
                                 '<div class="row"><a href="/">← назад</a></div>'
                                 % esc(chr(10).join(log)))
        if not PUSH:
            log.append('PUSH=0 — в origin не отправляли')
        return self.page('<h1>Опубликовано</h1><div class="msg ok">Изменения ушли в GitHub,'
                         ' сайт обновится через минуту.\n\n%s</div>'
                         '<div class="row"><a href="/">← назад</a></div>' % esc(chr(10).join(log)))


_BUILD = None


def _build_module():
    """build.py из корня репозитория (палитры, шрифты, CSS темы)."""
    global _BUILD
    if _BUILD is None:
        if REPO_DIR not in sys.path:
            sys.path.insert(0, REPO_DIR)
        import build as build_module
        _BUILD = build_module
    return _BUILD


def publish_commands():
    """Публикация: commit + push. При PUSH=0 ничего не трогаем.

    Локальные тесты запускают сервер с PUSH=0; иначе они создавали бы коммиты
    в рабочем репозитории и мусорили историю.
    """
    if not PUSH:
        return []
    # Перед push подтягиваем origin: пока кнопка нажималась, туда могли прилететь
    # коммиты разработчика, и прямой push был бы отклонён («not fast-forward»).
    return [['git', 'add', '-A'],
            ['git', 'commit', '-m', 'Контент из админки'],
            ['git', 'pull', '--rebase', '--autostash', '-q', 'origin', 'main'],
            ['git', 'push', 'origin', 'HEAD:main']]


def action_is_save(form):
    return (fget(form, 'action') or 'save') == 'save'


def load_json_text(name):
    try:
        with open(content_path(name), encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return '[]' if name == 'trainers.json' else '{}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=7200)
    ap.add_argument('--host', default='127.0.0.1')
    args = ap.parse_args()
    if not ADMIN_PASS:
        raise SystemExit('ADMIN_PASS не задан — сервер не запускаю')
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    print('админка: http://%s:%d  (repo: %s)' % (args.host, args.port, REPO_DIR))
    srv.serve_forever()


if __name__ == '__main__':
    main()
