# PowerShell deployment script for ESMSM API

Write-Host "=== ESMSM Deployment Script ===" -ForegroundColor Green
Write-Host ""

# Check Python version
Write-Host "Checking Python version..." -ForegroundColor Yellow
python --version

# Install dependencies
Write-Host ""
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt
pip install -r requirements-api.txt

# Run tests
Write-Host ""
Write-Host "Running tests..." -ForegroundColor Yellow
python test_quick.py

# Start API server
Write-Host ""
Write-Host "Starting API server..." -ForegroundColor Green
Write-Host "API will be available at http://localhost:8000" -ForegroundColor Cyan
Write-Host "Documentation at http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

uvicorn app:app --host 0.0.0.0 --port 8000 --reload

