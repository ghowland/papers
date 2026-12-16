# electron_prop.py
# Electron propagation on substrate lattice
# One electron per path, one site per tick, tangle at gates

from vdr import VDR
from vdr.linalg import Vec

class ElectronState:
    """State of one electron propagating through the lattice."""

    def __init__(self, name, path, amplitude_real, amplitude_imag):
        """
        name: identifier string
        path: list of (q, r) coordinates the electron follows
        amplitude_real: VDR, real part of quantum amplitude
        amplitude_imag: VDR, imaginary part of quantum amplitude
        """
        self.name = name
        self.path = path
        self.tick = 0                     # current tick (position index)
        self.amp_re = amplitude_real
        self.amp_im = amplitude_imag
        self.tangled_with = None          # name of entangled partner
        self.tangle_value = VDR(0)        # bilateral tangle strength
        self.history = []                 # list of (tick, coord, amp_re, amp_im)

    @property
    def coord(self):
        """Current lattice coordinate."""
        if self.tick < len(self.path):
            return self.path[self.tick]
        return self.path[-1]              # stay at end

    @property
    def prob(self):
        """Born rule: |amplitude|^2."""
        return self.amp_re * self.amp_re + self.amp_im * self.amp_im

    @property
    def finished(self):
        """True when electron has reached end of path."""
        return self.tick >= len(self.path) - 1

    def record(self):
        """Save current state to history."""
        self.history.append((
            self.tick,
            self.coord,
            self.amp_re,
            self.amp_im,
        ))

    def advance(self):
        """Move one site along path. One tick."""
        self.record()
        if not self.finished:
            self.tick += 1


def apply_tangle(electron_a, electron_b, tangle_value, cos_half, sin_half):
    """
    Apply tangle gate when two electrons share a site.

    The gate is a controlled rotation parameterized by the tangle value.
    tangle_value: sin^2(theta/2) of the rotation angle.
    cos_half, sin_half: exact cos(theta/2) and sin(theta/2).

    For minimum tangle (sin^2(pi/8)):
        theta/2 = pi/8
        cos_half = cos(pi/8)
        sin_half = sin(pi/8)

    The operation on the two-electron state:
        |a'_re> = cos * a_re - sin * b_im
        |a'_im> = cos * a_im + sin * b_re
        |b'_re> = cos * b_re + sin * a_im
        |b'_im> = cos * b_im - sin * a_re

    This is a rotation in the joint state space that creates
    bilateral tangle of magnitude sin^2(theta/2).
    """
    a_re = electron_a.amp_re
    a_im = electron_a.amp_im
    b_re = electron_b.amp_re
    b_im = electron_b.amp_im

    # Apply rotation
    electron_a.amp_re = cos_half * a_re - sin_half * b_im
    electron_a.amp_im = cos_half * a_im + sin_half * b_re
    electron_b.amp_re = cos_half * b_re + sin_half * a_im
    electron_b.amp_im = cos_half * b_im - sin_half * a_re

    # Record tangle
    electron_a.tangled_with = electron_b.name
    electron_a.tangle_value = tangle_value
    electron_b.tangled_with = electron_a.name
    electron_b.tangle_value = tangle_value


def verify_norm_conservation(electrons):
    """Total probability must equal number of electrons."""
    total = VDR(0)
    for e in electrons:
        total = total + e.prob
    return total


def propagate(lattice, electrons, gate_sites, cos_half, sin_half, tangle_value):
    """
    Run full propagation of all electrons through the lattice.

    lattice: HexLattice with paths and gates carved
    electrons: list of ElectronState objects
    gate_sites: set of (q, r) coordinates where gates are
    cos_half, sin_half: exact trig values for the gate rotation
    tangle_value: sin^2(theta/2) for the gate

    Returns: list of electrons after propagation complete
    """
    # Find max path length
    max_ticks = max(len(e.path) for e in electrons)

    print(f"  Propagating {len(electrons)} electrons for {max_ticks} ticks\n")

    for tick in range(max_ticks):
        # Check for gate interactions: electrons at same site
        coords = {}
        for e in electrons:
            c = e.coord
            if c not in coords:
                coords[c] = []
            coords[c].append(e)

        # Apply tangle at gate sites
        for coord, group in coords.items():
            if coord in gate_sites and len(group) == 2:
                apply_tangle(group[0], group[1], tangle_value, cos_half, sin_half)
                print(f"  Tick {tick}: GATE at {coord}")
                print(f"    {group[0].name}: amp = ({group[0].amp_re.to_float():.6f}, {group[0].amp_im.to_float():.6f})")
                print(f"    {group[1].name}: amp = ({group[1].amp_re.to_float():.6f}, {group[1].amp_im.to_float():.6f})")

        # Verify norm conservation
        norm = verify_norm_conservation(electrons)
        norm_ok = norm == VDR(len(electrons))

        # Advance all electrons
        for e in electrons:
            e.advance()

    return electrons


# --- Experiment 3: Propagation with gate ---

def experiment_propagation():
    """
    Two electrons propagate along paths, meet at a gate,
    tangle, then continue. Verify norm conservation throughout.
    """
    from substrate_sim_01 import HexLattice, FLOOR, COST_U1

    # Use exact sin(pi/8) and cos(pi/8)
    from vdr.math.transcendental import sqrt_newton
    SQRT2 = sqrt_newton(VDR(2), depth=7)

    # cos(pi/8) = sqrt((2+sqrt2)/4) = sqrt(2+sqrt2) / 2
    # sin(pi/8) = sqrt((2-sqrt2)/4) = sqrt(2-sqrt2) / 2
    cos_half = sqrt_newton((VDR(2) + SQRT2) / VDR(4), depth=7)
    sin_half = sqrt_newton((VDR(2) - SQRT2) / VDR(4), depth=7)

    # Verify sin^2 + cos^2 = 1
    trig_check = cos_half * cos_half + sin_half * sin_half
    print("=== Experiment 3: Electron Propagation ===\n")
    print(f"  cos(pi/8) = {cos_half.to_float():.6f}")
    print(f"  sin(pi/8) = {sin_half.to_float():.6f}")
    print(f"  cos^2 + sin^2 = {trig_check.to_float():.10f}")
    print(f"  sin^2(pi/8) = {(sin_half * sin_half).to_float():.6f}")
    print(f"  FLOOR = {FLOOR.to_float():.6f}")
    print()

    # Build lattice
    lattice = HexLattice(radius=4)

    # Path A: left to right through (0,0)
    path_a_coords = [(-3, 0), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (3, 0)]

    # Path B: approaches (0,0) from offset, same length
    # Pad with wait at start so both arrive at gate simultaneously
    path_b_coords = [(-1, 1), (-1, 1), (-1, 1), (0, 0), (1, -1), (1, -1), (1, -1)]

    lattice.carve_path(path_a_coords)
    lattice.carve_path([(-1, 1), (0, 0), (1, -1)])
    lattice.set_gate_at(0, 0, FLOOR)
    lattice.carve_walls()

    # Create electrons
    # Electron A: amplitude 1+0i (fully real)
    # Electron B: amplitude 1+0i (fully real)
    e_a = ElectronState("A", path_a_coords, VDR(1), VDR(0))
    e_b = ElectronState("B", path_b_coords, VDR(1), VDR(0))

    # Initial norm
    norm_init = verify_norm_conservation([e_a, e_b])
    print(f"  Initial norm: {norm_init.to_float():.6f} (expect 2.0)")
    print()

    # Propagate
    gate_sites = {(0, 0)}
    electrons = propagate(
        lattice, [e_a, e_b], gate_sites,
        cos_half, sin_half, FLOOR
    )

    # Final state
    print()
    print("  Final states:")
    for e in electrons:
        print(f"    {e.name}: coord={e.coord}, amp=({e.amp_re.to_float():.6f}, {e.amp_im.to_float():.6f}), prob={e.prob.to_float():.6f}")
        print(f"      tangled_with={e.tangled_with}, tangle={e.tangle_value.to_float():.6f}")
    print()

    # Final norm
    norm_final = verify_norm_conservation(electrons)
    print(f"  Final norm: {norm_final.to_float():.10f}")
    norm_diff = norm_final - norm_init
    print(f"  Norm difference: {norm_diff.to_float():.2e}")
    print(f"  Norm conserved (exact): {norm_init == norm_final}")
    print(f"  Norm conserved (<1e-30): {abs(norm_diff.to_float()) < 1e-30}")
    print()

    # Print history
    print("  Propagation history:")
    for e in electrons:
        print(f"    {e.name}:")
        for tick, coord, re, im in e.history:
            print(f"      tick {tick}: {coord} amp=({re.to_float():.6f}, {im.to_float():.6f})")
    print()

    print("=== Experiment 3 Complete ===\n")


if __name__ == "__main__":
    experiment_propagation()
