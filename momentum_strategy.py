"""
Momentum Trading Strategy Implementation

Implements strategies to exploit the short-term momentum phenomenon
documented in the ESMSM model.
"""

import numpy as np
import pandas as pd
from typing import Tuple, Optional, Dict
from esmsm_model import ESMSM


class MomentumStrategy:
    """
    Momentum trading strategy that exploits short-term continuation patterns.
    
    Based on the empirical finding that stocks with positive returns over
    the past period tend to continue performing well in the short term.
    """
    
    def __init__(self, lookback_period: int = 12, holding_period: int = 1,
                 rebalance_frequency: int = 1):
        """
        Initialize momentum strategy.
        
        Parameters:
        -----------
        lookback_period : int
            Number of periods to look back for momentum signal (e.g., 12 months)
        holding_period : int
            Number of periods to hold positions
        rebalance_frequency : int
            Frequency of rebalancing (1 = every period)
        """
        self.lookback_period = lookback_period
        self.holding_period = holding_period
        self.rebalance_frequency = rebalance_frequency
        
    def generate_signals(self, returns: np.ndarray) -> np.ndarray:
        """
        Generate trading signals based on momentum.
        
        Parameters:
        -----------
        returns : np.ndarray
            Historical returns
            
        Returns:
        --------
        signals : np.ndarray
            Trading signals (-1, 0, 1) for sell, hold, buy
        """
        n = len(returns)
        signals = np.zeros(n)
        
        for t in range(self.lookback_period, n):
            # Calculate cumulative return over lookback period
            lookback_return = np.sum(returns[t - self.lookback_period:t])
            
            # Generate signal: buy if positive momentum, sell if negative
            if lookback_return > 0:
                signals[t] = 1  # Buy
            elif lookback_return < 0:
                signals[t] = -1  # Sell
            else:
                signals[t] = 0  # Hold
        
        return signals
    
    def backtest(self, returns: np.ndarray, 
                 transaction_costs: float = 0.001) -> Dict:
        """
        Backtest the momentum strategy.
        
        Parameters:
        -----------
        returns : np.ndarray
            Historical returns
        transaction_costs : float
            Transaction cost per trade (e.g., 0.001 = 0.1%)
            
        Returns:
        --------
        results : dict
            Backtest results including returns, Sharpe ratio, etc.
        """
        signals = self.generate_signals(returns)
        n = len(returns)
        
        # Calculate strategy returns
        strategy_returns = np.zeros(n)
        positions = np.zeros(n)
        
        for t in range(1, n):
            # Update position based on signal
            if t % self.rebalance_frequency == 0:
                positions[t] = signals[t]
            else:
                positions[t] = positions[t-1]
            
            # Calculate return (including transaction costs)
            if positions[t] != positions[t-1] and positions[t-1] != 0:
                # Position change - apply transaction cost
                strategy_returns[t] = positions[t-1] * returns[t] - transaction_costs
            else:
                strategy_returns[t] = positions[t-1] * returns[t]
        
        # Calculate performance metrics
        cumulative_returns = np.cumprod(1 + strategy_returns)
        total_return = cumulative_returns[-1] - 1
        
        # Annualized return (assuming 252 trading days per year)
        periods_per_year = 252
        n_years = n / periods_per_year
        annualized_return = (1 + total_return) ** (1 / n_years) - 1 if n_years > 0 else 0
        
        # Sharpe ratio
        excess_returns = strategy_returns - np.mean(returns)
        sharpe_ratio = (np.mean(excess_returns) / np.std(excess_returns) * 
                       np.sqrt(periods_per_year)) if np.std(excess_returns) > 0 else 0
        
        # Maximum drawdown
        running_max = np.maximum.accumulate(cumulative_returns)
        drawdown = (cumulative_returns - running_max) / running_max
        max_drawdown = np.min(drawdown)
        
        # Win rate
        winning_trades = np.sum(strategy_returns > 0)
        total_trades = np.sum(np.abs(np.diff(positions)) > 0)
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        return {
            'strategy_returns': strategy_returns,
            'cumulative_returns': cumulative_returns,
            'positions': positions,
            'signals': signals,
            'total_return': total_return,
            'annualized_return': annualized_return,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'total_trades': total_trades
        }
    
    def portfolio_strategy(self, asset_returns: pd.DataFrame,
                          top_n: int = 10, bottom_n: int = 10) -> Dict:
        """
        Portfolio-based momentum strategy.
        
        Buy top N assets with highest momentum, sell bottom N assets.
        This is the classic momentum strategy from the literature.
        
        Parameters:
        -----------
        asset_returns : pd.DataFrame
            Returns for multiple assets (columns = assets, rows = time)
        top_n : int
            Number of top momentum assets to buy
        bottom_n : int
            Number of bottom momentum assets to sell
            
        Returns:
        --------
        results : dict
            Strategy results
        """
        n_periods, n_assets = asset_returns.shape
        
        # Calculate momentum scores (cumulative returns over lookback)
        momentum_scores = asset_returns.rolling(
            window=self.lookback_period
        ).sum().shift(1)
        
        # Initialize portfolio
        portfolio_returns = np.zeros(n_periods)
        positions = pd.DataFrame(0, index=asset_returns.index, 
                                columns=asset_returns.columns)
        
        for t in range(self.lookback_period, n_periods):
            if t % self.rebalance_frequency == 0:
                # Rank assets by momentum
                scores = momentum_scores.iloc[t]
                ranked = scores.sort_values(ascending=False)
                
                # Long top N, short bottom N
                long_assets = ranked.head(top_n).index
                short_assets = ranked.tail(bottom_n).index
                
                # Equal weight positions
                long_weight = 1.0 / top_n if top_n > 0 else 0
                short_weight = -1.0 / bottom_n if bottom_n > 0 else 0
                
                # Update positions
                positions.loc[asset_returns.index[t], :] = 0
                positions.loc[asset_returns.index[t], long_assets] = long_weight
                positions.loc[asset_returns.index[t], short_assets] = short_weight
            
            # Calculate portfolio return
            if t > 0:
                portfolio_returns[t] = np.sum(
                    positions.iloc[t-1] * asset_returns.iloc[t]
                )
        
        # Calculate performance metrics
        cumulative_returns = np.cumprod(1 + portfolio_returns)
        total_return = cumulative_returns[-1] - 1
        
        periods_per_year = 252
        n_years = n_periods / periods_per_year
        annualized_return = (1 + total_return) ** (1 / n_years) - 1 if n_years > 0 else 0
        
        sharpe_ratio = (np.mean(portfolio_returns) / np.std(portfolio_returns) * 
                       np.sqrt(periods_per_year)) if np.std(portfolio_returns) > 0 else 0
        
        running_max = np.maximum.accumulate(cumulative_returns)
        drawdown = (cumulative_returns - running_max) / running_max
        max_drawdown = np.min(drawdown)
        
        return {
            'portfolio_returns': portfolio_returns,
            'cumulative_returns': cumulative_returns,
            'positions': positions,
            'total_return': total_return,
            'annualized_return': annualized_return,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown
        }


def analyze_momentum_effect(returns: np.ndarray, 
                           max_k: int = 12) -> pd.DataFrame:
    """
    Analyze momentum effect by calculating AC1(k) for different k.
    
    This replicates the empirical analysis showing positive autocorrelation
    for k-period returns over periods from 3 to 9 months.
    
    Parameters:
    -----------
    returns : np.ndarray
        Return series
    max_k : int
        Maximum k to test
        
    Returns:
    --------
    results : pd.DataFrame
        AC1(k) values and significance
    """
    n = len(returns)
    results = []
    
    for k in range(1, max_k + 1):
        # Calculate k-period returns
        k_period_returns = []
        for i in range(k, n):
            k_ret = np.sum(returns[i-k:i])
            k_period_returns.append(k_ret)
        
        k_period_returns = np.array(k_period_returns)
        
        if len(k_period_returns) > 1:
            # Calculate first-order autocorrelation
            mean_k = np.mean(k_period_returns)
            centered = k_period_returns - mean_k
            
            if len(centered) > 1:
                numerator = np.sum(centered[:-1] * centered[1:])
                denominator = np.sum(centered**2)
                ac1 = numerator / denominator if denominator > 0 else 0.0
                
                # Simple significance test (t-statistic approximation)
                se = 1.0 / np.sqrt(len(centered) - 1)
                t_stat = ac1 / se if se > 0 else 0.0
                is_significant = abs(t_stat) > 1.96  # 95% confidence
                
                results.append({
                    'k': k,
                    'AC1(k)': ac1,
                    't_statistic': t_stat,
                    'significant': is_significant,
                    'n_observations': len(k_period_returns)
                })
    
    return pd.DataFrame(results)

