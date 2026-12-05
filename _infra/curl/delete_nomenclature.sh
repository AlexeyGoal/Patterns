#!/usr/bin/env bash

# Удаление номенклатуры по коду (UUID).
# Использование: ./03_delete_nomenclature.sh <uuid номенклатуры>
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/common.sh"

if [ "$#" -lt 1 ]; then
    echo "Использование: $0 <uuid номенклатуры>" >&2
    exit 1
fi

NOMENCLATURE_ID="$1"

check_server

curl -sS --fail -X DELETE \
    "${BASE_URL}/api/entities/nomenclature/${NOMENCLATURE_ID}" | print_json
