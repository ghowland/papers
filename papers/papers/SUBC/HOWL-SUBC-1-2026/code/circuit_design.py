# circuit_design.py
# Design tool: specify a logic operation, generate the lattice layout
# Tests: NOT, CNOT, Toffoli equivalents in substrate tangle gates

from vdr import VDR
from vdr.math.transcendental import sqrt_newton
from hilbert_prop import JointState, PathElectron, propagate_hilbert, COS_PI8, SIN_PI8, COS_PI4, SIN_PI4, COS_3PI8, SIN_3PI8
from substrate_sim_01 import FLOOR, COST_U1, COST_SU2, COST_SU3


class SubstrateCircuit:
    """
    A circuit defined as a sequence of tangle gates on named electrons.
    No lattice geometry — pure logic layer.
    Geometry is generated after the logic is defined.
    """

    def __init__(self, electron_names):
        self.names = list(electron_names)
        self.n = len(self.names)
        self.name_to_idx = {name: i for i, name in enumerate(self.names)}
        self.gates = []       # list of (idx_a, idx_b, cos, sin, cost, label)

    def add_gate(self, name_a, name_b, strength="U1", label=None):
        """
        Add a tangle gate between two named electrons.
        strength: "U1", "SU2", or "SU3"
        """
        idx_a = self.name_to_idx[name_a]
        idx_b = self.name_to_idx[name_b]

        params = {
            "U1":  (COS_PI8,  SIN_PI8,  COST_U1),
            "SU2": (COS_PI4,  SIN_PI4,  COST_SU2),
            "SU3": (COS_3PI8, SIN_3PI8, COST_SU3),
        }
        cos_h, sin_h, cost = params[strength]

        if label is None:
            label = f"{name_a}-{name_b}({strength})"

        self.gates.append((idx_a, idx_b, cos_h, sin_h, cost, label))

    def run(self, initial_state=None):
        """
        Execute the circuit on a JointState.
        Returns the final state.
        """
        if initial_state is None:
            state = JointState(self.n)
        else:
            state = initial_state

        for idx_a, idx_b, cos_h, sin_h, cost, label in self.gates:
            state.apply_gate(idx_a, idx_b, cos_h, sin_h)

        return state

    def run_with_input(self, input_bits):
        """
        Run circuit with specific input state.
        input_bits: list of 0 or 1, one per electron.
        0 = ground state (real), 1 = excited state (imaginary).
        """
        state = JointState(self.n)
        # Set initial state from input bits
        idx = 0
        for i, bit in enumerate(input_bits):
            if bit:
                idx = idx | (1 << i)
        # Clear default and set input
        state.amps_re[0] = VDR(0)
        state.amps_re[idx] = VDR(1)
        return self.run(state)

    def truth_table(self, strengths_label=""):
        """
        Run circuit for all 2^N input combinations.
        Print the full truth table.
        """
        print(f"  Truth table ({self.n} electrons, {len(self.gates)} gates) {strengths_label}")
        print(f"  {'Input':<{self.n+2}} | Output probabilities")
        print(f"  {'-'*(self.n+2)}-+-{'-'*40}")

        for input_val in range(2**self.n):
            input_bits = [(input_val >> i) & 1 for i in range(self.n)]
            state = self.run_with_input(input_bits)

            # Format input
            in_str = ''.join(str(b) for b in input_bits)

            # Find dominant output states
            outputs = []
            for j in range(state.dim):
                prob = state.amps_re[j] * state.amps_re[j] + state.amps_im[j] * state.amps_im[j]
                if abs(prob.to_float()) > 0.001:
                    out_bits = ''.join(str((j >> k) & 1) for k in range(self.n))
                    outputs.append((out_bits, prob.to_float()))

            out_str = ', '.join(f"|{bits}>:{prob:.3f}" for bits, prob in outputs)
            print(f"  {in_str:<{self.n+2}} | {out_str}")

        print()

    def budget_report(self):
        """Report cumulative tangle budget per electron."""
        budgets = [VDR(0)] * self.n
        for idx_a, idx_b, cos_h, sin_h, cost, label in self.gates:
            budgets[idx_a] = budgets[idx_a] + cost
            budgets[idx_b] = budgets[idx_b] + cost

        print("  Budget report:")
        for i, name in enumerate(self.names):
            used = budgets[i]
            free = VDR(1) - used
            ok = free >= VDR(0)
            over = used > VDR(1)
            status = "OK" if not over else "OVER BUDGET"
            print(f"    {name}: used={used.to_float():.6f}, free={free.to_float():.6f} {status}")

            # Check if another floor-cost gate fits
            if free >= FLOOR:
                print(f"      Can accept another U(1) gate")
            else:
                print(f"      No more gates possible")
        print()


# --- Experiments ---

def experiment_single_su2_swap():
    """
    SU(2) gate = 50/50 split.
    Two SU(2) gates in sequence = full swap.
    Test: |10> -> |01> after two SU(2) gates.
    """
    print("=== Experiment 10: SU(2) Swap ===\n")

    # Single SU(2) gate
    circ1 = SubstrateCircuit(["A", "B"])
    circ1.add_gate("A", "B", "SU2")

    print("  Single SU(2) gate:")
    circ1.truth_table("1x SU(2)")

    # Double SU(2) gate = swap
    circ2 = SubstrateCircuit(["A", "B"])
    circ2.add_gate("A", "B", "SU2")
    circ2.add_gate("A", "B", "SU2")

    print("  Double SU(2) gate (swap):")
    circ2.truth_table("2x SU(2)")
    circ2.budget_report()

    # Verify: |10> -> |01>
    state = circ2.run_with_input([1, 0])
    prob_01 = state.amps_re[2] * state.amps_re[2] + state.amps_im[2] * state.amps_im[2]
    print(f"  |10> -> |01> probability: {prob_01.to_float():.6f}")
    print(f"  Full swap: {abs(prob_01.to_float() - 1.0) < 1e-10}")
    print()

    print("=== Experiment 10 Complete ===\n")


def experiment_controlled_tangle():
    """
    Three electrons: control (C), target A, target B.
    Gate between A and B, conditioned on C being in |1>.

    Implementation: use three sequential gates to build
    a controlled interaction.

    C-A gate transfers control information to A.
    A-B gate tangles A and B.
    C-A gate again to uncompute control.

    This is the substrate equivalent of a controlled gate.
    """
    print("=== Experiment 11: Controlled Tangle ===\n")

    # Uncontrolled: just gate A-B
    print("  Uncontrolled A-B gate:")
    circ_unc = SubstrateCircuit(["A", "B"])
    circ_unc.add_gate("A", "B", "SU2")
    circ_unc.truth_table("uncontrolled")

    # Controlled: C-A, A-B, C-A
    print("  Controlled gate (C controls A-B):")
    circ_ctrl = SubstrateCircuit(["C", "A", "B"])
    circ_ctrl.add_gate("C", "A", "SU2", "control-transfer")
    circ_ctrl.add_gate("A", "B", "SU2", "target-gate")
    circ_ctrl.add_gate("C", "A", "SU2", "control-uncompute")
    circ_ctrl.truth_table("C-A, A-B, C-A")
    circ_ctrl.budget_report()

    print("=== Experiment 11 Complete ===\n")


def experiment_gate_depth():
    """
    How many sequential U(1) gates can electron A sustain?
    Test the cascade: each gate tangles A with a fresh electron.
    After 6 gates, A's budget is exhausted.
    """
    print("=== Experiment 12: Gate Depth Cascade ===\n")

    for n_gates in [1, 2, 3, 4, 5, 6]:
        names = ["A"] + [f"B{i}" for i in range(n_gates)]
        circ = SubstrateCircuit(names)

        for i in range(n_gates):
            circ.add_gate("A", f"B{i}", "U1")

        state = circ.run()
        norm = state.norm()
        norm_diff = abs((norm - VDR(1)).to_float())

        # Count nonzero basis states
        nonzero = 0
        for j in range(state.dim):
            prob = state.amps_re[j] * state.amps_re[j] + state.amps_im[j] * state.amps_im[j]
            if abs(prob.to_float()) > 1e-30:
                nonzero += 1

        print(f"  {n_gates} U(1) gates: {nonzero} basis states occupied, norm_diff={norm_diff:.2e}")

    print()

    # Budget after 6 gates
    circ6 = SubstrateCircuit(["A"] + [f"B{i}" for i in range(6)])
    for i in range(6):
        circ6.add_gate("A", f"B{i}", "U1")
    circ6.budget_report()

    print("=== Experiment 12 Complete ===\n")


def experiment_mixed_strength_circuit():
    """
    Circuit with all three gate strengths.
    A-B at U(1), A-C at SU(2), A-D at SU(3).
    Total budget on A: 0.146 + 0.500 + 0.854 = 1.500 > 1.0
    This circuit EXCEEDS A's budget.
    The design tool should flag this.
    """
    print("=== Experiment 13: Mixed Strengths and Budget Overflow ===\n")

    circ = SubstrateCircuit(["A", "B", "C", "D"])
    circ.add_gate("A", "B", "U1")
    circ.add_gate("A", "C", "SU2")
    circ.add_gate("A", "D", "SU3")

    circ.budget_report()

    # The state computation still works (Hilbert space doesn't enforce budget)
    # but the design is physically impossible
    state = circ.run()
    norm = state.norm()
    print(f"  Hilbert space norm: {norm.to_float():.10f} (math works, physics doesn't)")
    print()

    # Valid alternative: A-B at U1, A-C at U1, A-D at U1 (3 * 0.146 = 0.439)
    print("  Valid alternative (3x U(1)):")
    circ2 = SubstrateCircuit(["A", "B", "C", "D"])
    circ2.add_gate("A", "B", "U1")
    circ2.add_gate("A", "C", "U1")
    circ2.add_gate("A", "D", "U1")
    circ2.budget_report()

    state2 = circ2.run()
    print("  Output state:")
    state2.print_state(["A", "B", "C", "D"])
    print()

    print("=== Experiment 13 Complete ===\n")


if __name__ == "__main__":
    experiment_single_su2_swap()
    experiment_controlled_tangle()
    experiment_gate_depth()
    experiment_mixed_strength_circuit()
    