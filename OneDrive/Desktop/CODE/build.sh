#!/usr/bin/env bash
set -o errexit

python manage.py migrate

exec gunicorn Energy_AI_Forecasting.wsgi:application
