#!/bin/bash
set -e

# Cron schedule reads from .env but defaults to 1 AM if not present otherwise
CRON_SCHEDULE=${CRON_SCHEDULE:-"0 1 * * *"}

# create cron job file:
echo "$CRON_SCHEDULE cd /app && python main.py >> /proc/1/fd/1 2>&1" > /etc/cron.d/pokemon-loader
# Set cron-required permissions
chmod 0644 /etc/cron.d/pokemon-loader
# Register the cron job with the system
crontab /etc/cron.d/pokemon-loader

echo "start-etl-cron: Running main.py initially ..."
python main.py

echo "start-etl-cron: sleep until next run."
# Keep container running in foreground
cron -f