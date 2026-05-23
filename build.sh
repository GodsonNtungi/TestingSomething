#!/usr/bin/env bash
set -o errexit

echo "==> Building React frontend"
cd frontend
npm install
npm run build
cd ..

echo "==> Installing Python deps"
cd backend
pip install -r requirements.txt

echo "==> Django migrate + collectstatic"
python manage.py migrate --noinput
python manage.py collectstatic --noinput
