# buffer_relay.py
# Buffer electron pool: relay results between stages
# Tests: state transfer, chained buffers, budgeted half adder

from vdr import VDR
from hilbert_prop import JointState, COS_PI4, SIN_PI4, COS_PI8, SIN_PI8
from path_control import apply_controlled_gate
from substrate_sim_01 import FLOOR, COST_U1, COST_SU2


def measure(state, idx):
    """P(electron idx = |1>)."""
    prob = VDR(0)
    for i in range(state.dim):
        if (i >> idx) & 1:
            prob = prob + state.amps_re[i] * state.amps_re[i]
            prob = prob + state.amps_im[i] * state.amps_im[i]
    return prob


def prepare(n, bit_map):
    """Create JointState with specific initial bits."""
    state = JointState(n)
    idx = 0
    for electron, val in bit_map.items():
        if val:
            idx = idx | (1 << electron)
    state.amps_re[0] = VDR(0)
    state.amps_re[idx] = VDR(1)
    return state


def controlled_swap(state, ctrl, a, b):
    """Controlled double-SU(2): when ctrl=1, swap a and b."""
    apply_controlled_gate(state, ctrl, a, b, COS_PI4, SIN_PI4)
    apply_controlled_gate(state, ctrl, a, b, COS_PI4, SIN_PI4)


def doubly_controlled_swap(state, c1, c2, target):
    """Doubly controlled double-SU(2)."""
    from path_control import apply_doubly_controlled_gate
    apply_doubly_controlled_gate(state, c1, c2, target, COS_PI4, SIN_PI4)
    apply_doubly_controlled_gate(state, c1, c2, target, COS_PI4, SIN_PI4)


def unconditional_swap(state, a, b):
    """
    Double SU(2) on a-b.
    WARNING: this is a double bit-flip, NOT a value transfer.
    |00> -> |11>, |11> -> |00>, |01> -> |10>, |10> -> |01>.
    Only looks like a transfer when source=|1> and target=|0>.
    Use controlled_swap relay (experiment 28) for general value transfer.
    Cost: 2 * SU(2) = 1.0 on both a and b.
    """
    state.apply_gate(a, b, COS_PI4, SIN_PI4)
    state.apply_gate(a, b, COS_PI4, SIN_PI4)


class BudgetTracker:
    """Track tangle budget per electron across operations."""

    def __init__(self, names):
        self.names = list(names)
        self.budgets = {name: VDR(0) for name in names}

    def charge(self, name, cost):
        """Add cost to an electron's used budget."""
        self.budgets[name] = self.budgets[name] + cost

    def charge_unconditional_swap(self, a, b):
        """Two SU(2) gates on both electrons."""
        self.charge(a, VDR(2) * COST_SU2)
        self.charge(b, VDR(2) * COST_SU2)

    def charge_controlled_swap(self, ctrl, a, b):
        """Control uses U(1), targets use SU(2), doubled for swap."""
        self.charge(ctrl, VDR(2) * COST_U1)
        self.charge(a, VDR(2) * COST_SU2)
        self.charge(b, VDR(2) * COST_SU2)

    def charge_doubly_controlled_swap(self, c1, c2, target):
        """Two controls use U(1), target uses SU(2), doubled."""
        self.charge(c1, VDR(2) * COST_U1)
        self.charge(c2, VDR(2) * COST_U1)
        self.charge(target, VDR(2) * COST_SU2)

    def report(self):
        """Print budget report."""
        print("    Budget report:")
        over_list = []
        for name in self.names:
            used = self.budgets[name]
            free = VDR(1) - used
            over = used > VDR(1)
            status = "OVER" if over else "ok"
            print(f"      {name:>8}: used={used.to_float():.3f} free={free.to_float():.3f} {status}")
            if over:
                over_list.append(name)

        if over_list:
            print(f"    VIOLATIONS: {', '.join(over_list)}")
        else:
            print(f"    All within budget")
        print()
        return len(over_list) == 0


# --- Experiments ---

def experiment_state_transfer():
    """
    Basic state transfer: move value from electron A to buffer B.
    A starts with value, B starts |0>.
    After transfer: B has value, A has |0>.
    """
    print("=== Experiment 26: State Transfer ===\n")

    print("  Unconditional swap (double SU(2)):")
    print("  Source -> Buffer. Source becomes |0>, Buffer gets value.\n")

    all_pass = True
    for src_val in [0, 1]:
        # 2 electrons: SRC(0), BUF(1)
        state = prepare(2, {0: src_val})

        unconditional_swap(state, 0, 1)

        src_prob = measure(state, 0).to_float()
        buf_prob = measure(state, 1).to_float()
        norm = state.norm().to_float()

        # After swap: src should be 0, buf should be src_val
        exp_src = 0
        exp_buf = src_val
        match = abs(src_prob - exp_src) < 0.001 and abs(buf_prob - exp_buf) < 0.001

        if not match:
            all_pass = False

        print(f"    SRC={src_val}: after swap SRC={src_prob:.3f} BUF={buf_prob:.3f} norm={norm:.6f} {'PASS' if match else 'FAIL'}")

    print(f"\n    Result: {'ALL PASS' if all_pass else 'FAILURES DETECTED'}")
    print()

    # Budget
    bt = BudgetTracker(["SRC", "BUF"])
    bt.charge_unconditional_swap("SRC", "BUF")
    bt.report()

    print("=== Experiment 26 Complete ===\n")


def experiment_relay_chain():
    """
    Chain of buffer relays: A -> B1 -> B2 -> B3.
    Value must arrive at B3 intact.
    Each intermediate electron is consumed (budget spent).
    """
    print("=== Experiment 27: Relay Chain ===\n")

    # 4 electrons: SRC(0), B1(1), B2(2), B3(3)
    n = 4

    all_pass = True
    for src_val in [0, 1]:
        state = prepare(n, {0: src_val})

        unconditional_swap(state, 0, 1)  # SRC -> B1
        unconditional_swap(state, 1, 2)  # B1 -> B2
        unconditional_swap(state, 2, 3)  # B2 -> B3

        probs = [measure(state, i).to_float() for i in range(n)]
        norm = state.norm().to_float()

        # Only B3 should have the value
        exp = [0, 0, 0, src_val]
        match = all(abs(probs[i] - exp[i]) < 0.001 for i in range(n))
        if not match:
            all_pass = False

        prob_str = ' '.join(f'{p:.3f}' for p in probs)
        print(f"    SRC={src_val}: [{prob_str}] norm={norm:.6f} {'PASS' if match else 'FAIL'}")

    print(f"\n    Result: {'ALL PASS' if all_pass else 'FAILURES DETECTED'}")
    print()

    bt = BudgetTracker(["SRC", "B1", "B2", "B3"])
    bt.charge_unconditional_swap("SRC", "B1")
    bt.charge_unconditional_swap("B1", "B2")
    bt.charge_unconditional_swap("B2", "B3")
    bt.report()

    # Note: B1 is used twice (receive from SRC, send to B2)
    # Total on B1: 2 * 1.0 = 2.0 — OVER BUDGET
    # This means relay chains need dedicated one-use buffers

    print("    Issue: intermediate buffers used twice (receive + send).")
    print("    Each buffer must be single-use: receive OR send, not both.")
    print("    Solution: interleaved buffer pool.\n")

    print("=== Experiment 27 Complete ===\n")


def experiment_single_use_relay():
    """
    Correct relay chain with single-use buffers.
    Each buffer receives once and is never reused.
    The source electron sends to buffer.
    A fresh read electron copies the buffer value via controlled route.

    But copying also costs budget on the buffer.

    Actual solution: the buffer IS the wire.
    The electron does not get relayed.
    A fresh electron is injected at each stage,
    and the previous stage's output CONTROLS the fresh electron's path.

    SRC value -> controls fork for FRESH1
    FRESH1 value -> controls fork for FRESH2
    etc.

    Each control costs U(1) = 0.146 on the source.
    Each fresh electron takes a path set by the control.
    The fresh electron arrives at |0> or |1> based on the fork.

    But the fork IS the NOT problem — routing based on state.
    That requires a controlled swap, which costs SU(2) on the target.

    Minimum relay cost:
    - Source: U(1) control = 0.146
    - Fresh target: SU(2) swap = 1.000 (from swap with |1> ancilla)
    - Ancilla: SU(2) swap = 1.000

    Per relay hop: 1 source control + 1 fresh + 1 ancilla.
    Source can relay 6 times before its control budget is exhausted
    (6 * 0.146 = 0.878 < 1.0).
    """
    print("=== Experiment 28: Single-Use Relay ===\n")

    # Relay via controlled swap:
    # SRC controls swap of FRESH with ANC(|1>)
    # SRC=0: FRESH stays |0>, ANC stays |1> (no swap)
    # SRC=1: FRESH becomes |1>, ANC becomes |0> (swap)
    # FRESH now holds a copy of SRC's value.
    # SRC's budget: U(1) control cost only.

    # 3 electrons per hop: SRC(0), FRESH(1), ANC(2)
    n = 3

    print("  Single-hop relay: SRC -> FRESH via controlled swap with ANC")
    print("  SRC: control cost only (U(1) = 0.146)")
    print("  FRESH: swap cost (SU(2) = 1.000)")
    print("  ANC: swap cost (SU(2) = 1.000)")
    print()

    all_pass = True
    for src_val in [0, 1]:
        # ANC starts |1>
        init = {2: 1}
        if src_val:
            init[0] = 1

        state = prepare(n, init)
        controlled_swap(state, 0, 1, 2)  # SRC controls FRESH-ANC swap

        src_prob = measure(state, 0).to_float()
        fresh_prob = measure(state, 1).to_float()
        anc_prob = measure(state, 2).to_float()
        norm = state.norm().to_float()

        match = abs(fresh_prob - src_val) < 0.001
        if not match:
            all_pass = False

        print(f"    SRC={src_val}: SRC={src_prob:.3f} FRESH={fresh_prob:.3f} ANC={anc_prob:.3f} norm={norm:.6f} {'PASS' if match else 'FAIL'}")

    print(f"\n    Result: {'ALL PASS' if all_pass else 'FAILURES DETECTED'}")
    print()

    bt = BudgetTracker(["SRC", "FRESH", "ANC"])
    bt.charge_controlled_swap("SRC", "FRESH", "ANC")
    bt.report()

    print("    SRC used only U(1) control budget = 0.293")
    print("    SRC can control 3 more relays before budget exhausted")
    print(f"    Remaining: {(VDR(1) - VDR(2) * COST_U1).to_float():.3f}")
    print()

    print("=== Experiment 28 Complete ===\n")


def experiment_multi_hop_relay():
    """
    Multi-hop relay: SRC -> FRESH1 -> FRESH2 -> FRESH3
    Each hop uses a fresh electron and a fresh ancilla.
    SRC only pays control cost per hop.
    But FRESH1 pays control cost for the second hop + swap cost from first hop.
    So FRESH1 total = 1.0 (swap) + 0.293 (control) = 1.293 OVER.

    Solution: each hop's output electron is the NEXT hop's control.
    That electron was freshly created with full budget.
    It spent 1.0 on its swap. It has 0.0 left. Can't control.

    Real solution: the relay is not a chain.
    Each stage produces a fresh output electron.
    That output electron is the input to the next gate, not to another relay.
    The relay is single-hop. Stage outputs feed directly into the next stage's inputs.
    Budget is managed per-stage, not per-chain.
    """
    print("=== Experiment 29: Multi-Hop Budget Analysis ===\n")

    # Hop 1: SRC -> F1 (SRC pays U1 control)
    # Hop 2: F1 -> F2 (F1 pays U1 control + already paid SU2 swap = OVER)
    # This doesn't work.

    print("  Naive chain: SRC -> F1 -> F2")
    bt_naive = BudgetTracker(["SRC", "F1", "ANC1", "F2", "ANC2"])
    bt_naive.charge_controlled_swap("SRC", "F1", "ANC1")   # hop 1
    bt_naive.charge_controlled_swap("F1", "F2", "ANC2")    # hop 2: F1 controls
    bt_naive.report()

    print("  F1 is over budget: received value (1.0) + sent value (0.293) = 1.293")
    print()

    # Solution: parallel fan-out from SRC
    # SRC controls F1 (hop 1), SRC controls F2 (hop 2), etc.
    # Each hop costs SRC one U(1) control = 0.293
    # SRC can fan out to floor(1.0 / 0.293) = 3 copies before over budget

    print("  Fan-out solution: SRC controls multiple fresh electrons in parallel")

    max_fanout = 0
    budget = VDR(1)
    control_cost = VDR(2) * COST_U1
    while budget >= control_cost:
        budget = budget - control_cost
        max_fanout += 1

    print(f"    Control cost per fan-out: {control_cost.to_float():.3f}")
    print(f"    Max fan-out from one source: {max_fanout}")
    print(f"    Remaining budget after {max_fanout}: {budget.to_float():.3f}")
    print()

    # Test 3-way fan-out
    # SRC(0), F1(1), ANC1(2), F2(3), ANC2(4), F3(5), ANC3(6)
    n = 7
    print("  3-way fan-out test:")

    all_pass = True
    for src_val in [0, 1]:
        init = {2: 1, 4: 1, 6: 1}  # all ancillas |1>
        if src_val:
            init[0] = 1

        state = prepare(n, init)
        controlled_swap(state, 0, 1, 2)  # SRC -> F1
        controlled_swap(state, 0, 3, 4)  # SRC -> F2
        controlled_swap(state, 0, 5, 6)  # SRC -> F3

        f1 = measure(state, 1).to_float()
        f2 = measure(state, 3).to_float()
        f3 = measure(state, 5).to_float()
        norm = state.norm().to_float()

        match = (abs(f1 - src_val) < 0.001 and
                 abs(f2 - src_val) < 0.001 and
                 abs(f3 - src_val) < 0.001)
        if not match:
            all_pass = False

        print(f"    SRC={src_val}: F1={f1:.3f} F2={f2:.3f} F3={f3:.3f} norm={norm:.6f} {'PASS' if match else 'FAIL'}")

    print(f"\n    Result: {'ALL PASS' if all_pass else 'FAILURES DETECTED'}")
    print()

    bt = BudgetTracker(["SRC", "F1", "ANC1", "F2", "ANC2", "F3", "ANC3"])
    bt.charge_controlled_swap("SRC", "F1", "ANC1")
    bt.charge_controlled_swap("SRC", "F2", "ANC2")
    bt.charge_controlled_swap("SRC", "F3", "ANC3")
    bt.report()

    print("=== Experiment 29 Complete ===\n")


def experiment_budgeted_half_adder():
    """
    Half adder with all operations within budget.
    Uses buffer relays where needed.

    Strategy:
    - Input A fans out to: AND control, XOR control
    - Input B fans out to: AND control, XOR control
    - Each fan-out is a controlled swap (U1 cost on source)
    - Gate targets are fresh electrons

    Electron allocation:
    - A(0): input, used as control twice = 2 * U1 = 0.293
    - B(1): input, used as control twice = 2 * U1 = 0.293
    - CARRY(2): AND output, used as target once = SU2 = 1.0
    - SUM(3): XOR output stage 1, used as target once = SU2 = 1.0
    - ANC_XOR(4): XOR ancilla, starts |1>, used as target once = SU2 = 1.0
    - SUM2(5): XOR output stage 2, fresh target = SU2 = 1.0
    - ANC_XOR2(6): XOR ancilla 2, starts |1> = SU2 = 1.0

    XOR with budget awareness:
    - Stage 1: A controls SUM-ANC_XOR swap. SUM gets A's value.
      Cost: A=U1 control, SUM=SU2, ANC_XOR=SU2. SUM budget: 1.0 (spent).
    - Stage 2: B controls SUM2-ANC_XOR2 swap. SUM2 gets B's value.
      Cost: B=U1 control, SUM2=SU2, ANC_XOR2=SU2. SUM2 budget: 1.0 (spent).
    - But we need A XOR B, not A and B separately.
      We need B to conditionally flip the result of stage 1.
      Stage 1 result is on SUM. SUM budget is spent.
      Need to relay SUM to a fresh electron, then apply B's control.

    This is getting expensive. Let's count properly.
    """
    print("=== Experiment 30: Budgeted Half Adder ===\n")

    # Minimal budgeted XOR:
    # A controls RESULT-ANC1 swap: RESULT = A
    # B controls RESULT2-ANC2 swap: RESULT2 = B
    # To get XOR we need the sequential flip.
    # 
    # Alternative: use the two-control structure.
    # A XOR B = (A OR B) AND NOT(A AND B)
    # But that needs more gates.
    #
    # Simplest budgeted XOR:
    # ANC starts |1>
    # Step 1: A controls RESULT-ANC swap. RESULT gets A's value.
    #   A: +U1 control. RESULT: +SU2 swap. ANC: +SU2 swap.
    # Step 2: B needs to flip RESULT if B=1.
    #   RESULT is spent (1.0). Can't swap again.
    #   Relay RESULT to FRESH: costs RESULT U1 control = 0.293. OVER (1.0 + 0.293 = 1.293).
    #
    # RESULT cannot relay. It is fully consumed.
    # B must act on a FRESH electron that starts with RESULT's value.
    # But getting RESULT's value to FRESH requires RESULT to control, which costs budget it doesn't have.
    #
    # The fundamental constraint: an electron that has been a swap target (SU2 cost = 1.0)
    # cannot do ANYTHING else. Its budget is zero.
    #
    # Solution: the XOR must be done in one operation, not two.
    # Use a SINGLE controlled swap where the control is computed from A and B.
    #
    # Pre-compute A XOR B using the doubly-controlled approach?
    # No — that gives AND, not XOR.
    #
    # XOR in one step: impossible with these primitives.
    # XOR requires knowing both A and B, which requires two control operations on the target.
    #
    # Revised architecture: each gate target has budget for exactly ONE swap (1.0).
    # XOR needs TWO swaps on the same target. Therefore XOR cannot be done on
    # a single target electron.
    #
    # Solution: XOR needs TWO target electrons, one per input.
    # Then measure both outputs. XOR = exactly one of them is |1>.
    #
    # This is a measurement-based XOR:
    # F_A: controlled by A, starts |0>, becomes A's value. Cost: A=U1, F_A=SU2, ANC_A=SU2.
    # F_B: controlled by B, starts |0>, becomes B's value. Cost: B=U1, F_B=SU2, ANC_B=SU2.
    # XOR = P(F_A=1) + P(F_B=1) - 2*P(F_A=1 AND F_B=1)
    # 
    # But in the Hilbert space, F_A and F_B are entangled with their sources.
    # The joint probability P(F_A=1 AND F_B=1) is what we need to subtract.
    # This requires a readout, not a gate.
    #
    # In substrate computing: the XOR output is TWO wires, not one.
    # The downstream gate reads both wires. If the downstream gate is an AND,
    # it needs "exactly one of these two is |1>" which is the XOR condition.
    #
    # This changes the architecture. Let's implement it.

    # Budgeted half adder with split XOR output:
    # A(0), B(1): inputs
    # CARRY(2): AND output = A AND B
    # FA(3): copy of A for SUM computation
    # FB(4): copy of B for SUM computation  
    # ANC_A(5): ancilla for FA copy, starts |1>
    # ANC_B(6): ancilla for FB copy, starts |1>
    #
    # CARRY = A AND B (doubly controlled swap)
    # FA = copy of A (controlled swap A -> FA-ANC_A)
    # FB = copy of B (controlled swap B -> FB-ANC_B)
    # SUM = FA XOR FB = exactly one of FA, FB is |1>
    #   Read as: P(SUM=1) = P(FA=1) + P(FB=1) - 2*P(FA=1,FB=1)

    A, B, CARRY, FA, FB, ANC_A, ANC_B = 0, 1, 2, 3, 4, 5, 6
    n = 7

    expected = {
        (0, 0): (0, 0),  # (SUM, CARRY)
        (1, 0): (1, 0),
        (0, 1): (1, 0),
        (1, 1): (0, 1),
    }

    print(f"  Electrons: 7 (A, B, CARRY, FA, FB, ANC_A, ANC_B)")
    print(f"  Hilbert space: 2^7 = 128 dimensions")
    print(f"  SUM is computed from FA and FB marginals")
    print()

    all_pass = True
    for a_val in [0, 1]:
        for b_val in [0, 1]:
            init = {ANC_A: 1, ANC_B: 1}
            if a_val: init[A] = 1
            if b_val: init[B] = 1

            state = prepare(n, init)

            # CARRY = A AND B
            doubly_controlled_swap(state, A, B, CARRY)

            # FA = copy of A
            controlled_swap(state, A, FA, ANC_A)

            # FB = copy of B
            controlled_swap(state, B, FB, ANC_B)

            # Measure
            carry_prob = measure(state, CARRY).to_float()
            fa_prob = measure(state, FA).to_float()
            fb_prob = measure(state, FB).to_float()

            # SUM from marginals
            # In product state (no entanglement between FA and FB):
            # P(exactly one) = P(FA)*P(~FB) + P(~FA)*P(FB)
            # But FA and FB may be entangled through shared A,B sources.
            # Compute directly: sum over basis states where exactly one of FA,FB is |1>
            sum_prob = VDR(0)
            for i in range(state.dim):
                fa_bit = (i >> FA) & 1
                fb_bit = (i >> FB) & 1
                if fa_bit + fb_bit == 1:  # exactly one
                    p = state.amps_re[i] * state.amps_re[i] + state.amps_im[i] * state.amps_im[i]
                    sum_prob = sum_prob + p
            sum_val = sum_prob.to_float()

            norm = state.norm().to_float()

            exp_sum, exp_carry = expected[(a_val, b_val)]
            match = abs(sum_val - exp_sum) < 0.001 and abs(carry_prob - exp_carry) < 0.001
            if not match:
                all_pass = False

            print(f"    {a_val}+{b_val} = {carry_prob:.0f}{sum_val:.0f}  SUM={sum_val:.3f} CARRY={carry_prob:.3f}  norm={norm:.6f}  {'PASS' if match else 'FAIL'}")

    print(f"\n    Result: {'ALL PASS' if all_pass else 'FAILURES DETECTED'}")
    print()

    bt = BudgetTracker(["A", "B", "CARRY", "FA", "FB", "ANC_A", "ANC_B"])
    bt.charge_doubly_controlled_swap("A", "B", "CARRY")
    bt.charge_controlled_swap("A", "FA", "ANC_A")
    bt.charge_controlled_swap("B", "FB", "ANC_B")
    all_ok = bt.report()

    if all_ok:
        print("    FIRST FULLY BUDGETED HALF ADDER")
    print()

    print("=== Experiment 30 Complete ===\n")


def experiment_resource_summary():
    """Summary of substrate computing resource costs."""
    print("=== Experiment 31: Resource Cost Summary ===\n")

    u1 = COST_U1.to_float()
    su2 = COST_SU2.to_float()
    ctrl = (VDR(2) * COST_U1).to_float()
    swap = (VDR(2) * COST_SU2).to_float()

    print("  Primitive costs:")
    print(f"    U(1) channel:     {u1:.6f}")
    print(f"    SU(2) channel:    {su2:.6f}")
    print(f"    Control (2*U1):   {ctrl:.6f}")
    print(f"    Swap (2*SU2):     {swap:.6f}")
    print()

    max_controls = 0
    b = VDR(1)
    while b >= VDR(2) * COST_U1:
        b = b - VDR(2) * COST_U1
        max_controls += 1

    max_fanout = max_controls

    print("  Per-electron limits:")
    print(f"    Max controls from one electron:  {max_controls}")
    print(f"    Max fan-out from one electron:    {max_fanout}")
    print(f"    Max swaps on one electron:        1")
    print(f"    Budget after {max_controls} controls: {b.to_float():.6f}")
    print()

    print("  Gate costs (electrons needed):")
    print(f"    NOT:    0 electrons (wiring)")
    print(f"    COPY:   2 fresh + 1 control = 3 electrons per copy")
    print(f"    AND:    1 fresh output")
    print(f"    XOR:    2 fresh outputs (split readout)")
    print(f"    RELAY:  2 fresh + 1 control = 3 electrons per hop")
    print()

    print("  Half adder (budgeted):")
    print(f"    Inputs:   2 (A, B)")
    print(f"    Outputs:  3 (CARRY, FA, FB where SUM = exactly one of FA,FB)")
    print(f"    Ancillas: 2 (ANC_A, ANC_B)")
    print(f"    Total:    7 electrons")
    print()

    print("  Scaling law:")
    print(f"    N-bit ripple carry adder:")
    print(f"      Inputs:   2N")
    print(f"      Outputs:  N+1 (N sum bits + carry)")
    print(f"      Ancillas: ~5N (copies, XOR ancillas, carry intermediates)")
    print(f"      Total:    ~8N electrons")
    print(f"      Gates:    ~6N tangle operations")
    print()

    print("  Physical scale (silicon lattice, bond length 0.235nm):")
    print(f"    8-bit adder: ~64 electrons, ~48 gates")
    print(f"    Path width:  1 atom")
    print(f"    Gate width:  ~1.2nm (5 lattice sites)")
    print(f"    Chip area:   ~100nm x 100nm for 8-bit adder")
    print(f"    Clock:       transit time (no external clock)")
    print()

    print("=== Experiment 31 Complete ===\n")


if __name__ == "__main__":
    experiment_state_transfer()
    experiment_relay_chain()
    experiment_single_use_relay()
    experiment_multi_hop_relay()
    experiment_budgeted_half_adder()
    experiment_resource_summary()
    