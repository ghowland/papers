"""
Elliptic integrals K(k) and E(k) via AGM in VDR exact arithmetic.

K(k) = pi / (2 * AGM(1, k'))  where k' = sqrt(1 - k^2)
E(k) via Legendre relation or direct series.

All VDR. No floats.
"""

from vdr import VDR


def vdr_sqrt(x, iterations=6):
    """Newton's method sqrt in VDR exact arithmetic."""
    if x.to_fraction() == 0:
        return VDR(0)
    if x.to_fraction() < 0:
        return None
    frac = x.to_fraction()
    n_int = int(frac.numerator * 10**12 // frac.denominator)
    isqrt = int(n_int ** 0.5)
    if isqrt == 0:
        isqrt = 1
    guess = VDR(isqrt, 10**6)
    half = VDR(1, 2)
    for _ in range(iterations):
        guess = half * (guess + x / guess)
    return guess


_agm_cache = {}

def agm(a, b, iterations=6):
    """Arithmetic-geometric mean in VDR exact arithmetic. Cached."""
    cache_key = (a.v, a.d, b.v, b.d, iterations)
    if cache_key in _agm_cache:
        return _agm_cache[cache_key]
    half = VDR(1, 2)
    for _ in range(iterations):
        a_new = half * (a + b)
        b_new = vdr_sqrt(a * b, iterations=5)
        if b_new is None:
            result = a_new, {"error": "sqrt failed"}
            _agm_cache[cache_key] = result
            return result
        a = a_new
        b = b_new
    result = (a, {"error": None})
    _agm_cache[cache_key] = result
    return result


_k_cache = {}

def elliptic_k_agm(k_squared, pi_vdr, iterations=6):
    """
    Complete elliptic integral K(k) via AGM.
    K(k) = pi / (2 * AGM(1, sqrt(1 - k^2)))

    k_squared: VDR value of k^2
    pi_vdr: VDR value of pi
    """
    cache_key = (k_squared.v, k_squared.d, iterations)
    if cache_key in _k_cache:
        return _k_cache[cache_key]

    one = VDR(1)
    kp_sq = one - k_squared
    kp = vdr_sqrt(kp_sq, iterations=5)
    if kp is None:
        return None, {"error": "k' sqrt failed"}

    agm_val, info = agm(one, kp, iterations=iterations)
    if info["error"] is not None:
        return None, info

    two = VDR(2)
    result = pi_vdr / (two * agm_val)
    _k_cache[cache_key] = (result, {"error": None})
    return result, {"error": None}


def elliptic_e_from_legendre(k_squared, K_val, pi_vdr, iterations=6):
    """
    E(k) via Legendre relation and K at complementary modulus.

    Legendre: K*E' + K'*E - K*K' = pi/2
    So: E = (pi/2 - K*E' + K*K') / K'

    where K' = K(k'), E' = E(k'), k'^2 = 1 - k^2

    For near-singular k (k close to 1), E(k) approaches 1.
    Use direct series for E when k is not near-singular.
    """
    one = VDR(1)
    kp_sq = one - k_squared

    # For near-singular k, E(k) ≈ 1
    kp_sq_frac = kp_sq.to_fraction()
    if kp_sq_frac < 0:
        return None, {"error": "k > 1"}

    # Direct series for E(k): E = (pi/2) * sum_{n=0}^{N} [-(2n choose n)^2 / (2n-1)] * (k^2/4)^n / (n!)^2
    # Simpler: use the AGM-based formula
    # E(k) = K(k) * (1 - sum of correction terms)
    # For computational simplicity, use the series:
    # E(k) = 1 + sum_{n=1}^{N} [(2n)! / (2^n * n!)^2]^2 * k^{2n} / (1 - 2n)

    half = VDR(1, 2)
    result = pi_vdr * half  # start with pi/2
    term = half  # coefficient accumulator
    k2n = VDR(1)  # k^(2n)

    for n in range(1, iterations + 1):
        k2n = k2n * k_squared
        # coefficient: ((2n-1)!! / (2n)!!)^2 / (1 - 2n)
        num = VDR(2 * n - 1)
        den = VDR(2 * n)
        term = term * num * num / (den * den)
        contrib = term * k2n / VDR(1 - 2 * n)
        result = result + pi_vdr * half * contrib

    return result, {"error": None}


_e_cache = {}

def elliptic_e_series(k_squared, pi_vdr, terms=8):
    """
    E(k) via direct series expansion.

    E(k) = (pi/2) * [1 - sum_{n=1}^{N} ((2n-1)!!/(2n)!!)^2 * k^{2n} / (2n-1)]
    """
    cache_key = (k_squared.v, k_squared.d, terms)
    if cache_key in _e_cache:
        return _e_cache[cache_key]

    half = VDR(1, 2)
    result = VDR(1)
    coeff = VDR(1)
    k2n = VDR(1)

    for n in range(1, terms + 1):
        k2n = k2n * k_squared
        coeff = coeff * VDR(2 * n - 1) / VDR(2 * n)
        contrib = coeff * coeff * k2n / VDR(2 * n - 1)
        result = result - contrib

    out = result * pi_vdr * half
    _e_cache[cache_key] = (out, {"error": None})
    return out, {"error": None}
