"""
Expanded-State Markov Model (ESMSM) with Positive Duration Dependence

This model incorporates positive duration dependence to capture both:
- Short-term momentum (tendency to continue in the same direction)
- Subsequent mean reversion (reversal after momentum period)

The autocorrelation function exhibits damped oscillation, starting positive
and periodically changing sign.
"""

import numpy as np
from scipy import linalg
from scipy.optimize import minimize
from typing import Tuple, Optional, Dict
import warnings


class ESMSM:
    """
    Expanded-State Markov Model with positive duration dependence.
    
    The model extends a standard Markov chain by incorporating duration states,
    allowing for momentum effects that decay over time.
    """
    
    def __init__(self, n_states: int = 2, max_duration: int = 10):
        """
        Initialize the ESMSM model.
        
        Parameters:
        -----------
        n_states : int
            Number of underlying states (typically 2: up/down)
        max_duration : int
            Maximum duration to track in the expanded state space
        """
        self.n_states = n_states
        self.max_duration = max_duration
        self.expanded_n_states = n_states * max_duration
        
        # Transition matrix (expanded state space)
        self.P = None
        
        # State means and volatilities
        self.mu = np.zeros(n_states)
        self.sigma = np.ones(n_states)
        
        # Duration dependence parameters
        self.alpha = 0.5  # Base transition probability
        self.beta = 0.1   # Duration dependence strength
        
        # Stationary distribution
        self.pi = None
        
    def _build_transition_matrix(self) -> np.ndarray:
        """
        Build the expanded-state transition matrix with duration dependence.
        
        The matrix structure:
        - States are organized as (state, duration) pairs
        - Higher duration increases probability of staying in same state (momentum)
        - After max_duration, transitions become more likely (mean reversion)
        """
        P = np.zeros((self.expanded_n_states, self.expanded_n_states))
        
        for i in range(self.n_states):
            for d in range(self.max_duration):
                current_idx = i * self.max_duration + d
                
                # Calculate duration-dependent transition probabilities
                # Momentum: higher duration -> higher probability of continuing
                if d < self.max_duration - 1:
                    # Continue in same state with increased duration
                    continue_prob = self.alpha + self.beta * (d + 1)
                    continue_prob = min(continue_prob, 0.95)  # Cap at 0.95
                    P[current_idx, i * self.max_duration + d + 1] = continue_prob
                    
                    # Switch to other state(s) with decreased probability
                    switch_prob = (1 - continue_prob) / (self.n_states - 1)
                    for j in range(self.n_states):
                        if j != i:
                            P[current_idx, j * self.max_duration + 0] = switch_prob
                else:
                    # At max duration, force transition (mean reversion)
                    switch_prob = 1.0 / self.n_states
                    for j in range(self.n_states):
                        P[current_idx, j * self.max_duration + 0] = switch_prob
        
        return P
    
    def set_parameters(self, alpha: float, beta: float, 
                      mu: Optional[np.ndarray] = None,
                      sigma: Optional[np.ndarray] = None):
        """
        Set model parameters.
        
        Parameters:
        -----------
        alpha : float
            Base transition probability (0 < alpha < 1)
        beta : float
            Duration dependence strength (typically small, e.g., 0.05-0.2)
        mu : array-like, optional
            Mean returns for each state
        sigma : array-like, optional
            Volatility for each state
        """
        self.alpha = alpha
        self.beta = beta
        
        if mu is not None:
            self.mu = np.array(mu)
        if sigma is not None:
            self.sigma = np.array(sigma)
        
        # Rebuild transition matrix with new parameters
        self.P = self._build_transition_matrix()
        
        # Calculate stationary distribution
        self._compute_stationary_distribution()
    
    def _compute_stationary_distribution(self):
        """Compute the stationary distribution of the expanded-state chain."""
        if self.P is None:
            self.P = self._build_transition_matrix()
        
        # Find left eigenvector corresponding to eigenvalue 1
        eigenvals, eigenvecs = linalg.eig(self.P.T)
        idx = np.argmax(np.real(eigenvals))
        pi = np.real(eigenvecs[:, idx])
        pi = pi / pi.sum()  # Normalize
        self.pi = pi
    
    def simulate(self, n_periods: int, initial_state: Optional[int] = None) -> Tuple[np.ndarray, np.ndarray]:
        """
        Simulate returns from the ESMSM model.
        
        Parameters:
        -----------
        n_periods : int
            Number of periods to simulate
        initial_state : int, optional
            Initial expanded state index
            
        Returns:
        --------
        returns : np.ndarray
            Simulated returns
        states : np.ndarray
            Simulated expanded states
        """
        if self.P is None:
            self.P = self._build_transition_matrix()
            self._compute_stationary_distribution()
        
        # Initialize state
        if initial_state is None:
            initial_state = np.random.choice(self.expanded_n_states, p=self.pi)
        
        states = np.zeros(n_periods, dtype=int)
        returns = np.zeros(n_periods)
        
        current_state = initial_state
        
        for t in range(n_periods):
            states[t] = current_state
            
            # Determine underlying state and generate return
            underlying_state = current_state // self.max_duration
            returns[t] = np.random.normal(
                self.mu[underlying_state],
                self.sigma[underlying_state]
            )
            
            # Transition to next state
            current_state = np.random.choice(
                self.expanded_n_states,
                p=self.P[current_state, :]
            )
        
        return returns, states
    
    def autocorrelation_function(self, max_lag: int = 50) -> np.ndarray:
        """
        Calculate the theoretical autocorrelation function.
        
        The autocorrelation exhibits damped oscillation:
        - Starts positive (momentum)
        - Periodically changes sign (mean reversion)
        - Decays over time
        
        Parameters:
        -----------
        max_lag : int
            Maximum lag to calculate
            
        Returns:
        --------
        acf : np.ndarray
            Autocorrelation function values
        """
        if self.P is None:
            self.P = self._build_transition_matrix()
            self._compute_stationary_distribution()
        
        # Calculate state-dependent means
        state_means = np.zeros(self.expanded_n_states)
        for i in range(self.n_states):
            for d in range(self.max_duration):
                idx = i * self.max_duration + d
                state_means[idx] = self.mu[i]
        
        # Calculate unconditional mean
        unconditional_mean = np.dot(self.pi, state_means)
        
        # Calculate variance
        state_vars = np.zeros(self.expanded_n_states)
        for i in range(self.n_states):
            for d in range(self.max_duration):
                idx = i * self.max_duration + d
                state_vars[idx] = self.sigma[i]**2 + self.mu[i]**2
        
        unconditional_var = np.dot(self.pi, state_vars) - unconditional_mean**2
        
        # Calculate autocovariance function
        acf = np.zeros(max_lag + 1)
        acf[0] = 1.0  # Autocorrelation at lag 0 is 1
        
        # Compute P^n for each lag
        P_power = np.eye(self.expanded_n_states)
        
        for lag in range(1, max_lag + 1):
            P_power = P_power @ self.P
            
            # Calculate autocovariance
            autocov = 0.0
            for i in range(self.expanded_n_states):
                for j in range(self.expanded_n_states):
                    autocov += (self.pi[i] * 
                               (state_means[i] - unconditional_mean) *
                               P_power[i, j] *
                               (state_means[j] - unconditional_mean))
            
            acf[lag] = autocov / unconditional_var if unconditional_var > 0 else 0.0
        
        return acf
    
    def estimate_parameters(self, returns: np.ndarray, 
                           method: str = 'moments') -> Dict:
        """
        Estimate model parameters from observed returns.
        
        Parameters:
        -----------
        returns : np.ndarray
            Observed return series
        method : str
            Estimation method ('moments' or 'mle')
            
        Returns:
        --------
        params : dict
            Estimated parameters
        """
        if method == 'moments':
            return self._estimate_moments(returns)
        elif method == 'mle':
            return self._estimate_mle(returns)
        else:
            raise ValueError(f"Unknown method: {method}")
    
    def _estimate_moments(self, returns: np.ndarray) -> Dict:
        """
        Estimate parameters using method of moments.
        
        Focuses on matching autocorrelation structure.
        """
        # Calculate empirical autocorrelations
        n = len(returns)
        mean_return = np.mean(returns)
        centered_returns = returns - mean_return
        
        max_lag = min(20, n // 4)
        empirical_acf = np.zeros(max_lag + 1)
        
        for lag in range(max_lag + 1):
            if lag == 0:
                empirical_acf[lag] = 1.0
            else:
                numerator = np.sum(centered_returns[:-lag] * centered_returns[lag:])
                denominator = np.sum(centered_returns**2)
                empirical_acf[lag] = numerator / denominator if denominator > 0 else 0.0
        
        # Find first significant positive autocorrelation
        # This indicates momentum duration
        momentum_duration = 1
        for lag in range(1, min(10, max_lag)):
            if empirical_acf[lag] > 0.05:  # Threshold for significance
                momentum_duration = lag
            else:
                break
        
        # Estimate parameters to match momentum duration
        # Higher beta -> longer momentum
        estimated_beta = 0.05 + 0.02 * momentum_duration
        estimated_alpha = 0.5
        
        # Estimate state means and volatilities
        # Simple approach: split returns into positive/negative
        positive_returns = returns[returns > 0]
        negative_returns = returns[returns < 0]
        
        mu_est = np.array([
            np.mean(negative_returns) if len(negative_returns) > 0 else -0.01,
            np.mean(positive_returns) if len(positive_returns) > 0 else 0.01
        ])
        
        sigma_est = np.array([
            np.std(negative_returns) if len(negative_returns) > 0 else np.std(returns),
            np.std(positive_returns) if len(positive_returns) > 0 else np.std(returns)
        ])
        
        # Set parameters
        self.set_parameters(estimated_alpha, estimated_beta, mu_est, sigma_est)
        
        return {
            'alpha': estimated_alpha,
            'beta': estimated_beta,
            'mu': mu_est,
            'sigma': sigma_est,
            'momentum_duration': momentum_duration
        }
    
    def _estimate_mle(self, returns: np.ndarray) -> Dict:
        """
        Estimate parameters using maximum likelihood (simplified version).
        """
        # For full MLE, would need to use forward-backward algorithm
        # Here we use a simplified approach
        warnings.warn("MLE estimation is simplified. Using moments method instead.")
        return self._estimate_moments(returns)
    
    def ac1_k_period(self, k: int) -> float:
        """
        Calculate first-order autocorrelation of k-period returns.
        
        This is the key statistic mentioned in the literature for measuring
        momentum effects.
        
        Parameters:
        -----------
        k : int
            Period length (e.g., 3, 6, 9 months)
            
        Returns:
        --------
        ac1 : float
            First-order autocorrelation of k-period returns
        """
        acf = self.autocorrelation_function(max_lag=k+1)
        return acf[k] if k < len(acf) else 0.0

