"""
Zeta subtraction experiment: subtract integer×ζ from each Laporta integral,
compute residuals, compare to post-subtraction elliptic forms.

The integrals are signed: C81a is positive, C81b and C81c are negative, etc.
The magnitude values from pool are unsigned. Signs are applied here.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.elliptic import elliptic_k_agm, elliptic_e_series
from lib.report import fmt


# Signs of the Laporta integrals
SIGNS = {
    "c81a": 1, "c81b": -1, "c81c": -1,
    "c83a": 1, "c83b": -1, "c83c": -1,
}

# Post-subtraction form names
FORM_NAMES = {
    "c81a": "K*pi", "c81b": "K^3", "c81c": "K",
    "c83a": "K^2/pi", "c83b": "E*pi", "c83c": "K^3",
}

# Which topology each integral belongs to (for modulus selection)
TOPOLOGY = {
    "c81a": "81", "c81b": "81", "c81c": "81",
    "c83a": "83", "c83b": "83", "c83c": "83",
}


class ZetaSubtractionExperiment(Experiment):

    def run(self, ctx):
        pi = ctx["pi_num"]
        z3 = ctx["zeta3"]
        z5 = ctx["zeta5"]
        zetas = {3: z3, 5: z5}

        k81 = ctx["k81_extracted"]
        k83 = ctx["k83_extracted"]
        moduli = {"81": k81, "83": k83}

        # Compute K and E at both moduli
        K_vals = {}
        E_vals = {}
        for label, k_val in moduli.items():
            k_sq = k_val * k_val
            K_v, _ = elliptic_k_agm(k_sq, pi, iterations=15)
            E_v, _ = elliptic_e_series(k_sq, pi, terms=20)
            K_vals[label] = K_v
            E_vals[label] = E_v

        results = {}
        integrals = ["c81a", "c81b", "c81c", "c83a", "c83b", "c83c"]

        for integral in integrals:
            mag = ctx[f"laporta_{integral}_magnitude"]
            sign = SIGNS[integral]
            signed_val = mag * VDR(sign)

            # ζ subtraction parameters
            zeta_int_vdr = ctx[f"sub_{integral}_zeta_int"]
            zeta_type_vdr = ctx[f"sub_{integral}_zeta_type"]
            zeta_int = int(zeta_int_vdr.to_fraction())
            zeta_type = int(zeta_type_vdr.to_fraction())
            zeta_val = zetas[zeta_type]

            # Subtract: residual = C_i - n×ζ(s)
            # Note: the subtraction sign convention from the papers is
            # C81a + 2ζ(3) means residual = C81a + 2×ζ(3), i.e. we ADD
            # So: residual = signed_val + zeta_int × zeta_val
            # But the data has sub_c81a_zeta_int = 2 meaning +2ζ(3)
            # and sub_c81b_zeta_int = -5 meaning -5ζ(5), i.e. residual = C81b - 5ζ(5)
            # Actually from the papers: "C81a + 2ζ(3)" and "C81b − 5ζ(5)"
            # The sign convention: the integer IS the coefficient to add
            # So residual = signed_val + zeta_int × ζ
            # But C81b is negative (−8.748), and sub_c81b_zeta_int = −5
            # C81b − 5ζ(5) = −8.748 − 5×1.037 = −8.748 − 5.185 = −13.933
            # From data: residual ≈ −13.933, form K³
            # So: residual = signed_val + zeta_int × ζ ... let me check
            # paper says "C81b − 5ζ(5)" gives residual ~−13.933
            # signed_val = −8.748
            # −8.748 + (−5)×1.037 = −8.748 − 5.185 = −13.933 ✓
            # So yes: residual = signed_val + zeta_int × ζ

            residual = signed_val + VDR(zeta_int) * zeta_val
            results[f"residual_{integral}"] = residual

            # Compute predicted form value
            topo = TOPOLOGY[integral]
            K_v = K_vals[topo]
            E_v = E_vals[topo]
            pq = ctx[f"sub_{integral}_form_pq_num"]  # rational coefficient p/q as VDR
            form_name = FORM_NAMES[integral]

            if K_v is not None:
                if form_name == "K*pi":
                    form_val = pq * K_v * pi
                elif form_name == "K^3":
                    form_val = pq * K_v * K_v * K_v
                elif form_name == "K":
                    form_val = pq * K_v
                elif form_name == "K^2/pi":
                    form_val = pq * K_v * K_v / pi
                elif form_name == "E*pi":
                    if E_v is not None:
                        form_val = pq * E_v * pi
                    else:
                        form_val = None
                else:
                    form_val = None

                if form_val is not None:
                    results[f"form_predicted_{integral}"] = form_val
                    results[f"form_name_{integral}"] = form_name
                    # Miss percentage
                    if residual.to_fraction() != 0:
                        miss = (form_val - residual) / residual * VDR(100)
                        results[f"post_sub_miss_pct_{integral}"] = miss

        # Summary: how many improved
        results["integrals_processed"] = len(integrals)

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  ZETA SUBTRACTION EXPERIMENT")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  {'Integral':<10} {'Residual':<14} {'Form':<10} {'Predicted':<14} {'Miss %'}")
        lines.append("  " + "─" * 62)

        for integral in ["c81a", "c81b", "c81c", "c83a", "c83b", "c83c"]:
            res = results.get(f"residual_{integral}")
            form = results.get(f"form_name_{integral}", "—")
            pred = results.get(f"form_predicted_{integral}")
            miss = results.get(f"post_sub_miss_pct_{integral}")
            lines.append(f"  {integral:<10} {fmt(res):<14} {form:<10} {fmt(pred):<14} {fmt(miss) if miss else '—'}")

        lines.append("")
        lines.append(f"  Integrals processed: {results.get('integrals_processed')}")
        lines.append("=" * 70)
        return lines

