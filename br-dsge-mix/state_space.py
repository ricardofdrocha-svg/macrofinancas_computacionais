"""Linear state-space simulation: s[t] = T @ s[t-1] + R @ eps[t].

Observations: y[t] = Z @ s[t]. All computations use float64.
States and shocks are one-dimensional vectors; trajectories are time-major.
This module accepts solved matrices; it does not estimate or solve a DSGE.
"""
import operator
import numpy as np


def _array(value, name, ndim):
    """Convert a real numeric input and validate its rank and finiteness."""
    if np.iscomplexobj(value):
        raise ValueError(f"{name} must be real")
    a = np.asarray(value, dtype=np.float64)
    if a.ndim != ndim or not np.all(np.isfinite(a)):
        raise ValueError(f"{name} must be a finite {ndim}-dimensional array")
    return a


def _matrices(T, R):
    T, R = _array(T, 'T', 2), _array(R, 'R', 2)
    n = T.shape[0]
    if n == 0 or T.shape != (n, n) or R.shape[0] != n or R.shape[1] == 0:
        raise ValueError('Expected T (n,n) and R (n,m), with n,m > 0')
    return T, R


def _observation_matrix(Z, n):
    Z = _array(Z, 'Z', 2)
    if Z.shape[1] != n or Z.shape[0] == 0:
        raise ValueError('Expected Z (p,n), with p > 0')
    return Z


def _vector(value, name, length):
    a = _array(value, name, 1)
    if a.shape != (length,):
        raise ValueError(f'{name} must have shape ({length},)')
    return a


def transition(T, R, s_previous, epsilon):
    """Return the next state (n,) given T (n,n), R (n,m), state and shock."""
    T, R = _matrices(T, R)
    s_previous = _vector(s_previous, 's_previous', T.shape[0])
    epsilon = _vector(epsilon, 'epsilon', R.shape[1])
    with np.errstate(over='raise', invalid='raise'):
        return T @ s_previous + R @ epsilon


def observation(Z, s_current):
    """Return observables (p,) from Z (p,n) and the current state (n,)."""
    s_current = _array(s_current, 's_current', 1)
    Z = _observation_matrix(Z, s_current.size)
    with np.errstate(over='raise', invalid='raise'):
        return Z @ s_current


def simulate(T, R, Z, s0, shocks):
    """Return (states, observations), shapes (h,n) and (h,p).

    shocks has shape (h,m); row 0 is the first future period.
    The initial state s0 is excluded from the returned trajectories.
    An empty horizon is supported with correctly shaped empty outputs.
    """
    T, R = _matrices(T, R)
    n, m = R.shape
    Z = _observation_matrix(Z, n)
    s_current = _vector(s0, 's0', n)
    shocks = _array(shocks, 'shocks', 2)
    if shocks.shape[1] != m:
        raise ValueError(f'shocks must have {m} columns')
    h = shocks.shape[0]
    states = np.empty((h, n), dtype=np.float64)
    observations = np.empty((h, Z.shape[0]), dtype=np.float64)
    # Validate once, outside the loop, to avoid repeated overhead.
    with np.errstate(over='raise', invalid='raise'):
        for t, epsilon in enumerate(shocks):
            s_current = T @ s_current + R @ epsilon
            states[t] = s_current
            observations[t] = Z @ s_current
    return states, observations


def impulse_response(T, R, Z, shock_index, horizon=20, shock_size=1.0):
    """Return state and observable IRFs for one structural shock.

    shock_index is zero-based; row 0 is the impact period. The initial
    state is zero and subsequent shocks are zero. A unit shock represents
    one standard deviation only if structural shocks are standardized.
    """
    T, R = _matrices(T, R)
    if isinstance(horizon, (bool, np.bool_)) or isinstance(shock_index, (bool, np.bool_)):
        raise TypeError('horizon and shock_index must be integers')
    horizon, shock_index = operator.index(horizon), operator.index(shock_index)
    if horizon <= 0:
        raise ValueError('horizon must be positive')
    if not 0 <= shock_index < R.shape[1]:
        raise ValueError('shock_index out of range')
    size = _array(shock_size, 'shock_size', 0).item()
    s0 = np.zeros(T.shape[0], dtype=np.float64)
    shocks = np.zeros((horizon, R.shape[1]), dtype=np.float64)
    shocks[0, shock_index] = size
    return simulate(T, R, Z, s0, shocks)
