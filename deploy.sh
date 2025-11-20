#!/bin/bash
# Quick deployment script for ESMSM API

set -e

echo "=== ESMSM Deployment Script ==="
echo ""

# Check Python version
echo "Checking Python version..."
python --version

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt
pip install -r requirements-api.txt

# Run tests
echo ""
echo "Running tests..."
python test_quick.py

# Start API server
echo ""
echo "Starting API server..."
echo "API will be available at http://localhost:8000"
echo "Documentation at http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

uvicorn app:app --host 0.0.0.0 --port 8000 --reload

