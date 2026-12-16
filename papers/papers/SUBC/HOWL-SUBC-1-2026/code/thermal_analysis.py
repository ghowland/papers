# thermal_analysis.py
# Thermal reality of substrate computing
# Shows that the chip runs cold — heat output is negligible

from vdr import VDR
from substrate_sim_01 import COST_U1


# --- Physical constants ---

KB = 4.14e-21          # Boltzmann constant * 300K in Joules
E_LANDAUER = KB * 0.693  # kT ln(2) at 300K
ELECTRON_MASS = 9.109e-31  # kg
BALLISTIC_V = 1e6      # m/s in silicon


def experiment_thermal_budget():
    """
    Complete thermal accounting for a substrate 8-bit adder.
    Every joule in, every joule out, where it goes.
    """
    print("=== Experiment 48: Thermal Budget — 8-Bit Adder ===\n")

    n_bits = 8
    n_electrons = 53
    n_gates = 45
    n_readout_bits = n_bits + 1  # 8 sum + 1 carry

    # --- Energy IN ---

    # Electron injection: each electron enters with kinetic energy
    ke_per_electron = 0.5 * ELECTRON_MASS * BALLISTIC_V ** 2
    total_ke_in = n_electrons * ke_per_electron

    print("  ENERGY IN (per operation):")
    print(f"    Electrons injected:     {n_electrons}")
    print(f"    KE per electron:        {ke_per_electron:.2e} J")
    print(f"    Total KE injected:      {total_ke_in:.2e} J")
    print(f"    Gate energy cost:        0 J (reversible path routing)")
    print(f"    Total energy in:        {total_ke_in:.2e} J")
    print()

    # --- Energy OUT ---

    # Electrons exit with kinetic energy intact
    # (path routing does not change electron speed)
    total_ke_out = n_electrons * ke_per_electron

    # Heat from readout
    readout_heat = n_readout_bits * E_LANDAUER

    print("  ENERGY OUT (per operation):")
    print(f"    Electrons exiting:      {n_electrons}")
    print(f"    KE per electron:        {ke_per_electron:.2e} J (unchanged)")
    print(f"    Total KE exiting:       {total_ke_out:.2e} J")
    print(f"    Readout bits:           {n_readout_bits}")
    print(f"    Heat per readout bit:   {E_LANDAUER:.2e} J (Landauer limit)")
    print(f"    Total readout heat:     {readout_heat:.2e} J")
    print()

    # --- Balance ---

    energy_in = total_ke_in
    energy_out_ke = total_ke_out
    energy_out_heat = readout_heat
    energy_out_total = energy_out_ke + energy_out_heat
    balance = energy_in - energy_out_total

    print("  ENERGY BALANCE:")
    print(f"    In:                     {energy_in:.2e} J")
    print(f"    Out (KE, recoverable):  {energy_out_ke:.2e} J")
    print(f"    Out (heat, Landauer):   {energy_out_heat:.2e} J")
    print(f"    Balance:                {balance:.2e} J")
    print(f"    KE recovery:            {energy_out_ke/energy_in*100:.1f}%")
    print(f"    Heat fraction:          {energy_out_heat/energy_in*100:.4f}%")
    print()

    # --- Thermal at operating frequency ---

    print("  THERMAL OUTPUT AT OPERATING RATES:")
    print()

    for freq_hz, freq_label in [(1e3, "1 kHz"), (1e6, "1 MHz"),
                                 (1e9, "1 GHz"), (5e9, "5 GHz"),
                                 (1e12, "1 THz"), (1.9e13, "19 THz (max)")]:

        heat_watts = readout_heat * freq_hz
        ke_watts = total_ke_in * freq_hz

        # Context: how much heat is this?
        if heat_watts < 1e-15:
            heat_context = "below thermal noise"
        elif heat_watts < 1e-9:
            heat_context = "picowatts"
        elif heat_watts < 1e-6:
            heat_context = "nanowatts"
        elif heat_watts < 1e-3:
            heat_context = "microwatts"
        else:
            heat_context = "milliwatts"

        print(f"    {freq_label:>12}: heat = {heat_watts:.2e} W  ({heat_context})")

    print()

    # --- Comparison with CMOS ---

    print("  COMPARISON WITH CMOS 3nm AT 5 GHz:")
    print()

    cmos_heat_per_op = 5.25e-17  # from experiment 46
    cmos_freq = 5e9
    cmos_heat_watts = cmos_heat_per_op * cmos_freq

    sub_heat_watts_5ghz = readout_heat * cmos_freq

    print(f"    CMOS 3nm heat:          {cmos_heat_watts:.2e} W = {cmos_heat_watts*1e3:.2f} mW")
    print(f"    Substrate heat:         {sub_heat_watts_5ghz:.2e} W = {sub_heat_watts_5ghz*1e9:.4f} nW")
    print(f"    Ratio:                  {cmos_heat_watts/sub_heat_watts_5ghz:.0f}x")
    print()

    # --- What does this mean for a real chip? ---

    print("  REAL CHIP THERMAL ANALYSIS:")
    print()

    # 1000 8-bit adders (small ALU)
    n_adders = 1000
    total_heat_5ghz = sub_heat_watts_5ghz * n_adders

    print(f"    1000 adders at 5 GHz:")
    print(f"      Substrate heat:       {total_heat_5ghz:.2e} W = {total_heat_5ghz*1e6:.4f} μW")
    print(f"      CMOS 3nm heat:        {cmos_heat_watts * n_adders:.2e} W = {cmos_heat_watts * n_adders * 1e3:.1f} mW")
    print()

    # Full processor equivalent: 10 billion transistors
    # At 4 transistors per gate, 2.5 billion gates
    # At 28 transistors per 8-bit adder, ~357 million adders equivalent
    n_adders_full = 357_000_000
    total_heat_full = sub_heat_watts_5ghz * n_adders_full
    cmos_heat_full = cmos_heat_watts * n_adders_full

    print(f"    Full processor equivalent (357M adder-equivalents at 5 GHz):")
    print(f"      Substrate heat:       {total_heat_full:.2e} W = {total_heat_full*1e3:.4f} mW")
    print(f"      CMOS 3nm heat:        {cmos_heat_full:.2e} W = {cmos_heat_full:.1f} W")
    print()

    # --- Electron recirculation ---

    print("  ELECTRON RECIRCULATION:")
    print()
    print(f"    Electrons exit the device with {ke_per_electron:.2e} J KE each.")
    print(f"    Three options:")
    print()
    print(f"    1. FEED NEXT STAGE:")
    print(f"       Electron enters next circuit with existing velocity.")
    print(f"       No energy cost at the boundary.")
    print(f"       Total system KE is injected once at the first stage.")
    print(f"       KE cost amortized over pipeline depth.")
    print()

    pipeline_depth = 10
    amortized_ke = total_ke_in / pipeline_depth
    print(f"       {pipeline_depth}-stage pipeline: {amortized_ke:.2e} J KE per stage")
    print(f"       Effective energy per op: {amortized_ke + readout_heat:.2e} J")
    print()

    print(f"    2. RECIRCULATE:")
    print(f"       Collect exiting electrons, return to input.")
    print(f"       Steering cost: ~U(1) per electron = {COST_U1.to_float():.3f} of budget")
    print(f"       Energy for steering: negligible (path routing)")
    print(f"       Net energy cost: readout only = {readout_heat:.2e} J/op")
    print()

    print(f"    3. DUMP TO COLLECTOR:")
    print(f"       Worst case. All KE becomes heat.")
    print(f"       Heat per op: {total_ke_in + readout_heat:.2e} J")
    print(f"       At 5 GHz: {(total_ke_in + readout_heat) * 5e9:.2e} W = {(total_ke_in + readout_heat) * 5e9 * 1e3:.4f} mW")
    print(f"       Still {cmos_heat_watts / ((total_ke_in + readout_heat) * 5e9):.0f}x less than CMOS")
    print()

    print("=== Experiment 48 Complete ===\n")


def experiment_thermal_comparison_table():
    """Clean comparison table with all three scenarios."""
    print("=== Experiment 49: Thermal Comparison Table ===\n")

    n_electrons = 53
    n_readout = 9
    ke_per_electron = 0.5 * ELECTRON_MASS * BALLISTIC_V ** 2
    total_ke = n_electrons * ke_per_electron
    readout_heat = n_readout * E_LANDAUER
    cmos_heat = 5.25e-17

    freq = 5e9  # 5 GHz

    scenarios = [
        ("Recirculated (best)",   readout_heat,              "Electrons returned to input"),
        ("Pipelined (typical)",   total_ke / 10 + readout_heat, "KE amortized over 10 stages"),
        ("Dumped (worst)",        total_ke + readout_heat,   "All KE becomes heat"),
        ("CMOS 3nm",              cmos_heat,                 "All energy dissipated"),
    ]

    print(f"  8-bit adder at 5 GHz — heat dissipated per operation and per second")
    print()
    print(f"  {'Scenario':<26} {'Heat/op (J)':<14} {'Heat/s (W)':<14} {'vs CMOS':<10} {'Note'}")
    print(f"  {'-'*26} {'-'*14} {'-'*14} {'-'*10} {'-'*35}")

    for name, heat_j, note in scenarios:
        heat_w = heat_j * freq
        ratio = cmos_heat * freq / heat_w if heat_w > 0 else 0
        ratio_str = f"{ratio:.0f}x less" if name != "CMOS 3nm" else "baseline"
        print(f"  {name:<26} {heat_j:<14.2e} {heat_w:<14.2e} {ratio_str:<10} {note}")

    print()

    # Physical context
    print("  Physical context:")
    print(f"    Human body heat:         ~100 W")
    print(f"    LED indicator:           ~0.05 W")
    print(f"    Quartz watch:            ~0.000001 W")
    print()

    best_heat_w = readout_heat * freq
    print(f"    Substrate (recirculated): {best_heat_w:.2e} W")
    print(f"    That is {100 / best_heat_w:.0e}x less than body heat")
    print(f"    The chip does not need cooling. It needs insulation from ambient.")
    print()

    print("=== Experiment 49 Complete ===\n")


def experiment_temperature_rise():
    """
    Estimate temperature rise of the substrate chip.
    """
    print("=== Experiment 50: Temperature Rise Estimate ===\n")

    n_readout = 9
    readout_heat = n_readout * E_LANDAUER
    freq = 5e9
    heat_watts = readout_heat * freq

    # Chip thermal mass
    # 53 atoms of silicon + ~53 atoms of walls = ~200 atoms
    # Mass of 200 Si atoms: 200 * 28.085 * 1.66e-27 = 9.3e-24 kg
    # Specific heat of Si: 700 J/(kg·K)
    # Thermal mass: 9.3e-24 * 700 = 6.5e-21 J/K

    n_atoms = 200
    si_mass_kg = n_atoms * 28.085 * 1.66e-27
    si_specific_heat = 700  # J/(kg·K)
    thermal_mass = si_mass_kg * si_specific_heat

    print(f"  Chip parameters:")
    print(f"    Active atoms:           ~{n_atoms}")
    print(f"    Silicon mass:           {si_mass_kg:.2e} kg")
    print(f"    Specific heat (Si):     {si_specific_heat} J/(kg·K)")
    print(f"    Thermal mass:           {thermal_mass:.2e} J/K")
    print()

    # Temperature rise per operation
    dt_per_op = readout_heat / thermal_mass
    print(f"  Temperature rise per operation:")
    print(f"    Heat per op:            {readout_heat:.2e} J")
    print(f"    ΔT per op:              {dt_per_op:.2e} K")
    print(f"    That is {dt_per_op:.1e} degrees per addition.")
    print()

    # At continuous 5 GHz (adiabatic, no cooling)
    # In 1 second: 5e9 operations
    dt_per_second = heat_watts / thermal_mass
    print(f"  Adiabatic temperature rise at 5 GHz (no cooling):")
    print(f"    Heat per second:        {heat_watts:.2e} W")
    print(f"    ΔT per second:          {dt_per_second:.2e} K/s")
    print()

    # Time to reach 1 degree
    if dt_per_second > 0:
        time_1k = 1.0 / dt_per_second
        print(f"    Time to rise 1 K:       {time_1k:.2e} seconds")
        if time_1k > 3600:
            print(f"                            = {time_1k/3600:.1f} hours")
        elif time_1k > 60:
            print(f"                            = {time_1k/60:.1f} minutes")
    print()

    # But the chip is IN a silicon substrate that conducts heat away
    # Silicon thermal conductivity: 150 W/(m·K)
    # At these scales, heat conduction is effectively instantaneous
    si_conductivity = 150  # W/(m·K)

    print(f"  Heat dissipation into substrate:")
    print(f"    Silicon thermal conductivity: {si_conductivity} W/(m·K)")
    print(f"    Heat generated: {heat_watts:.2e} W")
    print(f"    Required ΔT to conduct heat away:")

    # Simple 1D estimate: Q = k * A * ΔT / L
    # A = chip area ~ 0.003 μm² = 3e-15 m²
    # L = distance to substrate = 1 nm = 1e-9 m
    chip_area = 3e-15  # m²
    conduction_length = 1e-9  # m
    dt_steady = heat_watts * conduction_length / (si_conductivity * chip_area)

    print(f"    Chip area:              {chip_area:.0e} m²")
    print(f"    Conduction path:        {conduction_length:.0e} m")
    print(f"    Steady-state ΔT:        {dt_steady:.2e} K")
    print(f"    The temperature rise is unmeasurable.")
    print()

    # Contrast with CMOS
    cmos_heat_watts = 5.25e-17 * freq
    cmos_area = 6.17e-14  # m² (from experiment 43)
    cmos_dt = cmos_heat_watts * conduction_length / (si_conductivity * cmos_area)
    print(f"  Contrast — CMOS 3nm at 5 GHz:")
    print(f"    Heat: {cmos_heat_watts:.2e} W")
    print(f"    Steady-state ΔT: {cmos_dt:.2e} K")
    print(f"    Also negligible for a single adder.")
    print()

    print(f"  The thermal question is not about the adder.")
    print(f"  It is about 10 billion transistors on one die.")
    print(f"  CMOS at scale: ~100 W (needs heatsink, fan, thermal paste)")
    print(f"  Substrate at scale: ~{readout_heat * freq * 357_000_000:.2e} W (needs nothing)")
    print()

    print("=== Experiment 50 Complete ===\n")


if __name__ == "__main__":
    experiment_thermal_budget()
    experiment_thermal_comparison_table()
    experiment_temperature_rise()
    