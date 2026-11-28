# -*- coding: utf-8 -*-
"""Админка Dynamite Gym. Запуск на .227.

Что делает: показывает JSON-файлы контента, даёт править их в браузере,
по кнопке «Опубликовать» запускает build.py и коммитит результат в git.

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
"""
import argparse
import base64
import html
import json
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlparse

ADMIN_USER = os.environ.get('ADMIN_USER', 'admin')
ADMIN_PASS = os.environ.get('ADMIN_PASS', '')
REPO_DIR = os.environ.get('REPO_DIR') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUSH = os.environ.get('PUSH', '1') != '0'
CONTENT_DIR = os.path.join(REPO_DIR, 'content')
FILES = ('trainers.json', 'site.json')

PAGE = '''<!doctype html><html lang="ru"><head><meta charset="utf-8">
<title>Dynamite Gym — админка</title>
<style>
 body{{margin:0;background:#17130F;color:#F6F4F0;font:15px/1.5 "Segoe UI",sans-serif}}
 header{{display:flex;align-items:center;gap:16px;padding:14px 20px;border-bottom:1px solid #453C35}}
 header b{{font-size:15px;letter-spacing:.06em}}
 header form{{margin-left:auto}}
 main{{max-width:900px;margin:0 auto;padding:20px}}
 h1{{font-size:18px;margin:0 0 6px}}
 p.hint{{color:#B3ABA4;font-size:13px;margin:0 0 18px}}
 textarea{{width:100%;min-height:420px;background:#241E1A;color:#F6F4F0;border:2px solid #7A736C;
   border-radius:2px;padding:14px;font:13px/1.55 Consolas,monospace;box-sizing:border-box}}
 button{{min-height:48px;padding:12px 24px;border:2px solid transparent;border-radius:2px;
   background:#FF6A58;color:#17130F;font:600 15px "Segoe UI",sans-serif;cursor:pointer}}
 button.ghost{{background:none;border-color:#453C35;color:#F6F4F0}}
 .row{{display:flex;gap:10px;align-items:center;margin-top:14px;flex-wrap:wrap}}
 .msg{{margin-top:14px;padding:12px 14px;border-radius:2px;font-size:14px;white-space:pre-wrap}}
 .ok{{background:#1F2A1D;border:1px solid #3F6B3A;color:#B9D8B4}}
 .err{{background:#2A1A18;border:1px solid #8E1B14;color:#FFB3A6}}
 a{{color:#FF6A58}}
</style></head><body>
<header><b>DYNAMITE GYM</b><span style="color:#B3ABA4;font-size:13px">админка контента</span>
<form method="post" action="/logout"><button class="ghost" style="min-height:36px;padding:6px 14px">Выйти</button></form></header>
<main>{body}</main></body></html>'''


def run(cmd):
    r = subprocess.run(cmd, cwd=REPO_DIR, capture_output=True, text=True, shell=False)
    return r.returncode, (r.stdout or '') + (r.stderr or '')


class Handler(BaseHTTPRequestHandler):
    server_version = 'dynamite-admin'

    def log_message(self, fmt, *args):
        sys.stdout.write('%s - %s\n' % (self.address_string(), fmt % args))

    def authed(self):
        head = self.headers.get('Authorization', '')
        if not head.startswith('Basic '):
            return False
        try:
            user, _, pwd = base64.b64decode(head[6:]).decode('utf-8').partition(':')
        except Exception:
            return False
        return user == ADMIN_USER and pwd == ADMIN_PASS

    def send(self, code, body='', ctype='text/html; charset=utf-8', extra=None):
        data = body.encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def need_auth(self):
        self.send(401, 'Нужен пароль', extra={'WWW-Authenticate': 'Basic realm="Dynamite"'})

    def page(self, body):
        self.send(200, PAGE.format(body=body))

    def do_GET(self):
        if not self.authed():
            return self.need_auth()
        url = urlparse(self.path)
        if url.path == '/logout':
            return self.need_auth()
        if url.path.rstrip('/') in ('', '/index.html'):
            names = sorted(f for f in FILES if os.path.exists(os.path.join(CONTENT_DIR, f)))
            items = ''.join(
                f'<li><a href="/edit?file={quote(n)}">{html.escape(n)}</a></li>' for n in names
            ) or '<li>файлов нет</li>'
            return self.page(f'<h1>Контент</h1>'
                             f'<p class="hint">Правки сохраняются в репозиторий и уходят на сайт после сборки.</p>'
                             f'<ul>{items}</ul>'
                             f'<div class="row"><form method="post" action="/publish">'
                             f'<button>Опубликовать изменения</button></form></div>')
        if url.path == '/edit':
            name = parse_qs(url.query).get('file', [''])[0]
            if name not in FILES:
                return self.send(404, 'нет такого файла')
            path = os.path.join(CONTENT_DIR, name)
            try:
                text = open(path, encoding='utf-8').read()
            except FileNotFoundError:
                text = '[]'
            body = (f'<h1>{html.escape(name)}</h1>'
                    f'<p class="hint">JSON. Сохраните, потом нажмите «Опубликовать» на главной.</p>'
                    f'<form method="post" action="/save">'
                    f'<input type="hidden" name="file" value="{html.escape(name)}">'
                    f'<textarea name="text" spellcheck="false">{html.escape(text)}</textarea>'
                    f'<div class="row"><button>Сохранить файл</button>'
                    f'<a href="/">← назад</a></div></form>')
            return self.page(body)
        return self.send(404, 'нет страницы')

    def do_POST(self):
        if not self.authed():
            return self.need_auth()
        length = int(self.headers.get('Content-Length') or 0)
        form = parse_qs(self.rfile.read(length).decode('utf-8'))

        if self.path == '/save':
            name = form.get('file', [''])[0]
            text = form.get('text', [''])[0]
            if name not in FILES:
                return self.send(400, 'нет такого файла')
            try:
                json.loads(text)
            except json.JSONDecodeError as e:
                return self.page(f'<div class="msg err">JSON невалиден: {e}</div>'
                                 f'<div class="row"><a href="/edit?file={quote(name)}">← вернуться</a></div>')
            with open(os.path.join(CONTENT_DIR, name), 'w', encoding='utf-8') as f:
                f.write(text)
            code, out = run([sys.executable, 'build.py', '--apply'])
            msg = 'файл сохранён, сборка прошла' if code == 0 else 'файл сохранён, но сборка упала'
            cls = 'ok' if code == 0 else 'err'
            return self.page(f'<div class="msg {cls}">{msg}\n\n{html.escape(out[-1500:])}</div>'
                             f'<div class="row"><a href="/">← к списку</a></div>')

        if self.path == '/publish':
            cmds = [['git', 'add', '-A'],
                    ['git', 'commit', '-m', 'Контент из админки'],
                    ['git', 'push', 'origin', 'HEAD']]
            log = []
            for cmd in cmds:
                code, out = run(cmd)
                log.append('$ ' + ' '.join(cmd) + '\n' + out.strip())
                if code != 0 and cmd[1] != 'commit':
                    return self.page(f'<div class="msg err">Ошибка:\n\n{html.escape(chr(10).join(log))}</div>'
                                     f'<div class="row"><a href="/">← назад</a></div>')
            if not PUSH:
                log.append('PUSH=0 — в origin не отправляли')
            return self.page(f'<div class="msg ok">Опубликовано\n\n{html.escape(chr(10).join(log))}</div>'
                             f'<div class="row"><a href="/">← назад</a></div>')
        return self.send(404, 'нет действия')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=7200)
    ap.add_argument('--host', default='127.0.0.1')
    args = ap.parse_args()
    if not ADMIN_PASS:
        raise SystemExit('ADMIN_PASS не задан — сервер не запускаю')
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f'админка: http://{args.host}:{args.port}  (repo: {REPO_DIR})')
    srv.serve_forever()


if __name__ == '__main__':
    main()
