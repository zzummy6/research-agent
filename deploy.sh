#!/bin/bash
set -e

echo "=== Building frontend ==="
cd frontend
npm install --production=false
npm run build
cd ..

echo "=== Starting Docker services ==="
docker-compose up -d

echo "=== Done ==="
echo "Frontend: http://localhost"
echo "Backend:  http://localhost:8000"
echo "Health:   http://localhost/health"
