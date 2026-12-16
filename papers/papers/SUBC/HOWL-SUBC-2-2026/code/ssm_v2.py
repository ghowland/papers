# ssm_v2.py
# SSM v2: corrected TOPS counting, stream-refresh RAM, external memory hierarchy
# Substrate Streaming Multiprocessor — H100-class integer accelerator

from vdr import VDR
from substrate_sim_01 import COST_U1
import math


# --- Physical constants ---

SI_BOND_NM = 0.235
ELECTRON_MASS_KG = 9.109e-31
BALLISTIC_V_MS = 1e6
KB_J = 1.381e-23
ELECTRON_CHARGE_C = 1.602e-19
ELECTRON_KE_J = 0.5 * ELECTRON_MASS_KG * BALLISTIC_V_MS ** 2


def mfp_pure_si(temp_k):
    """Electron MFP in pure ²⁸Si at temperature T (nm)."""
    if temp_k > 100:
        return 6000.0 / temp_k
    elif temp_k > 10:
        return 6000.0 / temp_k * (100.0 / temp_k) ** 0.5
    else:
        return min(1e6, 6e5 / max(temp_k, 0.1))


def e_landauer(temp_k):
    """Landauer limit at temperature T (joules)."""
    return KB_J * temp_k * 0.693


# --- Multiply-Add Unit ---

class MACUnit:
    """8-bit integer multiply-add unit."""

    def __init__(self, bits=8):
        self.bits = bits
        self.acc_bits = bits * 2

        # Partial products: bits² CCNOT gates
        self.pp_gates = bits * bits
        self.pp_electrons = bits * bits * 3

        # Adder tree
        self.tree_levels = int(math.ceil(math.log2(bits)))
        self.tree_gates = 0
        self.tree_electrons = 0
        pairs = bits
        width = bits
        for level in range(self.tree_levels):
            n_adders = pairs // 2
            adder_gates = 6 * width - 3
            adder_electrons = 7 * width - 3
            self.tree_gates += n_adders * adder_gates
            self.tree_electrons += n_adders * adder_electrons
            pairs = n_adders + (pairs % 2)
            width += 1

        # Accumulate adder
        self.acc_gates = 6 * self.acc_bits - 3
        self.acc_electrons = 7 * self.acc_bits - 3

        # Totals
        self.total_gates = self.pp_gates + self.tree_gates + self.acc_gates
        self.total_electrons = self.pp_electrons + self.tree_electrons + self.acc_electrons

        # Critical path
        self.crit_gates = 1 + self.tree_levels * bits + self.acc_bits
        self.crit_path_nm = self.crit_gates * SI_BOND_NM * 5
        self.latency_fs = (self.crit_path_nm * 1e-9 / BALLISTIC_V_MS) * 1e15


# --- Stream-Refresh RAM ---

class StreamRAM:
    """Continuous-refresh substrate RAM."""

    def __init__(self, capacity_kb, temp_k):
        self.capacity_kb = capacity_kb
        self.capacity_bits = capacity_kb * 1024 * 8
        self.temp_k = temp_k

        self.loop_sites = 10
        self.loop_nm = self.loop_sites * SI_BOND_NM
        self.cell_area_nm2 = 20.0

        # MFP and scattering
        self.mfp_nm = mfp_pure_si(temp_k)
        self.scatter_time_ns = (self.mfp_nm * 1e-9 / BALLISTIC_V_MS) * 1e9

        # Refresh rate: refresh before scattering, with 10x margin
        self.refresh_period_ns = self.scatter_time_ns / 10
        self.refresh_rate_ghz = 1.0 / self.refresh_period_ns

        # Current per bit: one electron per refresh
        self.current_per_bit_a = ELECTRON_CHARGE_C * self.refresh_rate_ghz * 1e9
        self.total_current_a = self.current_per_bit_a * self.capacity_bits
        self.total_current_ma = self.total_current_a * 1e3

        # Scatter probability per refresh transit
        self.scatter_prob = 1.0 - math.exp(-self.loop_nm / self.mfp_nm)
        self.reliability_per_refresh = 1.0 - self.scatter_prob

        # Area
        self.total_area_nm2 = self.capacity_bits * self.cell_area_nm2
        self.total_area_mm2 = self.total_area_nm2 / 1e12

        # Power: each refresh electron carries KE
        self.refresh_power_w = (self.capacity_bits * ELECTRON_KE_J *
                                self.refresh_rate_ghz * 1e9)
        # Readout heat per refresh: negligible (no Landauer — refresh is reversible handoff)
        # The exiting electron controls the entering electron. No irreversible erasure.
        self.heat_per_refresh_w = 0  # CNOT handoff is reversible

        # Budget per refresh electron
        self.budget_per_electron = VDR(2) * COST_U1  # enter loop + handoff CNOT


# --- SSM v2 Configuration ---

class SSMv2:
    """Substrate Streaming Multiprocessor v2."""

    def __init__(self, array_dim=128, bits=8, ram_kb=32, temp_k=4,
                 batch_rate_ghz=1.0):
        self.array_dim = array_dim
        self.bits = bits
        self.temp_k = temp_k
        self.batch_rate_ghz = batch_rate_ghz

        # Compute
        self.unit = MACUnit(bits)
        self.n_units = array_dim * array_dim
        self.compute_electrons = self.n_units * self.unit.total_electrons
        self.compute_gates = self.n_units * self.unit.total_gates
        self.compute_area_mm2 = self.compute_electrons * 40.0 / 1e12

        # RAM
        self.ram = StreamRAM(ram_kb, temp_k)

        # I/O
        self.io_a = array_dim * bits
        self.io_b = array_dim * bits
        self.io_c = array_dim * bits * 2
        self.io_total = self.io_a + self.io_b + self.io_c
        self.io_electrons = self.io_total * 10
        self.io_area_mm2 = self.io_electrons * 40.0 / 1e12

        # Die totals
        self.total_electrons = (self.compute_electrons +
                                self.ram.capacity_bits +
                                self.io_electrons)
        self.total_area_mm2 = (self.compute_area_mm2 +
                               self.ram.total_area_mm2 +
                               self.io_area_mm2)
        self.die_side_mm = math.sqrt(self.total_area_mm2) * 1.2

        # MFP check
        self.mfp_nm = mfp_pure_si(temp_k)
        self.path_margin = self.mfp_nm / self.unit.crit_path_nm

        # TOPS counting: each batch, each unit does ONE multiply-add
        # That is 2 INT8 ops in NVIDIA counting (1 mul + 1 add)
        self.macs_per_batch = self.n_units
        self.ops_per_batch = self.macs_per_batch * 2  # NVIDIA convention
        self.tops = self.ops_per_batch * batch_rate_ghz * 1e9 / 1e12

        # To compute one full tile C[128×128] = A[128×128] × B[128×128]:
        # Each output element accumulates 128 products.
        # The systolic array pipelines this: 128 batches to fill the pipeline,
        # then one result per batch thereafter (fully pipelined).
        # Sustained throughput after pipeline fill = same TOPS.
        self.pipeline_depth = array_dim
        self.pipeline_fill_ns = self.pipeline_depth / batch_rate_ghz

        # Latency
        self.batch_period_ns = 1.0 / batch_rate_ghz
        self.tile_latency_ns = self.pipeline_fill_ns  # first tile result

        # Power
        self.e_landauer = e_landauer(temp_k)
        self.readout_heat_w = self.io_c * self.e_landauer * batch_rate_ghz * 1e9
        self.compute_ke_w = self.compute_electrons * ELECTRON_KE_J * batch_rate_ghz * 1e9
        self.chip_power_w = self.readout_heat_w + self.compute_ke_w + self.ram.refresh_power_w

        # Memory bandwidth to host
        self.bytes_per_batch = (self.io_a + self.io_b) / 8
        self.host_bw_tbs = self.bytes_per_batch * batch_rate_ghz * 1e9 / 1e12


# --- Experiments ---

def experiment_stream_ram():
    """Stream-refresh RAM parameters."""
    print("=== Experiment 62: Stream-Refresh RAM ===\n")

    for temp in [77, 20, 10, 4, 1]:
        for kb in [1, 4, 16, 32]:
            ram = StreamRAM(kb, temp)
            print(f"  {temp:>3}K, {kb:>3}KB: "
                  f"scatter={ram.scatter_time_ns:.3f}ns "
                  f"refresh={ram.refresh_rate_ghz:.1f}GHz "
                  f"current={ram.total_current_ma:.3f}mA "
                  f"reliability={ram.reliability_per_refresh*100:.4f}% "
                  f"power={ram.refresh_power_w:.2e}W")

    print()

    # Detailed 4K 32KB analysis
    ram = StreamRAM(32, 4)
    print(f"  Detailed: 32 KB at 4K")
    print(f"    Bits:            {ram.capacity_bits:,}")
    print(f"    MFP:             {ram.mfp_nm:.0f} nm")
    print(f"    Scatter time:    {ram.scatter_time_ns:.3f} ns")
    print(f"    Refresh period:  {ram.refresh_period_ns:.4f} ns")
    print(f"    Refresh rate:    {ram.refresh_rate_ghz:.1f} GHz")
    print(f"    Current/bit:     {ram.current_per_bit_a:.2e} A")
    print(f"    Total current:   {ram.total_current_ma:.3f} mA")
    print(f"    Scatter/refresh: {ram.scatter_prob:.6f}")
    print(f"    Reliability:     {ram.reliability_per_refresh*100:.4f}%")
    print(f"    Area:            {ram.total_area_mm2:.4f} mm²")
    print(f"    Refresh power:   {ram.refresh_power_w:.2e} W")
    print(f"    Budget/electron: {ram.budget_per_electron.to_float():.3f}")
    print()

    print("=== Experiment 62 Complete ===\n")


def experiment_ssm_v2_spec():
    """Full SSM v2 specification."""
    print("=== Experiment 63: SSM v2 Specification ===\n")

    ssm = SSMv2(128, 8, 32, 4, 1.0)

    print(f"  SSM v2 — 128×128 INT8 Systolic Array")
    print(f"  Operating temperature: {ssm.temp_k}K")
    print(f"  Batch rate: {ssm.batch_rate_ghz} GHz")
    print()

    print(f"  COMPUTE:")
    print(f"    Units:           {ssm.n_units:,}")
    print(f"    Electrons/unit:  {ssm.unit.total_electrons}")
    print(f"    Gates/unit:      {ssm.unit.total_gates}")
    print(f"    Critical path:   {ssm.unit.crit_gates} gates, {ssm.unit.crit_path_nm:.1f} nm")
    print(f"    Latency/unit:    {ssm.unit.latency_fs:.1f} fs")
    print(f"    MFP margin:      {ssm.path_margin:.0f}x")
    print(f"    Compute area:    {ssm.compute_area_mm2:.4f} mm²")
    print()

    print(f"  MEMORY (stream-refresh):")
    print(f"    Capacity:        {ssm.ram.capacity_kb} KB (tile buffer)")
    print(f"    Refresh rate:    {ssm.ram.refresh_rate_ghz:.1f} GHz")
    print(f"    Refresh current: {ssm.ram.total_current_ma:.3f} mA")
    print(f"    Memory area:     {ssm.ram.total_area_mm2:.4f} mm²")
    print(f"    Refresh power:   {ssm.ram.refresh_power_w:.2e} W")
    print()

    print(f"  I/O:")
    print(f"    A input:         {ssm.io_a} channels")
    print(f"    B input:         {ssm.io_b} channels")
    print(f"    C output:        {ssm.io_c} channels")
    print(f"    Total:           {ssm.io_total} channels")
    print(f"    Host bandwidth:  {ssm.host_bw_tbs:.2f} TB/s")
    print()

    print(f"  DIE:")
    print(f"    Compute elec:    {ssm.compute_electrons:,}")
    print(f"    Memory bits:     {ssm.ram.capacity_bits:,}")
    print(f"    I/O elec:        {ssm.io_electrons:,}")
    print(f"    Total:           {ssm.total_electrons:,}")
    print(f"    Total area:      {ssm.total_area_mm2:.4f} mm²")
    print(f"    Die side:        {ssm.die_side_mm:.2f} mm")
    print()

    print(f"  PERFORMANCE:")
    print(f"    MACs/batch:      {ssm.macs_per_batch:,}")
    print(f"    INT8 TOPS:       {ssm.tops:.1f} (NVIDIA counting: mul+add = 2 ops)")
    print(f"    Pipeline depth:  {ssm.pipeline_depth} batches")
    print(f"    Pipeline fill:   {ssm.pipeline_fill_ns:.0f} ns")
    print(f"    Sustained rate:  {ssm.tops:.1f} TOPS after fill")
    print()

    print(f"  POWER:")
    print(f"    Readout heat:    {ssm.readout_heat_w:.2e} W")
    print(f"    Compute KE:      {ssm.compute_ke_w:.2e} W (recoverable)")
    print(f"    RAM refresh:     {ssm.ram.refresh_power_w:.2e} W (recoverable)")
    print(f"    Chip total:      {ssm.chip_power_w:.2e} W")
    print()

    print("=== Experiment 63 Complete ===\n")


def experiment_ssm_v2_vs_h100():
    """SSM v2 vs H100 comparison."""
    print("=== Experiment 64: SSM v2 vs H100 ===\n")

    ssm = SSMv2(128, 8, 32, 4, 1.0)

    # H100 reference
    h100_tops = 1979
    h100_tdp = 700
    h100_die_mm2 = 814
    h100_hbm_tbs = 3.35
    h100_price = 30000

    # SSM system power
    cryo_w = 2000
    io_w = 50
    ssm_system_w = cryo_w + io_w + ssm.chip_power_w

    print(f"  {'Parameter':<30} {'H100':<20} {'SSM v2':<20} {'Ratio':<10}")
    print(f"  {'-'*30} {'-'*20} {'-'*20} {'-'*10}")

    print(f"  {'INT8 TOPS':<30} {h100_tops:<20} {ssm.tops:<20.1f} {ssm.tops/h100_tops:<10.2f}x")
    print(f"  {'Die area (mm²)':<30} {h100_die_mm2:<20} {ssm.total_area_mm2:<20.4f} {h100_die_mm2/ssm.total_area_mm2:<10.0f}x")
    print(f"  {'Chip power (W)':<30} {h100_tdp:<20} {ssm.chip_power_w:<20.4f} {h100_tdp/ssm.chip_power_w:<10.0f}x")
    print(f"  {'System power (W)':<30} {h100_tdp:<20} {ssm_system_w:<20.0f} {h100_tdp/ssm_system_w:<10.2f}x")

    h100_tops_w = h100_tops / h100_tdp
    ssm_tops_w_sys = ssm.tops / ssm_system_w
    ssm_tops_w_chip = ssm.tops / ssm.chip_power_w
    print(f"  {'TOPS/W (system)':<30} {h100_tops_w:<20.1f} {ssm_tops_w_sys:<20.4f} {ssm_tops_w_sys/h100_tops_w:<10.3f}x")
    print(f"  {'TOPS/W (chip)':<30} {h100_tops_w:<20.1f} {ssm_tops_w_chip:<20.0f} {ssm_tops_w_chip/h100_tops_w:<10.0f}x")

    h100_tops_mm2 = h100_tops / h100_die_mm2
    ssm_tops_mm2 = ssm.tops / ssm.total_area_mm2
    print(f"  {'TOPS/mm²':<30} {h100_tops_mm2:<20.1f} {ssm_tops_mm2:<20.0f} {ssm_tops_mm2/h100_tops_mm2:<10.0f}x")

    print(f"  {'Memory bandwidth (TB/s)':<30} {h100_hbm_tbs:<20} {ssm.host_bw_tbs:<20.2f}")
    print(f"  {'On-chip buffer':<30} {'80MB L2+reg':<20} {f'{ssm.ram.capacity_kb}KB tile buf':<20}")
    print(f"  {'Precision':<30} {'INT8 rounded':<20} {'INT8 exact (VDR)':<20}")
    print(f"  {'Temperature':<30} {'358K (85°C)':<20} {f'{ssm.temp_k}K':<20}")
    print()

    # The honest assessment
    print(f"  ASSESSMENT:")
    print(f"    SSM v2 at 1 GHz batch delivers {ssm.tops:.1f} TOPS.")
    print(f"    H100 delivers {h100_tops} TOPS.")
    print(f"    SSM v2 is {h100_tops/ssm.tops:.0f}x slower in raw throughput.")
    print()
    print(f"    SSM v2 wins on:")
    print(f"      Chip power:    {h100_tdp/ssm.chip_power_w:.0f}x less")
    print(f"      Die area:      {h100_die_mm2/ssm.total_area_mm2:.0f}x smaller")
    print(f"      TOPS/mm²:      {ssm_tops_mm2/h100_tops_mm2:.0f}x denser")
    print(f"      Precision:     exact (zero accumulation error)")
    print(f"      Determinism:   identical results every run")
    print()
    print(f"    SSM v2 loses on:")
    print(f"      Raw TOPS:      {h100_tops/ssm.tops:.0f}x slower")
    print(f"      System power:  {ssm_system_w/h100_tdp:.1f}x more (cryocooler)")
    print(f"      TOPS/W system: {h100_tops_w/ssm_tops_w_sys:.0f}x worse")
    print(f"      Fabrication:   not yet manufacturable")
    print()

    # Path to H100 parity
    parity_rate_ghz = h100_tops / (ssm.n_units * 2) / 1e3
    print(f"  PATH TO H100 PARITY:")
    print(f"    Need {parity_rate_ghz:.0f} GHz batch rate for TOPS parity.")
    print(f"    Current single-electron sources: ~1-10 GHz.")
    print(f"    At 10 GHz batch rate: {ssm.tops * 10:.0f} TOPS = {ssm.tops*10/h100_tops:.1f}x H100.")
    print(f"    At 60 GHz batch rate: {ssm.tops * 60:.0f} TOPS = {ssm.tops*60/h100_tops:.1f}x H100.")
    print()

    print("=== Experiment 64 Complete ===\n")


def experiment_scaling_v2():
    """SSM v2 scaling across array sizes and batch rates."""
    print("=== Experiment 65: SSM v2 Scaling ===\n")

    print(f"  {'Config':<20} {'Array':<10} {'TOPS':<8} {'Die(mm²)':<10} {'Chip(W)':<10} {'RAM(mA)':<10}")
    print(f"  {'-'*20} {'-'*10} {'-'*8} {'-'*10} {'-'*10} {'-'*10}")

    configs = [
        ("SSM-S 1GHz",    32,  1.0),
        ("SSM-M 1GHz",    64,  1.0),
        ("SSM-1 1GHz",   128,  1.0),
        ("SSM-L 1GHz",   256,  1.0),
        ("SSM-1 10GHz",  128, 10.0),
        ("SSM-1 100GHz", 128, 100.0),
        ("SSM-L 10GHz",  256, 10.0),
    ]

    for name, dim, rate in configs:
        ssm = SSMv2(dim, 8, 32, 4, rate)
        print(f"  {name:<20} {dim}×{dim:<6} {ssm.tops:<8.0f} {ssm.total_area_mm2:<10.4f} {ssm.chip_power_w:<10.4f} {ssm.ram.total_current_ma:<10.3f}")

    print()

    # Identify the H100-equivalent config
    target_tops = 1979
    for rate in [1, 10, 20, 50, 60, 100]:
        ssm = SSMv2(128, 8, 32, 4, float(rate))
        if ssm.tops >= target_tops:
            print(f"  H100 parity: 128×128 at {rate} GHz = {ssm.tops:.0f} TOPS")
            print(f"    Die: {ssm.total_area_mm2:.4f} mm²")
            print(f"    Chip power: {ssm.chip_power_w:.2f} W")
            print(f"    RAM current: {ssm.ram.total_current_ma:.1f} mA")
            break

    print()
    print("=== Experiment 65 Complete ===\n")


if __name__ == "__main__":
    experiment_stream_ram()
    experiment_ssm_v2_spec()
    experiment_ssm_v2_vs_h100()
    experiment_scaling_v2()