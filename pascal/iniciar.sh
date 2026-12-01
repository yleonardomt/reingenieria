#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
command -v fpc >/dev/null || { echo 'Instale Free Pascal: sudo apt install fp-compiler';exit 1; }
mkdir -p ../.runtime/pascal
fpc -Fu. -FU../.runtime/pascal -FE../.runtime/pascal sudoku.pas
exec ../.runtime/pascal/sudoku "$@"
