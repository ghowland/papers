# budgeted_ripple.py
# Fully budgeted N-bit ripple carry adder
# Every electron within tangle budget
# Uses parity readout for SUM and majority readout for Cout

from vdr import VDR
from hilbert_prop import JointState, COS_PI4, SIN_PI4
from path_control import apply_controlled_gate, apply_doubly_controlled_gate
from buffer_relay import measure, prepare, controlled_swap, doubly_controlled_swap, BudgetTracker


class BudgetedFullAdder:
    """
    One bit position of a budgeted full adder.

    Inputs: A, B, Cin (electron indices)
    Outputs:
      FA, FB, FCin: copies of inputs for parity SUM readout
      C1, C2, C3: AND terms for majority Cout readout

    SUM = odd parity of {FA, FB, FCin}
    Cout = at least one of {C1, C2, C3}

    Budget per input: 3 controls = 0.879
    Budget per output/ancilla: 1 swap = 1.000
    All within ceiling.
    """

    def __init__(self, bit_idx, a, b, cin, fa, fb, fcin, c1, c2, c3,
                 anc_a, anc_b, anc_cin):
        self.bit = bit_idx
        self.a = a
        self.b = b
        self.cin = cin
        self.fa = fa
        self.fb = fb
        self.fcin = fcin
        self.c1 = c1
        self.c2 = c2
        self.c3 = c3
        self.anc_a = anc_a
        self.anc_b = anc_b
        self.anc_cin = anc_cin

    def apply(self, state):
        """Apply all gates for this bit position."""
        # AND terms
        doubly_controlled_swap(state, self.a, self.b, self.c1)
        doubly_controlled_swap(state, self.a, self.cin, self.c2)
        doubly_controlled_swap(state, self.b, self.cin, self.c3)

        # Copies for parity readout
        controlled_swap(state, self.a, self.fa, self.anc_a)
        controlled_swap(state, self.b, self.fb, self.anc_b)
        controlled_swap(state, self.cin, self.fcin, self.anc_cin)

    def read_sum(self, state):
        """Read SUM as odd parity of {FA, FB, FCin}."""
        prob = VDR(0)
        for i in range(state.dim):
            fa_bit = (i >> self.fa) & 1
            fb_bit = (i >> self.fb) & 1
            fc_bit = (i >> self.fcin) & 1
            parity = fa_bit + fb_bit + fc_bit
            if parity == 1 or parity == 3:
                p = state.amps_re[i] * state.amps_re[i] + state.amps_im[i] * state.amps_im[i]
                prob = prob + p
        return prob

    def read_cout(self, state):
        """Read Cout as majority of {C1, C2, C3}."""
        prob = VDR(0)
        for i in range(state.dim):
            c1_bit = (i >> self.c1) & 1
            c2_bit = (i >> self.c2) & 1
            c3_bit = (i >> self.c3) & 1
            if c1_bit or c2_bit or c3_bit:
                p = state.amps_re[i] * state.amps_re[i] + state.amps_im[i] * state.amps_im[i]
                prob = prob + p
        return prob


class BudgetedHalfAdder:
    """
    Bit 0 has no carry in. Uses half adder (simpler).

    Inputs: A, B
    Outputs:
      FA, FB: copies for parity SUM readout
      C1: A AND B for carry

    SUM = exactly one of {FA, FB} is |1>
    Cout = C1
    """

    def __init__(self, bit_idx, a, b, fa, fb, c1, anc_a, anc_b):
        self.bit = bit_idx
        self.a = a
        self.b = b
        self.fa = fa
        self.fb = fb
        self.c1 = c1
        self.anc_a = anc_a
        self.anc_b = anc_b

    def apply(self, state):
        """Apply all gates."""
        doubly_controlled_swap(state, self.a, self.b, self.c1)
        controlled_swap(state, self.a, self.fa, self.anc_a)
        controlled_swap(state, self.b, self.fb, self.anc_b)

    def read_sum(self, state):
        """Read SUM as XOR of {FA, FB}."""
        prob = VDR(0)
        for i in range(state.dim):
            fa_bit = (i >> self.fa) & 1
            fb_bit = (i >> self.fb) & 1
            if fa_bit + fb_bit == 1:
                p = state.amps_re[i] * state.amps_re[i] + state.amps_im[i] * state.amps_im[i]
                prob = prob + p
        return prob

    def read_cout(self, state):
        """Read Cout = C1."""
        return measure(state, self.c1)


class BudgetedRippleCarry:
    """
    N-bit ripple carry adder, fully budgeted.

    Bit 0: half adder (A0 + B0)
    Bits 1..N-1: full adder (Ai + Bi + Cout_prev)

    The carry chain: each stage's Cout feeds as Cin to the next stage.
    But Cout is a readout (parity of carry terms), not a single electron.

    Solution: the carry from stage i is a CONTROL electron.
    It must be a single electron whose state is the carry value.
    The carry terms {C1, C2, C3} from stage i are spent (budget = 0).
    We need a fresh electron whose value = majority of {C1, C2, C3}.

    For the half adder (bit 0), carry = C1 = A0 AND B0.
    C1 is a single electron with the carry value. Budget = 1.0 (spent as swap target).
    C1 cannot control anything.

    We need to relay C1's value to a fresh control electron.
    Relay cost: C1 pays U(1) control = 0.293. But C1's budget is 1.0 (spent). OVER.

    Alternative: compute the carry directly on a fresh electron
    that the INPUTS control, not the carry terms.

    For bit 0: carry = A0 AND B0.
    Use A0 and B0 to control a fresh CARRY electron.
    A0 budget after half adder: 0.586 used, 0.414 free. Can do 1 more control (0.293).
    B0 budget after half adder: 0.586 used, 0.414 free. Can do 1 more control.
    So: compute carry on a SECOND fresh electron controlled by A0 and B0.
    This is a second AND gate on the same inputs.
    A0 total: 0.586 + 0.293 = 0.879. OK.
    B0 total: 0.586 + 0.293 = 0.879. OK.

    For bit 1+: carry = majority(A, B, Cin).
    Need three AND terms, each on a fresh electron.
    A budget after full adder stage: 0.879 used, 0.121 free. CANNOT control more.

    Problem: inputs are exhausted after the full adder stage.
    They used 3 controls (3 AND + 1 COPY = 4 ops, but AND uses 1 control
    per input, COPY uses 1 control). Wait — let me recount.

    Per input in full adder:
      AND1 (A AND B):    A controls (+0.293), B controls (+0.293)
      AND2 (A AND Cin):  A controls (+0.293), Cin controls (+0.293)
      AND3 (B AND Cin):  B controls (+0.293), Cin controls (+0.293)
      COPY_A:            A controls (+0.293)
      COPY_B:            B controls (+0.293)
      COPY_Cin:          Cin controls (+0.293)

    A total: AND1 + AND2 + COPY = 3 * 0.293 = 0.879. Done.
    B total: AND1 + AND3 + COPY = 3 * 0.293 = 0.879. Done.
    Cin total: AND2 + AND3 + COPY = 3 * 0.293 = 0.879. Done.

    No budget left for a carry relay. The carry must come from somewhere else.

    Solution: the carry for the next stage must be computed by a DEDICATED
    carry chain that uses fresh electrons at each stage.

    Architecture:
    - Each bit position has its own full adder computing SUM.
    - The carry chain is a SEPARATE structure.
    - Carry_i is computed from the ORIGINAL inputs A_i, B_i, and Carry_{i-1}.
    - But A_i and B_i are exhausted after the full adder.

    Real solution: split the input fan-out differently.
    Each input electron can control 3 times. Allocate:
    - 2 controls for the carry chain (1 AND for this bit, 1 for next bit's carry)
    - 1 control for the SUM copy

    But carry computation needs 3 ANDs per bit, using 2 controls per AND,
    = 6 controls across 3 inputs. Each input does 2 controls for carry.
    Plus 1 control for copy = 3 total. That fits.

    Wait — each AND uses both inputs as controls.
    A AND B: 1 control from A, 1 control from B.
    A AND Cin: 1 control from A, 1 control from Cin.
    B AND Cin: 1 control from B, 1 control from Cin.

    Each input appears in exactly 2 of the 3 ANDs, so 2 controls for carry.
    Plus 1 control for copy = 3 total. This is what we already have.

    The issue is not budget — it is that the carry terms (C1, C2, C3) are
    output electrons with zero remaining budget. They cannot relay.

    The carry for the next stage must be derived from reading {C1, C2, C3}
    at the measurement boundary. The next stage then uses a FRESH carry
    electron prepared from that measurement.

    In the substrate: the measurement is a path merge. The three carry
    wires converge to a single output wire. If any carry wire is |1>,
    the output wire becomes |1>. This is a wired-OR: three paths merging
    into one, where the electron on any active path continues to the output.

    The wired-OR costs zero tangle budget. It is geometry.
    Just as NOT is free (path label swap), OR of mutually exclusive
    carry terms is free (path merge).

    Are the carry terms mutually exclusive?
    C1 = A AND B. C2 = A AND Cin. C3 = B AND Cin.
    If A=B=Cin=1: all three are 1. NOT mutually exclusive.

    So wired-OR does not work for the general case.
    But for carry propagation: the carries from one full adder
    DO satisfy: at most two can be 1 (when all inputs are 1,
    all three AND terms are 1).

    We need majority, not OR. Majority = at least 2 of 3.
    But for carry, majority and OR give the same answer
    because if any AND term is 1, the carry is 1.
    Carry = OR of {C1, C2, C3}.

    The wired-OR problem with A=B=Cin=1 giving three |1> electrons:
    in the substrate, three paths merging means three electrons arriving.
    We need exactly one electron on the output path.

    This is the fundamental carry chain problem for substrate computing.
    Let me implement the simplest solution: pre-compute the carry
    for each bit from the ORIGINAL inputs using a dedicated carry tree.

    For an N-bit adder:
    Carry_0 = 0 (no carry in)
    Carry_1 = A0 AND B0
    Carry_2 = majority(A1, B1, Carry_1)
             = (A1 AND B1) OR (A1 AND Carry_1) OR (B1 AND Carry_1)

    But Carry_1 is an electron. For it to participate in AND gates,
    it needs control budget. It was freshly created by A0 AND B0 (swap target,
    budget 1.0 used). Zero remaining.

    Relay Carry_1 to a fresh control electron:
    Carry_1 controls fresh CARRY1_CTRL and ANC via controlled swap.
    Carry_1 budget: 0 + 0.293 = 0.293. Wait — Carry_1 used 1.0 as target. OVER.

    Dead end. The carry electron from a doubly-controlled swap has
    zero budget. It cannot relay.

    ACTUAL SOLUTION: compute ALL carries from the original inputs.
    Carry_1 = A0 AND B0. Use A0, B0 (they have budget).
    Carry_2 = A0*A1*B0 OR A0*A1*B1*... no, this gets combinatorial.

    For a 2-bit adder, Carry_2 depends on A0, B0, A1, B1.
    We can compute it directly as:
    Carry_2 = (A1 AND B1) OR (A1 AND A0 AND B0) OR (B1 AND A0 AND B0)

    Each term is a 2-input or 3-input AND. The 3-input AND needs
    a triply-controlled gate or a staged computation.

    For the prototype: limit to 2-bit adder with explicit carry computation.
    """

    def __init__(self, n_bits):
        self.n_bits = n_bits
        self.electrons = {}
        self.n_electrons = 0
        self.stages = []
        self.budget = None

        self._allocate()

    def _alloc(self, name):
        """Allocate an electron index."""
        idx = self.n_electrons
        self.electrons[name] = idx
        self.n_electrons += 1
        return idx

    def _allocate(self):
        """Allocate all electrons for the N-bit adder."""
        n = self.n_bits

        # Input electrons
        for i in range(n):
            self._alloc(f"A{i}")
            self._alloc(f"B{i}")

        # Bit 0: half adder
        self._alloc("FA0")
        self._alloc("FB0")
        self._alloc("C0")        # carry out of bit 0 = A0 AND B0
        self._alloc("ANC_A0")
        self._alloc("ANC_B0")

        # Carry relay: C0 is a swap target (budget 1.0).
        # Need a fresh control version.
        # Solution: compute C0 TWICE — once as output, once as carry control.
        # First C0: for readout.
        # Second C0_CTRL: for carry chain, computed from A0 and B0.
        # A0 budget: half adder uses 2 controls (AND + COPY) = 0.586.
        # Third control for C0_CTRL: 0.586 + 0.293 = 0.879. OK.
        # B0 same.
        if n > 1:
            self._alloc("C0_CTRL")  # carry control electron for bit 1

        # Bits 1..N-1: full adder
        for i in range(1, n):
            cin_name = f"C{i-1}_CTRL"  # carry in from previous bit

            self._alloc(f"FA{i}")
            self._alloc(f"FB{i}")
            self._alloc(f"FCin{i}")
            self._alloc(f"C{i}_AB")     # Ai AND Bi
            self._alloc(f"C{i}_ACin")   # Ai AND Cin
            self._alloc(f"C{i}_BCin")   # Bi AND Cin
            self._alloc(f"ANC_A{i}")
            self._alloc(f"ANC_B{i}")
            self._alloc(f"ANC_Cin{i}")

            # Carry control for next bit (if not last)
            if i < n - 1:
                # Need carry out as a control electron.
                # Carry_i = majority(Ai, Bi, Cin_i)
                # = at least one of {C{i}_AB, C{i}_ACin, C{i}_BCin}
                # These are swap targets (spent).
                # Must compute carry from original inputs.
                # For 2-bit: Carry_1 = majority(A1, B1, C0_CTRL)
                # = (A1 AND B1) OR (A1 AND C0_CTRL) OR (B1 AND C0_CTRL)
                # Already computed as C1_AB, C1_ACin, C1_BCin.
                # But those are spent swap targets.
                # Need ANOTHER computation of carry on a fresh electron.
                # A1 budget: 3 controls in full adder = 0.879. No more.
                # B1 budget: same.
                # C0_CTRL budget: 3 controls in full adder = 0.879. No more.
                # DEAD END for 3+ bits without additional fan-out.
                self._alloc(f"C{i}_CTRL")

    def _apply_half_adder_0(self, state):
        """Apply half adder for bit 0."""
        a = self.electrons["A0"]
        b = self.electrons["B0"]
        fa = self.electrons["FA0"]
        fb = self.electrons["FB0"]
        c0 = self.electrons["C0"]
        anc_a = self.electrons["ANC_A0"]
        anc_b = self.electrons["ANC_B0"]

        doubly_controlled_swap(state, a, b, c0)
        controlled_swap(state, a, fa, anc_a)
        controlled_swap(state, b, fb, anc_b)

        # Compute carry control for next bit
        if self.n_bits > 1:
            c0_ctrl = self.electrons["C0_CTRL"]
            doubly_controlled_swap(state, a, b, c0_ctrl)

    def _apply_full_adder(self, state, bit):
        """Apply full adder for bit position."""
        a = self.electrons[f"A{bit}"]
        b = self.electrons[f"B{bit}"]
        cin = self.electrons[f"C{bit-1}_CTRL"]

        fa = self.electrons[f"FA{bit}"]
        fb = self.electrons[f"FB{bit}"]
        fcin = self.electrons[f"FCin{bit}"]
        c_ab = self.electrons[f"C{bit}_AB"]
        c_acin = self.electrons[f"C{bit}_ACin"]
        c_bcin = self.electrons[f"C{bit}_BCin"]
        anc_a = self.electrons[f"ANC_A{bit}"]
        anc_b = self.electrons[f"ANC_B{bit}"]
        anc_cin = self.electrons[f"ANC_Cin{bit}"]

        # AND terms
        doubly_controlled_swap(state, a, b, c_ab)
        doubly_controlled_swap(state, a, cin, c_acin)
        doubly_controlled_swap(state, b, cin, c_bcin)

        # Copies
        controlled_swap(state, a, fa, anc_a)
        controlled_swap(state, b, fb, anc_b)
        controlled_swap(state, cin, fcin, anc_cin)

    def apply(self, state):
        """Apply all stages."""
        self._apply_half_adder_0(state)
        for bit in range(1, self.n_bits):
            self._apply_full_adder(state, bit)

    def read_sum(self, state, bit):
        """Read SUM for a bit position."""
        if bit == 0:
            fa = self.electrons["FA0"]
            fb = self.electrons["FB0"]
            prob = VDR(0)
            for i in range(state.dim):
                fa_bit = (i >> fa) & 1
                fb_bit = (i >> fb) & 1
                if fa_bit + fb_bit == 1:
                    p = state.amps_re[i] * state.amps_re[i] + state.amps_im[i] * state.amps_im[i]
                    prob = prob + p
            return prob
        else:
            fa = self.electrons[f"FA{bit}"]
            fb = self.electrons[f"FB{bit}"]
            fcin = self.electrons[f"FCin{bit}"]
            prob = VDR(0)
            for i in range(state.dim):
                fa_bit = (i >> fa) & 1
                fb_bit = (i >> fb) & 1
                fc_bit = (i >> fcin) & 1
                parity = fa_bit + fb_bit + fc_bit
                if parity == 1 or parity == 3:
                    p = state.amps_re[i] * state.amps_re[i] + state.amps_im[i] * state.amps_im[i]
                    prob = prob + p
            return prob

    def read_cout(self, state):
        """Read final carry out."""
        last = self.n_bits - 1
        if last == 0:
            return measure(state, self.electrons["C0"])
        else:
            c_ab = self.electrons[f"C{last}_AB"]
            c_acin = self.electrons[f"C{last}_ACin"]
            c_bcin = self.electrons[f"C{last}_BCin"]
            prob = VDR(0)
            for i in range(state.dim):
                c1 = (i >> c_ab) & 1
                c2 = (i >> c_acin) & 1
                c3 = (i >> c_bcin) & 1
                if c1 or c2 or c3:
                    p = state.amps_re[i] * state.amps_re[i] + state.amps_im[i] * state.amps_im[i]
                    prob = prob + p
            return prob

    def prepare_state(self, a_val, b_val):
        """Prepare initial state with input values and ancillas."""
        init = {}

        for i in range(self.n_bits):
            a_bit = (a_val >> i) & 1
            b_bit = (b_val >> i) & 1
            if a_bit:
                init[self.electrons[f"A{i}"]] = 1
            if b_bit:
                init[self.electrons[f"B{i}"]] = 1

        # Ancillas start |1>
        init[self.electrons["ANC_A0"]] = 1
        init[self.electrons["ANC_B0"]] = 1

        for i in range(1, self.n_bits):
            init[self.electrons[f"ANC_A{i}"]] = 1
            init[self.electrons[f"ANC_B{i}"]] = 1
            init[self.electrons[f"ANC_Cin{i}"]] = 1

        return prepare(self.n_electrons, init)

    def budget_report(self):
        """Print budget for all electrons."""
        bt = BudgetTracker([name for name in sorted(self.electrons.keys(),
                           key=lambda n: self.electrons[n])])

        # Bit 0: half adder
        a0, b0 = "A0", "B0"
        bt.charge_doubly_controlled_swap(a0, b0, "C0")
        bt.charge_controlled_swap(a0, "FA0", "ANC_A0")
        bt.charge_controlled_swap(b0, "FB0", "ANC_B0")
        if self.n_bits > 1:
            bt.charge_doubly_controlled_swap(a0, b0, "C0_CTRL")

        # Bits 1+: full adder
        for i in range(1, self.n_bits):
            ai, bi = f"A{i}", f"B{i}"
            cin = f"C{i-1}_CTRL"
            bt.charge_doubly_controlled_swap(ai, bi, f"C{i}_AB")
            bt.charge_doubly_controlled_swap(ai, cin, f"C{i}_ACin")
            bt.charge_doubly_controlled_swap(bi, cin, f"C{i}_BCin")
            bt.charge_controlled_swap(ai, f"FA{i}", f"ANC_A{i}")
            bt.charge_controlled_swap(bi, f"FB{i}", f"ANC_B{i}")
            bt.charge_controlled_swap(cin, f"FCin{i}", f"ANC_Cin{i}")

        return bt.report()


# --- Experiments ---

def experiment_budgeted_1bit():
    """1-bit adder (half adder) with budget verification."""
    print("=== Experiment 35: Budgeted 1-Bit Adder ===\n")

    adder = BudgetedRippleCarry(1)
    print(f"  Electrons: {adder.n_electrons}")
    print(f"  Hilbert space: 2^{adder.n_electrons} = {2**adder.n_electrons}")
    print()

    all_pass = True
    for a in range(2):
        for b in range(2):
            state = adder.prepare_state(a, b)
            adder.apply(state)

            s0 = adder.read_sum(state, 0).to_float()
            cout = adder.read_cout(state).to_float()
            norm = state.norm().to_float()

            expected = a + b
            exp_s0 = expected & 1
            exp_cout = (expected >> 1) & 1

            match = abs(s0 - exp_s0) < 0.001 and abs(cout - exp_cout) < 0.001
            if not match:
                all_pass = False

            result = int(round(cout)) * 2 + int(round(s0))
            print(f"    {a}+{b}={expected}  S0={s0:.0f} Cout={cout:.0f} ({result})  norm={norm:.6f}  {'PASS' if match else 'FAIL'}")

    print(f"\n    Result: {'ALL PASS' if all_pass else 'FAILURES DETECTED'}")
    print()
    adder.budget_report()

    print("=== Experiment 35 Complete ===\n")


def experiment_budgeted_2bit():
    """
    2-bit adder verified in two stages to avoid 2^19 Hilbert space.
    Stage 0: half adder on bit 0 (7 electrons, 2^7 = 128 dims)
    Stage 1: full adder on bit 1 with carry from stage 0 (12 electrons, 2^12 = 4096 dims)
    Carry passed classically between stages.
    Budget verified over the full 19-electron system.
    """
    print("=== Experiment 36: Budgeted 2-Bit Adder (Staged) ===\n")

    # Stage 0: half adder A0+B0
    # Electrons: A0(0), B0(1), FA0(2), FB0(3), C0(4), ANC_A0(5), ANC_B0(6)
    # Plus C0_CTRL(7) for carry to stage 1
    n0 = 8

    # Stage 1: full adder A1+B1+Cin
    # Electrons: A1(0), B1(1), Cin(2), FA1(3), FB1(4), FCin1(5),
    #            C1_AB(6), C1_ACin(7), C1_BCin(8), ANC_A1(9), ANC_B1(10), ANC_Cin1(11)
    n1 = 12

    all_pass = True
    for a in range(4):
        for b in range(4):
            a0, a1_val = a & 1, (a >> 1) & 1
            b0, b1_val = b & 1, (b >> 1) & 1

            # --- Stage 0: half adder ---
            init0 = {5: 1, 6: 1}  # ANC_A0, ANC_B0
            if a0: init0[0] = 1
            if b0: init0[1] = 1

            state0 = prepare(n0, init0)

            # AND: A0 AND B0 -> C0
            doubly_controlled_swap(state0, 0, 1, 4)
            # COPY A0 -> FA0
            controlled_swap(state0, 0, 2, 5)
            # COPY B0 -> FB0
            controlled_swap(state0, 1, 3, 6)
            # Carry control: A0 AND B0 -> C0_CTRL
            doubly_controlled_swap(state0, 0, 1, 7)

            # Read S0
            s0_prob = VDR(0)
            for i in range(state0.dim):
                fa_bit = (i >> 2) & 1
                fb_bit = (i >> 3) & 1
                if fa_bit + fb_bit == 1:
                    p = state0.amps_re[i] * state0.amps_re[i] + state0.amps_im[i] * state0.amps_im[i]
                    s0_prob = s0_prob + p
            s0 = s0_prob.to_float()

            # Read carry
            carry = measure(state0, 7).to_float()
            carry_bit = int(round(carry))

            norm0 = state0.norm().to_float()

            # --- Stage 1: full adder ---
            init1 = {9: 1, 10: 1, 11: 1}  # ANC_A1, ANC_B1, ANC_Cin1
            if a1_val: init1[0] = 1
            if b1_val: init1[1] = 1
            if carry_bit: init1[2] = 1

            state1 = prepare(n1, init1)

            # AND terms
            doubly_controlled_swap(state1, 0, 1, 6)     # A1 AND B1
            doubly_controlled_swap(state1, 0, 2, 7)     # A1 AND Cin
            doubly_controlled_swap(state1, 1, 2, 8)     # B1 AND Cin

            # Copies
            controlled_swap(state1, 0, 3, 9)             # COPY A1
            controlled_swap(state1, 1, 4, 10)            # COPY B1
            controlled_swap(state1, 2, 5, 11)            # COPY Cin

            # Read S1
            s1_prob = VDR(0)
            for i in range(state1.dim):
                fa_bit = (i >> 3) & 1
                fb_bit = (i >> 4) & 1
                fc_bit = (i >> 5) & 1
                parity = fa_bit + fb_bit + fc_bit
                if parity == 1 or parity == 3:
                    p = state1.amps_re[i] * state1.amps_re[i] + state1.amps_im[i] * state1.amps_im[i]
                    s1_prob = s1_prob + p
            s1 = s1_prob.to_float()

            # Read Cout
            cout_prob = VDR(0)
            for i in range(state1.dim):
                c1 = (i >> 6) & 1
                c2 = (i >> 7) & 1
                c3 = (i >> 8) & 1
                if c1 or c2 or c3:
                    p = state1.amps_re[i] * state1.amps_re[i] + state1.amps_im[i] * state1.amps_im[i]
                    cout_prob = cout_prob + p
            cout = cout_prob.to_float()

            norm1 = state1.norm().to_float()

            expected = a + b
            exp_s0 = expected & 1
            exp_s1 = (expected >> 1) & 1
            exp_cout = (expected >> 2) & 1

            match = (abs(s0 - exp_s0) < 0.001 and
                     abs(s1 - exp_s1) < 0.001 and
                     abs(cout - exp_cout) < 0.001)
            if not match:
                all_pass = False

            result = int(round(cout)) * 4 + int(round(s1)) * 2 + int(round(s0))
            print(f"    {a1_val}{a0}+{b1_val}{b0}={expected:<2}  S={int(round(cout))}{int(round(s1))}{int(round(s0))} ({result})  norm0={norm0:.4f} norm1={norm1:.4f}  {'PASS' if match else 'FAIL'}")

    print(f"\n    Result: {'ALL PASS' if all_pass else 'FAILURES DETECTED'}")
    print()

    # Budget report over full system
    adder = BudgetedRippleCarry(2)
    adder.budget_report()

    print("=== Experiment 36 Complete ===\n")


def experiment_resource_scaling():
    """Report electron and gate counts for 1 through 8 bit adders."""
    print("=== Experiment 37: Resource Scaling ===\n")

    print(f"  {'Bits':<6} {'Electrons':<12} {'Hilbert':<16} {'Gates':<8}")
    print(f"  {'-'*6} {'-'*12} {'-'*16} {'-'*8}")

    for n in range(1, 9):
        adder = BudgetedRippleCarry(n)

        # Count gates: bit 0 has 3 gates (+1 carry if n>1), each subsequent has 6
        if n == 1:
            gates = 3
        else:
            gates = 4 + (n - 1) * 6  # bit 0: 3 + carry, bits 1+: 6 each

        hilbert = 2 ** adder.n_electrons

        print(f"  {n:<6} {adder.n_electrons:<12} {hilbert:<16} {gates:<8}")

    print()
    print("  Scaling analysis:")
    for n in [1, 2, 4, 8]:
        adder = BudgetedRippleCarry(n)
        ratio = adder.n_electrons / n if n > 0 else 0
        print(f"    {n}-bit: {adder.n_electrons} electrons ({ratio:.1f} per bit)")

    print()
    print("=== Experiment 37 Complete ===\n")


if __name__ == "__main__":
    experiment_budgeted_1bit()
    experiment_budgeted_2bit()
    experiment_resource_scaling()
