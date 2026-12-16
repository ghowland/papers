# layout_compiler.py
# Compile a SubstrateCircuit into a physical hex lattice layout
# Maps electrons to paths, gates to intersections, buffers to relay sites

from vdr import VDR
from substrate_sim_01 import HexLattice, FLOOR, COST_U1, COST_SU2
from hilbert_prop import JointState, COS_PI4, SIN_PI4, COS_PI8, SIN_PI8
from path_control import apply_controlled_gate, apply_doubly_controlled_gate
from buffer_relay import measure, prepare, controlled_swap, doubly_controlled_swap, BudgetTracker


class PhysicalLayout:
    """
    Compile abstract circuit operations into hex lattice geometry.

    Convention:
    - Electrons flow left to right (increasing q).
    - Each electron occupies a horizontal row at a fixed r coordinate.
    - Rows are separated by 2 units (1 wall row between paths).
    - Gates are placed where two paths bend toward each other
      and share one adjacency cell.
    - Buffer electrons are placed on short stub paths branching
      from the main path.
    """

    def __init__(self):
        self.electrons = []       # list of {name, idx, row, role, path}
        self.gates = []           # list of {type, electrons, col, site}
        self.buffers = []         # list of {name, idx, row, path}
        self.next_row = 0
        self.next_idx = 0
        self.next_col = 4         # start gates at column 4, leave input space
        self.col_spacing = 4      # columns between gates
        self.total_cols = 0
        self.name_to_info = {}

    def add_electron(self, name, role="input"):
        """
        Add an electron on its own row.
        role: input, output, ancilla, buffer
        """
        row = self.next_row
        self.next_row += 2        # skip 1 row for wall
        idx = self.next_idx
        self.next_idx += 1

        info = {
            "name": name,
            "idx": idx,
            "row": row,
            "role": role,
            "path": [],
            "budget_used": VDR(0),
        }
        self.electrons.append(info)
        self.name_to_info[name] = info
        return info

    def add_controlled_gate(self, ctrl_name, target_a_name, target_b_name, label=""):
        """
        Place a controlled swap gate.
        ctrl routes to fork. target_a and target_b share adjacency at gate site.
        """
        col = self.next_col
        self.next_col += self.col_spacing

        ctrl = self.name_to_info[ctrl_name]
        ta = self.name_to_info[target_a_name]
        tb = self.name_to_info[target_b_name]

        # Gate site: midpoint between target_a and target_b rows
        gate_row_a = ta["row"]
        gate_row_b = tb["row"]

        gate = {
            "type": "controlled_swap",
            "ctrl": ctrl_name,
            "target_a": target_a_name,
            "target_b": target_b_name,
            "col": col,
            "label": label,
        }
        self.gates.append(gate)

        # Budget
        ctrl["budget_used"] = ctrl["budget_used"] + VDR(2) * COST_U1
        ta["budget_used"] = ta["budget_used"] + VDR(2) * COST_SU2
        tb["budget_used"] = tb["budget_used"] + VDR(2) * COST_SU2

        return gate

    def add_doubly_controlled_gate(self, c1_name, c2_name, target_name, label=""):
        """Place a doubly controlled swap gate (AND gate)."""
        col = self.next_col
        self.next_col += self.col_spacing

        c1 = self.name_to_info[c1_name]
        c2 = self.name_to_info[c2_name]
        t = self.name_to_info[target_name]

        gate = {
            "type": "doubly_controlled_swap",
            "ctrl1": c1_name,
            "ctrl2": c2_name,
            "target": target_name,
            "col": col,
            "label": label,
        }
        self.gates.append(gate)

        c1["budget_used"] = c1["budget_used"] + VDR(2) * COST_U1
        c2["budget_used"] = c2["budget_used"] + VDR(2) * COST_U1
        t["budget_used"] = t["budget_used"] + VDR(2) * COST_SU2

        return gate

    def build_paths(self):
        """Generate path coordinates for all electrons."""
        self.total_cols = self.next_col + 4  # padding at end

        for e in self.electrons:
            row = e["row"]
            path = []
            for col in range(self.total_cols):
                path.append((col, row))
            e["path"] = path

    def build_lattice(self):
        """
        Build the hex lattice with paths, walls, and gates.
        Returns the lattice and gate site coordinates.
        """
        self.build_paths()

        total_rows = self.next_row + 1
        radius = max(self.total_cols, total_rows)
        lattice = HexLattice(radius)

        # Carve all electron paths
        for e in self.electrons:
            lattice.carve_path(e["path"])

        # Mark gate sites
        gate_sites = set()
        for gate in self.gates:
            col = gate["col"]
            if gate["type"] == "controlled_swap":
                ta = self.name_to_info[gate["target_a"]]
                tb = self.name_to_info[gate["target_b"]]
                # Bend paths toward each other at gate column
                mid_row = (ta["row"] + tb["row"]) // 2
                gate_coord = (col, mid_row)
                gate_sites.add(gate_coord)
                # Add bend segments
                for step_row in range(ta["row"], mid_row):
                    lattice.carve_path([(col, step_row)])
                for step_row in range(mid_row, tb["row"] + 1):
                    lattice.carve_path([(col, step_row)])
                lattice.set_gate_at(col, mid_row, FLOOR)

            elif gate["type"] == "doubly_controlled_swap":
                t = self.name_to_info[gate["target"]]
                gate_coord = (col, t["row"])
                gate_sites.add(gate_coord)
                # Connect control paths to gate column
                c1 = self.name_to_info[gate["ctrl1"]]
                c2 = self.name_to_info[gate["ctrl2"]]
                for step_row in range(min(c1["row"], t["row"]), max(c1["row"], t["row"]) + 1):
                    lattice.carve_path([(col, step_row)])
                for step_row in range(min(c2["row"], t["row"]), max(c2["row"], t["row"]) + 1):
                    lattice.carve_path([(col, step_row)])
                lattice.set_gate_at(col, t["row"], FLOOR)

        lattice.carve_walls()
        return lattice, gate_sites

    def budget_report(self):
        """Print budget for all electrons."""
        print("    Budget report:")
        violations = []
        for e in self.electrons:
            used = e["budget_used"]
            free = VDR(1) - used
            over = used > VDR(1)
            status = "OVER" if over else "ok"
            print(f"      {e['name']:>10} ({e['role']:<8}): used={used.to_float():.3f} free={free.to_float():.3f} {status}")
            if over:
                violations.append(e["name"])

        if violations:
            print(f"    VIOLATIONS: {', '.join(violations)}")
        else:
            print(f"    All within budget")
        print()
        return len(violations) == 0

    def print_schematic(self):
        """Print ASCII schematic of the layout."""
        self.build_paths()

        print("    Schematic:")
        print()

        # Build grid
        grid = {}
        for e in self.electrons:
            for col, row in e["path"]:
                grid[(col, row)] = "-"
            # Label at start
            grid[(0, e["row"])] = e["name"][0]

        # Mark gates
        for gate in self.gates:
            col = gate["col"]
            if gate["type"] == "controlled_swap":
                ta = self.name_to_info[gate["target_a"]]
                tb = self.name_to_info[gate["target_b"]]
                mid_row = (ta["row"] + tb["row"]) // 2
                grid[(col, mid_row)] = "G"
                # Vertical connections
                for r in range(ta["row"] + 1, tb["row"]):
                    if r != mid_row:
                        grid[(col, r)] = "|"
                # Control connection
                ctrl = self.name_to_info[gate["ctrl"]]
                grid[(col, ctrl["row"])] = "C"

            elif gate["type"] == "doubly_controlled_swap":
                t = self.name_to_info[gate["target"]]
                grid[(col, t["row"])] = "G"
                c1 = self.name_to_info[gate["ctrl1"]]
                c2 = self.name_to_info[gate["ctrl2"]]
                grid[(col, c1["row"])] = "C"
                grid[(col, c2["row"])] = "C"
                # Vertical connections
                min_r = min(c1["row"], c2["row"], t["row"])
                max_r = max(c1["row"], c2["row"], t["row"])
                for r in range(min_r + 1, max_r):
                    if (col, r) not in grid or grid[(col, r)] == " ":
                        grid[(col, r)] = "|"

        # Render
        min_row = min(r for c, r in grid)
        max_row = max(r for c, r in grid)
        min_col = 0
        max_col = self.total_cols - 1

        for row in range(min_row, max_row + 1):
            line = "      "
            for col in range(min_col, max_col + 1):
                ch = grid.get((col, row), " ")
                line += ch
            # Trim trailing spaces
            print(line.rstrip())

        print()

    def print_summary(self):
        """Print layout summary."""
        n_inputs = sum(1 for e in self.electrons if e["role"] == "input")
        n_outputs = sum(1 for e in self.electrons if e["role"] == "output")
        n_ancillas = sum(1 for e in self.electrons if e["role"] == "ancilla")
        n_gates = len(self.gates)

        print(f"    Layout summary:")
        print(f"      Electrons: {len(self.electrons)} ({n_inputs} input, {n_outputs} output, {n_ancillas} ancilla)")
        print(f"      Gates: {n_gates}")
        print(f"      Rows: {self.next_row // 2}")
        print(f"      Columns: {self.total_cols}")
        print(f"      Hilbert space: 2^{len(self.electrons)} = {2**len(self.electrons)} dimensions")
        print()


def compile_half_adder():
    """Compile the budgeted half adder into a physical layout."""
    layout = PhysicalLayout()

    # Inputs
    layout.add_electron("A", "input")
    layout.add_electron("B", "input")

    # Outputs
    layout.add_electron("CARRY", "output")
    layout.add_electron("FA", "output")
    layout.add_electron("FB", "output")

    # Ancillas
    layout.add_electron("ANC_A", "ancilla")
    layout.add_electron("ANC_B", "ancilla")

    # Gates
    layout.add_doubly_controlled_gate("A", "B", "CARRY", "AND")
    layout.add_controlled_gate("A", "FA", "ANC_A", "COPY_A")
    layout.add_controlled_gate("B", "FB", "ANC_B", "COPY_B")

    return layout


def compile_and_gate():
    """Compile AND gate."""
    layout = PhysicalLayout()
    layout.add_electron("A", "input")
    layout.add_electron("B", "input")
    layout.add_electron("OUT", "output")
    layout.add_doubly_controlled_gate("A", "B", "OUT", "AND")
    return layout


def compile_xor_gate():
    """Compile XOR gate."""
    layout = PhysicalLayout()
    layout.add_electron("A", "input")
    layout.add_electron("B", "input")
    layout.add_electron("ANC", "ancilla")
    layout.add_controlled_gate("A", "B", "ANC", "XOR")
    return layout


# --- Experiments ---

def experiment_compile_gates():
    """Compile basic gates and show layouts."""
    print("=== Experiment 32: Gate Layouts ===\n")

    for name, compiler in [("AND", compile_and_gate),
                           ("XOR", compile_xor_gate),
                           ("Half Adder", compile_half_adder)]:
        print(f"  {name} Gate Layout:")
        layout = compiler()
        layout.print_schematic()
        layout.print_summary()
        layout.budget_report()

    print("=== Experiment 32 Complete ===\n")


def experiment_compile_and_simulate():
    """
    Compile the budgeted half adder, build the lattice,
    then simulate it in Hilbert space to verify the layout
    produces correct results.
    """
    print("=== Experiment 33: Compile + Simulate Half Adder ===\n")

    layout = compile_half_adder()
    lattice, gate_sites = layout.build_lattice()

    print("  Compiled layout:")
    layout.print_schematic()
    layout.print_summary()
    layout.budget_report()

    # Simulate
    A, B, CARRY, FA, FB, ANC_A, ANC_B = 0, 1, 2, 3, 4, 5, 6

    expected = {
        (0, 0): (0, 0),
        (1, 0): (1, 0),
        (0, 1): (1, 0),
        (1, 1): (0, 1),
    }

    print("  Simulation results:")
    all_pass = True
    for a_val in [0, 1]:
        for b_val in [0, 1]:
            init = {ANC_A: 1, ANC_B: 1}
            if a_val: init[A] = 1
            if b_val: init[B] = 1

            state = prepare(7, init)

            # Execute gates in layout order
            doubly_controlled_swap(state, A, B, CARRY)
            controlled_swap(state, A, FA, ANC_A)
            controlled_swap(state, B, FB, ANC_B)

            carry_prob = measure(state, CARRY).to_float()
            sum_prob = VDR(0)
            for i in range(state.dim):
                fa_bit = (i >> FA) & 1
                fb_bit = (i >> FB) & 1
                if fa_bit + fb_bit == 1:
                    p = state.amps_re[i] * state.amps_re[i] + state.amps_im[i] * state.amps_im[i]
                    sum_prob = sum_prob + p
            sum_val = sum_prob.to_float()

            norm = state.norm().to_float()
            exp_sum, exp_carry = expected[(a_val, b_val)]
            match = abs(sum_val - exp_sum) < 0.001 and abs(carry_prob - exp_carry) < 0.001
            if not match:
                all_pass = False

            print(f"    {a_val}+{b_val} = {carry_prob:.0f}{sum_val:.0f}  norm={norm:.6f}  {'PASS' if match else 'FAIL'}")

    print(f"\n    Result: {'ALL PASS' if all_pass else 'FAILURES DETECTED'}")
    print()

    print("=== Experiment 33 Complete ===\n")


def experiment_compile_full_adder():
    """
    Compile a budgeted full adder.
    Uses two half adder stages with relay buffers between them.
    """
    print("=== Experiment 34: Compiled Full Adder ===\n")

    layout = PhysicalLayout()

    # Inputs
    layout.add_electron("A", "input")
    layout.add_electron("B", "input")
    layout.add_electron("Cin", "input")

    # Stage 1 outputs: half adder A+B
    layout.add_electron("C1", "output")       # partial carry = A AND B
    layout.add_electron("FA", "output")       # copy of A
    layout.add_electron("FB", "output")       # copy of B

    # Stage 1 ancillas
    layout.add_electron("ANC_A", "ancilla")
    layout.add_electron("ANC_B", "ancilla")

    # Stage 2 outputs: half adder (A XOR B) + Cin
    # But FA and FB are spent. We need a merged XOR readout.
    # The XOR of A and B is "exactly one of FA, FB is |1>".
    # We need this value to control stage 2.
    # FA and FB have zero budget — they cannot control anything.
    #
    # Solution: A and B still have budget (0.414 each after stage 1).
    # A can control one more relay (0.414 >= 0.293).
    # B can control one more relay (0.414 >= 0.293).
    # We need A XOR B as a single control for stage 2.
    # But XOR of two controls requires two operations on a target.
    # Each operation costs the target SU(2) = 1.0.
    # A fresh target has budget 1.0 — room for exactly one swap.
    #
    # Alternative: compute carry differently.
    # Cout = (A AND B) OR ((A XOR B) AND Cin)
    # C1 = A AND B (already computed, spent)
    # We need (A XOR B) AND Cin.
    # (A XOR B) requires reading FA/FB (spent) or recomputing.
    # Recompute: A and B still have budget for one more control each.
    #
    # Stage 2 carry: (A XOR B) AND Cin
    # = NOT(NOT(A XOR B) OR NOT(Cin))  — no, still needs XOR
    #
    # Direct approach: 
    # Cout = A AND B OR (A XOR B) AND Cin
    #      = A AND B OR A AND Cin XOR B AND Cin  — no
    #      = A*B + A*Cin + B*Cin - 2*A*B*Cin     — majority function
    #
    # Majority: Cout = 1 when at least 2 of {A, B, Cin} are 1.
    # = (A AND B) OR (A AND Cin) OR (B AND Cin)
    # Since the ANDs are mutually exclusive in the carry context:
    # Actually they are not mutually exclusive. A=B=Cin=1 gives all three.
    #
    # Simplest: compute three AND terms, OR them.
    # Each AND costs: 2*U1 on each control, 2*SU2 on target.
    # A has 0.414 remaining. Each AND control costs 0.293. A can do 1 more.
    # B has 0.414 remaining. Same.
    # Cin has 1.000. Can do 3 controls.
    #
    # AND1: A AND B = C1 (done, spent)
    # AND2: A AND Cin -> C2. A: +0.293 (total 0.879). Cin: +0.293 (total 0.293).
    # AND3: B AND Cin -> C3. B: +0.293 (total 0.879). Cin: +0.293 (total 0.586).
    #
    # SUM = A XOR B XOR Cin = odd parity of {A, B, Cin}
    # = exactly 1 or exactly 3 of {FA, FB, FCin} are |1>
    # Need FCin = copy of Cin.

    # Stage 2 electrons
    layout.add_electron("C2", "output")       # A AND Cin
    layout.add_electron("C3", "output")       # B AND Cin
    layout.add_electron("FCin", "output")     # copy of Cin
    layout.add_electron("ANC_Cin", "ancilla")

    # Stage 1 gates
    layout.add_doubly_controlled_gate("A", "B", "C1", "A_AND_B")
    layout.add_controlled_gate("A", "FA", "ANC_A", "COPY_A")
    layout.add_controlled_gate("B", "FB", "ANC_B", "COPY_B")

    # Stage 2 gates
    layout.add_doubly_controlled_gate("A", "Cin", "C2", "A_AND_Cin")
    layout.add_doubly_controlled_gate("B", "Cin", "C3", "B_AND_Cin")
    layout.add_controlled_gate("Cin", "FCin", "ANC_Cin", "COPY_Cin")

    layout.print_schematic()
    layout.print_summary()
    ok = layout.budget_report()

    # Simulate
    # Indices: A=0, B=1, Cin=2, C1=3, FA=4, FB=5, ANC_A=6, ANC_B=7,
    #          C2=8, C3=9, FCin=10, ANC_Cin=11
    n = 12

    expected = {
        (0,0,0): (0, 0),
        (1,0,0): (1, 0),
        (0,1,0): (1, 0),
        (1,1,0): (0, 1),
        (0,0,1): (1, 0),
        (1,0,1): (0, 1),
        (0,1,1): (0, 1),
        (1,1,1): (1, 1),
    }

    print("  Simulation:")
    all_pass = True
    for a_val in [0, 1]:
        for b_val in [0, 1]:
            for cin_val in [0, 1]:
                init = {6: 1, 7: 1, 11: 1}  # ANC_A, ANC_B, ANC_Cin
                if a_val: init[0] = 1
                if b_val: init[1] = 1
                if cin_val: init[2] = 1

                state = prepare(n, init)

                # Stage 1
                doubly_controlled_swap(state, 0, 1, 3)       # A AND B -> C1
                controlled_swap(state, 0, 4, 6)              # COPY A -> FA
                controlled_swap(state, 1, 5, 7)              # COPY B -> FB

                # Stage 2
                doubly_controlled_swap(state, 0, 2, 8)       # A AND Cin -> C2
                doubly_controlled_swap(state, 1, 2, 9)       # B AND Cin -> C3
                controlled_swap(state, 2, 10, 11)            # COPY Cin -> FCin

                # Readout
                # Cout = C1 OR C2 OR C3 = at least one carry is |1>
                # (mutually exclusive? C1=A*B, C2=A*Cin, C3=B*Cin.
                #  A=B=Cin=1: C1=1, C2=1, C3=1. NOT mutually exclusive.)
                # Need: P(at least one of C1,C2,C3 is |1>)
                cout_prob = VDR(0)
                for i in range(state.dim):
                    c1_bit = (i >> 3) & 1
                    c2_bit = (i >> 8) & 1
                    c3_bit = (i >> 9) & 1
                    if c1_bit or c2_bit or c3_bit:
                        p = state.amps_re[i] * state.amps_re[i] + state.amps_im[i] * state.amps_im[i]
                        cout_prob = cout_prob + p

                # SUM = odd parity of {FA, FB, FCin}
                sum_prob = VDR(0)
                for i in range(state.dim):
                    fa_bit = (i >> 4) & 1
                    fb_bit = (i >> 5) & 1
                    fc_bit = (i >> 10) & 1
                    parity = fa_bit + fb_bit + fc_bit
                    if parity == 1 or parity == 3:
                        p = state.amps_re[i] * state.amps_re[i] + state.amps_im[i] * state.amps_im[i]
                        sum_prob = sum_prob + p

                norm = state.norm().to_float()
                sum_val = sum_prob.to_float()
                cout_val = cout_prob.to_float()

                exp_sum, exp_cout = expected[(a_val, b_val, cin_val)]
                match = abs(sum_val - exp_sum) < 0.001 and abs(cout_val - exp_cout) < 0.001
                if not match:
                    all_pass = False

                total = a_val + b_val + cin_val
                print(f"    {a_val}+{b_val}+{cin_val}={total}  SUM={sum_val:.3f} Cout={cout_val:.3f}  norm={norm:.6f}  {'PASS' if match else 'FAIL'}")

    print(f"\n    Result: {'ALL PASS' if all_pass else 'FAILURES DETECTED'}")
    print()

    print("=== Experiment 34 Complete ===\n")


if __name__ == "__main__":
    experiment_compile_gates()
    experiment_compile_and_simulate()
    experiment_compile_full_adder()
    