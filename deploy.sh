#!/bin/bash

# Simple deployment script for Health Search API

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed"
    exit 1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python3 is not installed"
    exit 1
fi

echo "Starting deployment..."

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Stop existing database container if running
docker stop healthsearch_db 2>/dev/null || true
docker rm healthsearch_db 2>/dev/null || true

# Start database
echo "Starting database..."
docker compose -f docker-compose.db-only.yml up -d

# Wait for database to be ready
echo "Waiting for database..."
sleep 10

# Enable pgvector extension
docker exec healthsearch_db psql -U myuser -d healthsearch -c "CREATE EXTENSION IF NOT EXISTS vector;" 2>/dev/null

# Kill any existing API process
pkill -f "uvicorn main:app" 2>/dev/null || true

# Start API
echo "Starting API..."
export DATABASE_URL=postgresql://myuser:mypassword@localhost:5432/healthsearch
uvicorn main:app --host 0.0.0.0 --port 8000 &

# Wait for API to start
sleep 5

# Add test data
echo "Adding test data..."
curl -s -X POST http://localhost:8000/add_note \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer 1234567890" \
  -d '{"patient_id": "test1", "note": "Patient has severe headache and nausea"}' > /dev/null

curl -s -X POST http://localhost:8000/add_note \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer 1234567890" \
  -d '{"patient_id": "test2", "note": "Patient reports chest pain and shortness of breath"}' > /dev/null

curl -s -X POST http://localhost:8000/add_note \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer 1234567890" \
  -d '{"patient_id": "test3", "note": "Patient has diabetes and needs insulin adjustment"}' > /dev/null

# Test search
echo "Testing search..."
curl -s -X GET "http://localhost:8000/search_notes?query=headache" \
  -H "Authorization: Bearer 1234567890" > /dev/null

echo ""
echo "Deployment complete!"
echo ""
echo "API is running at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"
echo ""
echo "Test the API:"
echo "curl http://localhost:8000/"
echo ""
echo "To stop:"
echo "pkill -f 'uvicorn main:app'"
echo "docker compose -f docker-compose.db-only.yml down"