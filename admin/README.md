# Админка Dynamite Gym (на .227)

Сервис с паролем: правит `content/*.json`, собирает сайт и пушит в GitHub.
Токенов в браузере нет — доступ к origin у сервера.

## Установка на сервер

```bash
# 1. клон рядом с домашней папкой пользователя, который будет пушить
cd /opt && git clone git@github.com:karpovai9696-spec/dinamit-gym.git
cd dinamit-gym

# 2. проверка, что сборка работает
python3 build.py            # dry run
python3 build.py --apply    # запись

# 3. запуск вручную для проверки
ADMIN_USER=admin ADMIN_PASS='длинный-пароль' python3 admin/server.py --port 7200
```

Порт слушает только `127.0.0.1` — снаружи не виден. Доступ через SSH-туннель:

```bash
ssh -L 7200:127.0.0.1:7200 user@192.168.1.227
# в браузере: http://127.0.0.1:7200
```

Так же сделан доступ к FreeLLMAPI (`notes/start-freellmapi-tunnel.ps1`) — привычная схема.

## systemd

```ini
[Unit]
Description=Dynamite Gym admin
After=network.target

[Service]
User=www-data
WorkingDirectory=/opt/dinamit-gym
Environment=ADMIN_USER=admin
Environment=ADMIN_PASS=сменить-на-длинный
Environment=HOME=/var/lib/dynamite
ExecStart=/usr/bin/python3 admin/server.py --port 7200
Restart=always

[Install]
WantedBy=multi-user.target
```

`HOME` нужен, чтобы git нашёл ключ/креденшелы для `git push`.

## Как пользоваться

1. Открыть `/` → выбрать `trainers.json` или `site.json`.
2. Править JSON → «Сохранить файл». Сервер проверит JSON и запустит `build.py`.
3. Вернуться на главную → «Опубликовать изменения»: `git add -A`, commit, push.
4. Через ~40 секунд GitHub Pages пересобирает сайт.

`build.py` переписывает в `index.html` блоки по маркерам:
`<!--c:coaches:*-->` (тренеры из `trainers.json`), `<!--c:prices:*-->` и
`<!--c:faq:*-->` (тарифы и вопросы из `site.json`), `<!--c:tel*-->`,
`<!--c:heroeyebrow:*-->`, `<!--c:herofoot:*-->`, `<!--c:contacts:*-->`
(телефон, адрес, часы из `contacts` в `site.json`). Часы в скриптах — блок
`/*c:jscontact:*/` (`PHONE` и `HOURS`), строки в JS их используют.

Страницы тренеров `trainer-*.html` тоже собираются из JSON: шаблон
`content/trainer-page.tpl`, данные — `trainers.json` + `site.json`. Снял
`published` — страница удаляется, карточка пропадает; вернул — появляется
обратно. HTML страниц руками не правим, только шаблон.

JSON-LD `FAQPage` и `HealthClub` (телефон, адрес, часы) генерируются из тех же
данных, поэтому правка в админке не расходится с разметкой для поисковиков.
Обёртки (`.coach-grid`, `.price-grid`, `.faq-list`) сборка не трогает — только
внутренности.

Если правили HTML руками, а JSON не трогали, CI упадёт на шаге
`python build.py --check`. Локально то же самое: `python build.py` покажет
расхождение, `--apply` его запишет.

## Ограничения текущей версии

- правятся два файла: `trainers.json` и `site.json` (цены, FAQ, контакты);
  шапки и тексты секций пока живут в `index.html`;
- фото тренеров пока кладутся в `assets/trainers/` вручную;
- нет журнала правок и откатов (история — в git);
- пароль один на всех, без ролей;
- Basic Auth без HTTPS — годится только для localhost-туннеля. Если открывать
  наружу, нужен TLS-прокси (nginx + Let's Encrypt) перед сервисом.
