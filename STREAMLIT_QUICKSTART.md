# Streamlit Quick Start 🚀

Get your ESMSM model running on Streamlit in 3 steps!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- streamlit
- plotly
- numpy, scipy, pandas, matplotlib
- All ESMSM dependencies

## Step 2: Run Locally

**Windows:**
```bash
streamlit run streamlit_app.py
```

**Or double-click:** `run_streamlit.bat`

**Linux/Mac:**
```bash
streamlit run streamlit_app.py
```

**Or run:** `bash run_streamlit.sh`

The app will open at: **http://localhost:8501**

## Step 3: Deploy to Streamlit Cloud

### Option A: Deploy from GitHub (Easiest)

1. **Create GitHub repository**
   ```bash
   git init
   git add .
   git commit -m "ESMSM Streamlit app"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/esmsm.git
   git push -u origin main
   ```

2. **Go to Streamlit Cloud**
   - Visit: https://share.streamlit.io/
   - Sign in with GitHub
   - Click "New app"
   - Select your repository
   - Main file: `streamlit_app.py`
   - Click "Deploy!"

3. **Done!** Your app is live at: `https://your-app-name.streamlit.app`

### Option B: Deploy from Local (Streamlit CLI)

```bash
streamlit deploy
```

## What You Get

The Streamlit app includes:

✅ **Interactive Model Simulation** - Adjust parameters and see results in real-time
✅ **Autocorrelation Analysis** - Visualize damped oscillation patterns
✅ **Momentum Analysis** - Analyze AC1(k) for different periods
✅ **Trading Strategy Backtesting** - Test momentum strategies
✅ **Parameter Estimation** - Estimate model parameters from your data
✅ **Data Upload** - Upload your own CSV files
✅ **Beautiful Visualizations** - Interactive Plotly charts

## Troubleshooting

**Import errors?**
```bash
pip install streamlit plotly
```

**Port already in use?**
```bash
streamlit run streamlit_app.py --server.port 8502
```

**App not loading?**
- Check that all files are in the same directory
- Verify `requirements.txt` includes all dependencies
- Check Streamlit Cloud logs for errors

## Next Steps

- Customize the app in `streamlit_app.py`
- Add your own features
- Share your app URL with others!

For detailed deployment instructions, see [STREAMLIT_DEPLOYMENT.md](STREAMLIT_DEPLOYMENT.md)

