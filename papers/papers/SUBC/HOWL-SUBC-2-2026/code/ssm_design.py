# ssm_design.py
# Substrate Streaming Multiprocessor (SSM)
# H100-equivalent integer exact-arithmetic accelerator
# Compute + integrated RAM on one ²⁸Si die at 4K

from vdr import VDR
from substrate_sim_01 import COST_U1, COST_SU2
import math


# --- Physical constants ---

SI_BOND_NM = 0.235
SI_LATTICE_NM = 0.543
ELECTRON_MASS_KG = 9.109e-31
BALLISTIC_V_MS = 1e6
KB_J = 1.381e-23
E_LANDAUER_300K = KB_J * 300 * 0.693
E_LANDAUER_4K = KB_J * 4 * 0.693
ELECTRON_KE_J = 0.5 * ELECTRON_MASS_KG * BALLISTIC_V_MS ** 2


def mfp_pure_si(temp_k):
    """Electron MFP in pure ²⁸Si at temperature T."""
    if temp_k > 100:
        return 6000.0 / temp_k
    elif temp_k > 10:
        return 6000.0 / temp_k * (100.0 / temp_k) ** 0.5
    else:
        return min(1e6, 6e5 / max(temp_k, 0.1))


# --- Multiply-Add Unit ---

class MultiplyAddUnit:
    """8-bit integer multiply-add unit specifications."""

    def __init__(self, bit_width=8):
        self.bits = bit_width
        self.acc_bits = bit_width * 2  # accumulator width

        # Partial product: bits × bits AND gates
        self.pp_count = bit_width * bit_width
        self.pp_gates = self.pp_count  # 1 CCNOT each
        self.pp_electrons = self.pp_count * 3  # 3 per CCNOT target + 2 controls reused

        # Adder tree: log2(bits) levels
        self.tree_levels = int(math.ceil(math.log2(bit_width)))

        # Count gates and electrons per level
        self.tree_gates = 0
        self.tree_electrons = 0
        pairs = bit_width  # partial products to sum
        width = bit_width  # current sum width
        for level in range(self.tree_levels):
            n_adders = pairs // 2
            # Each adder: ~6*width gates, ~7*width-3 electrons (from scaling law)
            adder_gates = 6 * width - 3
            adder_electrons = 7 * width - 3  # path-routed, from experiment 41
            self.tree_gates += n_adders * adder_gates
            self.tree_electrons += n_adders * adder_electrons
            pairs = n_adders + (pairs % 2)
            width = width + 1  # sum is 1 bit wider

        # Accumulate: one adder at accumulator width
        self.acc_gates = 6 * self.acc_bits - 3
        self.acc_electrons = 7 * self.acc_bits - 3

        # Total
        self.total_gates = self.pp_gates + self.tree_gates + self.acc_gates
        self.total_electrons = self.pp_electrons + self.tree_electrons + self.acc_electrons

        # Critical path: 1 AND + tree_levels * carry chain + 1 acc carry chain
        self.critical_path_gates = 1 + self.tree_levels * bit_width + self.acc_bits
        self.critical_path_nm = self.critical_path_gates * SI_BOND_NM * 5  # 5 atoms per gate
        self.latency_fs = self.critical_path_nm * 1e-9 / BALLISTIC_V_MS * 1e15


class RAMCell:
    """Substrate RAM cell: path fork latch."""

    def __init__(self):
        self.loop_sites = 10
        self.loop_nm = self.loop_sites * SI_BOND_NM
        self.electrons_per_cell = 1  # data electron (controls are shared)
        self.area_nm2 = 20.0  # loop + fork + merge + walls

        # Write: 1 CNOT (U1 on data, U1 on control)
        self.write_cost = COST_U1
        # Read: 1 CNOT
        self.read_cost = COST_U1

    def retention_ns(self, temp_k):
        """Retention time before scattering, in nanoseconds."""
        mfp = mfp_pure_si(temp_k)
        total_path_nm = mfp  # electron scatters after MFP distance
        loops = total_path_nm / self.loop_nm
        time_per_loop_fs = self.loop_nm * 1e-9 / BALLISTIC_V_MS * 1e15
        total_fs = loops * time_per_loop_fs
        return total_fs / 1e6  # fs to ns


# --- SSM Configuration ---

class SSMConfig:
    """Substrate Streaming Multiprocessor configuration."""

    def __init__(self, array_dim=128, bit_width=8, mem_mb=8,
                 temp_k=4, batch_rate_ghz=1.0, redundancy=1):
        self.array_dim = array_dim
        self.bit_width = bit_width
        self.mem_mb = mem_mb
        self.temp_k = temp_k
        self.batch_rate_ghz = batch_rate_ghz
        self.redundancy = redundancy  # 1 = none, 3 = TMR, 5 = 5MR

        # Compute unit
        self.unit = MultiplyAddUnit(bit_width)

        # Array
        self.n_units = array_dim * array_dim * redundancy
        self.compute_electrons = self.n_units * self.unit.total_electrons
        self.compute_gates = self.n_units * self.unit.total_gates
        self.compute_area_nm2 = self.compute_electrons * 40.0  # ~40 nm² per electron path
        self.compute_area_mm2 = self.compute_area_nm2 / 1e12

        # Memory
        self.ram = RAMCell()
        self.mem_bits = mem_mb * 8 * 1024 * 1024
        self.mem_electrons = self.mem_bits * self.ram.electrons_per_cell
        self.mem_area_nm2 = self.mem_bits * self.ram.area_nm2
        self.mem_area_mm2 = self.mem_area_nm2 / 1e12

        # I/O
        # Edge channels: A inputs (left), B inputs (top), C outputs (bottom)
        self.io_a_channels = array_dim * bit_width
        self.io_b_channels = array_dim * bit_width
        self.io_c_channels = array_dim * bit_width * 2  # accumulator width
        self.io_total = self.io_a_channels + self.io_b_channels + self.io_c_channels
        self.io_electrons = self.io_total * 10  # routing paths
        self.io_area_mm2 = self.io_electrons * 40.0 / 1e12

        # Total die
        self.total_electrons = self.compute_electrons + self.mem_electrons + self.io_electrons
        self.total_area_mm2 = self.compute_area_mm2 + self.mem_area_mm2 + self.io_area_mm2
        self.die_side_mm = math.sqrt(self.total_area_mm2) * 1.2  # 20% margin for spacing

        # Performance
        self.ops_per_batch = array_dim * array_dim  # one MAC per unit per batch
        self.batch_rate_hz = batch_rate_ghz * 1e9
        self.tops = self.ops_per_batch * self.batch_rate_hz / 1e12

        # Latency
        self.compute_latency_fs = self.unit.latency_fs
        self.batch_period_ns = 1.0 / batch_rate_ghz

        # MFP check
        self.mfp_nm = mfp_pure_si(temp_k)
        self.path_margin = self.mfp_nm / self.unit.critical_path_nm

        # Reliability
        if self.path_margin > 20:
            self.single_path_reliability = 1.0 - math.exp(-self.path_margin)
        else:
            self.single_path_reliability = math.exp(-1.0 / self.path_margin)

        if redundancy == 1:
            self.system_reliability = self.single_path_reliability
        elif redundancy == 3:
            p = self.single_path_reliability
            self.system_reliability = 3 * p**2 * (1-p) + p**3
        elif redundancy == 5:
            p = self.single_path_reliability
            self.system_reliability = (10 * p**3 * (1-p)**2 +
                                       5 * p**4 * (1-p) + p**5)
        else:
            self.system_reliability = self.single_path_reliability

        # RAM retention
        self.ram_retention_ns = self.ram.retention_ns(temp_k)
        self.ram_cycles = self.ram_retention_ns / self.batch_period_ns

        # Power
        self.readout_bits_per_batch = self.io_c_channels
        e_landauer = E_LANDAUER_4K if temp_k <= 10 else E_LANDAUER_300K * temp_k / 300
        self.compute_heat_w = self.readout_bits_per_batch * e_landauer * self.batch_rate_hz
        self.compute_ke_w = self.compute_electrons * ELECTRON_KE_J * self.batch_rate_hz
        self.total_chip_w = self.compute_heat_w + self.compute_ke_w

        # Memory bandwidth
        self.bytes_per_batch = (self.io_a_channels + self.io_b_channels) / 8  # input bytes
        self.mem_bw_tbs = self.bytes_per_batch * self.batch_rate_hz / 1e12


class H100Ref:
    """NVIDIA H100 reference parameters."""
    INT8_TOPS = 1979
    FP16_TFLOPS = 990
    TDP_W = 700
    DIE_MM2 = 814
    HBM3_TB_S = 3.35
    TRANSISTORS_B = 80
    PROCESS_NM = 4
    PRICE_USD = 30000


# --- Experiments ---

def experiment_unit_params():
    """Multiply-add unit parameters at each bit width."""
    print("=== Experiment 55: Multiply-Add Unit Parameters ===\n")

    print(f"  {'Bits':<6} {'Gates':<8} {'Electrons':<12} {'Crit path':<12} {'Path (nm)':<12} {'Latency (fs)':<14}")
    print(f"  {'-'*6} {'-'*8} {'-'*12} {'-'*12} {'-'*12} {'-'*14}")

    for bits in [2, 4, 8, 16]:
        u = MultiplyAddUnit(bits)
        print(f"  {bits:<6} {u.total_gates:<8} {u.total_electrons:<12} {u.critical_path_gates:<12} {u.critical_path_nm:<12.1f} {u.latency_fs:<14.1f}")

    print()

    # MFP compatibility
    print(f"  MFP compatibility (pure ²⁸Si):")
    print(f"  {'Bits':<6} {'Path (nm)':<12} {'MFP@300K':<10} {'MFP@77K':<10} {'MFP@20K':<10} {'MFP@4K':<10}")
    print(f"  {'-'*6} {'-'*12} {'-'*10} {'-'*10} {'-'*10} {'-'*10}")

    for bits in [2, 4, 8, 16]:
        u = MultiplyAddUnit(bits)
        path = u.critical_path_nm
        fits = {}
        for t in [300, 77, 20, 4]:
            mfp = mfp_pure_si(t)
            margin = mfp / path
            fits[t] = f"{margin:.1f}x" if margin >= 1 else "FAIL"
        print(f"  {bits:<6} {path:<12.1f} {fits[300]:<10} {fits[77]:<10} {fits[20]:<10} {fits[4]:<10}")

    print()
    print("=== Experiment 55 Complete ===\n")


def experiment_ram_params():
    """RAM cell parameters at each temperature."""
    print("=== Experiment 56: RAM Cell Parameters ===\n")

    ram = RAMCell()

    print(f"  Cell: path fork latch, {ram.loop_sites} sites, {ram.loop_nm:.3f} nm loop")
    print(f"  Area: {ram.area_nm2:.0f} nm² per bit")
    print(f"  Write: U(1) = {COST_U1.to_float():.6f} per op")
    print(f"  Read:  U(1) = {COST_U1.to_float():.6f} per op")
    print()

    print(f"  {'Temp (K)':<10} {'MFP (nm)':<14} {'Retention (ns)':<16} {'Cycles@1GHz':<14} {'Status':<12}")
    print(f"  {'-'*10} {'-'*14} {'-'*16} {'-'*14} {'-'*12}")

    for t in [300, 77, 20, 10, 4, 1]:
        mfp = mfp_pure_si(t)
        ret = ram.retention_ns(t)
        cycles = ret  # at 1 GHz, 1 cycle = 1 ns
        if cycles >= 100:
            status = "STATIC"
        elif cycles >= 10:
            status = "LOW REFRESH"
        elif cycles >= 1:
            status = "REFRESH"
        else:
            status = "TOO SHORT"

        def fmt_mfp(nm):
            if nm >= 1e6: return f"{nm/1e6:.0f} mm"
            elif nm >= 1e3: return f"{nm/1e3:.1f} μm"
            else: return f"{nm:.1f} nm"

        print(f"  {t:<10} {fmt_mfp(mfp):<14} {ret:<16.2f} {cycles:<14.0f} {status:<12}")

    print()

    # Memory density comparison
    print(f"  Memory density comparison:")
    print(f"    Substrate RAM:  {ram.area_nm2:.0f} nm²/bit = {1e6/ram.area_nm2:.0f} Mbit/mm²")

    # SRAM 7nm: ~0.027 μm²/bit = 27,000 nm²/bit
    sram_7nm = 27000
    # SRAM 3nm: ~0.012 μm²/bit = 12,000 nm²/bit
    sram_3nm = 12000
    # HBM3 DRAM: ~0.003 μm²/bit = 3,000 nm²/bit
    dram_hbm3 = 3000

    print(f"    SRAM (7nm):     {sram_7nm:.0f} nm²/bit = {1e6/sram_7nm:.0f} Mbit/mm²")
    print(f"    SRAM (3nm):     {sram_3nm:.0f} nm²/bit = {1e6/sram_3nm:.0f} Mbit/mm²")
    print(f"    HBM3 DRAM:      {dram_hbm3:.0f} nm²/bit = {1e6/dram_hbm3:.0f} Mbit/mm²")
    print(f"    Substrate vs SRAM 3nm: {sram_3nm / ram.area_nm2:.0f}x denser")
    print(f"    Substrate vs HBM3:     {dram_hbm3 / ram.area_nm2:.0f}x denser")
    print()

    print("=== Experiment 56 Complete ===\n")


def experiment_ssm_configs():
    """Explore SSM configurations."""
    print("=== Experiment 57: SSM Configurations ===\n")

    configs = [
        ("SSM-S (small)",    32,  8,  1,   4, 1.0, 1),
        ("SSM-M (medium)",   64,  8,  4,   4, 1.0, 1),
        ("SSM-1 (target)",  128,  8,  8,   4, 1.0, 1),
        ("SSM-1T (TMR)",    128,  8,  8,   4, 1.0, 3),
        ("SSM-L (large)",   256,  8, 32,   4, 1.0, 1),
        ("SSM-77K",         128,  8,  8,  77, 1.0, 3),
        ("SSM-10G",         128,  8,  8,   4, 10.0, 1),
        ("SSM-4bit",        128,  4,  8, 300, 1.0, 1),
    ]

    print(f"  {'Config':<18} {'Array':<8} {'Bits':<6} {'RAM':<6} {'T(K)':<6} {'Rate':<6} {'Red':<5} {'TOPS':<10} {'Electrons':<12} {'Die(mm²)':<10}")
    print(f"  {'-'*18} {'-'*8} {'-'*6} {'-'*6} {'-'*6} {'-'*6} {'-'*5} {'-'*10} {'-'*12} {'-'*10}")

    for name, dim, bits, mem, temp, rate, red in configs:
        ssm = SSMConfig(dim, bits, mem, temp, rate, red)
        print(f"  {name:<18} {dim}×{dim:<4} {bits:<6} {mem}MB{'':<2} {temp:<6} {rate:<6} {red}x{'':<3} {ssm.tops:<10.0f} {ssm.total_electrons:<12} {ssm.total_area_mm2:<10.2f}")

    print()
    print("=== Experiment 57 Complete ===\n")


def experiment_ssm_vs_h100():
    """Detailed SSM-1 vs H100 comparison."""
    print("=== Experiment 58: SSM-1 vs H100 ===\n")

    ssm = SSMConfig(128, 8, 8, 4, 1.0, 1)
    h100 = H100Ref()

    print("  SUBSTRATE STREAMING MULTIPROCESSOR (SSM-1)")
    print("  vs NVIDIA H100")
    print()

    print(f"  {'Parameter':<30} {'H100':<24} {'SSM-1':<24} {'Ratio':<10}")
    print(f"  {'-'*30} {'-'*24} {'-'*24} {'-'*10}")

    # Compute
    ssm_tops = ssm.tops
    ratio_tops = ssm_tops / h100.INT8_TOPS
    print(f"  {'INT8 throughput (TOPS)':<30} {h100.INT8_TOPS:<24} {ssm_tops:<24.0f} {ratio_tops:<10.1f}x")

    # Latency
    h100_latency_ns = 1.0 / (h100.INT8_TOPS * 1e12 / (128*128)) * 1e9  # time for one 128x128 tile
    ssm_latency_ns = ssm.compute_latency_fs / 1e6
    print(f"  {'Tile latency (ns)':<30} {h100_latency_ns:<24.3f} {ssm_latency_ns:<24.6f} {h100_latency_ns/ssm_latency_ns:<10.0f}x")

    # Die
    print(f"  {'Die area (mm²)':<30} {h100.DIE_MM2:<24} {ssm.total_area_mm2:<24.2f} {h100.DIE_MM2/ssm.total_area_mm2:<10.0f}x")

    # Elements
    h100_elements = f"{h100.TRANSISTORS_B}B transistors"
    ssm_elements = f"{ssm.total_electrons/1e6:.1f}M electrons"
    print(f"  {'Active elements':<30} {h100_elements:<24} {ssm_elements:<24}")

    # Power
    print(f"  {'Chip compute power (W)':<30} {'~400':<24} {ssm.compute_heat_w:<24.6f} {400/ssm.compute_heat_w:<10.0f}x")
    print(f"  {'Chip total power (W)':<30} {h100.TDP_W:<24} {ssm.total_chip_w:<24.6f} {h100.TDP_W/ssm.total_chip_w:<10.0f}x")

    # System power
    ssm_system_w = 2000 + ssm.total_chip_w  # cryocooler + chip
    print(f"  {'System power (W)':<30} {h100.TDP_W:<24} {ssm_system_w:<24.0f} {h100.TDP_W/ssm_system_w:<10.2f}x")

    # Memory
    print(f"  {'On-chip memory':<30} {'80 MB L2 + HBM3':<24} {f'{ssm.mem_mb} MB integrated':<24}")
    print(f"  {'Memory bandwidth (TB/s)':<30} {h100.HBM3_TB_S:<24} {ssm.mem_bw_tbs:<24.2f}")
    print(f"  {'Memory density (Mbit/mm²)':<30} {f'{1e6/12000:.0f} (SRAM 3nm)':<24} {f'{1e6/20:.0f} (substrate)':<24}")

    # Precision
    print(f"  {'Arithmetic':<30} {'INT8/FP16/FP32 rounded':<24} {'INT8 exact (VDR)':<24}")
    print(f"  {'Accumulation error':<30} {'grows with chain length':<24} {'zero':<24}")
    print(f"  {'Deterministic':<30} {'no (thermal noise)':<24} {'yes':<24}")

    # Operating conditions
    print(f"  {'Temperature':<30} {'~85°C (junction)':<24} {'4 K':<24}")
    print(f"  {'Cooling':<30} {'liquid cooling':<24} {'GM cryocooler':<24}")
    print(f"  {'Process':<30} {'TSMC 4N':<24} {'atomic-precision':<24}")

    # Cost
    print(f"  {'Unit cost':<30} {'~$30,000':<24} {'~$35,000 (est.)':<24}")

    print()

    # MFP and reliability
    print(f"  SSM-1 operating margins:")
    print(f"    Critical path: {ssm.unit.critical_path_nm:.1f} nm")
    print(f"    MFP at {ssm.temp_k}K: {ssm.mfp_nm:.0f} nm")
    print(f"    Path margin: {ssm.path_margin:.0f}x")
    print(f"    Single-path reliability: {ssm.single_path_reliability*100:.4f}%")
    print(f"    System reliability: {ssm.system_reliability*100:.4f}%")
    print()
    print(f"    RAM retention: {ssm.ram_retention_ns:.0f} ns")
    print(f"    Batch period: {ssm.batch_period_ns:.1f} ns")
    print(f"    RAM cycles between refresh: {ssm.ram_cycles:.0f}")
    print(f"    RAM status: {'STATIC' if ssm.ram_cycles >= 100 else 'REFRESH NEEDED'}")
    print()

    # Performance per watt
    h100_tops_w = h100.INT8_TOPS / h100.TDP_W
    ssm_tops_w = ssm.tops / ssm_system_w
    print(f"  Performance per watt:")
    print(f"    H100: {h100_tops_w:.1f} TOPS/W")
    print(f"    SSM-1: {ssm_tops_w:.1f} TOPS/W (system)")
    print(f"    SSM-1: {ssm.tops / ssm.total_chip_w:.0f} TOPS/W (chip only)")
    print(f"    Ratio (system): {ssm_tops_w / h100_tops_w:.1f}x")
    print()

    # Performance per mm²
    h100_tops_mm2 = h100.INT8_TOPS / h100.DIE_MM2
    ssm_tops_mm2 = ssm.tops / ssm.total_area_mm2
    print(f"  Performance per mm²:")
    print(f"    H100: {h100_tops_mm2:.1f} TOPS/mm²")
    print(f"    SSM-1: {ssm_tops_mm2:.0f} TOPS/mm²")
    print(f"    Ratio: {ssm_tops_mm2 / h100_tops_mm2:.0f}x")
    print()

    print("=== Experiment 58 Complete ===\n")


def experiment_ssm_power_breakdown():
    """Detailed power analysis for SSM-1."""
    print("=== Experiment 59: SSM-1 Power Breakdown ===\n")

    ssm = SSMConfig(128, 8, 8, 4, 1.0, 1)

    print(f"  SSM-1 Power Analysis at {ssm.temp_k}K, {ssm.batch_rate_ghz} GHz batch rate")
    print()

    # Chip power
    print(f"  CHIP POWER:")
    print(f"    Gate dissipation:    0 W (reversible)")
    print(f"    Readout heat:        {ssm.compute_heat_w:.2e} W ({ssm.readout_bits_per_batch} bits × {E_LANDAUER_4K:.2e} J × {ssm.batch_rate_hz:.0e} Hz)")
    print(f"    Electron KE:         {ssm.compute_ke_w:.2e} W (recoverable)")
    print(f"    Total chip:          {ssm.total_chip_w:.2e} W")
    print()

    # Cryocooler power
    cryo_w = 2000  # typical 4K GM cryocooler
    cryo_efficiency = ssm.total_chip_w / cryo_w
    print(f"  CRYOCOOLER:")
    print(f"    Type:                GM closed-cycle, 2-stage")
    print(f"    Electrical input:    {cryo_w} W")
    print(f"    Heat removed at 4K:  ~1 W capacity")
    print(f"    Chip heat load:      {ssm.compute_heat_w:.2e} W")
    print(f"    Utilisation:         {ssm.compute_heat_w / 1.0 * 100:.6f}% of capacity")
    print(f"    The cryocooler runs at negligible load.")
    print(f"    Its power is for maintaining 4K, not for removing chip heat.")
    print()

    # I/O power (room temperature side)
    io_power_w = 50  # PCIe/CXL interface
    print(f"  I/O INTERFACE:")
    print(f"    PCIe/CXL:            {io_power_w} W (standard)")
    print()

    # Total system
    total_system = cryo_w + io_power_w
    print(f"  TOTAL SYSTEM:          {total_system} W")
    print(f"    Cryocooler:          {cryo_w} W ({cryo_w/total_system*100:.0f}%)")
    print(f"    I/O:                 {io_power_w} W ({io_power_w/total_system*100:.0f}%)")
    print(f"    Chip:                {ssm.total_chip_w:.2e} W (~0%)")
    print()

    # Comparison
    print(f"  POWER COMPARISON:")
    print(f"    H100:                700 W (compute-dominated)")
    print(f"    SSM-1:               {total_system} W (cryocooler-dominated)")
    print(f"    H100 compute:        ~400 W of 700 W = 57%")
    print(f"    SSM-1 compute:       {ssm.total_chip_w:.2e} W of {total_system} W = {ssm.total_chip_w/total_system*100:.6f}%")
    print()

    # Energy per operation
    h100_energy = 700 / (1979 * 1e12)  # J/op
    ssm_energy_system = total_system / (ssm.tops * 1e12)
    ssm_energy_chip = ssm.total_chip_w / (ssm.tops * 1e12)
    print(f"  ENERGY PER OPERATION:")
    print(f"    H100:                {h100_energy:.2e} J/op")
    print(f"    SSM-1 (system):      {ssm_energy_system:.2e} J/op")
    print(f"    SSM-1 (chip):        {ssm_energy_chip:.2e} J/op")
    print(f"    Ratio (system):      {h100_energy/ssm_energy_system:.1f}x")
    print(f"    Ratio (chip):        {h100_energy/ssm_energy_chip:.0f}x")
    print()

    print("=== Experiment 59 Complete ===\n")


def experiment_ssm_bom():
    """Full bill of materials for SSM-1."""
    print("=== Experiment 60: SSM-1 Bill of Materials ===\n")

    ssm = SSMConfig(128, 8, 8, 4, 1.0, 1)

    bom = [
        ("²⁸Si die (compute + RAM)", f"{ssm.die_side_mm:.1f}mm × {ssm.die_side_mm:.1f}mm, [111], 99.995%", 500),
        ("Copper Faraday cage", "12mm × 12mm × 6mm, 1mm wall", 5),
        ("Wire bonds", f"{ssm.io_total} channels, Au", 300),
        ("Cold-side carrier", "alumina PCB, 4K compatible", 200),
        ("Warm-side interface PCB", "FR4, PCIe/CXL connector", 150),
        ("Thermal link", "OFHC copper rod, cage to cold head", 100),
        ("Cryocooler (4K)", "2-stage GM, 1W at 4K, 2kW input", 30000),
        ("Vacuum housing", "SS304, indium seals, 150mm flange", 2500),
        ("Radiation shields", "Al, 2 stages (40K + 4K)", 500),
        ("Feedthrough connectors", f"hermetic, {ssm.io_total} pins", 1000),
        ("Power supply", "2.5 kW, cryocooler compressor", 600),
        ("PCIe/CXL controller", "FPGA or ASIC, data marshalling", 200),
        ("SRAM buffer (warm side)", "8 MB, standard", 10),
        ("Assembly, test, cal", "—", 3000),
    ]

    total = 0
    print(f"  {'Component':<35} {'Specification':<45} {'Cost ($)':<10}")
    print(f"  {'-'*35} {'-'*45} {'-'*10}")

    for comp, spec, cost in bom:
        print(f"  {comp:<35} {spec:<45} {cost:<10}")
        total += cost

    print(f"  {'-'*35} {'-'*45} {'-'*10}")
    print(f"  {'TOTAL':<35} {'':<45} {total:<10}")
    print()

    print(f"  Die parameters:")
    print(f"    Compute electrons:   {ssm.compute_electrons:,}")
    print(f"    Memory electrons:    {ssm.mem_electrons:,}")
    print(f"    I/O electrons:       {ssm.io_electrons:,}")
    print(f"    Total electrons:     {ssm.total_electrons:,}")
    print(f"    Compute area:        {ssm.compute_area_mm2:.2f} mm²")
    print(f"    Memory area:         {ssm.mem_area_mm2:.2f} mm²")
    print(f"    I/O area:            {ssm.io_area_mm2:.4f} mm²")
    print(f"    Total area:          {ssm.total_area_mm2:.2f} mm²")
    print(f"    Die side:            {ssm.die_side_mm:.1f} mm")
    print()

    print("=== Experiment 60 Complete ===\n")


def experiment_inference_workload():
    """Model a real inference workload: transformer attention layer."""
    print("=== Experiment 61: Transformer Inference Workload ===\n")

    ssm = SSMConfig(128, 8, 8, 4, 1.0, 1)

    # GPT-2 small attention: d_model=768, n_heads=12, head_dim=64
    # Q, K, V projections: 768 × 768 matrix multiply each
    # Attention: softmax(QK^T/√d_k)V — but we do integer MAC only

    d_model = 768
    n_heads = 12
    head_dim = 64
    seq_len = 1024

    print(f"  Transformer attention layer (GPT-2 scale):")
    print(f"    d_model: {d_model}")
    print(f"    n_heads: {n_heads}")
    print(f"    head_dim: {head_dim}")
    print(f"    seq_len: {seq_len}")
    print()

    # QKV projection: 3 × (seq_len × d_model) × (d_model × d_model)
    # Each is a matrix multiply: (1024 × 768) × (768 × 768)
    # Tiled into 128×128 tiles:
    # A tiles: ceil(1024/128) × ceil(768/128) = 8 × 6 = 48
    # B tiles: ceil(768/128) × ceil(768/128) = 6 × 6 = 36
    # Total tile-pairs per projection: 48 × 6 (inner dimension) = 288
    # (each C tile accumulates over 6 inner tiles)

    a_tiles = math.ceil(seq_len / 128) * math.ceil(d_model / 128)
    b_tiles = math.ceil(d_model / 128) * math.ceil(d_model / 128)
    inner_tiles = math.ceil(d_model / 128)
    c_tiles = math.ceil(seq_len / 128) * math.ceil(d_model / 128)
    tile_ops = c_tiles * inner_tiles  # tile-pair multiplies per projection

    total_tile_ops = tile_ops * 3  # Q, K, V projections

    # Attention score: (seq_len × head_dim) × (head_dim × seq_len) per head
    # Tiled: ceil(1024/128) × ceil(64/128) × ceil(1024/128) = 8 × 1 × 8 = 64 per head
    attn_tile_ops = (math.ceil(seq_len / 128) *
                     math.ceil(head_dim / 128) *
                     math.ceil(seq_len / 128)) * n_heads

    # Attention output: (seq_len × seq_len) × (seq_len × head_dim) per head
    # We skip softmax (not integer MAC). Just count the MAC ops.
    attn_out_tile_ops = (math.ceil(seq_len / 128) *
                         math.ceil(seq_len / 128) *
                         math.ceil(head_dim / 128)) * n_heads

    # Output projection: (seq_len × d_model) × (d_model × d_model)
    out_tile_ops = c_tiles * inner_tiles

    total_all = total_tile_ops + attn_tile_ops + attn_out_tile_ops + out_tile_ops

    print(f"  Tile operations (128×128 MAC each):")
    print(f"    QKV projections:   {total_tile_ops} tiles ({tile_ops} × 3)")
    print(f"    Attention scores:  {attn_tile_ops} tiles")
    print(f"    Attention output:  {attn_out_tile_ops} tiles")
    print(f"    Output projection: {out_tile_ops} tiles")
    print(f"    Total:             {total_all} tiles")
    print()

    # Time on SSM-1
    time_per_tile_ns = ssm.batch_period_ns  # 1 tile per batch
    total_time_ns = total_all * time_per_tile_ns
    total_time_us = total_time_ns / 1000

    print(f"  Time on SSM-1 at {ssm.batch_rate_ghz} GHz:")
    print(f"    Per tile:          {time_per_tile_ns:.1f} ns")
    print(f"    Total:             {total_time_us:.1f} μs")
    print()

    # Time on H100
    # H100 at 1979 TOPS INT8: ops per tile = 128³ = 2,097,152
    ops_per_tile = 128 * 128 * 128
    h100_tiles_per_s = H100Ref.INT8_TOPS * 1e12 / ops_per_tile
    h100_time_per_tile_ns = 1e9 / h100_tiles_per_s
    h100_total_ns = total_all * h100_time_per_tile_ns
    h100_total_us = h100_total_ns / 1000

    print(f"  Time on H100:")
    print(f"    Per tile:          {h100_time_per_tile_ns:.1f} ns")
    print(f"    Total:             {h100_total_us:.1f} μs")
    print()

    print(f"  Speedup (SSM-1 vs H100): {h100_total_us / total_time_us:.1f}x")
    print()

    # Tokens per second
    tokens_per_layer_us = total_time_us
    n_layers = 12  # GPT-2 small
    total_per_token_us = tokens_per_layer_us * n_layers
    tokens_per_s = 1e6 / total_per_token_us

    h100_per_token_us = h100_total_us * n_layers
    h100_tokens_per_s = 1e6 / h100_per_token_us

    print(f"  Token generation (GPT-2 small, {n_layers} layers):")
    print(f"    SSM-1: {total_per_token_us:.1f} μs/token = {tokens_per_s:.0f} tokens/s")
    print(f"    H100:  {h100_per_token_us:.1f} μs/token = {h100_tokens_per_s:.0f} tokens/s")
    print(f"    Speedup: {h100_per_token_us / total_per_token_us:.1f}x")
    print()

    print("=== Experiment 61 Complete ===\n")


if __name__ == "__main__":
    experiment_unit_params()
    experiment_ram_params()
    experiment_ssm_configs()
    experiment_ssm_vs_h100()
    experiment_ssm_power_breakdown()
    experiment_ssm_bom()
    experiment_inference_workload()
    