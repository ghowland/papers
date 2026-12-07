"""
PCTRM channel budget computations in VDR exact arithmetic.

All constants come from the experiment context (ctx dict).
Nothing is hard-coded here.
"""

from vdr import VDR


def per_electron_surplus(n_outer_int, ceiling_int, e_channel, r_budget):
    """
    Compute per-electron surplus from outer electron count.

    All parameters are VDR values from the input context.
    """
    n = VDR(n_outer_int)
    if n_outer_int == 0:
        return r_budget

    em = VDR(1)
    siblings = n - VDR(1)
    max_screen = VDR(ceiling_int - 1)
    if siblings.to_fraction() < max_screen.to_fraction():
        screen = siblings
    else:
        screen = max_screen
    boundary = VDR(1) / n
    higgs = VDR(1)
    total = em + screen + boundary + higgs
    cost = total * e_channel
    return r_budget - cost


def boundary_modulus(surplus_dopant, surplus_host):
    """
    k = surplus(dopant) / surplus(host)

    Returns dict with k, s_lower, s_upper, error.
    """
    s_host_frac = surplus_host.to_fraction()
    s_dop_frac = surplus_dopant.to_fraction()

    if s_host_frac <= 0:
        return {"k": None, "s_lower": surplus_dopant, "s_upper": surplus_host,
                "error": "host surplus non-positive"}
    if s_dop_frac <= 0:
        return {"k": None, "s_lower": surplus_dopant, "s_upper": surplus_host,
                "error": "dopant surplus non-positive (THERMAL)"}

    k = surplus_dopant / surplus_host
    return {"k": k, "s_lower": surplus_dopant, "s_upper": surplus_host,
            "error": None}


def activation_energy(k_modulus, host_bandgap_mev, host_outer_e, beta_sq):
    """
    E_a = E_gap * |1 - k| * beta^2 / N_host

    Returns VDR activation energy in meV, or None.
    """
    if k_modulus is None:
        return None

    k_frac = k_modulus.to_fraction()
    if k_frac > 1:
        mismatch = k_modulus - VDR(1)
    else:
        mismatch = VDR(1) - k_modulus

    n_host = VDR(host_outer_e)
    return host_bandgap_mev * mismatch * beta_sq / n_host


def activation_energy_thermal(host_gap, beta_sq):
    """
    For THERMAL dopants (surplus <= 0).
    E_a(THERMAL) = E_gap * beta^2 / 2
    """
    return host_gap * beta_sq / VDR(2)

