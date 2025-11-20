"""
FastAPI Web Application for ESMSM Model

Deploy the ESMSM model as a REST API for easy integration.
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field
from typing import List, Optional
import numpy as np
import io
import base64
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt

from esmsm_model import ESMSM
from momentum_strategy import MomentumStrategy, analyze_momentum_effect
from visualization import (plot_autocorrelation_function,
                          plot_strategy_performance,
                          plot_momentum_analysis)

app = FastAPI(
    title="ESMSM Model API",
    description="Expanded-State Markov Model API for momentum analysis and trading strategies",
    version="1.0.0"
)


# Request/Response Models
class ModelParameters(BaseModel):
    n_states: int = Field(default=2, ge=2, le=5, description="Number of underlying states")
    max_duration: int = Field(default=10, ge=5, le=20, description="Maximum duration to track")
    alpha: float = Field(default=0.5, ge=0.1, le=0.9, description="Base transition probability")
    beta: float = Field(default=0.08, ge=0.01, le=0.3, description="Duration dependence strength")
    mu: List[float] = Field(default=[-0.01, 0.01], description="Mean returns for each state")
    sigma: List[float] = Field(default=[0.02, 0.02], description="Volatility for each state")


class SimulationRequest(BaseModel):
    parameters: ModelParameters
    n_periods: int = Field(default=1000, ge=10, le=10000, description="Number of periods to simulate")


class EstimationRequest(BaseModel):
    returns: List[float] = Field(..., description="Historical returns array")
    n_states: int = Field(default=2, ge=2, le=5)
    max_duration: int = Field(default=10, ge=5, le=20)


class StrategyRequest(BaseModel):
    returns: List[float] = Field(..., description="Historical returns array")
    lookback_period: int = Field(default=12, ge=1, le=24)
    holding_period: int = Field(default=1, ge=1, le=12)
    rebalance_frequency: int = Field(default=1, ge=1, le=12)
    transaction_costs: float = Field(default=0.001, ge=0, le=0.01)


class MomentumAnalysisRequest(BaseModel):
    returns: List[float] = Field(..., description="Historical returns array")
    max_k: int = Field(default=12, ge=1, le=24)


@app.get("/")
async def root():
    """API root endpoint."""
    return {
        "message": "ESMSM Model API",
        "version": "1.0.0",
        "endpoints": {
            "/docs": "Interactive API documentation",
            "/health": "Health check",
            "/simulate": "Simulate returns from ESMSM model",
            "/estimate": "Estimate model parameters from data",
            "/autocorrelation": "Calculate autocorrelation function",
            "/momentum-analysis": "Analyze momentum effect",
            "/strategy/backtest": "Backtest momentum strategy"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "ESMSM API"}


@app.post("/simulate")
async def simulate(request: SimulationRequest):
    """
    Simulate returns from the ESMSM model.
    
    Returns simulated returns and states.
    """
    try:
        model = ESMSM(
            n_states=request.parameters.n_states,
            max_duration=request.parameters.max_duration
        )
        model.set_parameters(
            alpha=request.parameters.alpha,
            beta=request.parameters.beta,
            mu=np.array(request.parameters.mu),
            sigma=np.array(request.parameters.sigma)
        )
        
        returns, states = model.simulate(n_periods=request.n_periods)
        
        return {
            "returns": returns.tolist(),
            "states": states.tolist(),
            "statistics": {
                "mean": float(np.mean(returns)),
                "std": float(np.std(returns)),
                "min": float(np.min(returns)),
                "max": float(np.max(returns)),
                "total_return": float(np.prod(1 + returns) - 1)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/estimate")
async def estimate_parameters(request: EstimationRequest):
    """
    Estimate ESMSM parameters from historical returns.
    """
    try:
        returns = np.array(request.returns)
        
        model = ESMSM(
            n_states=request.n_states,
            max_duration=request.max_duration
        )
        params = model.estimate_parameters(returns, method='moments')
        
        return {
            "parameters": {
                "alpha": float(params['alpha']),
                "beta": float(params['beta']),
                "mu": params['mu'].tolist(),
                "sigma": params['sigma'].tolist(),
                "momentum_duration": int(params['momentum_duration'])
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/autocorrelation")
async def get_autocorrelation(request: ModelParameters, max_lag: int = 30):
    """
    Calculate the autocorrelation function for given parameters.
    """
    try:
        model = ESMSM(
            n_states=request.n_states,
            max_duration=request.max_duration
        )
        model.set_parameters(
            alpha=request.alpha,
            beta=request.beta,
            mu=np.array(request.mu),
            sigma=np.array(request.sigma)
        )
        
        acf = model.autocorrelation_function(max_lag=max_lag)
        
        return {
            "autocorrelation": acf.tolist(),
            "lags": list(range(len(acf))),
            "momentum_region": {
                "first_positive_lag": int(np.where(acf[1:] > 0)[0][0] + 1) if np.any(acf[1:] > 0) else None,
                "max_positive_lag": int(np.where(acf > 0)[0][-1]) if np.any(acf > 0) else None
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/autocorrelation/plot")
async def plot_autocorrelation(request: ModelParameters, max_lag: int = 30):
    """
    Generate and return autocorrelation function plot as image.
    """
    try:
        model = ESMSM(
            n_states=request.n_states,
            max_duration=request.max_duration
        )
        model.set_parameters(
            alpha=request.alpha,
            beta=request.beta,
            mu=np.array(request.mu),
            sigma=np.array(request.sigma)
        )
        
        fig = plot_autocorrelation_function(model, max_lag=max_lag)
        
        # Convert to base64
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        plt.close(fig)
        
        image_base64 = base64.b64encode(buf.read()).decode('utf-8')
        
        return {"image": f"data:image/png;base64,{image_base64}"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/momentum-analysis")
async def analyze_momentum(request: MomentumAnalysisRequest):
    """
    Analyze momentum effect by calculating AC1(k) for different k.
    """
    try:
        returns = np.array(request.returns)
        results_df = analyze_momentum_effect(returns, max_k=request.max_k)
        
        return {
            "results": results_df.to_dict('records'),
            "summary": {
                "significant_positive": int(np.sum(
                    (results_df['significant']) & (results_df['AC1(k)'] > 0)
                )),
                "significant_negative": int(np.sum(
                    (results_df['significant']) & (results_df['AC1(k)'] < 0)
                ))
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/strategy/backtest")
async def backtest_strategy(request: StrategyRequest):
    """
    Backtest momentum trading strategy.
    """
    try:
        returns = np.array(request.returns)
        
        strategy = MomentumStrategy(
            lookback_period=request.lookback_period,
            holding_period=request.holding_period,
            rebalance_frequency=request.rebalance_frequency
        )
        
        results = strategy.backtest(returns, transaction_costs=request.transaction_costs)
        
        return {
            "performance": {
                "total_return": float(results['total_return']),
                "annualized_return": float(results['annualized_return']),
                "sharpe_ratio": float(results['sharpe_ratio']),
                "max_drawdown": float(results['max_drawdown']),
                "win_rate": float(results['win_rate']),
                "total_trades": int(results['total_trades'])
            },
            "returns": results['strategy_returns'].tolist(),
            "positions": results['positions'].tolist()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/strategy/backtest/plot")
async def plot_strategy(request: StrategyRequest):
    """
    Generate strategy performance plot.
    """
    try:
        returns = np.array(request.returns)
        
        strategy = MomentumStrategy(
            lookback_period=request.lookback_period,
            holding_period=request.holding_period,
            rebalance_frequency=request.rebalance_frequency
        )
        
        results = strategy.backtest(returns, transaction_costs=request.transaction_costs)
        
        fig = plot_strategy_performance(results, benchmark_returns=returns)
        
        # Convert to base64
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        plt.close(fig)
        
        image_base64 = base64.b64encode(buf.read()).decode('utf-8')
        
        return {"image": f"data:image/png;base64,{image_base64}"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

