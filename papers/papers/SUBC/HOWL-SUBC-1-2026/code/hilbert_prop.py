# hilbert_prop.py
# Full Hilbert space electron propagation
# Joint state vector over all electrons
# Gates operate as tensor product operators on the full space

from vdr import VDR
from vdr.linalg import Vec, Mat
from vdr.math.transcendental import sqrt_newton
from vdr.math.number_theory import vdr_pow
from substrate_sim_01 import HexLattice, FLOOR, COST_U1, COST_SU2, COST_SU3

# Exact trig
SQRT2 = sqrt_newton(VDR(2), depth=7)
COS_PI8 = sqrt_newton((VDR(2) + SQRT2) / VDR(4), depth=7)
SIN_PI8 = sqrt_newton((VDR(2) - SQRT2) / VDR(4), depth=7)
COS_PI4 = sqrt_newton(VDR(1, 2), depth=7)
SIN_PI4 = COS_PI4
COS_3PI8 = SIN_PI8
SIN_3PI8 = COS_PI8


class JointState:
    """
    Joint quantum state of N electrons in the full Hilbert space.

    Each electron has a 2D state space (real, imaginary amplitude).
    N electrons: 2^N dimensional Hilbert space.
    State vector has 2^N complex components, stored as 2^(N+1) reals.

    Basis ordering: each electron contributes one bit.
    Bit = 0: electron in "real" basis state.
    Bit = 1: electron in "imaginary" basis state.

    For N=2: |00>, |01>, |10>, |11> = 4 basis states.
    For N=3: 8 basis states.
    For N=4: 16 basis states.

    Each basis state has a complex amplitude (re, im).
    Total storage: 2^N pairs of VDR.
    """

    def __init__(self, n_electrons):
        self.n = n_electrons
        self.dim = 1
        for _ in range(n_electrons):
            self.dim = self.dim * 2       # 2^N, computed as int
        # State: list of (re, im) pairs, one per basis state
        # Initialize to |00...0> = all electrons in real state
        self.amps_re = [VDR(0)] * self.dim
        self.amps_im = [VDR(0)] * self.dim
        self.amps_re[0] = VDR(1)          # |00...0> has amplitude 1

    def norm(self):
        """Sum of |amplitude|^2 over all basis states."""
        total = VDR(0)
        for i in range(self.dim):
            total = total + self.amps_re[i] * self.amps_re[i]
            total = total + self.amps_im[i] * self.amps_im[i]
        return total

    def prob(self, electron_idx):
        """
        Marginal probability that electron_idx is in |1> (imaginary basis).
        Sum |amp|^2 over all basis states where bit electron_idx is 1.
        """
        total = VDR(0)
        for i in range(self.dim):
            if (i >> electron_idx) & 1:
                total = total + self.amps_re[i] * self.amps_re[i]
                total = total + self.amps_im[i] * self.amps_im[i]
        return total

    def apply_gate(self, idx_a, idx_b, cos_h, sin_h):
        """
        Apply a tangle gate between electrons idx_a and idx_b.

        The gate is a rotation in the 2-electron subspace:
            |00> ->  cos|00> + sin|11>
            |01> ->  cos|01> + sin|10>
            |10> -> -sin|01> + cos|10>
            |11> -> -sin|00> + cos|11>

        Applied to every pair of basis states that differ only
        in bits idx_a and idx_b.
        """
        new_re = list(self.amps_re)
        new_im = list(self.amps_im)

        # Iterate over all basis states in groups of 4
        # (the 4 combinations of bits idx_a, idx_b)
        visited = set()

        for i in range(self.dim):
            if i in visited:
                continue

            # Find the four basis states in the (idx_a, idx_b) subspace
            bit_a = (i >> idx_a) & 1
            bit_b = (i >> idx_b) & 1

            # Base index: clear both bits
            base = i & ~(1 << idx_a) & ~(1 << idx_b)

            # Four indices
            i00 = base
            i01 = base | (1 << idx_b)
            i10 = base | (1 << idx_a)
            i11 = base | (1 << idx_a) | (1 << idx_b)

            visited.add(i00)
            visited.add(i01)
            visited.add(i10)
            visited.add(i11)

            # Read current amplitudes
            re00, im00 = self.amps_re[i00], self.amps_im[i00]
            re01, im01 = self.amps_re[i01], self.amps_im[i01]
            re10, im10 = self.amps_re[i10], self.amps_im[i10]
            re11, im11 = self.amps_re[i11], self.amps_im[i11]

            # Apply rotation: mix |00> <-> |11> and |01> <-> |10>
            # |00>' = cos|00> + sin|11>
            new_re[i00] = cos_h * re00 + sin_h * re11
            new_im[i00] = cos_h * im00 + sin_h * im11

            # |11>' = -sin|00> + cos|11>
            new_re[i11] = cos_h * re11 - sin_h * re00
            new_im[i11] = cos_h * im11 - sin_h * im00

            # |01>' = cos|01> + sin|10>
            new_re[i01] = cos_h * re01 + sin_h * re10
            new_im[i01] = cos_h * im01 + sin_h * im10

            # |10>' = -sin|01> + cos|10>
            new_re[i10] = cos_h * re10 - sin_h * re01
            new_im[i10] = cos_h * im10 - sin_h * im01

        self.amps_re = new_re
        self.amps_im = new_im

    def print_state(self, names=None):
        """Print all nonzero amplitudes."""
        for i in range(self.dim):
            re = self.amps_re[i]
            im = self.amps_im[i]
            prob = re * re + im * im
            if abs(prob.to_float()) > 1e-30:
                bits = format(i, f'0{self.n}b')
                if names:
                    label = ''.join(names[j] if bits[self.n - 1 - j] == '1' else '.'
                                   for j in range(self.n))
                else:
                    label = bits
                print(f"    |{label}> amp=({re.to_float():.6f}, {im.to_float():.6f}) prob={prob.to_float():.6f}")


class PathElectron:
    """Electron with a path through the lattice. No quantum state — that lives in JointState."""

    def __init__(self, name, idx, path):
        self.name = name
        self.idx = idx            # index in JointState
        self.path = path
        self.tick = 0

    @property
    def coord(self):
        if self.tick < len(self.path):
            return self.path[self.tick]
        return self.path[-1]

    @property
    def finished(self):
        return self.tick >= len(self.path) - 1

    def advance(self):
        if not self.finished:
            self.tick += 1


def propagate_hilbert(electrons, state, gate_sites, gate_params):
    """
    Propagate all electrons through lattice with full Hilbert space gates.

    electrons: list of PathElectron
    state: JointState
    gate_sites: set of (q, r) coordinates
    gate_params: dict mapping tangle_cost -> (cos_half, sin_half)
                 or single (cos_half, sin_half, cost) tuple for uniform gates
    """
    max_ticks = max(len(e.path) for e in electrons)

    cos_h, sin_h, cost = gate_params

    print(f"  Propagating {len(electrons)} electrons for {max_ticks} ticks")
    print(f"  Hilbert space dimension: {state.dim}")
    print()

    for tick in range(max_ticks):
        # Find electrons at gate sites
        at_gate = {}
        for e in electrons:
            if e.coord in gate_sites:
                if e.coord not in at_gate:
                    at_gate[e.coord] = []
                at_gate[e.coord].append(e)

        # Apply gates where two electrons share a gate site
        for coord, group in at_gate.items():
            if len(group) == 2:
                a, b = group[0], group[1]
                state.apply_gate(a.idx, b.idx, cos_h, sin_h)
                print(f"  Tick {tick}: GATE at {coord} between {a.name} and {b.name}")

                # Print state after gate
                norm = state.norm()
                print(f"    Norm: {norm.to_float():.10f}")

        # Advance all
        for e in electrons:
            e.advance()

    return state


# --- Experiments ---

def experiment_sequential_hilbert():
    """
    Same as experiment 4 but with full Hilbert space.
    Norm must be conserved exactly.
    """
    print("=== Experiment 7: Sequential Gates (Hilbert Space) ===\n")

    # 4 electrons: A, B, C, D
    state = JointState(4)

    # Paths — same as experiment 4
    path_a = [(-5, 0), (-4, 0), (-3, 0), (-2, 0), (-1, 0),
              (0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0)]
    path_b = [(-3, 1), (-3, 1), (-3, 1), (-2, 0), (-1, -1),
              (-1, -1), (-1, -1), (-1, -1), (-1, -1), (-1, -1), (-1, -1)]
    path_c = [(-1, 1), (-1, 1), (-1, 1), (-1, 1), (-1, 1),
              (0, 0), (1, -1), (1, -1), (1, -1), (1, -1), (1, -1)]
    path_d = [(1, 1), (1, 1), (1, 1), (1, 1), (1, 1),
              (1, 1), (1, 1), (2, 0), (3, -1), (3, -1), (3, -1)]

    electrons = [
        PathElectron("A", 0, path_a),
        PathElectron("B", 1, path_b),
        PathElectron("C", 2, path_c),
        PathElectron("D", 3, path_d),
    ]

    gate_sites = {(-2, 0), (0, 0), (2, 0)}
    gate_params = (COS_PI8, SIN_PI8, FLOOR)

    print(f"  Initial norm: {state.norm().to_float():.6f}")
    print("  Initial state:")
    state.print_state(["A", "B", "C", "D"])
    print()

    state = propagate_hilbert(electrons, state, gate_sites, gate_params)

    print()
    print("  Final state:")
    state.print_state(["A", "B", "C", "D"])
    print()

    norm_final = state.norm()
    norm_diff = (norm_final - VDR(1)).to_float()
    print(f"  Final norm: {norm_final.to_float():.10f}")
    print(f"  Norm difference from 1: {norm_diff:.2e}")
    print(f"  Norm conserved (<1e-30): {abs(norm_diff) < 1e-30}")
    print()

    print("=== Experiment 7 Complete ===\n")


def experiment_two_gate_hilbert():
    """
    Minimal test: 2 electrons, 1 gate.
    Must match experiment 3 results exactly.
    """
    print("=== Experiment 8: Two Electrons Single Gate (Hilbert Space) ===\n")

    state = JointState(2)

    path_a = [(-3, 0), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (3, 0)]
    path_b = [(-1, 1), (-1, 1), (-1, 1), (0, 0), (1, -1), (1, -1), (1, -1)]

    electrons = [
        PathElectron("A", 0, path_a),
        PathElectron("B", 1, path_b),
    ]

    gate_sites = {(0, 0)}
    gate_params = (COS_PI8, SIN_PI8, FLOOR)

    print(f"  Initial norm: {state.norm().to_float():.6f}")
    print("  Initial state:")
    state.print_state(["A", "B"])
    print()

    state = propagate_hilbert(electrons, state, gate_sites, gate_params)

    print()
    print("  Final state:")
    state.print_state(["A", "B"])
    print()

    norm_final = state.norm()
    norm_diff = (norm_final - VDR(1)).to_float()
    print(f"  Final norm: {norm_final.to_float():.10f}")
    print(f"  Norm difference from 1: {norm_diff:.2e}")
    print(f"  Norm conserved (<1e-30): {abs(norm_diff) < 1e-30}")
    print()

    print("=== Experiment 8 Complete ===\n")


def experiment_three_strengths_hilbert():
    """
    Three different gate strengths in Hilbert space.
    """
    print("=== Experiment 9: Three Gate Strengths (Hilbert Space) ===\n")

    gates = [
        ("U(1)",  COST_U1,  COS_PI8,  SIN_PI8),
        ("SU(2)", COST_SU2, COS_PI4,  SIN_PI4),
        ("SU(3)", COST_SU3, COS_3PI8, SIN_3PI8),
    ]

    for name, cost, cos_h, sin_h in gates:
        state = JointState(2)
        state.apply_gate(0, 1, cos_h, sin_h)

        norm = state.norm()
        norm_diff = (norm - VDR(1)).to_float()

        print(f"  {name} gate (cost={cost.to_float():.6f}):")
        state.print_state(["A", "B"])
        print(f"    Norm: {norm.to_float():.10f} (diff: {norm_diff:.2e})")
        print()

    print("=== Experiment 9 Complete ===\n")


if __name__ == "__main__":
    experiment_two_gate_hilbert()
    experiment_sequential_hilbert()
    experiment_three_strengths_hilbert()
    