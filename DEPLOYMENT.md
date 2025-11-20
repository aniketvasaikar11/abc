# ESMSM Deployment Guide

This guide covers multiple deployment options for the ESMSM model.

## Table of Contents

1. [Local Installation](#local-installation)
2. [Python Package Installation](#python-package-installation)
3. [Web API Deployment](#web-api-deployment)
4. [Docker Deployment](#docker-deployment)
5. [Cloud Deployment](#cloud-deployment)

---

## Local Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Steps

```bash
# Clone or navigate to the project directory
cd "path/to/esmsm"

# Install dependencies
pip install -r requirements.txt

# Run examples
python example_usage.py

# Run tests
python test_quick.py
```

---

## Python Package Installation

Install ESMSM as a Python package for use in other projects.

### Install from Local Directory

```bash
# Install in development mode
pip install -e .

# Or install normally
pip install .
```

### Install with API Dependencies

```bash
pip install -e ".[api]"
```

### Usage After Installation

```python
from esmsm_model import ESMSM
from momentum_strategy import MomentumStrategy

# Use the model
model = ESMSM(n_states=2, max_duration=10)
```

---

## Web API Deployment

Deploy ESMSM as a REST API using FastAPI.

### Local API Server

1. **Install API dependencies:**
   ```bash
   pip install -r requirements-api.txt
   ```

2. **Run the API server:**
   ```bash
   python app.py
   ```
   
   Or using uvicorn directly:
   ```bash
   uvicorn app:app --host 0.0.0.0 --port 8000 --reload
   ```

3. **Access the API:**
   - API Documentation: http://localhost:8000/docs
   - Alternative docs: http://localhost:8000/redoc
   - Health check: http://localhost:8000/health

### API Endpoints

- `POST /simulate` - Simulate returns from ESMSM model
- `POST /estimate` - Estimate model parameters from data
- `POST /autocorrelation` - Calculate autocorrelation function
- `POST /autocorrelation/plot` - Generate ACF plot
- `POST /momentum-analysis` - Analyze momentum effect
- `POST /strategy/backtest` - Backtest momentum strategy
- `POST /strategy/backtest/plot` - Generate strategy plot

### Example API Usage

```python
import requests

# Simulate returns
response = requests.post("http://localhost:8000/simulate", json={
    "parameters": {
        "n_states": 2,
        "max_duration": 10,
        "alpha": 0.5,
        "beta": 0.08,
        "mu": [-0.01, 0.01],
        "sigma": [0.02, 0.02]
    },
    "n_periods": 1000
})
data = response.json()
print(f"Simulated returns: {data['statistics']}")
```

### Production Deployment with Gunicorn

```bash
pip install gunicorn
gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

---

## Docker Deployment

### Build and Run with Docker

1. **Build the Docker image:**
   ```bash
   docker build -t esmsm-api .
   ```

2. **Run the container:**
   ```bash
   docker run -d -p 8000:8000 --name esmsm-api esmsm-api
   ```

3. **Check logs:**
   ```bash
   docker logs esmsm-api
   ```

4. **Stop the container:**
   ```bash
   docker stop esmsm-api
   docker rm esmsm-api
   ```

### Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Docker with Custom Configuration

```bash
docker run -d \
  -p 8000:8000 \
  -e PYTHONUNBUFFERED=1 \
  --name esmsm-api \
  esmsm-api
```

---

## Cloud Deployment

### AWS (Elastic Beanstalk)

1. **Install EB CLI:**
   ```bash
   pip install awsebcli
   ```

2. **Initialize EB:**
   ```bash
   eb init -p python-3.11 esmsm-api
   ```

3. **Create and deploy:**
   ```bash
   eb create esmsm-api-env
   eb deploy
   ```

### AWS (EC2)

1. **Launch EC2 instance** (Ubuntu 22.04 LTS)

2. **SSH into instance:**
   ```bash
   ssh -i your-key.pem ubuntu@your-ec2-ip
   ```

3. **Install dependencies:**
   ```bash
   sudo apt update
   sudo apt install python3-pip docker.io docker-compose -y
   ```

4. **Clone and deploy:**
   ```bash
   git clone your-repo
   cd esmsm
   docker-compose up -d
   ```

5. **Configure security group** to allow port 8000

### Google Cloud Platform (Cloud Run)

1. **Build and push to GCR:**
   ```bash
   gcloud builds submit --tag gcr.io/PROJECT-ID/esmsm-api
   ```

2. **Deploy to Cloud Run:**
   ```bash
   gcloud run deploy esmsm-api \
     --image gcr.io/PROJECT-ID/esmsm-api \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated
   ```

### Azure (Container Instances)

1. **Build and push to Azure Container Registry:**
   ```bash
   az acr build --registry myregistry --image esmsm-api:latest .
   ```

2. **Deploy:**
   ```bash
   az container create \
     --resource-group myResourceGroup \
     --name esmsm-api \
     --image myregistry.azurecr.io/esmsm-api:latest \
     --dns-name-label esmsm-api \
     --ports 8000
   ```

### Heroku

1. **Create Procfile:**
   ```
   web: uvicorn app:app --host 0.0.0.0 --port $PORT
   ```

2. **Deploy:**
   ```bash
   heroku create esmsm-api
   git push heroku main
   ```

### Railway

1. **Install Railway CLI:**
   ```bash
   npm i -g @railway/cli
   ```

2. **Deploy:**
   ```bash
   railway login
   railway init
   railway up
   ```

---

## Environment Variables

Create a `.env` file for configuration:

```env
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=false

# Model Defaults
DEFAULT_N_STATES=2
DEFAULT_MAX_DURATION=10
DEFAULT_ALPHA=0.5
DEFAULT_BETA=0.08

# Logging
LOG_LEVEL=INFO
```

---

## Monitoring and Health Checks

### Health Check Endpoint

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "service": "ESMSM API"
}
```

### Monitoring with Prometheus (Optional)

Add to `requirements-api.txt`:
```
prometheus-fastapi-instrumentator>=6.0.0
```

---

## Security Considerations

1. **Add authentication** for production:
   ```bash
   pip install python-jose[cryptography] passlib[bcrypt]
   ```

2. **Use HTTPS** with reverse proxy (nginx, Traefik)

3. **Rate limiting:**
   ```bash
   pip install slowapi
   ```

4. **Input validation** is handled by Pydantic models

---

## Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill process or use different port
uvicorn app:app --port 8001
```

### Docker Build Fails

```bash
# Clear Docker cache
docker system prune -a

# Rebuild without cache
docker build --no-cache -t esmsm-api .
```

### Import Errors

```bash
# Ensure all dependencies are installed
pip install -r requirements.txt
pip install -r requirements-api.txt

# Check Python path
python -c "import sys; print(sys.path)"
```

---

## Performance Optimization

1. **Use production ASGI server:**
   ```bash
   gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

2. **Enable caching** for repeated calculations

3. **Use async endpoints** for I/O-bound operations

4. **Scale horizontally** with load balancer

---

## Next Steps

- Set up CI/CD pipeline
- Add comprehensive logging
- Implement caching layer (Redis)
- Add database for storing results
- Set up monitoring and alerting

