# Expanded-State Markov Model (ESMSM)

A Python implementation of the Expanded-State Markov Model with positive duration dependence, designed to capture both short-term momentum and subsequent mean reversion in financial returns.

## Overview

The ESMSM extends standard Markov chain models by incorporating duration states, allowing the model to capture:

- **Short-term momentum**: The tendency for returns to continue in the same direction
- **Mean reversion**: The subsequent reversal after the momentum period
- **Damped oscillation**: The autocorrelation function exhibits a damped cosine wave pattern, starting positive and periodically changing sign

This model successfully replicates empirical findings showing positive autocorrelation in k-period returns over periods from 3 to 9 months, as documented in the financial literature.

## Key Features

1. **Core ESMSM Model** (`esmsm_model.py`)
   - Expanded-state transition matrix with duration dependence
   - Autocorrelation function calculation (damped oscillation)
   - Parameter estimation from data
   - Simulation capabilities

2. **Momentum Trading Strategy** (`momentum_strategy.py`)
   - Single-asset momentum strategy
   - Portfolio-based momentum strategy (long top N, short bottom N)
   - Backtesting framework with performance metrics
   - Momentum effect analysis (AC1(k) calculation)

3. **Visualization Tools** (`visualization.py`)
   - Autocorrelation function plots
   - Simulated returns visualization
   - Momentum analysis charts
   - Strategy performance plots
   - Parameter sensitivity analysis

4. **Example Usage** (`example_usage.py`)
   - Complete demonstration suite
   - Parameter estimation examples
   - Strategy backtesting examples

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### Basic Usage

```python
from esmsm_model import ESMSM
import numpy as np

# Initialize model
model = ESMSM(n_states=2, max_duration=10)

# Set parameters
model.set_parameters(
    alpha=0.5,      # Base transition probability
    beta=0.08,      # Duration dependence (momentum strength)
    mu=[-0.01, 0.01],      # Mean returns for each state
    sigma=[0.02, 0.02]     # Volatility for each state
)

# Simulate returns
returns, states = model.simulate(n_periods=1000)

# Calculate autocorrelation function
acf = model.autocorrelation_function(max_lag=30)

# Calculate AC1(k) for k-period returns
ac1_3 = model.ac1_k_period(3)  # 3-period momentum
ac1_6 = model.ac1_k_period(6)  # 6-period momentum
```

### Momentum Strategy

```python
from momentum_strategy import MomentumStrategy

# Initialize strategy
strategy = MomentumStrategy(
    lookback_period=12,  # 12 months
    holding_period=1,
    rebalance_frequency=1
)

# Backtest
results = strategy.backtest(returns, transaction_costs=0.001)

print(f"Total Return: {results['total_return']:.2%}")
print(f"Sharpe Ratio: {results['sharpe_ratio']:.2f}")
```

### Visualization

```python
from visualization import plot_autocorrelation_function, plot_strategy_performance

# Plot autocorrelation function
plot_autocorrelation_function(model, max_lag=30)
plt.show()

# Plot strategy performance
plot_strategy_performance(results)
plt.show()
```

## Running Examples

Run the complete example suite:

```bash
python example_usage.py
```

This will demonstrate:
1. Basic model simulation and autocorrelation analysis
2. Parameter estimation from data
3. Momentum effect analysis
4. Momentum trading strategy backtesting
5. Parameter sensitivity analysis

## Model Theory

### Expanded-State Structure

The ESMSM extends a standard 2-state Markov chain by tracking both:
- The underlying state (e.g., up/down)
- The duration in that state

This creates an expanded state space of size `n_states × max_duration`.

### Duration Dependence

The transition probabilities depend on duration:
- Higher duration → Higher probability of continuing (momentum)
- After `max_duration` → Forced transition (mean reversion)

Transition probability: `P(continue) = α + β × duration`

### Autocorrelation Function

The theoretical autocorrelation function exhibits:
- **Initial positive values**: Short-term momentum
- **Periodic sign changes**: Mean reversion cycles
- **Damped oscillation**: Decay over time

This matches empirical findings where AC1(k) is positive and significant for k = 3 to 9 months.

## Empirical Findings

The model successfully replicates documented empirical regularities:

1. **Momentum Duration**: Positive autocorrelation in k-period returns for k = 3-9 months
2. **Reversal**: Negative autocorrelation at longer horizons
3. **Damped Oscillation**: The autocorrelation function shows periodic sign changes

## Strategy Performance

Momentum strategies based on this model can exploit the documented phenomenon:
- Buy assets with positive returns over past 12 months
- Sell assets with negative returns over past 12 months
- Rebalance periodically to maintain momentum exposure

## Parameters

- `alpha` (float): Base transition probability (0 < alpha < 1)
- `beta` (float): Duration dependence strength (typically 0.05-0.2)
  - Higher beta → Stronger momentum → Longer momentum duration
- `mu` (array): Mean returns for each underlying state
- `sigma` (array): Volatility for each underlying state
- `max_duration` (int): Maximum duration to track (typically 8-12)

## References

This implementation is based on the Expanded-State Markov Model literature that documents:
- Short-term momentum in financial returns
- Positive autocorrelation in k-period returns (3-9 months)
- Subsequent mean reversion at longer horizons
- The damped oscillation pattern in autocorrelation functions

## Deployment

The ESMSM model can be deployed in multiple ways:

### 1. Streamlit Web App (Recommended for Interactive Use) ⭐
```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
streamlit run streamlit_app.py

# Deploy to Streamlit Cloud
# 1. Push code to GitHub
# 2. Visit https://share.streamlit.io/
# 3. Connect repository and deploy!
```
See [STREAMLIT_DEPLOYMENT.md](STREAMLIT_DEPLOYMENT.md) for detailed instructions.

### 2. Local Installation
```bash
pip install -r requirements.txt
python example_usage.py
```

### 3. Python Package
```bash
pip install -e .
# or with API dependencies
pip install -e ".[api]"
```

### 4. Web API (FastAPI)
```bash
# Install API dependencies
pip install -r requirements-api.txt

# Run API server
python app.py
# or
uvicorn app:app --host 0.0.0.0 --port 8000

# Access API docs at http://localhost:8000/docs
```

### 5. Docker
```bash
# Build and run
docker build -t esmsm-api .
docker run -p 8000:8000 esmsm-api

# Or use docker-compose
docker-compose up -d
```

### 6. Quick Deploy Scripts
- **Windows**: `.\deploy.ps1`
- **Linux/Mac**: `bash deploy.sh`

For detailed deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md).

## License

This project is provided as-is for educational and research purposes.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

