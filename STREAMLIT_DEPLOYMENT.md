# Streamlit Cloud Deployment Guide

Deploy your ESMSM model to Streamlit Cloud in minutes!

## Quick Deploy to Streamlit Cloud

### Option 1: Deploy from GitHub (Recommended)

1. **Push your code to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit: ESMSM Streamlit app"
   git branch -M main
   git remote add origin https://github.com/yourusername/esmsm.git
   git push -u origin main
   ```

2. **Go to Streamlit Cloud**
   - Visit: https://share.streamlit.io/
   - Sign in with GitHub

3. **Deploy**
   - Click "New app"
   - Select your repository
   - Set Main file path: `streamlit_app.py`
   - Click "Deploy!"

### Option 2: Deploy from Local Directory

1. **Install Streamlit**
   ```bash
   pip install streamlit
   ```

2. **Test locally**
   ```bash
   streamlit run streamlit_app.py
   ```

3. **Deploy to Streamlit Cloud**
   - Use the GitHub method above, or
   - Use Streamlit's CLI (if available)

## Local Testing

Before deploying, test your app locally:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run streamlit_app.py
```

The app will open at: http://localhost:8501

## Streamlit Cloud Configuration

### Required Files

Your repository should have:
- ✅ `streamlit_app.py` - Main Streamlit app
- ✅ `requirements.txt` - Python dependencies
- ✅ `esmsm_model.py` - ESMSM model
- ✅ `momentum_strategy.py` - Trading strategy
- ✅ `visualization.py` - Visualization functions

### Optional: `.streamlit/config.toml`

Create `.streamlit/config.toml` for custom configuration:

```toml
[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"

[server]
headless = true
port = 8501
enableCORS = false
enableXsrfProtection = true
```

### Optional: `packages.txt`

If you need system packages, create `packages.txt`:

```
# System packages (if needed)
```

## Features in the Streamlit App

The app includes:

1. **🏠 Home** - Overview and quick start
2. **🎲 Model Simulation** - Interactive parameter tuning and simulation
3. **📊 Autocorrelation Analysis** - Visualize damped oscillation
4. **📈 Momentum Analysis** - Analyze AC1(k) for different periods
5. **💰 Trading Strategy** - Backtest momentum strategies
6. **🔧 Parameter Estimation** - Estimate parameters from your data

## Customization

### Change App Title/Icon

Edit `streamlit_app.py`:

```python
st.set_page_config(
    page_title="Your Custom Title",
    page_icon="🎯",  # Change emoji
    layout="wide"
)
```

### Add Custom Theme

Create `.streamlit/config.toml` (see above)

### Environment Variables

Streamlit Cloud supports secrets. Create `.streamlit/secrets.toml`:

```toml
# .streamlit/secrets.toml
[api_keys]
# Add your API keys here if needed
```

Access in code:
```python
import streamlit as st
api_key = st.secrets["api_keys"]["your_key"]
```

## Troubleshooting

### App Won't Deploy

1. **Check requirements.txt**
   - Ensure all dependencies are listed
   - Check version compatibility

2. **Check file paths**
   - Main file should be `streamlit_app.py`
   - All imports should be correct

3. **Check logs**
   - View deployment logs in Streamlit Cloud
   - Look for import errors

### Import Errors

```python
# Make sure all files are in the same directory
# Or adjust imports:
from esmsm_model import ESMSM
from momentum_strategy import MomentumStrategy
```

### Memory Issues

If your app uses too much memory:
- Reduce simulation periods
- Add caching with `@st.cache_data`
- Optimize data processing

### Slow Performance

Add caching to expensive operations:

```python
@st.cache_data
def expensive_function():
    # Your code here
    pass
```

## Updating Your App

1. **Make changes locally**
2. **Test locally**: `streamlit run streamlit_app.py`
3. **Commit and push to GitHub**
4. **Streamlit Cloud auto-updates** (or manually redeploy)

## Sharing Your App

Once deployed, you'll get a URL like:
```
https://your-app-name.streamlit.app
```

Share this URL with others!

## Advanced: Custom Domain

Streamlit Cloud Pro allows custom domains. See Streamlit Cloud documentation.

## Support

- Streamlit Docs: https://docs.streamlit.io/
- Streamlit Community: https://discuss.streamlit.io/
- GitHub Issues: Report bugs in your repository

## Example Deployment Workflow

```bash
# 1. Initialize git (if not already)
git init

# 2. Add all files
git add .

# 3. Commit
git commit -m "Deploy ESMSM Streamlit app"

# 4. Create GitHub repo and push
git remote add origin https://github.com/yourusername/esmsm.git
git push -u origin main

# 5. Go to https://share.streamlit.io/
# 6. Click "New app"
# 7. Select repository and deploy!
```

That's it! Your app will be live in minutes. 🚀

