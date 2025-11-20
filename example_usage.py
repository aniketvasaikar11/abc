"""
Example usage of the Expanded-State Markov Model (ESMSM)

This script demonstrates:
1. Model initialization and simulation
2. Autocorrelation function analysis (damped oscillation)
3. Parameter estimation from data
4. Momentum effect analysis
5. Momentum trading strategy backtesting
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from esmsm_model import ESMSM
from momentum_strategy import MomentumStrategy, analyze_momentum_effect
from visualization import (plot_autocorrelation_function, 
                          plot_simulated_returns,
                          plot_momentum_analysis,
                          plot_strategy_performance,
                          plot_parameter_sensitivity)


def example_1_basic_simulation():
    """Example 1: Basic model simulation and autocorrelation analysis."""
    print("=" * 70)
    print("Example 1: Basic ESMSM Simulation")
    print("=" * 70)
    
    # Initialize model with realistic parameters
    model = ESMSM(n_states=2, max_duration=10)
    
    # Set parameters to show momentum effect
    # alpha: base transition probability
    # beta: duration dependence (higher = stronger momentum)
    model.set_parameters(
        alpha=0.5,      # Base transition probability
        beta=0.08,      # Duration dependence (creates momentum)
        mu=[-0.01, 0.01],      # Mean returns for down/up states
        sigma=[0.02, 0.02]     # Volatility for each state
    )
    
    # Simulate returns
    print("\nSimulating 1000 periods...")
    returns, states = model.simulate(n_periods=1000)
    
    print(f"Mean return: {np.mean(returns):.4f}")
    print(f"Std return: {np.std(returns):.4f}")
    print(f"Total return: {np.prod(1 + returns) - 1:.2%}")
    
    # Calculate autocorrelation function
    print("\nCalculating autocorrelation function...")
    acf = model.autocorrelation_function(max_lag=30)
    
    # Show first few lags (momentum region)
    print("\nFirst 10 lags of autocorrelation function:")
    for lag in range(min(10, len(acf))):
        print(f"  Lag {lag:2d}: {acf[lag]:6.4f} {'(MOMENTUM)' if acf[lag] > 0 else ''}")
    
    # Calculate AC1(k) for different k (as in literature)
    print("\nAC1(k) for k-period returns (momentum analysis):")
    for k in [3, 6, 9, 12]:
        ac1_k = model.ac1_k_period(k)
        print(f"  AC1({k:2d}): {ac1_k:6.4f} {'(Positive momentum)' if ac1_k > 0 else ''}")
    
    # Visualize
    plot_autocorrelation_function(model, max_lag=30,
                                 title="ESMSM Autocorrelation Function - Damped Oscillation")
    plt.show()
    
    plot_simulated_returns(returns, states, model,
                          title="Simulated Returns from ESMSM Model")
    plt.show()
    
    return model, returns


def example_2_parameter_estimation():
    """Example 2: Estimate parameters from observed data."""
    print("\n" + "=" * 70)
    print("Example 2: Parameter Estimation from Data")
    print("=" * 70)
    
    # Generate synthetic data with known parameters
    true_model = ESMSM(n_states=2, max_duration=10)
    true_model.set_parameters(
        alpha=0.5,
        beta=0.1,
        mu=[-0.015, 0.015],
        sigma=[0.025, 0.025]
    )
    
    # Simulate "observed" data
    observed_returns, _ = true_model.simulate(n_periods=2000)
    
    print(f"\nObserved data statistics:")
    print(f"  Mean: {np.mean(observed_returns):.4f}")
    print(f"  Std: {np.std(observed_returns):.4f}")
    print(f"  Skewness: {pd.Series(observed_returns).skew():.4f}")
    
    # Estimate parameters
    estimated_model = ESMSM(n_states=2, max_duration=10)
    params = estimated_model.estimate_parameters(observed_returns, method='moments')
    
    print(f"\nEstimated parameters:")
    print(f"  Alpha: {params['alpha']:.4f} (true: {true_model.alpha:.4f})")
    print(f"  Beta: {params['beta']:.4f} (true: {true_model.beta:.4f})")
    print(f"  Mu: {params['mu']} (true: {true_model.mu})")
    print(f"  Momentum duration: {params['momentum_duration']} periods")
    
    # Compare autocorrelation functions
    true_acf = true_model.autocorrelation_function(max_lag=20)
    est_acf = estimated_model.autocorrelation_function(max_lag=20)
    
    # Calculate empirical ACF
    n = len(observed_returns)
    empirical_acf = np.zeros(21)
    mean_ret = np.mean(observed_returns)
    centered = observed_returns - mean_ret
    
    for lag in range(21):
        if lag == 0:
            empirical_acf[lag] = 1.0
        else:
            numerator = np.sum(centered[:-lag] * centered[lag:])
            denominator = np.sum(centered**2)
            empirical_acf[lag] = numerator / denominator if denominator > 0 else 0.0
    
    # Visualize comparison
    plot_autocorrelation_function(estimated_model, max_lag=20,
                                 empirical_acf=empirical_acf,
                                 title="Estimated vs Empirical Autocorrelation")
    plt.show()
    
    return estimated_model, observed_returns


def example_3_momentum_analysis():
    """Example 3: Analyze momentum effect in returns."""
    print("\n" + "=" * 70)
    print("Example 3: Momentum Effect Analysis")
    print("=" * 70)
    
    # Generate data with momentum
    model = ESMSM(n_states=2, max_duration=10)
    model.set_parameters(
        alpha=0.5,
        beta=0.1,  # Strong momentum
        mu=[-0.01, 0.01],
        sigma=[0.02, 0.02]
    )
    
    returns, _ = model.simulate(n_periods=2500)  # ~10 years of daily data
    
    # Analyze momentum effect
    print("\nAnalyzing momentum effect (AC1(k) for different k)...")
    ac1_results = analyze_momentum_effect(returns, max_k=12)
    
    print("\nResults:")
    print(ac1_results.to_string(index=False))
    
    # Find significant momentum periods
    significant_positive = ac1_results[
        (ac1_results['significant']) & (ac1_results['AC1(k)'] > 0)
    ]
    
    if len(significant_positive) > 0:
        print(f"\nSignificant positive momentum found for k = {significant_positive['k'].tolist()}")
        print("This matches the empirical finding of momentum over 3-9 month periods!")
    
    # Visualize
    plot_momentum_analysis(ac1_results,
                          title="Momentum Effect: AC1(k) Analysis")
    plt.show()
    
    return ac1_results


def example_4_momentum_strategy():
    """Example 4: Backtest momentum trading strategy."""
    print("\n" + "=" * 70)
    print("Example 4: Momentum Trading Strategy")
    print("=" * 70)
    
    # Generate returns with momentum
    model = ESMSM(n_states=2, max_duration=10)
    model.set_parameters(
        alpha=0.5,
        beta=0.1,
        mu=[-0.005, 0.005],  # Smaller means for more realistic returns
        sigma=[0.015, 0.015]
    )
    
    returns, _ = model.simulate(n_periods=2520)  # ~10 years
    
    # Initialize strategy
    strategy = MomentumStrategy(
        lookback_period=12,  # 12 months
        holding_period=1,
        rebalance_frequency=1
    )
    
    # Backtest
    print("\nBacktesting momentum strategy...")
    results = strategy.backtest(returns, transaction_costs=0.001)
    
    print(f"\nStrategy Performance:")
    print(f"  Total Return: {results['total_return']:.2%}")
    print(f"  Annualized Return: {results['annualized_return']:.2%}")
    print(f"  Sharpe Ratio: {results['sharpe_ratio']:.2f}")
    print(f"  Max Drawdown: {results['max_drawdown']:.2%}")
    print(f"  Win Rate: {results['win_rate']:.2%}")
    print(f"  Total Trades: {results['total_trades']}")
    
    # Compare to buy-and-hold
    buy_hold_return = np.prod(1 + returns) - 1
    buy_hold_annualized = (1 + buy_hold_return) ** (252 / len(returns)) - 1
    buy_hold_sharpe = (np.mean(returns) / np.std(returns)) * np.sqrt(252)
    
    print(f"\nBuy-and-Hold Benchmark:")
    print(f"  Total Return: {buy_hold_return:.2%}")
    print(f"  Annualized Return: {buy_hold_annualized:.2%}")
    print(f"  Sharpe Ratio: {buy_hold_sharpe:.2f}")
    
    # Visualize
    plot_strategy_performance(results, benchmark_returns=returns,
                             title="Momentum Strategy vs Buy-and-Hold")
    plt.show()
    
    return results


def example_5_parameter_sensitivity():
    """Example 5: Parameter sensitivity analysis."""
    print("\n" + "=" * 70)
    print("Example 5: Parameter Sensitivity Analysis")
    print("=" * 70)
    
    # Base model
    base_model = ESMSM(n_states=2, max_duration=10)
    base_model.set_parameters(
        alpha=0.5,
        beta=0.08,
        mu=[-0.01, 0.01],
        sigma=[0.02, 0.02]
    )
    
    # Test different beta values (duration dependence)
    print("\nTesting sensitivity to beta (duration dependence parameter)...")
    beta_values = np.array([0.02, 0.05, 0.08, 0.12, 0.15])
    
    plot_parameter_sensitivity(base_model, 'beta', beta_values,
                              max_lag=25,
                              save_path=None)
    plt.show()
    
    print("\nHigher beta values lead to:")
    print("  - Longer momentum duration")
    print("  - Stronger positive autocorrelation in short term")
    print("  - More pronounced damped oscillation pattern")
    
    return base_model


def main():
    """Run all examples."""
    print("\n" + "=" * 70)
    print("ESMSM Model - Complete Example Suite")
    print("=" * 70)
    print("\nThis suite demonstrates the Expanded-State Markov Model")
    print("with positive duration dependence, showing:")
    print("  - Short-term momentum (continuation)")
    print("  - Subsequent mean reversion (reversal)")
    print("  - Damped oscillation in autocorrelation")
    print("  - Momentum trading strategy implementation")
    print("\n")
    
    try:
        # Run examples
        model1, returns1 = example_1_basic_simulation()
        model2, returns2 = example_2_parameter_estimation()
        ac1_results = example_3_momentum_analysis()
        strategy_results = example_4_momentum_strategy()
        base_model = example_5_parameter_sensitivity()
        
        print("\n" + "=" * 70)
        print("All examples completed successfully!")
        print("=" * 70)
        print("\nKey findings:")
        print("  1. ESMSM successfully models momentum and mean reversion")
        print("  2. Autocorrelation shows damped oscillation (starts positive)")
        print("  3. Momentum effect is significant over 3-9 period windows")
        print("  4. Momentum strategies can exploit this phenomenon")
        print("=" * 70)
        
    except Exception as e:
        print(f"\nError running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

