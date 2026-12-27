#!/usr/bin/env bash
set -e

# Kill both background processes cleanly when you press Ctrl+C
trap 'kill 0' EXIT

# Start FastAPI
echo "Starting FastAPI..."
(cd backend && source ./venv/bin/activate && uvicorn main:app --reload --port 8000) &

# Start React/Vite
echo "Starting Vite..."
(cd frontend && npm run dev) &

# Keep script running until Ctrl+C
wait