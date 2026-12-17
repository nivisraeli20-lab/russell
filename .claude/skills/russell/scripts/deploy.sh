#!/usr/bin/env bash
# Deploy a landing page folder to Netlify (production). Creates the site if missing.
# Usage: deploy.sh <site-dir> <site-name>      e.g. deploy.sh ./site easymode-workshop
# Auth: in the cloud the token is injected by the network proxy for api.netlify.com.
#       On Niv's computer set NETLIFY_AUTH_TOKEN (never paste it into chat or commit it).
set -euo pipefail
DIR=$(cd "$1" && pwd); NAME="$2"; API=https://api.netlify.com/api/v1
curl() { if [ -n "${NETLIFY_AUTH_TOKEN:-}" ]; then command curl -H "Authorization: Bearer $NETLIFY_AUTH_TOKEN" "$@"; else command curl "$@"; fi; }
ID=$(curl -s "$API/sites/$NAME.netlify.app" | python3 -c "import sys,json;print(json.load(sys.stdin).get('id') or '')" 2>/dev/null || true)
if [ -z "$ID" ]; then
  ID=$(curl -s -X POST "$API/sites" -H "Content-Type: application/json" -d "{\"name\":\"$NAME\"}" | python3 -c "import sys,json;j=json.load(sys.stdin);print(j.get('id') or '')")
  [ -z "$ID" ] && { echo "Could not create site $NAME (name taken?)"; exit 1; }
  echo "created site $NAME ($ID)"
fi
curl -s -X PATCH "$API/sites/$ID" -H "Content-Type: application/json" -d '{"built_with_badge_enabled":false}' >/dev/null
Z=$(mktemp -u).zip; (cd "$DIR" && zip -qr "$Z" .)
D=$(curl -s -X POST "$API/sites/$ID/deploys" -H "Content-Type: application/zip" --data-binary @"$Z" | python3 -c "import sys,json;print(json.load(sys.stdin)['id'])")
for i in $(seq 1 20); do st=$(curl -s "$API/deploys/$D" | python3 -c "import sys,json;print(json.load(sys.stdin)['state'])"); [ "$st" = ready ] && break; [ "$st" = error ] && break; sleep 3; done
LIVE=$(curl -s "$API/sites/$ID" | python3 -c "import sys,json;print(json.load(sys.stdin)['published_deploy']['id'])")
echo "deploy $D: $st | live deploy: $LIVE | https://$NAME.netlify.app"
rm -f "$Z"; [ "$st" = ready ] && [ "$LIVE" = "$D" ]
