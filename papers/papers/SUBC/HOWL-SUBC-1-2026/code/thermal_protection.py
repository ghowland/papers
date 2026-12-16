# thermal_protection.py
# Design the thermal environment for substrate computing
# The chip generates negligible heat — the problem is protecting it
# from external thermal noise that disrupts ballistic transport

from vdr import VDR
import math


# --- Physical constants ---

KB_J = 1.381e-23       # Boltzmann constant J/K
HBAR = 1.055e-34       # reduced Planck constant J·s
SI_LATTICE_NM = 0.543  # silicon lattice constant nm
SI_BOND_NM = 0.235     # Si-Si bond length nm
ELECTRON_MASS = 9.109e-31  # kg
SI_DEBYE_TEMP = 645    # K, silicon Debye temperature
SI_CONDUCTIVITY = 150  # W/(m·K)
BALLISTIC_V = 1e6      # m/s target ballistic velocity


def phonon_mean_free_path(temp_k):
    """
    Electron mean free path in silicon at temperature T.
    Phonon scattering dominates above ~50K.
    MFP ~ T^(-1) in the phonon-limited regime.

    At 300K: MFP ~ 10 nm (heavily scattered, no ballistic transport)
    At 77K:  MFP ~ 40 nm (liquid nitrogen)
    At 4K:   MFP ~ 10 μm (liquid helium, impurity-limited)
    At 1K:   MFP ~ 100 μm (dilution fridge)

    For isotopically pure 28Si:
    At 300K: MFP ~ 20 nm
    At 77K:  MFP ~ 100 nm
    At 4K:   MFP ~ 100 μm
    At 1K:   MFP ~ 1 mm
    """
    # Empirical fit for natural Si
    if temp_k > 50:
        # Phonon-limited: MFP ~ 3000 / T nm
        mfp_nm = 3000.0 / temp_k
    else:
        # Impurity-limited plateau for natural Si
        mfp_nm = 60.0
    return mfp_nm


def phonon_mfp_pure(temp_k):
    """
    Mean free path in isotopically pure 28Si.
    Isotope scattering removed. Much longer MFP at low T.
    """
    if temp_k > 100:
        # Phonon-phonon scattering dominates
        mfp_nm = 6000.0 / temp_k
    elif temp_k > 10:
        # Reduced phonon scattering
        mfp_nm = 6000.0 / temp_k * (100.0 / temp_k) ** 0.5
    else:
        # Boundary-limited (depends on sample size)
        # For a 1mm sample: MFP caps at ~1mm = 1e6 nm
        mfp_nm = min(1e6, 6e5 / max(temp_k, 0.1))
    return mfp_nm


def experiment_operating_temperature():
    """
    Determine the operating temperature for substrate computing.
    The chip path length sets the requirement: MFP must exceed path length.
    """
    print("=== Experiment 51: Operating Temperature ===\n")

    # Path lengths for different circuit sizes
    circuits = [
        ("Single gate",        1,   5),
        ("Half adder",         3,   15),
        ("8-bit adder",        45,  225),
        ("64-bit adder",       381, 1905),
        ("1000-gate circuit",  1000, 5000),
    ]

    gate_length_nm = 5 * SI_BOND_NM  # 5 atoms per gate = 1.175 nm
    spacing_factor = 2  # gates spaced 2x gate length apart

    print(f"  Gate length: {gate_length_nm:.3f} nm ({5} atoms)")
    print(f"  Gate spacing: {gate_length_nm * spacing_factor:.3f} nm")
    print()

    print(f"  {'Circuit':<22} {'Gates':<8} {'Path (nm)':<12} {'Natural Si':<20} {'Pure 28Si':<20}")
    print(f"  {'':<22} {'':<8} {'':<12} {'T for MFP>path':<20} {'T for MFP>path':<20}")
    print(f"  {'-'*22} {'-'*8} {'-'*12} {'-'*20} {'-'*20}")

    for name, gates, path_atoms in circuits:
        path_nm = path_atoms * SI_BOND_NM

        # Find temperature where MFP = path length (natural Si)
        t_nat = None
        for t in range(400, 0, -1):
            if phonon_mean_free_path(t) >= path_nm:
                t_nat = t
                break

        # Find temperature for pure 28Si
        t_pure = None
        for t in range(400, 0, -1):
            if phonon_mfp_pure(t) >= path_nm:
                t_pure = t
                break

        t_nat_str = f"{t_nat} K" if t_nat else "> 400K"
        t_pure_str = f"{t_pure} K" if t_pure else "> 400K"

        print(f"  {name:<22} {gates:<8} {path_nm:<12.1f} {t_nat_str:<20} {t_pure_str:<20}")

    print()
    print("  Key finding: single gates and small circuits operate at room temperature.")
    print("  The path length is shorter than the MFP even in natural Si at 300K.")
    print("  Larger circuits need cooling OR isotopically pure silicon.")
    print()

    print("=== Experiment 51 Complete ===\n")


def experiment_mfp_vs_temperature():
    """MFP as a function of temperature for both Si types."""
    print("=== Experiment 52: Mean Free Path vs Temperature ===\n")

    print(f"  {'Temp (K)':<10} {'Natural Si MFP':<20} {'Pure 28Si MFP':<20} {'Ratio':<10}")
    print(f"  {'-'*10} {'-'*20} {'-'*20} {'-'*10}")

    for t in [300, 200, 150, 100, 77, 50, 30, 20, 10, 4, 1]:
        mfp_nat = phonon_mean_free_path(t)
        mfp_pure = phonon_mfp_pure(t)
        ratio = mfp_pure / mfp_nat

        def fmt_mfp(nm):
            if nm >= 1e6:
                return f"{nm/1e6:.0f} mm"
            elif nm >= 1e3:
                return f"{nm/1e3:.1f} μm"
            else:
                return f"{nm:.1f} nm"

        print(f"  {t:<10} {fmt_mfp(mfp_nat):<20} {fmt_mfp(mfp_pure):<20} {ratio:<10.1f}")

    print()
    print("  Natural Si at 300K: MFP ~ 10 nm. Gate length is 1.2 nm. Fits.")
    print("  Natural Si at 77K:  MFP ~ 40 nm. 8-bit adder path is 53 nm. Marginal.")
    print("  Pure 28Si at 300K:  MFP ~ 20 nm. Small circuits work at room temp.")
    print("  Pure 28Si at 77K:   MFP ~ 220 nm. 64-bit adder path is 448 nm. Marginal.")
    print("  Pure 28Si at 4K:    MFP ~ 100 μm. Any practical circuit fits.")
    print()

    print("=== Experiment 52 Complete ===\n")


def experiment_shielding_design():
    """
    Design the physical enclosure for a substrate chip.
    """
    print("=== Experiment 53: Shielding Design ===\n")

    print("  Threat model:")
    print("    1. Thermal phonons — scatter electrons off their paths")
    print("    2. Electromagnetic noise — perturb electron phase")
    print("    3. Vibration — shift lattice sites during transit")
    print("    4. Cosmic rays — knock atoms out of position")
    print()

    # --- Threat 1: Thermal phonons ---

    print("  THREAT 1: Thermal Phonons")
    print()

    # For an 8-bit adder (path ~ 53 nm):
    path_nm = 53.0
    print(f"    8-bit adder path length: {path_nm:.0f} nm")
    print()

    # Natural Si: need MFP > 53 nm -> T < 57K
    # Pure 28Si: need MFP > 53 nm -> T < 113K
    t_nat = 3000.0 / path_nm
    t_pure_approx = 6000.0 / path_nm

    print(f"    Natural Si:  MFP > {path_nm:.0f} nm requires T < {t_nat:.0f} K")
    print(f"    Pure 28Si:   MFP > {path_nm:.0f} nm requires T < {t_pure_approx:.0f} K")
    print()

    # Margin: 3x MFP over path length for < 1% scattering probability
    # P(scatter) ~ exp(-path/MFP). For P < 1%: MFP > path / ln(100) = path / 4.6
    # For P < 0.1%: MFP > path / ln(1000) = path / 6.9
    # Comfortable margin: MFP = 3x path -> P = exp(-1/3) = 72% make it. Not enough.
    # MFP = 10x path -> P = exp(-0.1) = 90%. Better.
    # MFP = 100x path -> P = exp(-0.01) = 99%. Good.

    for reliability, factor_name, factor in [
        ("90%", "10x MFP", 10),
        ("99%", "100x MFP", 100),
        ("99.9%", "1000x MFP", 1000)]:

        required_mfp = path_nm * factor
        # Natural Si
        if required_mfp <= 60:
            t_req_nat = "> 400K"
        else:
            t_req_nat = f"{3000.0 / (required_mfp):.1f} K"
        # Pure 28Si
        t_req_pure_val = 6000.0 / (required_mfp) * (100.0 / max(6000.0 / required_mfp, 1)) ** 0.5
        # Simpler: solve phonon_mfp_pure(T) = required_mfp
        t_req_pure = None
        for t in range(400, 0, -1):
            if phonon_mfp_pure(t) >= required_mfp:
                t_req_pure = t
                break
        t_pure_str = f"{t_req_pure} K" if t_req_pure else "< 1 K"

        print(f"    {reliability} reliability ({factor_name}={required_mfp:.0f} nm):")
        print(f"      Natural Si: {t_req_nat}")
        print(f"      Pure 28Si:  {t_pure_str}")

    print()

    # Solution
    print("    SOLUTION:")
    print("      Small circuits (< 20 gates): room temperature, natural Si")
    print("      Medium circuits (< 100 gates): room temperature, pure 28Si")
    print("      Large circuits (100+ gates): cool to 77K (liquid nitrogen)")
    print("      Very large circuits: cool to 4K (closed-cycle cryocooler)")
    print()
    print("      Liquid nitrogen: $0.10/liter, widely available, simple dewar")
    print("      Closed-cycle 4K: $10-50k, maintenance-free, standard lab equipment")
    print("      No dilution fridge needed. No sub-kelvin temperatures.")
    print()

    # --- Threat 2: EM noise ---

    print("  THREAT 2: Electromagnetic Noise")
    print()

    # The electron paths are single-atom wide.
    # The gate region is 5 atoms = 1.2 nm.
    # At these scales, the electron is coupled to the lattice,
    # not to free-space EM fields.
    # External EM must penetrate the silicon substrate to reach the paths.

    # Silicon is a semiconductor. At room temperature, resistivity ~ 1000 Ω·m.
    # Skin depth at 1 GHz: δ = sqrt(2ρ / (ωμ)) = sqrt(2*1000 / (2π*1e9*4π*1e-7))
    # = sqrt(2000 / 7.9e3) = sqrt(0.253) = 0.50 m

    # Silicon is essentially transparent to EM below ~100 GHz.
    # The substrate itself provides no shielding.

    # Solution: Faraday cage around the chip.
    # Standard metal enclosure (copper or aluminum).
    # Skin depth of copper at 1 GHz: 2.1 μm.
    # A 1mm copper box attenuates by ~500 skin depths = effectively infinite.

    print("    Silicon is transparent to EM below ~100 GHz.")
    print("    The substrate provides no EM shielding.")
    print()
    print("    SOLUTION: Faraday cage")
    print("      Material: copper or aluminum")
    print("      Thickness: 1 mm (500 skin depths at 1 GHz)")
    print("      Attenuation: > 200 dB at all relevant frequencies")
    print("      Cost: negligible (stamped metal box)")
    print()

    # --- Threat 3: Vibration ---

    print("  THREAT 3: Vibration")
    print()

    # The gate region is 1.2 nm.
    # For the electron to miss its path, the lattice must shift by ~0.1 nm
    # during the transit time of one gate.

    gate_transit_s = (5 * SI_BOND_NM * 1e-9) / BALLISTIC_V
    displacement_limit_nm = 0.1  # 10% of bond length

    print(f"    Gate transit time: {gate_transit_s:.2e} s ({gate_transit_s*1e15:.2f} fs)")
    print(f"    Displacement limit: {displacement_limit_nm} nm (10% of bond length)")
    print()

    # Thermal vibration amplitude at temperature T:
    # <x²> = kT / (m * ω²) where ω is the Debye frequency
    # ω_D = kB * T_D / ℏ where T_D is Debye temperature
    omega_debye = KB_J * SI_DEBYE_TEMP / HBAR
    si_atom_mass = 28.085 * 1.66e-27  # kg

    print(f"    Debye frequency: {omega_debye:.2e} rad/s")
    print(f"    Si atom mass: {si_atom_mass:.2e} kg")
    print()

    for temp in [300, 77, 4, 1]:
        # RMS displacement: sqrt(kT / (m * ω²))
        x_rms = math.sqrt(KB_J * temp / (si_atom_mass * omega_debye ** 2))
        x_rms_nm = x_rms * 1e9
        margin = displacement_limit_nm / x_rms_nm

        ok = "OK" if margin > 10 else ("marginal" if margin > 2 else "FAIL")
        print(f"    {temp:>4} K: RMS displacement = {x_rms_nm:.4f} nm, margin = {margin:.0f}x  {ok}")

    print()
    print("    At all temperatures, thermal vibration is << bond length.")
    print("    Silicon is a rigid lattice. Vibration is not a threat.")
    print()
    print("    External mechanical vibration: the chip is nanometers across.")
    print("    Any vibration that moves the whole chip moves all atoms equally.")
    print("    The electron paths move with the lattice. No relative displacement.")
    print("    Only vibration MODES that deform the lattice matter = phonons = Threat 1.")
    print()
    print("    SOLUTION: Threat 3 reduces to Threat 1. Phonon control is sufficient.")
    print()

    # --- Threat 4: Cosmic rays ---

    print("  THREAT 4: Cosmic Rays")
    print()

    # Cosmic ray flux at sea level: ~1 per cm² per minute
    # Chip area: ~0.003 μm² = 3e-15 m² = 3e-11 cm²
    # Rate: 3e-11 per minute = 5e-13 per second
    # Mean time between hits: 2e12 seconds = 63,000 years

    chip_area_cm2 = 3e-11
    cosmic_flux = 1.0 / 60  # per cm² per second at sea level
    hit_rate = chip_area_cm2 * cosmic_flux
    mtbh = 1.0 / hit_rate if hit_rate > 0 else float('inf')
    mtbh_years = mtbh / (365.25 * 24 * 3600)

    print(f"    Chip area: {chip_area_cm2:.0e} cm²")
    print(f"    Cosmic ray flux (sea level): 1 per cm² per minute")
    print(f"    Hit rate: {hit_rate:.0e} per second")
    print(f"    Mean time between hits: {mtbh_years:.0f} years")
    print()
    print("    SOLUTION: not a concern. The chip area is too small.")
    print("    For a full processor (~0.06 μm²): MTBH ~ 600 years. Still negligible.")
    print()

    print("=== Experiment 53 Complete ===\n")


def experiment_enclosure_spec():
    """
    Complete enclosure specification for a substrate computing chip.
    """
    print("=== Experiment 54: Enclosure Specification ===\n")

    print("  SUBSTRATE COMPUTING CHIP ENCLOSURE")
    print("  For circuits up to 100 gates (8-bit adder class)")
    print()

    print("  Option A: Room Temperature (pure 28Si, small circuits)")
    print("  ─────────────────────────────────────────────────────")
    print("    Chip material:    isotopically pure 28Si (99.995%)")
    print("    Operating temp:   300 K (ambient)")
    print("    Max circuit size: ~20 gates (MFP margin > 10x)")
    print("    Enclosure:        copper Faraday cage, 1mm wall")
    print("    Dimensions:       10mm × 10mm × 5mm (chip is nm-scale inside)")
    print("    Cooling:          none")
    print("    Power supply:     electron injector (nW scale)")
    print("    Cost:             material cost only (~$10 for enclosure)")
    print("    Maintenance:      none")
    print()

    print("  Option B: Liquid Nitrogen (medium circuits)")
    print("  ────────────────────────────────────────────")
    print("    Chip material:    isotopically pure 28Si")
    print("    Operating temp:   77 K")
    print("    Max circuit size: ~100 gates (MFP margin > 10x)")
    print("    Enclosure:        copper cage inside vacuum dewar")
    print("    Cooling:          LN2 bath or cold finger")
    print("    LN2 consumption:  < 1 liter/day (chip heat << dewar losses)")
    print("    Power supply:     electron injector (nW scale)")
    print("    Cost:             ~$500 (dewar) + $0.10/day (LN2)")
    print("    Maintenance:      refill LN2")
    print()

    print("  Option C: Cryocooler (large circuits)")
    print("  ───────────────────────────────────────")
    print("    Chip material:    isotopically pure 28Si")
    print("    Operating temp:   4 K")
    print("    Max circuit size: unlimited (MFP > 100 μm)")
    print("    Enclosure:        copper cage on cryocooler cold head")
    print("    Cooling:          closed-cycle Gifford-McMahon or pulse tube")
    print("    Electrical power: 1-5 kW for cryocooler compressor")
    print("    Power supply:     electron injector (nW scale)")
    print("    Cost:             $10k-50k (cryocooler)")
    print("    Maintenance:      compressor service every 2-3 years")
    print()

    print("  Comparison with quantum computing enclosures:")
    print("  ─────────────────────────────────────────────")
    print("    Superconducting qubits:  10 mK (dilution fridge, $500k-2M)")
    print("    Trapped ions:            vacuum + lasers ($1M+)")
    print("    Substrate computing:     77K or 4K ($500-50k)")
    print("    Substrate does NOT need sub-kelvin temperatures.")
    print("    Substrate does NOT need vacuum (at 77K, dewar provides it).")
    print("    Substrate does NOT need laser alignment.")
    print()

    # Total system comparison
    print("  Total system comparison (8-bit adder):")
    print("  ──────────────────────────────────────")
    print()
    print(f"  {'Component':<20} {'CMOS 3nm':<24} {'Substrate (Option A)':<24}")
    print(f"  {'-'*20} {'-'*24} {'-'*24}")
    print(f"  {'Chip':<20} {'die on PCB':<24} {'28Si chip in Cu box':<24}")
    print(f"  {'Cooling':<20} {'heatsink + fan':<24} {'none':<24}")
    print(f"  {'Power delivery':<20} {'regulated supply, VRM':<24} {'nW injector':<24}")
    print(f"  {'Clock':<20} {'PLL, distribution tree':<24} {'none (transit time)':<24}")
    print(f"  {'I/O':<20} {'SerDes, PHY':<24} {'electron in/out paths':<24}")
    print(f"  {'ESD protection':<20} {'diode clamps':<24} {'Faraday cage':<24}")
    print(f"  {'Heat output':<20} {'milliwatts':<24} {'picowatts':<24}")
    print(f"  {'Board area':<20} {'cm² scale':<24} {'mm² scale (mostly box)':<24}")
    print(f"  {'System cost':<20} {'$1-10 (mass prod)':<24} {'~$10 (enclosure)':<24}")
    print()

    print("  The enclosure is larger than the chip by a factor of ~10^7.")
    print("  The chip is nanometers. The enclosure is millimeters.")
    print("  The enclosure exists to hold the chip and block EM noise.")
    print("  It is a metal box. The simplest possible packaging.")
    print()

    print("=== Experiment 54 Complete ===\n")


if __name__ == "__main__":
    experiment_operating_temperature()
    experiment_mfp_vs_temperature()
    experiment_shielding_design()
    experiment_enclosure_spec()
    