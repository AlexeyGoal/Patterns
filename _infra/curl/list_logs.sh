#!/usr/bin/env bash

# Получение последних событий журнала аудита.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/common.sh"

check_server

curl -sS --fail "${BASE_URL}/api/logs?category=CRUD&limit=50" | print_json
