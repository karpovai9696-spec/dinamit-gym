#!/bin/bash
# Публичный HTTPS-доступ к админке Dynamite Gym.
#
# 1) Если Tailscale Funnel уже настроен (sudo tailscale funnel --bg 8097),
#    используем постоянный адрес https://fitwave-227.tail55a726.ts.net — вопрос
#    смены поддомена закрыт, quick tunnel не нужен.
# 2) Иначе поднимаем Cloudflare quick tunnel: адрес случайный, меняется при
#    перезапуске, текущий пишется в logs/public-url.txt.
#
# В обоих случаях admin/api.json (его читает фронтенд на GitHub Pages)
# обновляется и пушится, если адрес изменился.
set -u
APP=$(cd "$(dirname "$0")/.." && pwd)
PORT=${DINAMIT_PORT:-8097}
STABLE=${DINAMIT_STABLE_URL:-https://fitwave-227.tail55a726.ts.net}
BIN=${CLOUDFLARED_BIN:-/home/karpov/bin/cloudflared}
LOGFILE="$APP/logs/cloudflared.log"
URLFILE="$APP/logs/public-url.txt"
APIFILE="$APP/admin/api.json"
mkdir -p "$APP/logs" "$(dirname "$BIN")"

publish_api() {
  local url="$1" current
  current=$(sed -n 's/.*"api": *"\([^"]*\)".*/\1/p' "$APIFILE" 2>/dev/null | head -1)
  [ "$current" = "$url" ] && return 0
  printf '{\n  "api": "%s"\n}\n' "$url" > "$APIFILE"
  cd "$APP" || return 0
  git add admin/api.json 2>/dev/null
  if git commit -q -m "Админка: адрес API = $url" 2>/dev/null; then
    if ! git push -q origin HEAD 2>/dev/null; then
      git fetch -q origin main 2>/dev/null
      git rebase -q --autostash origin/main 2>/dev/null
      git push -q origin HEAD 2>/dev/null || true
    fi
    echo "$(date '+%F %T') api.json = $url (запушен)" >> "$APP/logs/tunnel.log"
  fi
}

# --- постоянный адрес через Tailscale Funnel ---
if curl -fsS -m 8 "$STABLE/api/health" >/dev/null 2>&1; then
  printf '%s\n' "$STABLE" > "$URLFILE"
  publish_api "$STABLE"
  pkill -f "cloudflared tunnel --url http://127.0.0.1:$PORT" 2>/dev/null || true
  echo "$(date '+%F %T') funnel ok url=$STABLE" >> "$APP/logs/tunnel.log"
  exit 0
fi

# --- запасной путь: Cloudflare quick tunnel ---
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
if [ -n "$URL" ]; then
  printf '%s\n' "$URL" > "$URLFILE"
  publish_api "$URL"
fi
echo "$(date '+%F %T') tunnel start url=$URL" >> "$APP/logs/tunnel.log"
