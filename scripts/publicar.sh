#!/usr/bin/env bash
# Genera el sitio y lo publica en producción, en el proyecto de Vercel enlazado con site/.
#
#   scripts/publicar.sh
#
# Necesita la CLI de Vercel con sesión iniciada (vercel login) y chromium para las imágenes de compartir.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/build_site.py --og
if [ ! -f site/.vercel/project.json ]; then
  vercel link --yes --project pablofigueroa --cwd site
  rm -f site/.env.local site/.gitignore # el enlace deja un token de desarrollo que el sitio no usa
fi
vercel deploy site --prod --yes
