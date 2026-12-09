#!/bin/bash
API_USERNAME=admin API_PASSWORD=local_dev_password uvicorn src.api_router:app --port 8000 > uvicorn.log 2>&1 &
# Dedicated port 6380 (2026-12-08): a bare redis-server on 6379 is
# command-line-indistinguishable from redis serving OTHER projects, so the
# tray's Quit-All killed every redis on the machine (cross-project blast
# radius). This instance is now owned and identifiable.
redis-server --port 6380 > /dev/null 2>&1 &
export CELERY_BROKER_URL="redis://localhost:6380/0"
celery -A src.worker.celery_app worker --loglevel=info > /dev/null 2>&1 &
sleep 5
