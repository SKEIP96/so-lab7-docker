#!/bin/sh
set -e

PERSIST=/usr/share/nginx/html/persistent
mkdir -p "$PERSIST"

if [ ! -f "$PERSIST/volume-demo.txt" ]; then
    cat > "$PERSIST/volume-demo.txt" << EOF
Lab7 Docker Volume demo
This file lives in the named volume lab7-images-data.
It remains after container recreate if the volume is not deleted.
Created-at: $(date -u +%Y-%m-%dT%H:%M:%SZ)
EOF
fi

# Официальный entrypoint Nginx уже отработал. Запускаем сам сервер.
exec nginx -g "daemon off;"
