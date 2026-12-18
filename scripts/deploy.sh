#!/usr/bin/env bash
# Build the static site and copy it to the server. nginx serves /var/www/hydropi directly.
set -euo pipefail
cd "$(dirname "$0")/.."

SERVER="${SERVER:-aiuser@192.168.0.24}"
DEST="${DEST:-/var/www/hydropi}"

if [ -s "$HOME/.nvm/nvm.sh" ]; then
  # shellcheck disable=SC1091
  source "$HOME/.nvm/nvm.sh" && nvm use >/dev/null
fi

npm run build
rsync -az --delete --human-readable --stats dist/ "$SERVER:$DEST/" | grep -E 'Number of (regular )?files transferred|Total transferred'
curl -fsS -o /dev/null -w "https://hydropi.dombold.com/ -> %{http_code}\n" https://hydropi.dombold.com/ || echo "Site not reachable over HTTPS yet (DNS or certificate?)"
