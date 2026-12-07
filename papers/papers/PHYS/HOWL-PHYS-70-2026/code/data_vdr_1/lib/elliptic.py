"""
Elliptic integrals K(k) and E(k) in VDR exact arithmetic.

Uses Q50 basis (2^50, ~15 digits) for speed.
K(k) via AGM: K = pi / (2 * AGM(1, k'))
E(k) via series.
All cached.
"""

from vdr import VDR
import vdr.basis

# Set basis to Q50 for speed — 15 digit precision, tiny denominators
vdr.basis.set_default(bits=50)

_k_cache = {}
_e_cache = {}


def _to_q50(v):
    """Project VDR to Q50 basis."""
    return vdr.basis.to_qbasis(v, bits=50)


def vdr_sqrt(x, iterations=4):
    """Newton sqrt in Q50."""
    x = _to_q50(x)
    if x.to_fraction() == 0:
        return VDR(0)
    if x.to_fraction() < 0:
        return None
    frac = x.to_fraction()
    n_int = int(frac.numerator * 10**12 // frac.denominator)
    isqrt = int(n_int ** 0.5)
    if isqrt == 0:
        isqrt = 1
    guess = _to_q50(VDR(isqrt, 10**6))
    half = VDR(1, 2)
    for _ in range(iterations):
        guess = _to_q50(half * (guess + x / guess))
    return guess


def _agm(a, b, iterations=4):
    """AGM in Q50. Fast."""
    half = VDR(1, 2)
    for _ in range(iterations):
        a_new = _to_q50(half * (a + b))
        ab = _to_q50(a * b)
        b_new = vdr_sqrt(ab, iterations=3)
        if b_new is None:
            return a_new
        a = a_new
        b = b_new
    return a


def elliptic_k_agm(k_squared, pi_vdr, iterations=4):
    """K(k) via AGM in Q50. Cached."""
    frac = k_squared.to_fraction()
    cache_key = (frac.numerator, frac.denominator)
    if cache_key in _k_cache:
        return _k_cache[cache_key]

    k_squared = _to_q50(k_squared)
    one = _to_q50(VDR(1))
    kp_sq = _to_q50(one - k_squared)
    if kp_sq.to_fraction() < 0:
        return None, {"error": "k > 1"}
    kp = vdr_sqrt(kp_sq, iterations=3)
    if kp is None:
        return None, {"error": "k' sqrt failed"}

    agm_val = _agm(one, kp, iterations=iterations)
    pi_q = _to_q50(pi_vdr)
    result = _to_q50(pi_q / (_to_q50(VDR(2)) * agm_val))

    _k_cache[cache_key] = (result, {"error": None})
    return result, {"error": None}


def elliptic_e_series(k_squared, pi_vdr, terms=6):
    """E(k) via series in Q50. Cached."""
    frac = k_squared.to_fraction()
    cache_key = (frac.numerator, frac.denominator, terms)
    if cache_key in _e_cache:
        return _e_cache[cache_key]

    k_sq = _to_q50(k_squared)
    result = _to_q50(VDR(1))
    coeff = VDR(1)
    k2n = _to_q50(VDR(1))

    for n in range(1, terms + 1):
        k2n = _to_q50(k2n * k_sq)
        coeff = coeff * VDR(2 * n - 1) / VDR(2 * n)
        contrib = _to_q50(coeff * coeff * k2n / VDR(2 * n - 1))
        result = _to_q50(result - contrib)

    pi_q = _to_q50(pi_vdr)
    half = VDR(1, 2)
    out = _to_q50(result * pi_q * half)

    _e_cache[cache_key] = (out, {"error": None})
    return out, {"error": None}


def clear_caches():
    """Clear K and E caches."""
    _k_cache.clear()
    _e_cache.clear()
    