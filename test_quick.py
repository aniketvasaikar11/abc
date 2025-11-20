"""
Quick test script to verify ESMSM implementation works correctly.
"""

import numpy as np
from esmsm_model import ESMSM
from momentum_strategy import MomentumStrategy, analyze_momentum_effect

def test_basic_functionality():
    """Test basic model functionality."""
    print("Testing ESMSM basic functionality...")
    
    # Create model
    model = ESMSM(n_states=2, max_duration=10)
    model.set_parameters(
        alpha=0.5,
        beta=0.08,
        mu=[-0.01, 0.01],
        sigma=[0.02, 0.02]
    )
    
    # Simulate
    returns, states = model.simulate(n_periods=100)
    assert len(returns) == 100, "Simulation length mismatch"
    assert len(states) == 100, "State length mismatch"
    
    # Calculate ACF
    acf = model.autocorrelation_function(max_lag=10)
    assert len(acf) == 11, "ACF length mismatch"
    assert abs(acf[0] - 1.0) < 1e-6, "ACF at lag 0 should be 1.0"
    
    # Check momentum (first few lags should be positive)
    print(f"  First lag ACF: {acf[1]:.4f}")
    print(f"  Second lag ACF: {acf[2]:.4f}")
    
    print("✓ Basic functionality test passed!")
    return True

def test_momentum_strategy():
    """Test momentum strategy."""
    print("\nTesting momentum strategy...")
    
    # Generate returns
    model = ESMSM(n_states=2, max_duration=10)
    model.set_parameters(alpha=0.5, beta=0.1, mu=[-0.01, 0.01], sigma=[0.02, 0.02])
    returns, _ = model.simulate(n_periods=500)
    
    # Test strategy
    strategy = MomentumStrategy(lookback_period=12)
    results = strategy.backtest(returns)
    
    assert 'total_return' in results, "Missing total_return in results"
    assert 'sharpe_ratio' in results, "Missing sharpe_ratio in results"
    assert len(results['strategy_returns']) == len(returns), "Returns length mismatch"
    
    print(f"  Strategy return: {results['total_return']:.2%}")
    print(f"  Sharpe ratio: {results['sharpe_ratio']:.2f}")
    
    print("✓ Momentum strategy test passed!")
    return True

def test_momentum_analysis():
    """Test momentum analysis."""
    print("\nTesting momentum analysis...")
    
    # Generate returns
    model = ESMSM(n_states=2, max_duration=10)
    model.set_parameters(alpha=0.5, beta=0.1, mu=[-0.01, 0.01], sigma=[0.02, 0.02])
    returns, _ = model.simulate(n_periods=1000)
    
    # Analyze
    results = analyze_momentum_effect(returns, max_k=12)
    
    assert len(results) > 0, "No results from momentum analysis"
    assert 'AC1(k)' in results.columns, "Missing AC1(k) column"
    
    # Check for positive momentum
    positive_ac1 = results[results['AC1(k)'] > 0]
    print(f"  Found {len(positive_ac1)} periods with positive AC1(k)")
    
    print("✓ Momentum analysis test passed!")
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("ESMSM Quick Test Suite")
    print("=" * 60)
    
    try:
        test_basic_functionality()
        test_momentum_strategy()
        test_momentum_analysis()
        
        print("\n" + "=" * 60)
        print("All tests passed! ✓")
        print("=" * 60)
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()

