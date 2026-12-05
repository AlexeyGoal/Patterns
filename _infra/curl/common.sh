#!/usr/bin/env bash

# Общие параметры Curl-скриптов демонстрации API.
BASE_URL="${BASE_URL:-http://localhost:8080}"
BASE_URL="${BASE_URL%/}"

# Проверить доступность сервера перед выполнением запросов.
check_server() {
    if ! curl -sS --fail "${BASE_URL}/api/formats" > /dev/null; then
        echo "Сервер недоступен по адресу ${BASE_URL}." >&2
        echo "Запустите приложение: python main.py" >&2
        exit 1
    fi
}

# Красиво вывести JSON с сохранением кириллицы.
print_json() {
    python3 -c '
import json
import sys

json.dump(json.load(sys.stdin), sys.stdout, ensure_ascii=False, indent=4)
print()
'
}
