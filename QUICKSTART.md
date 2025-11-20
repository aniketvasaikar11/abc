# ESMSM Quick Start Guide

Get up and running with ESMSM in 5 minutes!

## Option 1: Local Python Script (Simplest)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run examples
python example_usage.py

# 3. Use in your code
python -c "from esmsm_model import ESMSM; print('ESMSM imported successfully!')"
```

## Option 2: Web API (Recommended for Integration)

### Windows
```powershell
# Install dependencies
pip install -r requirements.txt
pip install -r requirements-api.txt

# Run API
python app.py
```

### Linux/Mac
```bash
# Install dependencies
pip install -r requirements.txt
pip install -r requirements-api.txt

# Run API
python app.py
```

Then visit:
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Test the API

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
print(response.json())
```

## Option 3: Docker (Containerized)

```bash
# Build image
docker build -t esmsm-api .

# Run container
docker run -p 8000:8000 esmsm-api

# Or use docker-compose
docker-compose up -d
```

## Option 4: Install as Package

```bash
# Install in development mode
pip install -e .

# Now use anywhere
python -c "from esmsm_model import ESMSM; m = ESMSM(); print('Success!')"
```

## Quick Test

```bash
python test_quick.py
```

## Next Steps

1. **Explore Examples**: Run `python example_usage.py`
2. **Read Documentation**: See `README.md` and `DEPLOYMENT.md`
3. **Try the API**: Visit http://localhost:8000/docs
4. **Customize**: Modify parameters in `example_usage.py`

## Troubleshooting

**Import errors?**
```bash
pip install -r requirements.txt
```

**Port 8000 in use?**
```bash
# Use different port
uvicorn app:app --port 8001
```

**Docker issues?**
```bash
docker system prune -a
docker build --no-cache -t esmsm-api .
```

## Need Help?

- Check `DEPLOYMENT.md` for detailed deployment options
- Review `README.md` for usage examples
- See `example_usage.py` for code samples

