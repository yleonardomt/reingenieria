#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
umask 077
mkdir -p .datos/respaldos
archivo_wara=".datos/respaldos/wara-$(date +%Y%m%d-%H%M%S).dump"
.runtime/usr/lib/postgresql/16/bin/pg_dump -h "$PWD/.datos/socket" -p 5548 -Fc wara > "$archivo_wara"
printf 'Respaldo guardado: %s\n' "$archivo_wara"
