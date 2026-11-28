#!/bin/bash
# Публичный HTTPS-доступ к админке без проброса портов и без аккаунта:
# Cloudflare quick tunnel → https://<random>.trycloudflare.com
#
# Имя случайное и меняется при перезапуске туннеля, текущее всегда лежит в
# logs/public-url.txt. Стабильное имя даёт Tailscale Funnel (одна кнопка в
# консоли Tailscale) — тогда этот скрипт выключается.
#
# Запуск: cron раз в минуту (поднимает туннель, если он упал) или вручную.
set -u
APP=$(cd "$(dirname "$0")/.." && pwd)
PORT=${DINAMIT_PORT:-8097}
BIN=${CLOUDFLARED_BIN:-/home/karpov/bin/cloudflared}
LOGFILE="$APP/logs/cloudflared.log"
URLFILE="$APP/logs/public-url.txt"
mkdir -p "$APP/logs" "$(dirname "$BIN")"

if [ ! -x "$BIN" ]; then
  if [ -x /tmp/cloudflared ]; then
    cp /tmp/cloudflared "$BIN" && chmod +x "$BIN"
  else
    curl -fsSL -o "$BIN" \
      https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 \
      && chmod +x "$BIN" || { echo "$(date '+%F %T') cloudflared не скачался" >> "$APP/logs/tunnel.log"; exit 1; }
  fi
fi

if pgrep -f "cloudflared tunnel --url http://127.0.0.1:$PORT" >/dev/null 2>&1; then
  exit 0
fi

nohup "$BIN" tunnel --url "http://127.0.0.1:$PORT" --no-autoupdate >> "$LOGFILE" 2>&1 &
sleep 8
URL=$(grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' "$LOGFILE" | tail -1)
[ -n "$URL" ] && printf '%s\n' "$URL" > "$URLFILE"
echo "$(date '+%F %T') tunnel start url=$URL" >> "$APP/logs/tunnel.log"
