#!/bin/bash
# Публичный HTTPS-доступ к админке Dynamite Gym.
#
# 1) Постоянный адрес через Tailscale Funnel: если Funnel включён и его адрес
#    реально отвечает публично — переключаем admin/api.json на него и гасим
#    cloudflared.
# 2) Иначе Cloudflare quick tunnel: адрес случайный, текущий в logs/public-url.txt.
#
# Проверка Funnel идёт через DoH и --resolve: локальный DNS на этой сети
# (VPN/провайдер) может не знать *.ts.net, а публичный резолвер знает.
set -u
APP=$(cd "$(dirname "$0")/.." && pwd)
PORT=${DINAMIT_PORT:-8097}
STABLE_HOST=${DINAMIT_STABLE_HOST:-fitwave-227.tail55a726.ts.net}
STABLE="https://$STABLE_HOST"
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

# публичный IPv4 адреса Funnel по данным DoH Cloudflare
funnel_ip() {
  curl -fsS -m 8 -H 'accept: application/dns-json' \
    "https://cloudflare-dns.com/dns-query?name=$STABLE_HOST&type=A" 2>/dev/null \
    | sed -n 's/.*"data":"\([0-9][0-9.]*\)".*/\1/p' | head -1
}

funnel_ok() {
  tailscale funnel status 2>/dev/null | grep -q 'Funnel on' || return 1
  local ip
  ip=$(funnel_ip)
  [ -n "$ip" ] || return 1
  curl -fsS -m 10 --resolve "$STABLE_HOST:443:$ip" "$STABLE/api/health" >/dev/null 2>&1
}

FAILFILE="$APP/logs/funnel-fails"

if funnel_ok; then
  rm -f "$FAILFILE"
  printf '%s\n' "$STABLE" > "$URLFILE"
  publish_api "$STABLE"
  pkill -f "cloudflared tunnel --url http://127.0.0.1:$PORT" 2>/dev/null || true
  echo "$(date '+%F %T') funnel ok url=$STABLE" >> "$APP/logs/tunnel.log"
  exit 0
fi

# Funnel не ответил. Разовый сбой (DoH, сеть, короткая перезагрузка tailscaled)
# не повод переключать адрес: quick tunnel даёт новый URL каждый раз, и админка
# на минуту уезжает на мёртвый адрес. Меняем только с третьего провала подряд.
fails=$(cat "$FAILFILE" 2>/dev/null || echo 0)
fails=$((fails + 1))
echo "$fails" > "$FAILFILE"
if [ "$fails" -lt 3 ]; then
  printf '%s\n' "$STABLE" > "$URLFILE"
  echo "$(date '+%F %T') funnel fail $fails/3 — оставляю $STABLE" >> "$APP/logs/tunnel.log"
  exit 0
fi
echo "$(date '+%F %T') funnel fail 3 раза подряд — запасной туннель" >> "$APP/logs/tunnel.log"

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
  rm -f "$FAILFILE"
  printf '%s\n' "$URL" > "$URLFILE"
  publish_api "$URL"
fi
echo "$(date +'%F %T') tunnel start url=$URL" >> "$APP/logs/tunnel.log"
