"""
Visualization tools for ESMSM model analysis.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from typing import Optional, Tuple
from esmsm_model import ESMSM


def plot_autocorrelation_function(model: ESMSM, max_lag: int = 50,
                                  empirical_acf: Optional[np.ndarray] = None,
                                  title: str = "Autocorrelation Function (Damped Oscillation)",
                                  save_path: Optional[str] = None):
    """
    Plot the theoretical autocorrelation function showing damped oscillation.
    
    Parameters:
    -----------
    model : ESMSM
        Fitted ESMSM model
    max_lag : int
        Maximum lag to plot
    empirical_acf : np.ndarray, optional
        Empirical autocorrelation function to overlay
    title : str
        Plot title
    save_path : str, optional
        Path to save the figure
    """
    acf = model.autocorrelation_function(max_lag=max_lag)
    lags = np.arange(len(acf))
    
    plt.figure(figsize=(12, 6))
    
    # Plot theoretical ACF
    plt.plot(lags, acf, 'b-', linewidth=2, label='Theoretical ACF (ESMSM)', alpha=0.7)
    plt.axhline(y=0, color='k', linestyle='--', linewidth=0.5)
    plt.axhline(y=0.05, color='gray', linestyle=':', linewidth=0.5, alpha=0.5)
    plt.axhline(y=-0.05, color='gray', linestyle=':', linewidth=0.5, alpha=0.5)
    
    # Highlight momentum region (positive autocorrelation)
    positive_region = acf > 0
    if np.any(positive_region):
        plt.fill_between(lags, 0, acf, where=positive_region, 
                        alpha=0.3, color='green', label='Momentum Region')
    
    # Plot empirical ACF if provided
    if empirical_acf is not None:
        max_emp_lag = min(len(empirical_acf), max_lag + 1)
        emp_lags = np.arange(max_emp_lag)
        plt.plot(emp_lags, empirical_acf[:max_emp_lag], 'ro-', 
                markersize=4, label='Empirical ACF', alpha=0.6)
    
    plt.xlabel('Lag', fontsize=12)
    plt.ylabel('Autocorrelation', fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.xlim(0, max_lag)
    
    # Add annotations
    if len(acf) > 1:
        first_positive = np.where(acf[1:] > 0)[0]
        if len(first_positive) > 0:
            momentum_end = first_positive[-1] + 1
            plt.annotate(f'Momentum duration: ~{momentum_end} periods',
                        xy=(momentum_end, acf[momentum_end]),
                        xytext=(momentum_end + 5, acf[momentum_end] + 0.1),
                        arrowprops=dict(arrowstyle='->', color='green'),
                        fontsize=9, color='green')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return plt.gcf()


def plot_simulated_returns(returns: np.ndarray, states: np.ndarray,
                          model: ESMSM, title: str = "Simulated Returns from ESMSM",
                          save_path: Optional[str] = None):
    """
    Plot simulated returns with state coloring.
    
    Parameters:
    -----------
    returns : np.ndarray
        Simulated returns
    states : np.ndarray
        Simulated states
    model : ESMSM
        ESMSM model used for simulation
    title : str
        Plot title
    save_path : str, optional
        Path to save the figure
    """
    fig, axes = plt.subplots(2, 1, figsize=(14, 8), sharex=True)
    
    # Plot returns
    time = np.arange(len(returns))
    underlying_states = states // model.max_duration
    
    # Color code by underlying state
    colors = plt.cm.RdYlGn(underlying_states / (model.n_states - 1))
    
    axes[0].plot(time, returns, 'k-', linewidth=0.5, alpha=0.3)
    axes[0].scatter(time, returns, c=underlying_states, cmap='RdYlGn', 
                   s=10, alpha=0.6)
    axes[0].set_ylabel('Returns', fontsize=12)
    axes[0].set_title(title, fontsize=14, fontweight='bold')
    axes[0].grid(True, alpha=0.3)
    
    # Plot cumulative returns
    cumulative = np.cumprod(1 + returns)
    axes[1].plot(time, cumulative, 'b-', linewidth=2)
    axes[1].set_ylabel('Cumulative Returns', fontsize=12)
    axes[1].set_xlabel('Time', fontsize=12)
    axes[1].grid(True, alpha=0.3)
    axes[1].axhline(y=1, color='k', linestyle='--', linewidth=0.5)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return fig


def plot_momentum_analysis(ac1_results, title: str = "Momentum Effect Analysis (AC1(k))",
                          save_path: Optional[str] = None):
    """
    Plot AC1(k) analysis showing momentum duration.
    
    Parameters:
    -----------
    ac1_results : pd.DataFrame
        Results from analyze_momentum_effect
    title : str
        Plot title
    save_path : str, optional
        Path to save the figure
    """
    plt.figure(figsize=(12, 6))
    
    k_values = ac1_results['k'].values
    ac1_values = ac1_results['AC1(k)'].values
    significant = ac1_results['significant'].values
    
    # Color code by significance
    colors = ['green' if sig and val > 0 else 'red' if sig and val < 0 else 'gray' 
             for sig, val in zip(significant, ac1_values)]
    
    plt.bar(k_values, ac1_values, color=colors, alpha=0.6, edgecolor='black')
    plt.axhline(y=0, color='k', linestyle='-', linewidth=1)
    plt.axhline(y=0.05, color='gray', linestyle=':', linewidth=0.5, alpha=0.5)
    plt.axhline(y=-0.05, color='gray', linestyle=':', linewidth=0.5, alpha=0.5)
    
    plt.xlabel('k (Period Length)', fontsize=12)
    plt.ylabel('AC1(k) - First-Order Autocorrelation', fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3, axis='y')
    
    # Add legend
    green_patch = mpatches.Patch(color='green', alpha=0.6, label='Significant Positive (Momentum)')
    red_patch = mpatches.Patch(color='red', alpha=0.6, label='Significant Negative (Reversal)')
    gray_patch = mpatches.Patch(color='gray', alpha=0.6, label='Not Significant')
    plt.legend(handles=[green_patch, red_patch, gray_patch], fontsize=10)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return plt.gcf()


def plot_strategy_performance(backtest_results: dict, 
                             benchmark_returns: Optional[np.ndarray] = None,
                             title: str = "Momentum Strategy Performance",
                             save_path: Optional[str] = None):
    """
    Plot momentum strategy backtest results.
    
    Parameters:
    -----------
    backtest_results : dict
        Results from MomentumStrategy.backtest()
    benchmark_returns : np.ndarray, optional
        Benchmark returns for comparison
    title : str
        Plot title
    save_path : str, optional
        Path to save the figure
    """
    fig, axes = plt.subplots(3, 1, figsize=(14, 10), sharex=True)
    
    time = np.arange(len(backtest_results['strategy_returns']))
    
    # Plot cumulative returns
    axes[0].plot(time, backtest_results['cumulative_returns'], 
                'b-', linewidth=2, label='Strategy')
    
    if benchmark_returns is not None:
        benchmark_cumulative = np.cumprod(1 + benchmark_returns)
        axes[0].plot(time, benchmark_cumulative, 
                    'r--', linewidth=2, label='Benchmark', alpha=0.7)
    
    axes[0].axhline(y=1, color='k', linestyle='--', linewidth=0.5)
    axes[0].set_ylabel('Cumulative Returns', fontsize=12)
    axes[0].set_title(title, fontsize=14, fontweight='bold')
    axes[0].legend(fontsize=10)
    axes[0].grid(True, alpha=0.3)
    
    # Plot drawdown
    running_max = np.maximum.accumulate(backtest_results['cumulative_returns'])
    drawdown = (backtest_results['cumulative_returns'] - running_max) / running_max
    axes[1].fill_between(time, drawdown, 0, color='red', alpha=0.3)
    axes[1].plot(time, drawdown, 'r-', linewidth=1)
    axes[1].set_ylabel('Drawdown', fontsize=12)
    axes[1].grid(True, alpha=0.3)
    
    # Plot positions
    axes[2].plot(time, backtest_results['positions'], 'g-', linewidth=1, alpha=0.7)
    axes[2].axhline(y=0, color='k', linestyle='--', linewidth=0.5)
    axes[2].set_ylabel('Position', fontsize=12)
    axes[2].set_xlabel('Time', fontsize=12)
    axes[2].set_ylim(-1.5, 1.5)
    axes[2].grid(True, alpha=0.3)
    
    # Add performance metrics as text
    metrics_text = (f"Total Return: {backtest_results['total_return']:.2%}\n"
                   f"Annualized Return: {backtest_results['annualized_return']:.2%}\n"
                   f"Sharpe Ratio: {backtest_results['sharpe_ratio']:.2f}\n"
                   f"Max Drawdown: {backtest_results['max_drawdown']:.2%}\n"
                   f"Win Rate: {backtest_results['win_rate']:.2%}")
    
    axes[0].text(0.02, 0.98, metrics_text, transform=axes[0].transAxes,
                fontsize=9, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return fig


def plot_parameter_sensitivity(model: ESMSM, param_name: str, 
                              param_values: np.ndarray,
                              max_lag: int = 30,
                              save_path: Optional[str] = None):
    """
    Plot how autocorrelation function changes with parameter values.
    
    Parameters:
    -----------
    model : ESMSM
        Base ESMSM model
    param_name : str
        Parameter to vary ('alpha' or 'beta')
    param_values : np.ndarray
        Values to test
    max_lag : int
        Maximum lag for ACF
    save_path : str, optional
        Path to save the figure
    """
    plt.figure(figsize=(12, 6))
    
    lags = np.arange(max_lag + 1)
    
    for param_val in param_values:
        # Create temporary model with modified parameter
        temp_model = ESMSM(n_states=model.n_states, 
                          max_duration=model.max_duration)
        
        if param_name == 'alpha':
            temp_model.set_parameters(param_val, model.beta, 
                                     model.mu, model.sigma)
        elif param_name == 'beta':
            temp_model.set_parameters(model.alpha, param_val,
                                     model.mu, model.sigma)
        else:
            raise ValueError(f"Unknown parameter: {param_name}")
        
        acf = temp_model.autocorrelation_function(max_lag=max_lag)
        plt.plot(lags, acf, linewidth=2, alpha=0.7, 
                label=f'{param_name}={param_val:.3f}')
    
    plt.axhline(y=0, color='k', linestyle='--', linewidth=0.5)
    plt.xlabel('Lag', fontsize=12)
    plt.ylabel('Autocorrelation', fontsize=12)
    plt.title(f'Parameter Sensitivity: {param_name}', fontsize=14, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.xlim(0, max_lag)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return plt.gcf()

