"""
Streamlit Web App for ESMSM Model

Interactive web application for the Expanded-State Markov Model.
"""

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from io import BytesIO

from esmsm_model import ESMSM
from momentum_strategy import MomentumStrategy, analyze_momentum_effect
from visualization import (plot_autocorrelation_function,
                          plot_simulated_returns,
                          plot_momentum_analysis,
                          plot_strategy_performance)

# Page configuration
st.set_page_config(
    page_title="ESMSM Model - Expanded-State Markov Model",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">📈 ESMSM Model Dashboard</h1>', unsafe_allow_html=True)
st.markdown("**Expanded-State Markov Model with Positive Duration Dependence**")
st.markdown("---")

# Sidebar
st.sidebar.title("⚙️ Model Configuration")

# Initialize session state
if 'model' not in st.session_state:
    st.session_state.model = None
if 'simulated_returns' not in st.session_state:
    st.session_state.simulated_returns = None
if 'simulated_states' not in st.session_state:
    st.session_state.simulated_states = None

# Main menu
menu = st.sidebar.selectbox(
    "Select Feature",
    ["🏠 Home", "🎲 Model Simulation", "📊 Autocorrelation Analysis", 
     "📈 Momentum Analysis", "💰 Trading Strategy", "🔧 Parameter Estimation"]
)

# Home page
if menu == "🏠 Home":
    st.header("Welcome to ESMSM Model Dashboard")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("""
        **Short-term Momentum**
        
        The model captures the tendency for returns to continue in the same direction over short periods (3-9 months).
        """)
    
    with col2:
        st.info("""
        **Mean Reversion**
        
        After the momentum period, the model captures subsequent reversal patterns.
        """)
    
    with col3:
        st.info("""
        **Damped Oscillation**
        
        The autocorrelation function exhibits a damped cosine wave pattern.
        """)
    
    st.markdown("### Key Features")
    st.markdown("""
    1. **Model Simulation**: Generate returns from the ESMSM model
    2. **Autocorrelation Analysis**: Visualize the damped oscillation pattern
    3. **Momentum Analysis**: Analyze AC1(k) for different period lengths
    4. **Trading Strategy**: Backtest momentum-based trading strategies
    5. **Parameter Estimation**: Estimate model parameters from your data
    """)
    
    st.markdown("### Quick Start")
    st.code("""
# Basic usage
from esmsm_model import ESMSM

model = ESMSM(n_states=2, max_duration=10)
model.set_parameters(
    alpha=0.5,
    beta=0.08,
    mu=[-0.01, 0.01],
    sigma=[0.02, 0.02]
)

returns, states = model.simulate(n_periods=1000)
    """, language="python")

# Model Simulation
elif menu == "🎲 Model Simulation":
    st.header("Model Simulation")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Model Parameters")
        n_states = st.slider("Number of States", 2, 5, 2)
        max_duration = st.slider("Max Duration", 5, 20, 10)
        alpha = st.slider("Alpha (Base Transition)", 0.1, 0.9, 0.5, 0.01)
        beta = st.slider("Beta (Duration Dependence)", 0.01, 0.3, 0.08, 0.01)
        
        st.subheader("State Parameters")
        mu1 = st.number_input("State 1 Mean (μ₁)", -0.05, 0.05, -0.01, 0.001)
        sigma1 = st.number_input("State 1 Volatility (σ₁)", 0.001, 0.1, 0.02, 0.001)
        
        if n_states >= 2:
            mu2 = st.number_input("State 2 Mean (μ₂)", -0.05, 0.05, 0.01, 0.001)
            sigma2 = st.number_input("State 2 Volatility (σ₂)", 0.001, 0.1, 0.02, 0.001)
            mu = [mu1, mu2]
            sigma = [sigma1, sigma2]
        else:
            mu = [mu1]
            sigma = [sigma1]
    
    with col2:
        st.subheader("Simulation Settings")
        n_periods = st.number_input("Number of Periods", 100, 10000, 1000, 100)
        seed = st.number_input("Random Seed (optional)", 0, 10000, None)
        
        if seed is not None:
            np.random.seed(int(seed))
        
        if st.button("🚀 Run Simulation", type="primary", use_container_width=True):
            with st.spinner("Simulating..."):
                model = ESMSM(n_states=n_states, max_duration=max_duration)
                model.set_parameters(alpha, beta, np.array(mu), np.array(sigma))
                
                returns, states = model.simulate(n_periods=n_periods)
                
                st.session_state.model = model
                st.session_state.simulated_returns = returns
                st.session_state.simulated_states = states
                
                st.success("✅ Simulation completed!")
    
    # Display results
    if st.session_state.simulated_returns is not None:
        returns = st.session_state.simulated_returns
        states = st.session_state.simulated_states
        
        st.markdown("---")
        st.subheader("Simulation Results")
        
        # Statistics
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric("Mean Return", f"{np.mean(returns):.4f}")
        with col2:
            st.metric("Std Dev", f"{np.std(returns):.4f}")
        with col3:
            st.metric("Total Return", f"{np.prod(1 + returns) - 1:.2%}")
        with col4:
            st.metric("Min Return", f"{np.min(returns):.4f}")
        with col5:
            st.metric("Max Return", f"{np.max(returns):.4f}")
        
        # Plot returns
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            y=returns,
            mode='lines',
            name='Returns',
            line=dict(color='blue', width=1)
        ))
        fig.update_layout(
            title="Simulated Returns",
            xaxis_title="Time",
            yaxis_title="Return",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Cumulative returns
        cumulative = np.cumprod(1 + returns)
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            y=cumulative,
            mode='lines',
            name='Cumulative Returns',
            line=dict(color='green', width=2)
        ))
        fig2.add_hline(y=1, line_dash="dash", line_color="gray")
        fig2.update_layout(
            title="Cumulative Returns",
            xaxis_title="Time",
            yaxis_title="Cumulative Return",
            height=400
        )
        st.plotly_chart(fig2, use_container_width=True)
        
        # Download data
        df = pd.DataFrame({
            'Period': range(len(returns)),
            'Return': returns,
            'Cumulative': cumulative,
            'State': states
        })
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download Simulation Data",
            data=csv,
            file_name="esmsm_simulation.csv",
            mime="text/csv"
        )

# Autocorrelation Analysis
elif menu == "📊 Autocorrelation Analysis":
    st.header("Autocorrelation Function Analysis")
    
    if st.session_state.model is None:
        st.warning("⚠️ Please run a simulation first in the 'Model Simulation' section.")
        
        # Allow manual parameter input
        st.subheader("Or Enter Parameters Manually")
        col1, col2 = st.columns(2)
        with col1:
            n_states = st.slider("Number of States", 2, 5, 2, key="acf_states")
            max_duration = st.slider("Max Duration", 5, 20, 10, key="acf_duration")
            alpha = st.slider("Alpha", 0.1, 0.9, 0.5, 0.01, key="acf_alpha")
            beta = st.slider("Beta", 0.01, 0.3, 0.08, 0.01, key="acf_beta")
        with col2:
            mu1 = st.number_input("State 1 Mean", -0.05, 0.05, -0.01, 0.001, key="acf_mu1")
            sigma1 = st.number_input("State 1 Volatility", 0.001, 0.1, 0.02, 0.001, key="acf_sigma1")
            mu2 = st.number_input("State 2 Mean", -0.05, 0.05, 0.01, 0.001, key="acf_mu2")
            sigma2 = st.number_input("State 2 Volatility", 0.001, 0.1, 0.02, 0.001, key="acf_sigma2")
        
        if st.button("Calculate ACF", type="primary"):
            model = ESMSM(n_states=n_states, max_duration=max_duration)
            model.set_parameters(alpha, beta, np.array([mu1, mu2]), np.array([sigma1, sigma2]))
            st.session_state.model = model
    else:
        model = st.session_state.model
    
    if st.session_state.model is not None:
        max_lag = st.slider("Maximum Lag", 10, 100, 30)
        
        if st.button("📊 Calculate Autocorrelation Function", type="primary"):
            with st.spinner("Calculating ACF..."):
                acf = model.autocorrelation_function(max_lag=max_lag)
                lags = np.arange(len(acf))
                
                # Plot with Plotly
                fig = go.Figure()
                
                # Positive region
                positive_mask = acf > 0
                if np.any(positive_mask):
                    fig.add_trace(go.Scatter(
                        x=lags[positive_mask],
                        y=acf[positive_mask],
                        mode='lines+markers',
                        name='Positive (Momentum)',
                        line=dict(color='green', width=2),
                        fill='tozeroy',
                        fillcolor='rgba(0,255,0,0.2)'
                    ))
                
                # Negative region
                negative_mask = acf <= 0
                if np.any(negative_mask):
                    fig.add_trace(go.Scatter(
                        x=lags[negative_mask],
                        y=acf[negative_mask],
                        mode='lines+markers',
                        name='Negative (Reversal)',
                        line=dict(color='red', width=2),
                        fill='tozeroy',
                        fillcolor='rgba(255,0,0,0.2)'
                    ))
                
                fig.add_hline(y=0, line_dash="dash", line_color="gray")
                fig.add_hline(y=0.05, line_dash="dot", line_color="gray", opacity=0.5)
                fig.add_hline(y=-0.05, line_dash="dot", line_color="gray", opacity=0.5)
                
                fig.update_layout(
                    title="Autocorrelation Function - Damped Oscillation",
                    xaxis_title="Lag",
                    yaxis_title="Autocorrelation",
                    height=500,
                    hovermode='x unified'
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Statistics
                st.subheader("ACF Statistics")
                col1, col2, col3, col4 = st.columns(4)
                
                first_positive = np.where(acf[1:] > 0)[0]
                momentum_duration = first_positive[-1] + 1 if len(first_positive) > 0 else 0
                
                with col1:
                    st.metric("Momentum Duration", f"~{momentum_duration} periods")
                with col2:
                    st.metric("Max Positive ACF", f"{np.max(acf):.4f}")
                with col3:
                    st.metric("Min Negative ACF", f"{np.min(acf):.4f}")
                with col4:
                    st.metric("First Zero Crossing", f"Lag {np.where(acf[1:] < 0)[0][0] + 1 if np.any(acf[1:] < 0) else 'N/A'}")
                
                # AC1(k) for different k
                st.subheader("AC1(k) for k-Period Returns")
                k_values = st.multiselect(
                    "Select k values",
                    [3, 6, 9, 12, 18, 24],
                    default=[3, 6, 9, 12]
                )
                
                if k_values:
                    ac1_values = [model.ac1_k_period(k) for k in k_values]
                    df_ac1 = pd.DataFrame({
                        'k': k_values,
                        'AC1(k)': ac1_values
                    })
                    
                    fig_ac1 = go.Figure()
                    colors = ['green' if v > 0 else 'red' for v in ac1_values]
                    fig_ac1.add_trace(go.Bar(
                        x=df_ac1['k'],
                        y=df_ac1['AC1(k)'],
                        marker_color=colors,
                        text=[f"{v:.4f}" for v in ac1_values],
                        textposition='outside'
                    ))
                    fig_ac1.add_hline(y=0, line_dash="dash", line_color="gray")
                    fig_ac1.update_layout(
                        title="AC1(k) - First-Order Autocorrelation of k-Period Returns",
                        xaxis_title="k (Period Length)",
                        yaxis_title="AC1(k)",
                        height=400
                    )
                    st.plotly_chart(fig_ac1, use_container_width=True)
                    st.dataframe(df_ac1, use_container_width=True)

# Momentum Analysis
elif menu == "📈 Momentum Analysis":
    st.header("Momentum Effect Analysis")
    
    if st.session_state.simulated_returns is None:
        st.warning("⚠️ Please run a simulation first, or upload your own data.")
        
        # File upload
        uploaded_file = st.file_uploader("Upload CSV file with returns", type=['csv'])
        if uploaded_file is not None:
            df = pd.read_csv(uploaded_file)
            st.write("Preview:", df.head())
            
            return_col = st.selectbox("Select returns column", df.columns)
            if st.button("Analyze Momentum"):
                returns = df[return_col].values
                st.session_state.simulated_returns = returns
    else:
        returns = st.session_state.simulated_returns
    
    if st.session_state.simulated_returns is not None:
        returns = st.session_state.simulated_returns
        max_k = st.slider("Maximum k", 1, 24, 12)
        
        if st.button("🔍 Analyze Momentum Effect", type="primary"):
            with st.spinner("Analyzing momentum..."):
                results_df = analyze_momentum_effect(returns, max_k=max_k)
                
                # Plot
                fig = go.Figure()
                
                significant_positive = (results_df['significant']) & (results_df['AC1(k)'] > 0)
                significant_negative = (results_df['significant']) & (results_df['AC1(k)'] < 0)
                not_significant = ~results_df['significant']
                
                if np.any(significant_positive):
                    fig.add_trace(go.Bar(
                        x=results_df[significant_positive]['k'],
                        y=results_df[significant_positive]['AC1(k)'],
                        name='Significant Positive (Momentum)',
                        marker_color='green'
                    ))
                
                if np.any(significant_negative):
                    fig.add_trace(go.Bar(
                        x=results_df[significant_negative]['k'],
                        y=results_df[significant_negative]['AC1(k)'],
                        name='Significant Negative (Reversal)',
                        marker_color='red'
                    ))
                
                if np.any(not_significant):
                    fig.add_trace(go.Bar(
                        x=results_df[not_significant]['k'],
                        y=results_df[not_significant]['AC1(k)'],
                        name='Not Significant',
                        marker_color='gray'
                    ))
                
                fig.add_hline(y=0, line_dash="dash", line_color="black")
                fig.add_hline(y=0.05, line_dash="dot", line_color="gray", opacity=0.5)
                fig.add_hline(y=-0.05, line_dash="dot", line_color="gray", opacity=0.5)
                
                fig.update_layout(
                    title="Momentum Effect Analysis: AC1(k) for Different k",
                    xaxis_title="k (Period Length)",
                    yaxis_title="AC1(k)",
                    height=500,
                    barmode='group'
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Summary
                st.subheader("Summary")
                sig_positive = np.sum(significant_positive)
                sig_negative = np.sum(significant_negative)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Significant Positive (Momentum)", sig_positive)
                    if sig_positive > 0:
                        momentum_periods = results_df[significant_positive]['k'].tolist()
                        st.write(f"Periods: {momentum_periods}")
                with col2:
                    st.metric("Significant Negative (Reversal)", sig_negative)
                
                # Results table
                st.subheader("Detailed Results")
                st.dataframe(results_df, use_container_width=True)

# Trading Strategy
elif menu == "💰 Trading Strategy":
    st.header("Momentum Trading Strategy Backtest")
    
    if st.session_state.simulated_returns is None:
        st.warning("⚠️ Please run a simulation first, or upload your own data.")
        
        uploaded_file = st.file_uploader("Upload CSV file with returns", type=['csv'], key="strategy_upload")
        if uploaded_file is not None:
            df = pd.read_csv(uploaded_file)
            return_col = st.selectbox("Select returns column", df.columns, key="strategy_col")
            if st.button("Load Data"):
                returns = df[return_col].values
                st.session_state.simulated_returns = returns
    else:
        returns = st.session_state.simulated_returns
    
    if st.session_state.simulated_returns is not None:
        returns = st.session_state.simulated_returns
        
        st.subheader("Strategy Parameters")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            lookback = st.slider("Lookback Period", 1, 24, 12)
        with col2:
            holding = st.slider("Holding Period", 1, 12, 1)
        with col3:
            rebalance = st.slider("Rebalance Frequency", 1, 12, 1)
        
        transaction_costs = st.slider("Transaction Costs", 0.0, 0.01, 0.001, 0.0001)
        
        if st.button("🚀 Run Backtest", type="primary", use_container_width=True):
            with st.spinner("Running backtest..."):
                strategy = MomentumStrategy(
                    lookback_period=lookback,
                    holding_period=holding,
                    rebalance_frequency=rebalance
                )
                
                results = strategy.backtest(returns, transaction_costs=transaction_costs)
                
                # Performance metrics
                st.subheader("Performance Metrics")
                col1, col2, col3, col4, col5 = st.columns(5)
                
                with col1:
                    st.metric("Total Return", f"{results['total_return']:.2%}")
                with col2:
                    st.metric("Annualized Return", f"{results['annualized_return']:.2%}")
                with col3:
                    st.metric("Sharpe Ratio", f"{results['sharpe_ratio']:.2f}")
                with col4:
                    st.metric("Max Drawdown", f"{results['max_drawdown']:.2%}")
                with col5:
                    st.metric("Win Rate", f"{results['win_rate']:.2%}")
                
                # Compare to buy-and-hold
                buy_hold_return = np.prod(1 + returns) - 1
                buy_hold_annualized = (1 + buy_hold_return) ** (252 / len(returns)) - 1
                buy_hold_sharpe = (np.mean(returns) / np.std(returns)) * np.sqrt(252) if np.std(returns) > 0 else 0
                
                st.subheader("Strategy vs Buy-and-Hold")
                comparison_df = pd.DataFrame({
                    'Metric': ['Total Return', 'Annualized Return', 'Sharpe Ratio'],
                    'Strategy': [
                        f"{results['total_return']:.2%}",
                        f"{results['annualized_return']:.2%}",
                        f"{results['sharpe_ratio']:.2f}"
                    ],
                    'Buy-and-Hold': [
                        f"{buy_hold_return:.2%}",
                        f"{buy_hold_annualized:.2%}",
                        f"{buy_hold_sharpe:.2f}"
                    ]
                })
                st.dataframe(comparison_df, use_container_width=True)
                
                # Plot cumulative returns
                fig = go.Figure()
                strategy_cumulative = results['cumulative_returns']
                buy_hold_cumulative = np.cumprod(1 + returns)
                
                fig.add_trace(go.Scatter(
                    y=strategy_cumulative,
                    mode='lines',
                    name='Strategy',
                    line=dict(color='blue', width=2)
                ))
                fig.add_trace(go.Scatter(
                    y=buy_hold_cumulative,
                    mode='lines',
                    name='Buy-and-Hold',
                    line=dict(color='orange', width=2, dash='dash')
                ))
                fig.add_hline(y=1, line_dash="dot", line_color="gray")
                fig.update_layout(
                    title="Strategy Performance vs Buy-and-Hold",
                    xaxis_title="Time",
                    yaxis_title="Cumulative Returns",
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Drawdown
                running_max = np.maximum.accumulate(strategy_cumulative)
                drawdown = (strategy_cumulative - running_max) / running_max
                
                fig2 = go.Figure()
                fig2.add_trace(go.Scatter(
                    y=drawdown,
                    mode='lines',
                    fill='tozeroy',
                    name='Drawdown',
                    line=dict(color='red', width=1)
                ))
                fig2.update_layout(
                    title="Drawdown",
                    xaxis_title="Time",
                    yaxis_title="Drawdown",
                    height=300
                )
                st.plotly_chart(fig2, use_container_width=True)

# Parameter Estimation
elif menu == "🔧 Parameter Estimation":
    st.header("Parameter Estimation from Data")
    
    st.info("Upload your historical returns data to estimate ESMSM model parameters.")
    
    uploaded_file = st.file_uploader("Upload CSV file with returns", type=['csv'], key="estimation_upload")
    
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        st.write("Data Preview:", df.head())
        
        return_col = st.selectbox("Select returns column", df.columns, key="estimation_col")
        n_states = st.slider("Number of States", 2, 5, 2, key="est_n_states")
        max_duration = st.slider("Max Duration", 5, 20, 10, key="est_max_duration")
        
        if st.button("🔍 Estimate Parameters", type="primary", use_container_width=True):
            with st.spinner("Estimating parameters..."):
                returns = df[return_col].values
                
                model = ESMSM(n_states=n_states, max_duration=max_duration)
                params = model.estimate_parameters(returns, method='moments')
                
                st.session_state.model = model
                
                st.success("✅ Parameter estimation completed!")
                
                st.subheader("Estimated Parameters")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Alpha (Base Transition)", f"{params['alpha']:.4f}")
                    st.metric("Beta (Duration Dependence)", f"{params['beta']:.4f}")
                    st.metric("Momentum Duration", f"{params['momentum_duration']} periods")
                
                with col2:
                    st.write("**State Means (μ):**")
                    for i, mu in enumerate(params['mu']):
                        st.write(f"  State {i+1}: {mu:.4f}")
                    
                    st.write("**State Volatilities (σ):**")
                    for i, sigma in enumerate(params['sigma']):
                        st.write(f"  State {i+1}: {sigma:.4f}")
                
                # Display parameters as code
                st.subheader("Python Code")
                st.code(f"""
model = ESMSM(n_states={n_states}, max_duration={max_duration})
model.set_parameters(
    alpha={params['alpha']:.4f},
    beta={params['beta']:.4f},
    mu={params['mu'].tolist()},
    sigma={params['sigma'].tolist()}
)
                """, language="python")
                
                # Test the estimated model
                if st.button("🧪 Test Estimated Model"):
                    test_returns, test_states = model.simulate(n_periods=1000)
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Test Mean", f"{np.mean(test_returns):.4f}")
                    with col2:
                        st.metric("Test Std", f"{np.std(test_returns):.4f}")
                    with col3:
                        st.metric("Original Mean", f"{np.mean(returns):.4f}")

# Footer
st.markdown("---")
st.markdown("**ESMSM Model** - Expanded-State Markov Model with Positive Duration Dependence")
st.markdown("Built with Streamlit | [Documentation](https://github.com)")

