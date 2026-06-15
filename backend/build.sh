#!/usr/bin/env bash
# Render build script for the TaskFlow backend.
# Exit on error, on unset vars, and fail pipelines on the first failing command.
set -o errexit
set -o nounset
set -o pipefail

pip install --upgrade pip
pip install -r requirements.txt

# Collect static files for WhiteNoise to serve (admin + DRF browsable API).
python manage.py collectstatic --noinput

# Apply database migrations.
python manage.py migrate --noinput
