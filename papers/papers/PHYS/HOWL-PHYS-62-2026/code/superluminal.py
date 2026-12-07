#!/usr/bin/env python3
"""
PCTRM Superluminal Phenomena — Mechanical Explanations via VDR Exact Arithmetic

Models eight observed "superluminal" phenomena from the PCTRM substrate perspective.
Every computation uses VDR. No raw floats. No raw ints in computation.
Export to decimal only at final display.

Each model demonstrates that the substrate speed (1 cell/tick) is never exceeded
and that the apparent superluminal effect arises from one of four mechanisms:
  1. Graph-Euclidean asymmetry
  2. Pre-loaded state displacement
  3. Coordinate label motion
  4. Substrate growth
"""

from vdr import VDR
from vdr.math.transcendental import PI
from fractions import Fraction


# ════════════════════════════════════════════════════════════════
# Constants — all VDR
# ════════════════════════════════════════════════════════════════

ZERO = VDR(0)
ONE = VDR(1)
TWO = VDR(2)
THREE = VDR(3)
FOUR = VDR(4)
FIVE = VDR(5)
SIX = VDR(6)
SEVEN = VDR(7)
EIGHT = VDR(8)
TEN = VDR(10)
HUNDRED = VDR(100)
THOUSAND = VDR(1000)

# Substrate speed: 1 cell per tick (c = 1 in natural units)
C_SUBSTRATE = ONE

# Channel cost from PCTRM
TWO_PI = PI * TWO
E_CHANNEL = ONE / TWO_PI  # per-channel remainder cost per tick

# CKW budget
CKW_BUDGET = ONE

# β = π/4
BETA = PI / FOUR


# ════════════════════════════════════════════════════════════════
# Display helpers
# ════════════════════════════════════════════════════════════════

def export(label, v):
    """Export a VDR value to decimal string for display."""
    f = v.to_fraction()
    if f.denominator == 1:
        return f"  {label}: {f.numerator}"

    sign = "-" if (f.numerator < 0) != (f.denominator < 0) else ""
    num = abs(f.numerator)
    den = abs(f.denominator)
    integer_part = num // den
    remainder = num % den

    decimals = []
    for _ in range(12):
        remainder *= 10
        digit = remainder // den
        remainder = remainder % den
        decimals.append(str(int(digit)))

    dec_str = "".join(decimals).rstrip("0") or "0"
    return f"  {label}: {sign}{integer_part}.{dec_str}"


def header(title, mechanism):
    """Print section header."""
    print()
    print("─" * 72)
    print(f"  {title}")
    print(f"  Mechanism: {mechanism}")
    print("─" * 72)


def divider():
    print()


# ════════════════════════════════════════════════════════════════
# 1. EPR/Bell — Graph-Euclidean Asymmetry
# ════════════════════════════════════════════════════════════════

def model_epr_bell():
    header(
        "1. EPR/BELL ENTANGLEMENT CORRELATIONS",
        "Graph-Euclidean asymmetry"
    )

    # Two solitons separated by Euclidean distance D_euclidean
    # but connected by one DAG edge (one bilateral channel)
    d_euclidean_cells = VDR(1300000)  # ~1.3 km in Planck cells (Hensen et al.)
    # Actual value is ~8e37 Planck lengths, but we use representative number

    dag_edges = ONE  # one bilateral entanglement channel = one DAG edge

    # Setup cost: channel was established by physical interaction at c
    setup_ticks = d_euclidean_cells / C_SUBSTRATE
    print(export("Euclidean separation (cells)", d_euclidean_cells))
    print(export("DAG path length (edges)", dag_edges))
    print(export("Setup cost (ticks at c)", setup_ticks))

    # Measurement: channel-sharing merger at one endpoint
    # Terminates the edge. Both endpoints resolve simultaneously.
    measurement_propagation_ticks = ZERO  # no propagation — edge terminates
    print(export("Measurement propagation (ticks)", measurement_propagation_ticks))

    # Apparent speed if interpreted as signal
    # apparent_v = d_euclidean / measurement_time
    # measurement_time = 0 ticks → apparent_v = undefined (not infinite — no signal)
    print("  Apparent signal speed: undefined (no signal propagates)")
    print("  Substrate speed at every step: 1 cell/tick (c)")

    # Information content of the correlation
    # Pre-loaded at setup. Not determined by measurement.
    info_from_measurement = ZERO
    info_from_setup = ONE  # the full correlation was established at setup
    print(export("Information from measurement event", info_from_measurement))
    print(export("Information from setup (pre-loaded)", info_from_setup))

    # Geneva experiment: lower bound on hypothetical signal speed
    # If signal existed: v_signal > 10,000 c
    geneva_bound = VDR(10000)
    print(export("Geneva lower bound if signal existed (× c)", geneva_bound))
    print("  PCTRM: no signal exists. Bound is vacuous.")

    divider()


# ════════════════════════════════════════════════════════════════
# 2. Superluminal Group Velocity — Pre-loaded Displacement
# ════════════════════════════════════════════════════════════════

def model_anomalous_dispersion():
    header(
        "2. SUPERLUMINAL GROUP VELOCITY (ANOMALOUS DISPERSION)",
        "Pre-loaded state displacement"
    )

    # Wang et al. 2000: group velocity -310c in caesium gas
    # Medium: N atomic solitons in a chain
    n_atoms = VDR(1000)  # representative chain length
    medium_length_cells = VDR(60000)  # representative ~6 cm in relative units

    # Each photon between atoms: 1 cell/tick
    photon_speed = C_SUBSTRATE

    # Each atom: absorption + hold + re-emission
    # In anomalous dispersion, hold time is NEGATIVE effective
    # (phase-advanced re-emission from leading edge driving)
    # Model: normal hold time minus phase advance
    normal_hold_ticks = VDR(50)  # ticks per atomic interaction
    phase_advance_ticks = VDR(55)  # phase advance exceeds normal hold

    effective_hold = normal_hold_ticks - phase_advance_ticks  # negative
    print(export("Atoms in chain", n_atoms))
    print(export("Normal hold time per atom (ticks)", normal_hold_ticks))
    print(export("Phase advance per atom (ticks)", phase_advance_ticks))
    print(export("Effective hold per atom (ticks)", effective_hold))

    # Inter-atom transit: each gap at 1 cell/tick
    gap_cells = medium_length_cells / n_atoms
    inter_atom_ticks = gap_cells / photon_speed
    print(export("Inter-atom gap (cells)", gap_cells))
    print(export("Inter-atom transit (ticks)", inter_atom_ticks))

    # Total transit for envelope peak
    total_peak_ticks = n_atoms * (inter_atom_ticks + effective_hold)
    print(export("Total peak transit (ticks)", total_peak_ticks))

    # Vacuum transit for comparison
    vacuum_ticks = medium_length_cells / C_SUBSTRATE
    print(export("Vacuum transit (ticks)", vacuum_ticks))

    # Group velocity ratio
    if total_peak_ticks != ZERO:
        v_group_ratio = vacuum_ticks / total_peak_ticks
        print(export("Group velocity / c", v_group_ratio))
    else:
        print("  Group velocity / c: undefined (zero transit time)")

    # Signal velocity: front of pulse
    # Front = first photon to reach first atom. Moves at c.
    signal_ticks = vacuum_ticks  # front is not advanced
    v_signal = medium_length_cells / signal_ticks / C_SUBSTRATE
    print(export("Signal (front) velocity / c", v_signal))

    # Each individual photon
    print(export("Each photon between atoms (cells/tick)", photon_speed))
    print("  No soliton exceeded 1 cell/tick.")

    divider()


# ════════════════════════════════════════════════════════════════
# 3. Quantum Tunnelling — Graph-Euclidean Asymmetry
# ════════════════════════════════════════════════════════════════

def model_quantum_tunnelling():
    header(
        "3. QUANTUM TUNNELLING (HARTMAN EFFECT)",
        "Graph-Euclidean asymmetry"
    )

    # Barrier: extended in Euclidean space, short in DAG
    # Direction-conditional adjacency means graph connectivity
    # is richer than Euclidean distance implies

    # Thin barrier
    thin_barrier_euclidean = VDR(100)  # cells wide in Euclidean
    thin_barrier_dag = VDR(3)  # DAG edges through barrier

    # Thick barrier (Hartman effect: DAG path saturates)
    thick_barrier_euclidean = VDR(10000)  # 100x wider
    thick_barrier_dag = VDR(3)  # same DAG path — Hartman saturation

    # Very thick barrier
    very_thick_euclidean = VDR(1000000)
    very_thick_dag = VDR(3)  # still saturated

    print("  Thin barrier:")
    print(export("    Euclidean width (cells)", thin_barrier_euclidean))
    print(export("    DAG path (edges)", thin_barrier_dag))
    thin_ticks = thin_barrier_dag / C_SUBSTRATE
    print(export("    Traversal time (ticks)", thin_ticks))
    thin_apparent_v = thin_barrier_euclidean / thin_ticks
    print(export("    Apparent Euclidean speed (cells/tick)", thin_apparent_v))
    print(export("    Apparent speed / c", thin_apparent_v / C_SUBSTRATE))

    print("  Thick barrier (Hartman):")
    print(export("    Euclidean width (cells)", thick_barrier_euclidean))
    print(export("    DAG path (edges)", thick_barrier_dag))
    thick_ticks = thick_barrier_dag / C_SUBSTRATE
    print(export("    Traversal time (ticks)", thick_ticks))
    thick_apparent_v = thick_barrier_euclidean / thick_ticks
    print(export("    Apparent Euclidean speed (cells/tick)", thick_apparent_v))
    print(export("    Apparent speed / c", thick_apparent_v / C_SUBSTRATE))

    print("  Very thick barrier:")
    print(export("    Euclidean width (cells)", very_thick_euclidean))
    print(export("    DAG path (edges)", very_thick_dag))
    very_thick_ticks = very_thick_dag / C_SUBSTRATE
    print(export("    Traversal time (ticks)", very_thick_ticks))
    very_thick_apparent_v = very_thick_euclidean / very_thick_ticks
    print(export("    Apparent speed / c", very_thick_apparent_v / C_SUBSTRATE))

    print()
    print("  Hartman effect: DAG path saturates at 3 edges.")
    print("  Euclidean width increases 100x → 10000x.")
    print("  Traversal time unchanged. Apparent speed grows without bound.")
    print("  Substrate speed at each edge: 1 cell/tick (c).")

    divider()


# ════════════════════════════════════════════════════════════════
# 4. Phase Velocity — Coordinate Label Motion
# ════════════════════════════════════════════════════════════════

def model_phase_velocity():
    header(
        "4. SUPERLUMINAL PHASE VELOCITY",
        "Coordinate label motion"
    )

    # Phase velocity = ω/k. Can exceed c when ω/k > 1.
    # In PCTRM: phase surface is a label across soliton states.
    # Not a soliton. Not a channel. Not a DAG edge.

    # Example: dispersive medium with refractive index < 1 at some ω
    omega = VDR(100)  # angular frequency (ticks⁻¹)
    k = VDR(80)  # wavenumber (cells⁻¹)

    v_phase = omega / k
    print(export("Angular frequency ω (per tick)", omega))
    print(export("Wavenumber k (per cell)", k))
    print(export("Phase velocity v_ph = ω/k (cells/tick)", v_phase))
    print(export("Phase velocity / c", v_phase / C_SUBSTRATE))

    # Remainder consumed by phase surface motion
    remainder_consumed = ZERO
    print(export("Remainder consumed by phase motion", remainder_consumed))

    # Channel edges traversed by phase motion
    edges_traversed = ZERO
    print(export("DAG edges traversed by phase motion", edges_traversed))

    # Higgs cost of phase surface
    higgs_cost = ZERO
    print(export("Higgs tick-cost of phase surface", higgs_cost))

    print()
    print("  Phase surface is not a substrate object.")
    print("  Zero remainder. Zero edges. Zero Higgs cost.")
    print("  It is a coordinate label defined by the observer.")
    print("  Labels are not constrained by substrate computation rate.")
    print("  Superluminal phase velocity is not superluminal motion.")

    divider()


# ════════════════════════════════════════════════════════════════
# 5. Slow/Stopped Light — Pre-loaded Displacement
# ════════════════════════════════════════════════════════════════

def model_slow_light():
    header(
        "5. SLOW LIGHT AND STOPPED LIGHT (HAU ET AL.)",
        "Pre-loaded state displacement (absorption-reemission chain)"
    )

    # Hau 1999: light at 17 m/s in BEC
    # Model: chain of atomic solitons with long hold times

    n_atoms = VDR(500)
    medium_length_cells = VDR(100000)  # representative

    # Each photon between atoms: 1 cell/tick
    photon_speed = C_SUBSTRATE

    # BEC atomic hold time: very long (collective ground state,
    # minimal remainder available for reconfiguration)
    hold_ticks_per_atom = VDR(50000)  # long hold in BEC

    # Inter-atom transit
    gap_cells = medium_length_cells / n_atoms
    inter_atom_ticks = gap_cells / photon_speed

    print(export("Atoms in BEC chain", n_atoms))
    print(export("Medium length (cells)", medium_length_cells))
    print(export("Hold time per atom (ticks)", hold_ticks_per_atom))
    print(export("Inter-atom gap (cells)", gap_cells))
    print(export("Inter-atom transit (ticks)", inter_atom_ticks))

    # Total transit
    total_ticks = n_atoms * (inter_atom_ticks + hold_ticks_per_atom)
    vacuum_ticks = medium_length_cells / C_SUBSTRATE

    print(export("Total transit through BEC (ticks)", total_ticks))
    print(export("Vacuum transit (ticks)", vacuum_ticks))

    # Effective group velocity
    v_group = medium_length_cells / total_ticks
    ratio = v_group / C_SUBSTRATE
    print(export("Group velocity (cells/tick)", v_group))
    print(export("Group velocity / c", ratio))

    # Slowdown factor
    slowdown = vacuum_ticks / total_ticks
    print(export("v_group / c", slowdown))

    # Each photon between atoms
    print(export("Each photon speed (cells/tick)", photon_speed))

    print()
    print("  Stopped light: hold_ticks → ∞ (pattern stored in atom)")
    print("  No photon exists during storage.")
    print("  Re-emission creates new photon at 1 cell/tick.")
    print("  Substrate speed unchanged at every step.")

    divider()


# ════════════════════════════════════════════════════════════════
# 6. Cherenkov Radiation — Pre-loaded Displacement
# ════════════════════════════════════════════════════════════════

def model_cherenkov():
    header(
        "6. CHERENKOV RADIATION",
        "Pre-loaded state displacement (particle outruns medium chain)"
    )

    # Particle in water: n = 1.33, so v_light_medium = c/1.33
    # Particle (e.g. electron) has Higgs cost but can exceed c/n

    n_refraction = VDR(133, 100)  # refractive index 1.33

    # Medium photon group velocity
    v_light_medium = C_SUBSTRATE / n_refraction
    print(export("Refractive index n", n_refraction))
    print(export("Light speed in medium (cells/tick)", v_light_medium))

    # Particle speed: fraction of c determined by its Higgs cost
    # Relativistic electron: v ≈ 0.99c
    v_particle = VDR(99, 100)  # 0.99 cells/tick
    print(export("Particle speed (cells/tick)", v_particle))
    print(export("Particle speed / c", v_particle / C_SUBSTRATE))

    # Is particle faster than light in medium?
    exceeds_medium = v_particle / v_light_medium
    print(export("v_particle / v_light_medium", exceeds_medium))

    cherenkov_occurs = v_particle.to_fraction() > v_light_medium.to_fraction()
    print(f"  Cherenkov condition met: {cherenkov_occurs}")

    if cherenkov_occurs:
        # Cherenkov angle: cos(θ) = v_light_medium / v_particle
        # We compute cos(θ) exactly
        cos_theta = v_light_medium / v_particle
        print(export("cos(θ_Cherenkov)", cos_theta))

    # Substrate speeds
    print(export("Particle substrate speed (cells/tick)", v_particle))
    print(f"  Particle < c? {v_particle.to_fraction() < C_SUBSTRATE.to_fraction()}")
    print(export("Each photon between atoms (cells/tick)", C_SUBSTRATE))
    print("  No substrate speed exceeded.")
    print("  Particle outruns the medium chain, not the substrate.")

    divider()


# ════════════════════════════════════════════════════════════════
# 7. Cosmic Expansion — Substrate Growth
# ════════════════════════════════════════════════════════════════

def model_cosmic_expansion():
    header(
        "7. COSMIC EXPANSION (RECESSION > c)",
        "Substrate growth"
    )

    # Two galaxies separated by D cells
    # Hubble law: v_recession = H₀ × D
    # At large D, v_recession > c

    d_initial = VDR(1000000)  # initial separation (cells)

    # Hubble rate: new cells per existing cell per tick
    # Tiny number — represents expansion rate
    h_rate = VDR(1, 10000)  # 1 new cell per 10,000 existing cells per tick

    # Recession velocity = H × D
    v_recession = h_rate * d_initial
    print(export("Galaxy separation (cells)", d_initial))
    print(export("Expansion rate (new cells / cell / tick)", h_rate))
    print(export("Recession velocity (cells/tick)", v_recession))
    print(export("Recession velocity / c", v_recession / C_SUBSTRATE))

    superluminal = v_recession.to_fraction() > C_SUBSTRATE.to_fraction()
    print(f"  Recession exceeds c: {superluminal}")

    # Each galaxy's actual motion through the DAG
    galaxy_speed = VDR(1, 1000)  # local peculiar velocity, << c
    print(export("Each galaxy local speed (cells/tick)", galaxy_speed))
    print(export("Galaxy speed / c", galaxy_speed / C_SUBSTRATE))

    # New cells created between them per tick
    new_cells_per_tick = h_rate * d_initial
    print(export("New cells created per tick", new_cells_per_tick))

    # Photon trying to cross the gap
    photon_advance = C_SUBSTRATE  # 1 cell/tick toward other galaxy
    net_closing_rate = photon_advance - new_cells_per_tick
    print(export("Photon advance (cells/tick)", photon_advance))
    print(export("New cells per tick in gap", new_cells_per_tick))
    print(export("Net closing rate (cells/tick)", net_closing_rate))

    horizon = net_closing_rate.to_fraction() <= 0
    print(f"  Beyond cosmic horizon: {horizon}")

    if horizon:
        print("  Photon cannot reach distant galaxy.")
        print("  Graph growth exceeds photon advance rate.")
    else:
        print("  Photon will eventually arrive.")

    print()
    print("  No galaxy moves through the DAG at > c.")
    print("  The DAG itself grows between them.")
    print("  Recession velocity measures graph growth, not soliton motion.")

    divider()


# ════════════════════════════════════════════════════════════════
# 8. Loaded Chain Displacement
# ════════════════════════════════════════════════════════════════

def model_loaded_chain():
    header(
        "8. LOADED CHAIN DISPLACEMENT (ENTANGLED MEDIUM)",
        "Pre-loaded state displacement"
    )

    # Chain of N solitons, each sharing bilateral channels
    n_chain = VDR(100)

    # Each soliton's remainder budget
    r_budget = ONE  # normalised per PCTRM

    # Each bilateral channel costs E per tick
    e_cost = E_CHANNEL
    print(export("Chain length (solitons)", n_chain))
    print(export("Remainder budget per soliton (R)", r_budget))
    print(export("Channel cost per channel (E = 1/2π)", e_cost))

    # Channels per soliton in the chain: 2 (left + right neighbour)
    channels_per_soliton = TWO
    total_channel_cost = channels_per_soliton * e_cost
    remaining_budget = r_budget - total_channel_cost

    print(export("Channels per soliton (chain)", channels_per_soliton))
    print(export("Total channel cost per soliton", total_channel_cost))
    print(export("Remaining budget after channels", remaining_budget))

    # Photon hits tail at tick T
    # Tail absorbs photon (channel-sharing merger)
    # Displacement propagates: head emits at tick T
    displacement_ticks = ZERO  # displacement is instantaneous
    print(export("Displacement time (ticks)", displacement_ticks))

    # Information propagation: 1 channel per tick through chain
    info_propagation_ticks = n_chain - ONE
    print(export("Information propagation time (ticks)", info_propagation_ticks))

    # What the emitted photon carries
    info_from_incoming = ZERO  # none — pre-loaded state only
    info_from_setup = ONE  # full correlation from setup
    print(export("Info from incoming photon in emission", info_from_incoming))
    print(export("Info from setup in emission", info_from_setup))

    # Apparent speed of displacement
    chain_length_cells = n_chain * VDR(100)  # representative spacing
    if displacement_ticks == ZERO:
        print("  Apparent displacement speed: undefined (simultaneous)")
    else:
        apparent_v = chain_length_cells / displacement_ticks
        print(export("Apparent displacement speed", apparent_v))

    # Actual information speed: 1 channel per tick through the chain
    # Each channel is one DAG edge. One edge per tick. Always.
    # Euclidean distance between solitons is irrelevant to channel speed.
    info_speed_channels = ONE  # 1 channel per tick
    print(export("Information speed (channels/tick)", info_speed_channels))

    # Total information transit: N-1 channels at 1 channel/tick
    print(export("Information transit (ticks)", info_propagation_ticks))

    # No Euclidean speed computed — that conflates graph and Euclidean metrics.
    # The channel is 1 DAG edge. The edge spans 100 Euclidean cells.
    # The information crosses 1 edge in 1 tick, not 100 cells in 1 tick.
    # This IS graph-Euclidean asymmetry — same mechanism as EPR/Bell (model 1).
    soliton_spacing = chain_length_cells / n_chain
    print(export("Soliton spacing (Euclidean cells)", soliton_spacing))
    print(export("Channel length (DAG edges)", ONE))
    print("  Graph-Euclidean asymmetry: 1 edge spans many cells.")
    print("  Information speed is 1 edge/tick, not spacing/tick.")

    print()
    print("  Displacement carries pre-loaded state, not incoming info.")
    print("  Information propagates at ≤ c through the chain.")
    print("  No-signalling theorem: mechanical consequence of")
    print("  symmetric channel structure + pre-loaded states.")

    divider()


# ════════════════════════════════════════════════════════════════
# Summary: The Four Mechanisms
# ════════════════════════════════════════════════════════════════

def model_summary():
    print()
    print("═" * 72)
    print("  SUMMARY: FOUR MECHANISMS, ONE INVARIANT")
    print("═" * 72)
    print()

    mechanisms = [
        ("Graph-Euclidean asymmetry",
         "DAG path shorter than Euclidean distance",
         ["1. EPR/Bell correlations",
          "3. Quantum tunnelling (Hartman)"]),
        ("Pre-loaded state displacement",
         "Medium's pre-established channels reshape/displace signals",
         ["2. Anomalous dispersion (group velocity > c)",
          "5. Slow/stopped light (group velocity << c)",
          "6. Cherenkov radiation (particle > c/n)",
          "8. Loaded chain (correlation without information)"]),
        ("Coordinate label motion",
         "Mathematical surface sweeps across substrate objects",
         ["4. Phase velocity > c"]),
        ("Substrate growth",
         "DAG creates new cells between solitons",
         ["7. Cosmic expansion (recession > c)"]),
    ]

    for name, description, examples in mechanisms:
        print(f"  {name}")
        print(f"    {description}")
        for ex in examples:
            print(f"      • {ex}")
        print()

    print("  The invariant across all eight phenomena:")
    print(export("    Substrate speed (cells/tick)", C_SUBSTRATE))
    print(export("    Maximum soliton speed (cells/tick)", C_SUBSTRATE))
    print(export("    Channel propagation (edges/tick)", C_SUBSTRATE))
    print()
    print("  The DAG computes one cell per tick.")
    print("  The next cell does not exist until computed.")
    print("  Nothing within the DAG exceeds the DAG's computation rate.")
    print()

    # Channel budget reminder
    max_channels = VDR(6)
    rsa_required = VDR(4098)
    gap = rsa_required / max_channels
    print("  Connection to entanglement ceiling:")
    print(export("    Max bilateral channels per qubit", max_channels))
    print(export("    RSA-2048 requires", rsa_required))
    print(export("    Gap", gap))
    print("    The same substrate that prevents superluminal signalling")
    print("    prevents large-scale entanglement.")
    print("    Both limits arise from the DAG's finite per-tick budget.")

    print()
    print("═" * 72)
    print("  All computation VDR exact arithmetic. Zero floats.")
    print("═" * 72)


# ════════════════════════════════════════════════════════════════
# Main
# ════════════════════════════════════════════════════════════════

def main():
    print("═" * 72)
    print("  PCTRM SUPERLUMINAL PHENOMENA")
    print("  Mechanical Explanations via VDR Exact Arithmetic")
    print("═" * 72)

    model_epr_bell()
    model_anomalous_dispersion()
    model_quantum_tunnelling()
    model_phase_velocity()
    model_slow_light()
    model_cherenkov()
    model_cosmic_expansion()
    model_loaded_chain()
    model_summary()


if __name__ == "__main__":
    main()

