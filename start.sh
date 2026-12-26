#!/bin/bash
set -e

# Work in the folder this script lives in, wherever the repo is cloned
cd "$(dirname "$0")"

echo "🛠 Собираю образы и запускаю сервисы..."
docker-compose build
docker-compose up -d
