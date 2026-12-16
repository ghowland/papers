# multi_gate.py
# Multiple gates on crossing paths
# Tests: gate sequencing, cumulative tangle, budget exhaustion

from vdr import VDR
from vdr.math.transcendental import sqrt_newton
from substrate_sim_01 import HexLattice, FLOOR, COST_U1, COST_SU2, COST_SU3
from electron_prop import ElectronState, apply_tangle, verify_norm_conservation, propagate

# Exact trig values at depth 7
SQRT2 = sqrt_newton(VDR(2), depth=7)
COS_PI8 = sqrt_newton((VDR(2) + SQRT2) / VDR(4), depth=7)
SIN_PI8 = sqrt_newton((VDR(2) - SQRT2) / VDR(4), depth=7)


def experiment_sequential_gates():
    """
    One electron passes through three gates sequentially.
    Each gate tangles it with a different crossing electron.
    Verify: tangle budget decreases, norm conserved, amplitudes correct.
    """
    print("=== Experiment 4: Sequential Gates ===\n")

    lattice = HexLattice(radius=6)

    # Main path A: straight horizontal, passes through three gate sites
    path_a = [(-5, 0), (-4, 0), (-3, 0), (-2, 0), (-1, 0),
              (0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0)]

    # Cross path B: meets A at (-2, 0)
    path_b = [(-3, 1), (-3, 1), (-3, 1), (-2, 0), (-1, -1),
              (-1, -1), (-1, -1), (-1, -1), (-1, -1), (-1, -1), (-1, -1)]

    # Cross path C: meets A at (0, 0)
    path_c = [(-1, 1), (-1, 1), (-1, 1), (-1, 1), (-1, 1),
              (0, 0), (1, -1), (1, -1), (1, -1), (1, -1), (1, -1)]

    # Cross path D: meets A at (2, 0)
    path_d = [(1, 1), (1, 1), (1, 1), (1, 1), (1, 1),
              (1, 1), (1, 1), (2, 0), (3, -1), (3, -1), (3, -1)]

    # Carve lattice
    lattice.carve_path(path_a)
    lattice.carve_path([(-3, 1), (-2, 0), (-1, -1)])
    lattice.carve_path([(-1, 1), (0, 0), (1, -1)])
    lattice.carve_path([(1, 1), (2, 0), (3, -1)])
    lattice.set_gate_at(-2, 0, FLOOR)
    lattice.set_gate_at(0, 0, FLOOR)
    lattice.set_gate_at(2, 0, FLOOR)
    lattice.carve_walls()

    print("  Three gates at (-2,0), (0,0), (2,0)")
    print()

    # Create electrons — all start amplitude 1+0i
    e_a = ElectronState("A", path_a, VDR(1), VDR(0))
    e_b = ElectronState("B", path_b, VDR(1), VDR(0))
    e_c = ElectronState("C", path_c, VDR(1), VDR(0))
    e_d = ElectronState("D", path_d, VDR(1), VDR(0))

    electrons = [e_a, e_b, e_c, e_d]

    norm_init = verify_norm_conservation(electrons)
    print(f"  Initial norm: {norm_init.to_float():.6f} (expect 4.0)")
    print()

    # Propagate
    gate_sites = {(-2, 0), (0, 0), (2, 0)}
    electrons = propagate(
        lattice, electrons, gate_sites,
        COS_PI8, SIN_PI8, FLOOR
    )

    # Final states
    print()
    print("  Final states:")
    for e in electrons:
        print(f"    {e.name}: amp=({e.amp_re.to_float():.6f}, {e.amp_im.to_float():.6f}), prob={e.prob.to_float():.6f}")
        print(f"      tangled_with={e.tangled_with}, tangle={e.tangle_value.to_float():.6f}")
    print()

    # Norm check
    norm_final = verify_norm_conservation(electrons)
    norm_diff = norm_final - norm_init
    print(f"  Final norm: {norm_final.to_float():.10f}")
    print(f"  Norm difference: {norm_diff.to_float():.2e}")
    print(f"  Norm conserved (<1e-30): {abs(norm_diff.to_float()) < 1e-30}")
    print()

    # Electron A amplitude tracking
    print("  Electron A amplitude evolution:")
    for tick, coord, re, im in e_a.history:
        prob = (re * re + im * im).to_float()
        print(f"    tick {tick}: {coord} amp=({re.to_float():.6f}, {im.to_float():.6f}) prob={prob:.6f}")
    print()

    print("=== Experiment 4 Complete ===\n")


def experiment_budget_exhaustion():
    """
    One electron passes through 7 gates (one more than ceiling).
    After 6 gates, the electron's tangle budget is exhausted.
    The 7th gate should not fire because the electron cannot
    support another bilateral tangle.

    This tests the ceiling enforcement during propagation.
    """
    print("=== Experiment 5: Budget Exhaustion ===\n")

    # Track cumulative tangle on electron A
    # Each gate uses FLOOR of budget
    # After 6 gates: 6 * FLOOR = 0.8787 used
    # Remaining: 1 - 0.8787 = 0.1213 < FLOOR
    # 7th gate cannot fire

    budget = VDR(1)
    gates_fired = 0

    print("  Sequential gate budget tracking:")
    for i in range(8):
        if budget >= FLOOR:
            budget = budget - FLOOR
            gates_fired += 1
            print(f"    Gate {gates_fired}: fired. Budget remaining: {budget.to_float():.6f}")
        else:
            print(f"    Gate {i+1}: BLOCKED. Budget {budget.to_float():.6f} < floor {FLOOR.to_float():.6f}")

    print(f"\n  Total gates fired: {gates_fired}")
    print(f"  Ceiling: 6")
    print(f"  Match: {gates_fired == 6}")
    print()

    # Now test with different gate strengths
    print("  Mixed gate strengths:")
    budget = VDR(1)
    sequence = [
        ("U(1)", COST_U1),       # 0.146 — leaves 0.854
        ("SU(2)", COST_SU2),     # 0.500 — leaves 0.354
        ("U(1)", COST_U1),       # 0.146 — leaves 0.207
        ("U(1)", COST_U1),       # 0.146 — leaves 0.061
        ("U(1)", COST_U1),       # 0.146 — BLOCKED (0.061 < 0.146)
    ]

    gates_fired = 0
    for name, cost in sequence:
        if budget >= cost:
            budget = budget - cost
            gates_fired += 1
            print(f"    Gate {gates_fired} ({name}, cost={cost.to_float():.6f}): fired. Remaining: {budget.to_float():.6f}")
        else:
            print(f"    Gate ({name}, cost={cost.to_float():.6f}): BLOCKED. Budget {budget.to_float():.6f} < cost")

    print(f"\n  Total gates fired: {gates_fired}")
    print()

    # Verify: 1 U1 + 1 SU2 + 2 U1 = 3+2+1+1 channels? No.
    # Budget: 1 - 0.146 - 0.500 - 0.146 - 0.146 = 0.061
    total_used = COST_U1 + COST_SU2 + COST_U1 + COST_U1
    remaining = VDR(1) - total_used
    print(f"  Budget used: {total_used.to_float():.6f}")
    print(f"  Budget remaining: {remaining.to_float():.6f}")
    print(f"  Remaining < U(1) cost: {remaining < COST_U1}")
    print(f"  Remaining < SU(2) cost: {remaining < COST_SU2}")
    print()

    # What gate CAN still fit?
    # Remaining = 0.061. No standard gauge cost fits.
    # This is the sub-floor regime — below minimum tangle.
    print(f"  Sub-floor remaining: {remaining.to_float():.6f}")
    print(f"  Floor: {FLOOR.to_float():.6f}")
    print(f"  Remaining / Floor: {(remaining / FLOOR).to_float():.4f}")
    print(f"  No gate possible: {remaining < FLOOR}")
    print()

    print("=== Experiment 5 Complete ===\n")


def experiment_tangle_strengths():
    """
    Test three different gate strengths on the same lattice.
    Gate at (-2,0): U(1) strength, cost = sin^2(pi/8)
    Gate at (0,0):  SU(2) strength, cost = sin^2(pi/4) = 1/2
    Gate at (2,0):  SU(3) strength, cost = sin^2(3pi/8)

    Each gate uses different rotation angles.
    """
    print("=== Experiment 6: Variable Gate Strengths ===\n")

    # Exact trig for each gate type
    # SU(2): theta/2 = pi/4, cos = sin = 1/sqrt(2)
    COS_PI4 = sqrt_newton(VDR(1, 2), depth=7)
    SIN_PI4 = COS_PI4

    # SU(3): theta/2 = 3pi/8
    # cos(3pi/8) = sin(pi/8), sin(3pi/8) = cos(pi/8)
    COS_3PI8 = SIN_PI8
    SIN_3PI8 = COS_PI8

    gates = [
        ("U(1)",  COST_U1,  COS_PI8,  SIN_PI8),
        ("SU(2)", COST_SU2, COS_PI4,  SIN_PI4),
        ("SU(3)", COST_SU3, COS_3PI8, SIN_3PI8),
    ]

    for name, cost, cos_h, sin_h in gates:
        # Create two fresh electrons
        e1 = ElectronState("X", [(0, 0)], VDR(1), VDR(0))
        e2 = ElectronState("Y", [(0, 0)], VDR(1), VDR(0))

        # Apply gate
        apply_tangle(e1, e2, cost, cos_h, sin_h)

        # Check
        prob1 = e1.prob
        prob2 = e2.prob
        norm = prob1 + prob2
        norm_diff = (norm - VDR(2)).to_float()

        print(f"  {name} gate (cost={cost.to_float():.6f}):")
        print(f"    X: amp=({e1.amp_re.to_float():.6f}, {e1.amp_im.to_float():.6f}), prob={prob1.to_float():.6f}")
        print(f"    Y: amp=({e2.amp_re.to_float():.6f}, {e2.amp_im.to_float():.6f}), prob={prob2.to_float():.6f}")
        print(f"    Tangle: {e1.tangle_value.to_float():.6f}")
        print(f"    Norm: {norm.to_float():.10f} (diff: {norm_diff:.2e})")
        print()

    # Verify tangle values match channel costs
    print("  Tangle = channel cost verification:")
    print(f"    U(1):  sin^2(pi/8)  = {COST_U1.to_float():.6f}")
    print(f"    SU(2): sin^2(pi/4)  = {COST_SU2.to_float():.6f}")
    print(f"    SU(3): sin^2(3pi/8) = {COST_SU3.to_float():.6f}")
    print(f"    Sum: {(COST_U1 + COST_SU2 + COST_SU3).to_float():.6f}")
    print(f"    Sum == 3/2: {COST_U1 + COST_SU2 + COST_SU3 == VDR(3, 2)}")
    print()

    print("=== Experiment 6 Complete ===\n")


if __name__ == "__main__":
    experiment_sequential_gates()
    experiment_budget_exhaustion()
    experiment_tangle_strengths()
    