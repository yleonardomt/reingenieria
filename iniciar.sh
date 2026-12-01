#!/usr/bin/env bash
set -euo pipefail
raiz_wara="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$raiz_wara"
export PYTHONDONTWRITEBYTECODE=1
printf '\nWARA · ECOABRIGO Y SUDOKU · TIMESCALEDB\n1) EcoAbrigo\n2) Sudoku\n3) Ambos\n0) Salir\n'
read -r -p 'Opción: ' opcion_wara
case "$opcion_wara" in 1) ruta_wara=ecoabrigo;;2) ruta_wara=sudoku;;3) ruta_wara='';;0) exit 0;;*) exit 2;;esac
if [[ -x ../.venv/bin/python ]]; then python_wara="$(cd .. && pwd)/.venv/bin/python"; else
 command -v uv >/dev/null || { echo 'Instale uv y Python 3.12 para continuar.';exit 1; }
 [[ -x .venv/bin/python ]] || uv venv --python 3.12 .venv
 python_wara="$raiz_wara/.venv/bin/python"
fi
uv pip install --python "$python_wara" -r requirements.txt
"$python_wara" herramientas/instalar_motor.py
pg_wara="$raiz_wara/.runtime/usr/lib/postgresql/16/bin"
mkdir -p .datos/socket
chmod 700 .datos
if [[ ! -f .datos/pg/PG_VERSION ]]; then
 "$pg_wara/initdb" -D .datos/pg --auth-local=trust --auth-host=reject --no-locale -E UTF8 > .datos/inicializacion.log
fi
if ! "$pg_wara/pg_ctl" -D .datos/pg status >/dev/null; then
 "$pg_wara/pg_ctl" -D .datos/pg -l "$raiz_wara/.datos/motor.log" -o "-p 5548 -k $raiz_wara/.datos/socket -c listen_addresses='' -c shared_preload_libraries=timescaledb -c timescaledb.telemetry_level=off -c max_connections=30 -c shared_buffers=64MB" start
fi
if ! "$pg_wara/psql" -h "$raiz_wara/.datos/socket" -p 5548 -d postgres -Atc "SELECT 1 FROM pg_database WHERE datname='wara'" | grep -q 1; then
 "$pg_wara/createdb" -h "$raiz_wara/.datos/socket" -p 5548 wara
fi
"$python_wara" app/manage.py migrate --noinput
"$python_wara" app/manage.py preparar_demo
"$python_wara" - <<'PY'
import json
from pathlib import Path
print('\nCREDENCIALES LOCALES · no compartir públicamente')
for name,password in json.loads(Path('.datos/accesos.json').read_text()).items():print(f'{name}: {password}')
PY
export ALLOWED_HOSTS="${ALLOWED_HOSTS:-127.0.0.1,localhost}"
if [[ -n "${WSL_DISTRO_NAME:-}" ]]; then
 for ip_wara in $(hostname -I); do export ALLOWED_HOSTS="$ALLOWED_HOSTS,$ip_wara";printf 'Alternativa WSL: http://%s:8010/%s/\n' "$ip_wara" "$ruta_wara";done
fi
printf '\nAbrir: http://127.0.0.1:8010/%s/\nMantenga esta terminal abierta. Ctrl+C detiene la web.\n' "$ruta_wara"
exec "$python_wara" app/manage.py runserver 0.0.0.0:8010 --noreload
