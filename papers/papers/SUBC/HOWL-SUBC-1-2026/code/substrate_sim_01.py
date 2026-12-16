# substrate_sim_01.py
# Single-layer hex lattice substrate computing simulator
# Uses VDR exact arithmetic — zero floating-point

from vdr import VDR
from vdr.math.transcendental import PI, sin_series, cos_series
from vdr.math.combinatorics import binom
from vdr.math.graph import dijkstra
from vdr.math.number_theory import vdr_pow

# --- Constants from PCTRM ---

CEILING = VDR(6)                          # max simultaneous tangles
BETA = PI / VDR(4)                        # pi/4, L1/L2 conversion

# Exact channel costs from algebraic identities:
#   sin^2(pi/4) = 1/2
#   sin^2(pi/8) = (2 - sqrt(2)) / 4
#   sin^2(3pi/8) = (2 + sqrt(2)) / 4
#   sin^2(pi/8) + sin^2(3pi/8) = 1 (complementary angles)
#
# For VDR exact arithmetic, use sqrt(2) via Newton iteration.
from vdr.math.transcendental import sqrt_newton
SQRT2 = sqrt_newton(VDR(2), depth=15)

COST_SU2 = VDR(1, 2)                                  # sin^2(pi/4) = 1/2 exact
COST_U1 = (VDR(2) - SQRT2) / VDR(4)                   # sin^2(pi/8) = (2-sqrt2)/4
COST_SU3 = (VDR(2) + SQRT2) / VDR(4)                  # sin^2(3pi/8) = (2+sqrt2)/4
FLOOR = COST_U1                           # minimum tangle per gate

# --- Hex Lattice ---

class Site:
    """One site in the hex lattice."""
    def __init__(self, q, r):
        self.q = q                        # axial coordinate q
        self.r = r                        # axial coordinate r
        self.budget_used = VDR(0)         # tangle budget consumed
        self.state = "open"               # open, wall, path, gate

    @property
    def budget_free(self):
        return VDR(1) - self.budget_used

    @property
    def coord(self):
        return (self.q, self.r)

    def saturate(self):
        """Fill all tangle budget — site becomes wall."""
        self.budget_used = VDR(1)
        self.state = "wall"

    def set_path(self):
        """Mark as path site with full budget available."""
        self.state = "path"

    def set_gate(self, tangle_cost):
        """Reserve tangle budget for gate operation."""
        self.budget_used = VDR(1) - tangle_cost
        self.state = "gate"


def hex_neighbors(q, r):
    """Six neighbors in axial hex coordinates."""
    return [
        (q+1, r), (q-1, r),
        (q, r+1), (q, r-1),
        (q+1, r-1), (q-1, r+1),
    ]


class HexLattice:
    """Single-layer hex lattice for substrate computing."""

    def __init__(self, radius):
        """Create hex lattice with given radius from center."""
        self.sites = {}
        for q in range(-radius, radius+1):
            for r in range(-radius, radius+1):
                if abs(q + r) <= radius:
                    self.sites[(q, r)] = Site(q, r)

    def get(self, q, r):
        return self.sites.get((q, r))

    def neighbors(self, q, r):
        """Return list of adjacent sites that exist in lattice."""
        result = []
        for nq, nr in hex_neighbors(q, r):
            if (nq, nr) in self.sites:
                result.append(self.sites[(nq, nr)])
        return result

    def open_neighbors(self, q, r):
        """Return adjacent sites that are not walls."""
        return [s for s in self.neighbors(q, r)
                if s.state != "wall"]

    def carve_path(self, coords):
        """Mark a sequence of coordinates as path sites."""
        for q, r in coords:
            site = self.get(q, r)
            if site is not None:
                site.set_path()

    def carve_walls(self):
        """Saturate all non-path, non-gate sites."""
        for site in self.sites.values():
            if site.state == "open":
                site.saturate()

    def set_gate_at(self, q, r, tangle_value):
        """Place a gate at coordinate with specific tangle budget."""
        site = self.get(q, r)
        if site is not None:
            site.set_gate(tangle_value)

    def adjacency_graph(self):
        """Build adjacency dict for non-wall sites (for dijkstra)."""
        adj = {}
        for coord, site in self.sites.items():
            if site.state == "wall":
                continue
            edges = []
            for n in self.open_neighbors(*coord):
                # Edge weight = tangle cost to traverse
                edges.append((n.coord, VDR(1)))
            adj[coord] = edges
        return adj

    def print_lattice(self):
        """Print lattice state."""
        qs = sorted(set(q for q, r in self.sites))
        rs = sorted(set(r for q, r in self.sites))
        state_char = {
            "open": ".",
            "wall": "X",
            "path": "O",
            "gate": "G",
        }
        for r in rs:
            offset = " " * abs(r)
            row = offset
            for q in qs:
                site = self.get(q, r)
                if site is not None:
                    row += state_char[site.state] + " "
                else:
                    row += "  "
            print(row)


# --- Experiment 1: Two-path gate ---

def experiment_two_path_gate():
    """
    Create a minimal two-path circuit with one gate intersection.
    Verify tangle budget accounting.
    """
    print("=== Experiment 1: Two-Path Gate ===\n")

    lattice = HexLattice(radius=4)

    # Path A: horizontal through center
    path_a = [(-3, 0), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (3, 0)]

    # Path B: approaches from below, meets at (0,0), exits above
    path_b = [(-2, 2), (-1, 1), (0, 0), (1, -1), (2, -2)]

    # (0,0) is the gate site — shared by both paths
    lattice.carve_path(path_a)
    lattice.carve_path(path_b)

    # Gate at intersection with minimum tangle
    lattice.set_gate_at(0, 0, FLOOR)

    # Wall everything else
    lattice.carve_walls()

    print("Lattice layout:")
    lattice.print_lattice()
    print()

    # Verify budget at gate
    gate = lattice.get(0, 0)
    print(f"Gate site (0,0):")
    print(f"  Budget used:  {gate.budget_used.to_float():.6f}")
    print(f"  Budget free:  {gate.budget_free.to_float():.6f}")
    print(f"  Floor (min tangle): {FLOOR.to_float():.6f}")
    print(f"  Budget free == Floor: {gate.budget_free == FLOOR}")
    print()

    # Verify path sites have full budget
    for coord in [(-2, 0), (1, 0), (-1, 1)]:
        site = lattice.get(*coord)
        print(f"  Path site {coord}: budget_free = {site.budget_free.to_float():.6f}")
    print()

    # Verify wall sites have zero budget
    wall_site = None
    for site in lattice.sites.values():
        if site.state == "wall":
            wall_site = site
            break
    if wall_site:
        print(f"  Wall site {wall_site.coord}: budget_free = {wall_site.budget_free.to_float():.6f}")
    print()

    # Channel costs
    print("Channel costs (sin^2(N*pi/8)):")
    print(f"  U(1)  N=1: {COST_U1.to_float():.6f}")
    print(f"  SU(2) N=2: {COST_SU2.to_float():.6f}")
    print(f"  SU(3) N=3: {COST_SU3.to_float():.6f}")
    print(f"  Sum 3+2+1: {(COST_U1 + COST_SU2 + COST_SU3).to_float():.6f}")
    print(f"  Sum == 3/2: {COST_U1 + COST_SU2 + COST_SU3 == VDR(3, 2)}")
    print()

    # Verify saturation
    total_cost = COST_U1 + COST_SU2 + COST_SU3  # = 1.5 of budget
    print(f"  Total gauge cost: {total_cost.to_float():.6f}")
    print(f"  Ceiling = 6 channels at floor cost: {(VDR(6) * FLOOR).to_float():.6f}")
    print()

    # Path connectivity check
    adj = lattice.adjacency_graph()
    dist_a = dijkstra(adj, (-3, 0))
    print(f"  Shortest path (-3,0) to (3,0): {dist_a.get((3, 0), 'unreachable')}")
    dist_b = dijkstra(adj, (-2, 2))
    print(f"  Shortest path (-2,2) to (2,-2): {dist_b.get((2, -2), 'unreachable')}")
    print()

    print("=== Experiment 1 Complete ===\n")


# --- Experiment 2: Multi-gate tangle budget ---

def experiment_tangle_budget():
    """
    Test that a path site can support multiple gates
    up to the ceiling, and no more.
    """
    print("=== Experiment 2: Tangle Budget Ceiling ===\n")

    # A site with 6 minimum-tangle gates
    site = Site(0, 0)
    gates_placed = 0

    while site.budget_free >= FLOOR:
        site.budget_used = site.budget_used + FLOOR
        gates_placed += 1
        remaining = site.budget_free
        print(f"  Gate {gates_placed}: budget_free = {remaining.to_float():.6f}")

    print(f"\n  Total gates at floor cost: {gates_placed}")
    print(f"  Ceiling: {CEILING}")
    print(f"  Budget remaining: {site.budget_free.to_float():.6f}")
    print(f"  Budget remaining >= floor: {site.budget_free >= FLOOR}")
    print()

    # Verify: 6 * sin^2(pi/8) < 1 but 7 * sin^2(pi/8) > 1
    six_gates = VDR(6) * FLOOR
    seven_gates = VDR(7) * FLOOR
    print(f"  6 * floor = {six_gates.to_float():.6f} (< 1: {six_gates < VDR(1)})")
    print(f"  7 * floor = {seven_gates.to_float():.6f} (> 1: {seven_gates > VDR(1)})")
    print()

    print("=== Experiment 2 Complete ===\n")


# --- Run ---

if __name__ == "__main__":
    experiment_two_path_gate()
    experiment_tangle_budget()
    