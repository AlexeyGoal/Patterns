#!/usr/bin/env bash

# Получение списка номенклатуры.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/common.sh"

check_server

curl -sS --fail "${BASE_URL}/api/nomenclature" | print_json
