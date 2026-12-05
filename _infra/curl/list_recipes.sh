#!/usr/bin/env bash

# Получение списка рецептов.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/common.sh"

check_server

curl -sS --fail "${BASE_URL}/api/recipe" | print_json
