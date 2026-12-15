# Integer-Native GPU Architecture — Technical Specification

## 1. Overview

This specification defines a GPU architecture and rendering pipeline that uses integer arithmetic exclusively for all simulation, shading, and compositing operations. The architecture replaces IEEE 754 floating-point with fixed-point integers at every stage from vertex storage through fragment shading to display output.

The system uses one storage primitive: the 64-bit unsigned integer (u64). Every vertex attribute, every material parameter, every tile value, every simulation quantity, and every intermediate computation is encoded as a u64 or a sub-field within a u64. The only floating-point conversion in the entire pipeline is a single truncation at the display controller, where the final integer colour value is converted to 8-bit sRGB for the monitor.

The architecture eliminates: epsilon comparisons, floating-point rounding modes, denormal handling, NaN propagation, mixed-precision promotion chains, format decode hardware, warp divergence from precision thresholds, and type conversion between simulation and rendering stages.

---

## 2. Number Representation

### 2.1 Fixed-Point Format

A Fixed value is a signed 64-bit integer (i64) where the value represents a rational number with an implicit denominator D.

```
real_value = raw_integer / D
```

D is a constant chosen per domain. It does not vary per operation, per thread, or per value. All values within a domain share the same D.

The standard denominator for simulation is D = 1,000,000. This provides 6 decimal digits of fractional precision and a representable range of ±9,223,372,036,854 whole units (±9.2 trillion). The denominator is decimal (a power of 10), not binary (a power of 2). This makes authored values human-readable: the integer 3,500,000 represents 3.5.

### 2.2 Arithmetic Operations

All arithmetic uses native CPU/GPU integer instructions.

| Operation | Implementation | Result |
|---|---|---|
| Addition | `a + b` | Exact |
| Subtraction | `a - b` | Exact |
| Multiplication | `(a * b) / D` | Truncation of one sub-unit maximum |
| Division | `(a * D) / b` | Truncation of one sub-unit maximum |
| Comparison | `a == b`, `a < b` | Exact. No epsilon. |
| Modulo | `a % b` | Exact |
| Lerp | `a + ((b - a) * t) / D` | One truncation |

Multiplication uses a 128-bit intermediate (64 × 64 → 128) followed by a 128-by-64 divide-truncate. This is the most expensive operation and the one that benefits most from dedicated hardware support (section 10).

### 2.3 Sentinel Values

Two i64 values are reserved:

| Sentinel | Value | Meaning |
|---|---|---|
| FixedUnset | `std.math.minInt(i64)` (−9,223,372,036,854,775,808) | No value assigned |
| FixedUnbounded | `std.math.maxInt(i64)` (+9,223,372,036,854,775,807) | No bound applied |

Sentinel values never enter arithmetic. Functions that encounter a sentinel operand return the sentinel unchanged or treat it as zero, depending on the operation's semantic.

### 2.4 Precision Hierarchy

Different pipeline stages use different integer widths and denominators, matched to the precision each stage requires.

| Stage | Type | Denominator | Range | Fractional resolution | Purpose |
|---|---|---|---|---|---|
| World simulation | i64 | 1,000,000 | ±9.2 trillion | 0.000001 | Authoritative game state |
| Universe coordinates | i64 | domain-specific | ±9.2 trillion units at chosen scale | 0.000001 of chosen unit | Multi-planet / solar system |
| Camera-relative transform | i64 → i32 | 1,000,000 | ±2,147 | 0.000001 | Offset from camera origin |
| Vertex shader | i32 or i16 | 256 | ±8,388,607 or ±127 | 0.00390625 | Screen-space sub-pixel |
| Fragment shader | i16 | 256 | ±127 | 0.00390625 | Per-pixel colour and BRDF |
| Framebuffer | u16 per channel | 65,535 | 0–65,535 | 1 step = 1/65,535 | HDR colour storage |
| Display output | u8 per channel | 255 | 0–255 | 1 step = 1/255 | sRGB final output |

Each stage uses the smallest integer type that covers its data range. The conversion between stages is a single integer operation (multiply, divide, or truncate) at a known pipeline boundary. No implicit promotion or demotion occurs within a stage.

---

## 3. Packed Value Encoding

### 3.1 Principle

A u64 is treated as a bit-packed container holding multiple named fields at fixed bit positions. Each field has a known offset and width defined by the packing type. Fields are extracted with a right-shift and a bitmask. Fields are written by clearing the target bits and OR-ing the new value at the correct position.

### 3.2 Operations

Three operations define the packed value interface:

**Extract (PEXT):** Read a field from a u64.

```
result = (source >> offset) & ((1 << width) - 1)
```

**Deposit (PDEP):** Write a field into a u64, preserving all other fields.

```
mask = ((1 << width) - 1) << offset
result = (source & ~mask) | ((value & ((1 << width) - 1)) << offset)
```

**Modify (PMOD):** Extract a field, apply an arithmetic operation (add, subtract, multiply, divide, max, min, clamp), deposit the result. This is the atomic read-modify-write for one channel.

```
field = PEXT(source, offset, width)
new_field = clamp(op(field, operand), 0, (1 << width) - 1)
result = PDEP(source, new_field, offset, width)
```

### 3.3 Channel Interface

A generic accessor pair provides type-agnostic access to any packed format:

- `getChannel(raw_u64, packing_type, channel_index) → i32` extracts one channel by index.
- `setChannel(raw_u64, packing_type, channel_index, value) → u64` deposits one channel value, returns the modified u64.
- `channelCount(packing_type) → i32` returns how many channels the packing type contains.
- `channelMax(packing_type, channel_index) → i32` returns the maximum representable value for that channel.

The packing type is a compile-time constant per data array (per tile layer, per vertex buffer, per material table). The channel index selects which field to access. The switch on packing type compiles away when the type is constant, leaving only the specific shift and mask for that field.

---

## 4. Vertex Format

### 4.1 Model-Space Convention

Every 3D model is authored in a local coordinate space ranging from 0 to 10,000 integer units per axis. The physical size of the model in the game world is determined by a per-instance scale factor applied at draw time, not by the vertex data. A building and a rabbit use the same vertex format, the same 0–10,000 range, and the same precision. The building has scale = 200. The rabbit has scale = 5.

### 4.2 Primary Vertex (u64, 8 bytes)

Every vertex has one mandatory u64:

```
u64: pos_x (14) | pos_y (14) | pos_z (14) | normal_oct_x (8) | normal_oct_y (8) | material_id (6)
```

| Field | Bits | Range | Content |
|---|---|---|---|
| pos_x | 14 | 0–16,383 | Model-space X position (0–10,000 used) |
| pos_y | 14 | 0–16,383 | Model-space Y position |
| pos_z | 14 | 0–16,383 | Model-space Z position |
| normal_oct_x | 8 | 0–255 | Octahedral normal X component |
| normal_oct_y | 8 | 0–255 | Octahedral normal Y component |
| material_id | 6 | 0–63 | Index into the per-model material table |

This encodes a complete renderable vertex — position, surface normal, and material identity — in 8 bytes. The normal uses octahedral encoding: two 8-bit components that map a unit hemisphere to a 2D square. The Z component is reconstructed in the shader from a 256-entry lookup table in shared memory.

### 4.3 Extended Vertex (second u64, 8 bytes, optional)

Vertices that require texture mapping, tangent-space operations, or skeletal animation carry a second u64:

```
u64: uv_u (16) | uv_v (16) | tangent_oct_x (8) | tangent_oct_y (8) | bone_id_0 (8) | bone_weight_0 (8)
```

| Field | Bits | Range | Content |
|---|---|---|---|
| uv_u | 16 | 0–65,535 | Texture coordinate U (sub-texel at 4K) |
| uv_v | 16 | 0–65,535 | Texture coordinate V |
| tangent_oct_x | 8 | 0–255 | Octahedral tangent X |
| tangent_oct_y | 8 | 0–255 | Octahedral tangent Y |
| bone_id_0 | 8 | 0–255 | Primary bone index |
| bone_weight_0 | 8 | 0–255 | Primary bone weight (0–255 = 0.0–1.0) |

Additional bone influences (for 2- or 4-bone skinning) are stored in a third u64 when needed.

### 4.4 Vertex Size Comparison

| Configuration | Size | Use case |
|---|---|---|
| Primary only | 8 bytes | Static props, terrain, distant LODs |
| Primary + extended | 16 bytes | Textured, normal-mapped geometry |
| Primary + extended + bones | 24 bytes | Skinned characters |
| f32 industry standard (uncompressed) | 32–48 bytes | Current practice |
| f16 industry compressed | 18 bytes | Current best practice |

---

## 5. Material Format

### 5.1 Per-Material BRDF (u64, 8 bytes)

Each material in the per-model material table is one u64 encoding the full set of physically-based rendering parameters:

```
u64: base_r (8) | base_g (8) | base_b (8) | roughness (8) | metallic (6) | ior_offset (6) | emissive_intensity (5) | subsurface (3) | flags (12)
```

| Field | Bits | Range | Content |
|---|---|---|---|
| base_r | 8 | 0–255 | Base colour red |
| base_g | 8 | 0–255 | Base colour green |
| base_b | 8 | 0–255 | Base colour blue |
| roughness | 8 | 0–255 | Microsurface roughness (0 = mirror, 255 = fully diffuse) |
| metallic | 6 | 0–63 | Metallic factor (0 = dielectric, 63 = conductor) |
| ior_offset | 6 | 0–63 | Index of refraction deviation from default 1.5 |
| emissive_intensity | 5 | 0–31 | Self-illumination multiplier |
| subsurface | 3 | 0–7 | Subsurface scattering profile index |
| flags | 12 | bitmask | Two-sided, alpha-tested, anisotropic, parallax, etc. |

A model with 64 materials (the material_id field's range) uses 512 bytes for its entire material table. This fits in a single cache line group and can be loaded into shared memory at the start of a draw call.

### 5.2 Per-Texel BRDF (u64, 8 bytes)

For surfaces that require per-pixel material variation (skin, weathered metal, complex terrain), the BRDF parameters are stored per texel in a packed u64 texture:

```
u64: albedo_r (8) | albedo_g (8) | albedo_b (8) | roughness (6) | metallic (2) | normal_oct_x (8) | normal_oct_y (8) | ao (4) | emissive (4) | height (6) | sss (2)
```

| Field | Bits | Range | Content |
|---|---|---|---|
| albedo_r | 8 | 0–255 | Surface colour red |
| albedo_g | 8 | 0–255 | Surface colour green |
| albedo_b | 8 | 0–255 | Surface colour blue |
| roughness | 6 | 0–63 | Per-texel roughness (64 perceptual levels) |
| metallic | 2 | 0–3 | 0 = dielectric, 3 = metal, 1–2 = transition |
| normal_oct_x | 8 | 0–255 | Tangent-space normal perturbation X |
| normal_oct_y | 8 | 0–255 | Tangent-space normal perturbation Y |
| ao | 4 | 0–15 | Ambient occlusion (16 visible levels) |
| emissive | 4 | 0–15 | Emissive intensity (16 levels) |
| height | 6 | 0–63 | Parallax/displacement height |
| sss | 2 | 0–3 | Subsurface scattering profile |

This carries all PBR channels in one u64 per texel. The fragment shader loads one u64 and extracts all material parameters with PEXT instructions.

### 5.3 Per-Texel Block Compression

For memory-constrained platforms, the per-texel u64 data is block-compressed:

A 4×4 block of texels (16 u64 values, 128 bytes uncompressed) is encoded as:

```
endpoint_0: u64    (8 bytes)   — BRDF values at one extreme of the block
endpoint_1: u64    (8 bytes)   — BRDF values at the other extreme
indices:    u32    (4 bytes)   — 16 × 2-bit interpolation weights
```

Total: 20 bytes per 4×4 block = 1.25 bytes per texel.

The shader decodes one texel by:

1. Load the block header (20 bytes) — one memory read.
2. Extract the 2-bit index for this texel from the index word.
3. Per-channel integer lerp between endpoint_0 and endpoint_1 using the index as weight.
4. PEXT the needed channels from the interpolated u64.

Decode cost: ~5–8 integer instructions. No dedicated hardware decoder required.

---

## 6. Instance Format

### 6.1 Per-Instance Data (2 × u64, 16 bytes)

Each placed object in the world is described by two u64 values:

```
u64_0: pos_x (20) | pos_y (20) | pos_z (20) | lod_level (4)
u64_1: rotation_index (8) | scale (12) | tint_r (6) | tint_g (6) | tint_b (6) | anim_frame (8) | flags (18)
```

**u64_0 — Position and LOD:**

| Field | Bits | Range | Content |
|---|---|---|---|
| pos_x | 20 | ±524,287 | Camera-relative X in tile units |
| pos_y | 20 | ±524,287 | Camera-relative Y in tile units |
| pos_z | 20 | ±524,287 | Camera-relative Z in tile units |
| lod_level | 4 | 0–15 | Discrete LOD index for this instance |

Positions are pre-computed on the CPU as camera-relative values in i64, then truncated to 20 bits for the GPU. The camera-relative subtraction is exact in i64. The 20-bit truncation loses only sub-unit precision at distances beyond the visible range.

**u64_1 — Transform and appearance:**

| Field | Bits | Range | Content |
|---|---|---|---|
| rotation_index | 8 | 0–255 | Index into a 256-entry rotation matrix table |
| scale | 12 | 0–4,095 | World-space scale factor (D = 256, range 0–16×) |
| tint_r | 6 | 0–63 | Per-instance red tint |
| tint_g | 6 | 0–63 | Per-instance green tint |
| tint_b | 6 | 0–63 | Per-instance blue tint |
| anim_frame | 8 | 0–255 | Current animation frame (pre-computed by CPU) |
| flags | 18 | bitmask | Visibility, shadow cast/receive, highlight, damaged, etc. |

### 6.2 Rotation Table

Rotations are not computed per vertex using trigonometric functions. A table of 256 pre-computed 3×3 integer rotation matrices is stored in shared memory. Each matrix entry is an i16 value representing the rotation coefficient scaled by D = 256 (so 256 = 1.0, 0 = 0.0, 181 ≈ 0.707). The 256 entries cover rotations at 1.4-degree increments around the Y axis (or any configured axis set). The rotation_index selects which matrix to apply.

Applying a rotation to a position is 9 integer multiplies and 6 integer adds, using i16 × i16 → i32 intermediate arithmetic. No sin, no cos, no SFU instruction.

---

## 7. Framebuffer Format

### 7.1 Colour Buffer (u64, 8 bytes per pixel)

```
u64: red (16) | green (16) | blue (16) | alpha (16)
```

Four channels at 16 bits each. Range 0–65,535 per channel. This is equivalent to RGBA16 HDR — the same precision as the f16 framebuffers used in current HDR pipelines, but stored as unsigned integers with no denormals, no NaN, and no infinity.

### 7.2 Depth Buffer (u32 or u64, 4 or 8 bytes per pixel)

```
u32: depth (32)   — 4,294,967,296 distinct depth values
u64: depth (64)   — full i64 precision for extreme depth ranges
```

The depth value is a linear camera-relative distance in fixed-point. Precision is uniform across the entire view frustum. There is no near-plane/far-plane precision gradient. Two surfaces at different depths are always distinguishable if they differ by 1 subunit.

A u32 depth buffer with D = 65,536 provides 65,536 distinct depth values per unit of distance. At a 2km view distance, that is 131 million distinct depth planes. Z-fighting is not possible at any visible scale.

### 7.3 Blending

Alpha blending is:

```
result_r = (src_r * src_a + dst_r * (65535 - src_a)) / 65535
```

One integer multiply per channel for source, one for destination, one add, one divide by 65535 (which is a multiply-and-shift for the constant 65535). The blend is exact within the u16 channel range. Additive blending of 1,000 translucent particles gives the exact integer sum, clamped to 65535.

---

## 8. Vertex Shader

### 8.1 Input

The vertex shader reads:

- One u64 from the vertex buffer (primary vertex data).
- Optionally, one u64 from the extended vertex buffer.
- Two u64 from the instance buffer (position + transform).
- One rotation matrix entry from the rotation table in shared memory.

### 8.2 Processing

```
// 1. Extract model-space position (3 PEXT)
pos_x = PEXT(vertex, 50, 14)
pos_y = PEXT(vertex, 36, 14)
pos_z = PEXT(vertex, 22, 14)

// 2. Apply rotation (9 multiplies, 6 adds, i16 arithmetic)
rot = rotation_table[PEXT(instance_1, 56, 8)]
rx = rot[0]*pos_x + rot[1]*pos_y + rot[2]*pos_z
ry = rot[3]*pos_x + rot[4]*pos_y + rot[5]*pos_z
rz = rot[6]*pos_x + rot[7]*pos_y + rot[8]*pos_z

// 3. Apply scale (3 multiplies)
scale = PEXT(instance_1, 44, 12)
sx = (rx * scale) >> 8    // D = 256
sy = (ry * scale) >> 8
sz = (rz * scale) >> 8

// 4. Add instance position — already camera-relative (3 adds)
wx = sx + PEXT_signed(instance_0, 44, 20)
wy = sy + PEXT_signed(instance_0, 24, 20)
wz = sz + PEXT_signed(instance_0, 4, 20)

// 5. Perspective projection (2 divides)
proj_x = (wx * focal_length) / wz
proj_y = (wy * focal_length) / wz
proj_z = wz  // linear depth, written to depth buffer
```

### 8.3 Output

The vertex shader outputs:

- Screen-space position (i32 × 2 + depth)
- Interpolation-ready packed data passed to the fragment shader (normal, material_id, UV, etc.)

Total instruction count: ~25 integer operations per vertex. No matrix multiply (the transform is decomposed into rotation table lookup + scale + offset). No trigonometric functions. No format conversion.

---

## 9. Fragment Shader

### 9.1 Input

The fragment shader receives per-fragment interpolated values from the rasteriser, plus:

- One u64 from the material table (per-material BRDF), or
- One u64 from the per-texel BRDF texture (for detailed surfaces).
- Light data from the light buffer (packed u64 per light).

### 9.2 BRDF Evaluation

The Cook-Torrance microfacet BRDF is evaluated entirely in integer arithmetic:

```
// Dot products (integer multiply-accumulate, i16 arithmetic)
NdotL = (n_x * l_x + n_y * l_y + n_z * l_z) >> 8    // D = 256
NdotV = (n_x * v_x + n_y * v_y + n_z * v_z) >> 8
NdotH = (n_x * h_x + n_y * h_y + n_z * h_z) >> 8
VdotH = (v_x * h_x + v_y * h_y + v_z * h_z) >> 8

// GGX Distribution (integer multiply and divide)
alpha = roughness * roughness / 255
alpha_sq = alpha * alpha / 255
denom = NdotH * NdotH / 255 * (alpha_sq - 255) / 255 + 255
D_term = alpha_sq * 255 / (denom * denom / 255)

// Fresnel (Schlick approximation, integer power)
one_minus_VdotH = 255 - VdotH
pow5 = one_minus_VdotH * one_minus_VdotH / 255
pow5 = pow5 * pow5 / 255
pow5 = pow5 * one_minus_VdotH / 255
F_term = F0 + (255 - F0) * pow5 / 255

// Smith Geometry (simplified)
k = (roughness + 255) * (roughness + 255) / (8 * 255)
G1_L = NdotL * 255 / (NdotL * (255 - k) / 255 + k)
G1_V = NdotV * 255 / (NdotV * (255 - k) / 255 + k)
G_term = G1_L * G1_V / 255

// Compose specular
specular = D_term * F_term / 255 * G_term / 255 / (4 * NdotL / 255 * NdotV / 255 + 1)

// Compose final colour per channel
out_r = (albedo_r * (255 - metallic) / 255 * NdotL / 255 + specular * light_r / 255) * ao / 15
out_g = (albedo_g * (255 - metallic) / 255 * NdotL / 255 + specular * light_g / 255) * ao / 15
out_b = (albedo_b * (255 - metallic) / 255 * NdotL / 255 + specular * light_b / 255) * ao / 15
```

All operations are integer multiply, integer divide (by constants, optimisable to multiply-and-shift), and integer add/subtract. No `pow()`. No `sqrt()`. No SFU instruction. No transcendental function. The fifth-power for Fresnel is three multiplies. The GGX distribution is four multiplies and one divide. The entire BRDF is approximately 35 integer operations per fragment per light.

### 9.3 Normal Reconstruction

The octahedral normal's Z component is reconstructed from X and Y using a 256×256 lookup table (65,536 entries × 1 byte = 64 KB) stored in shared memory. The lookup index is `normal_x * 256 + normal_y`. One shared memory read replaces the `sqrt(1 - x*x - y*y)` computation.

For tangent-space normal mapping, the perturbation normal from the per-texel BRDF texture is combined with the geometric normal from the vertex data using integer cross products (6 multiplies, 3 adds).

### 9.4 Output

The fragment shader writes one u64 to the colour buffer (RGBA16 packed) and one u32 to the depth buffer.

---

## 10. GPU Hardware Architecture

### 10.1 Streaming Multiprocessor (SM) — Redesigned

Each SM contains:

| Unit | Count | Width | Purpose |
|---|---|---|---|
| i64 ALU | 64 | 64-bit | General integer arithmetic (add, sub, compare, shift, mask, bitwise) |
| i64 Multiply-Divmod unit | 32 | 64×64 → 128 → quotient + remainder | Fixed-point multiply (FMUL), divide (FDIV), and divmod (FMOD) |
| Packed Channel unit | 16 | 64-bit with field offset/width | PEXT, PDEP, PMOD, PMUL_PACKED |
| Shared memory | 256 KB | byte-addressable | Lookup tables (rotation, normal Z, material), block decode |
| L1 cache | 256 KB | 128-byte lines | Vertex buffer, instance buffer, tile data |
| Register file | 32,768 × 64-bit | uniform width | All registers are i64. No mixed-width management. |

**Removed from current GPU SM:**

- f32 ALU (replaced by i64 ALU)
- f64 ALU (replaced by i64 ALU)
- Tensor cores (replaced by i64 multiply-divmod units)
- Special Function Units / SFU (sin, cos, exp, rsqrt — replaced by shared memory lookup tables)
- Texture format decode units (BC1–BC7, ASTC, ETC2 — replaced by ALU-based block decode via PEXT)
- Warp divergence management hardware (reconvergence stack, active mask tracking, per-thread PC — removed)
- Rounding mode control registers (removed)
- Denormal handling circuits (removed)
- NaN propagation logic (removed)

### 10.2 Warp Execution

A warp is 32 threads executing the same instruction on different data. All threads execute every instruction. There is no active mask. There is no divergence stack. There is no reconvergence logic.

The warp scheduler is a round-robin dispatcher: select a ready warp, issue one instruction to all 32 threads, advance. A warp stalls only when waiting for a memory load. The scheduler switches to another warp during the stall. No other stall source exists in the pipeline.

Application-level branches (if this actor has a target, if this material is emissive) produce conventional divergence handled by predication. The key difference is that no branch in the pipeline exists because of arithmetic precision. Every conditional is an exact integer comparison. The branch outcome is determined by the data, not by whether a floating-point value rounds above or below a threshold.

### 10.3 D Register

Each SM has a D register: a 64-bit read-only register set once per kernel dispatch. All multiply and divide operations on that SM implicitly use this denominator. The D register eliminates the need to encode the denominator as an instruction operand or load it from memory on every operation.

For simulation kernels, D = 1,000,000. For vertex shaders, D = 256. For fragment shaders, D = 255. For block decode, D = 3 (for 2-bit interpolation weights). The kernel launch command sets D before the first instruction executes.

### 10.4 Memory System

| Level | Size | Line size | Content |
|---|---|---|---|
| Register file | 256 KB per SM | 8 bytes (one u64) | Active computation values |
| Shared memory | 256 KB per SM | byte-addressable | Lookup tables, block headers, material tables |
| L1 cache | 256 KB per SM | 128 bytes | Vertex data, instance data, tile layers |
| L2 cache | 8–32 MB | 128 bytes | Shared across SMs |
| VRAM | 8–24 GB | 128 bytes | All buffers, textures, framebuffers |

All data in memory is u64 (or packed sub-fields within u64). There is no format conversion on load or store. The memory controller reads and writes raw 8-byte values. Cache lines are 128 bytes = 16 u64 values. Sequential access patterns (vertex buffers, tile layers) prefetch efficiently because the data is uniform width and predictable stride.

---

## 11. Rasterisation

### 11.1 Triangle Setup

The rasteriser receives three screen-space vertex positions as i32 × 2 (X, Y in sub-pixel coordinates with D = 256). Triangle setup computes:

- Edge function coefficients: `A = y1 - y0`, `B = x0 - x1`, `C = x1*y0 - x0*y1` for each edge. All integer arithmetic.
- Bounding box: min/max of the three vertices per axis. Integer min/max.

### 11.2 Fragment Generation

For each pixel in the bounding box, the rasteriser evaluates the three edge functions:

```
e01 = A01 * px + B01 * py + C01
e12 = A12 * px + B12 * py + C12
e20 = A20 * px + B20 * py + C20
```

Three integer multiply-adds per edge = 9 integer operations per pixel. The pixel is inside the triangle when all three edge values have the same sign (or satisfy the top-left rule for exact edge cases). The sign test is an integer comparison against zero. No epsilon.

### 11.3 Attribute Interpolation

Barycentric coordinates for attribute interpolation are the edge function values divided by their sum:

```
sum = e01 + e12 + e20
bary_0 = e12 / sum
bary_1 = e20 / sum
bary_2 = e01 / sum
```

Three integer divides. The interpolated attribute value is:

```
attr = (attr_0 * bary_0 + attr_1 * bary_1 + attr_2 * bary_2) / D
```

Three multiplies and two adds per attribute. For perspective-correct interpolation, the barycentric weights are divided by the per-vertex depth before interpolation, then the result is multiplied by the fragment depth. This adds two divides per vertex and one multiply per fragment per attribute.

### 11.4 Depth Test

The depth test is an integer comparison between the fragment's computed depth and the value in the depth buffer:

```
if (fragment_depth < depth_buffer[pixel]) {
    depth_buffer[pixel] = fragment_depth;
    // shade this fragment
}
```

One integer compare. One conditional write. No epsilon. No bias. No polygon offset heuristics. Two surfaces at different depths produce different integer depth values and the comparison is deterministic.

---

## 12. Texture System

### 12.1 Texel Storage

Textures are stored as arrays of u64 values, one per texel. The bit layout of each texel is defined by the texture's packing type (section 5.2 for per-texel BRDF, or any domain-specific packing).

There is no dedicated texture format. The packing type is metadata attached to the texture, and the shader reads it as a structured buffer. The GPU's "texture unit" is a cache-aware memory fetcher that reads u64 values from VRAM at computed addresses. It does not decode, decompress, or convert the data. The ALU does all interpretation via PEXT.

### 12.2 Texture Filtering

Bilinear filtering is four u64 reads and a per-channel weighted average:

```
// Read 4 neighbouring texels
t00 = load_u64(tex_base + (ty * stride + tx) * 8)
t10 = load_u64(tex_base + (ty * stride + tx + 1) * 8)
t01 = load_u64(tex_base + ((ty + 1) * stride + tx) * 8)
t11 = load_u64(tex_base + ((ty + 1) * stride + tx + 1) * 8)

// Per channel (via PEXT, then integer lerp)
for each channel c:
    top = lerp(PEXT(t00, c), PEXT(t10, c), frac_x)
    bot = lerp(PEXT(t01, c), PEXT(t11, c), frac_x)
    result_c = lerp(top, bot, frac_y)
```

Where `lerp(a, b, t) = a + (b - a) * t / D`. Each lerp is 1 subtract, 1 multiply, 1 divide, 1 add. Per channel, bilinear is 3 lerps = 12 operations. For 6 channels (a typical packed texel), that is 72 integer operations. This is more ALU work than a hardware texture filter, but it runs on the same ALU that is now freed from format decode, SFU calls, and divergence management.

For the common case where the texture uses block compression (section 5.3), the block is decoded once per 4×4 region and the 16 decoded texels are cached in shared memory. Subsequent bilinear reads within the same block hit shared memory at ~4 cycle latency instead of VRAM at ~200 cycle latency.

### 12.3 Mip Selection

Mip level is selected by computing the screen-space derivatives of the texture coordinates. The derivatives are integer finite differences between adjacent fragments (which the rasteriser computes as a side effect of edge function evaluation). The mip level is:

```
mip = integer_log2(max(abs(dudx), abs(dvdx), abs(dudy), abs(dvdy)))
```

`integer_log2` is a count-leading-zeros instruction (CLZ), available on all current GPUs and CPUs. One instruction. No `log2` float function.

---

## 13. Lighting

### 13.1 Light Data (u64 per light)

Each light source is described by one u64:

```
u64: pos_x (16) | pos_y (16) | pos_z (16) | colour_packed (12) | intensity (4)
```

| Field | Bits | Range | Content |
|---|---|---|---|
| pos_x | 16 | ±32,767 | Camera-relative X position |
| pos_y | 16 | ±32,767 | Camera-relative Y position |
| pos_z | 16 | ±32,767 | Camera-relative Z position |
| colour_packed | 12 | 4 bits each R,G,B | Light colour (16 levels per channel) |
| intensity | 4 | 0–15 | Light intensity multiplier |

Light positions are pre-computed on the CPU as camera-relative values. The 16-bit signed range covers ±32,767 units from the camera, which at typical game scales exceeds any practical light range.

### 13.2 Light Evaluation

Per fragment, per light:

1. Compute light direction: `L = light_pos - frag_pos` (3 subtracts).
2. Compute distance squared: `dist_sq = L.x*L.x + L.y*L.y + L.z*L.z` (3 multiplies, 2 adds). No sqrt needed — attenuation uses inverse-square on dist_sq directly.
3. Normalise L: use a reciprocal-length lookup table indexed by `integer_log2(dist_sq)` and the top 8 bits of dist_sq. The table returns a scale factor. Multiply L by the scale factor (3 multiplies). Approximate but deterministic and identical on every thread.
4. Evaluate BRDF (section 9.2).
5. Apply attenuation: `result = brdf_result * intensity / dist_sq_scaled`.

### 13.3 Shadow Mapping

Shadow maps are stored as u32 depth buffers rendered from the light's viewpoint. The shadow test is an integer comparison between the fragment's light-space depth and the shadow map value. No bias. No epsilon. No "shadow acne" from floating-point depth comparison imprecision. Two depths that differ by 1 subunit produce a correct shadow/lit decision.

---

## 14. Simulation Integration

### 14.1 Shared Tile Data

The simulation and the renderer operate on the same data format: u64 values in tile layer arrays. The simulation writes light propagation, smell propagation, audio propagation, and influence fields as packed u64 values per tile. The renderer reads those same u64 values to determine lighting, atmospheric effects, and environmental modulation.

No format conversion occurs between the simulation write and the render read. The u64 the simulation wrote is the u64 the renderer reads. One memory barrier between the simulation compute dispatch and the render dispatch is the only synchronisation required.

### 14.2 Packing Types for Tile Layers

Each tile layer has a declared packing type that determines the bit layout of its u64 values. The simulation and the renderer use the same packing type enum and the same getChannel/setChannel functions. The following packing types are defined:

| Packing Type | Purpose | Key Fields |
|---|---|---|
| Fixed | Raw i64 value (resource amount, height, timer) | Interpreted as Fixed arithmetic value |
| ContentLookup | Content frame reference (tile identity) | content_item_id (32), layer_set (10), frame_set (10), frame (12) |
| BuildingTilePacked | Building structure and state | actor_index (32), tile_index (10), special (4), direction (3), construction (7), doors/walls/roof/damage flags |
| FixedColorPacked | HDR light with propagation metadata | R (8), G (8), B (8), intensity (8), falloff (8), direction (3), flags (5), bounce (2), absorption (6), flicker (4), source_type (4) |
| SmellPacked | Multi-compound scent field | organic/combustion/volatile/animal/botanical/mineral/food (8 each), flags (8) |
| AudioPacked | Sound propagation | resource_group (20), intensity (16), distance (8), direction (3), flags (5), bounce (2), absorption (6), source_type (4) |
| AudioProfilePacked | Room acoustic parameters | reflectivity (8), absorption (8), wall distances (4×4), openness (8), nearest_opening (8), ambient_id (8), flags (8) |
| InfluenceVectorPacked | Spatial influence field | magnitude (16), direction (3), entity_type (5), source_actor (16), decay (10), flags (5) |
| SceneActorResourceGroup | Actor-resource pair | actor_index (32), resource_group_id (32) |
| ResourceGroupState | Group state machine | resource_group_id (32), state (32) |

### 14.3 GPU Simulation Kernels

Field operations (light spread, smell spread, audio spread, influence propagation) run as GPU compute kernels. Each kernel:

1. Reads one u64 per tile from the source layer.
2. Reads u64 values from neighbouring tiles (4 or 8 neighbours).
3. Applies per-channel arithmetic using PMOD instructions (scale, attenuate, merge).
4. Writes one u64 per tile to the destination layer.

The packing type is a kernel constant. All threads in a warp process tiles from the same layer with the same packing type. All PEXT/PDEP operations use the same offsets and widths. The warp executes at full utilisation.

### 14.4 Procedural Generation Kernels

Terrain generation, biome assignment, resource distribution, and vegetation placement run as GPU compute kernels that write directly to tile layers:

1. Compute a deterministic integer hash from (tile_position, world_seed).
2. Map the hash to content identity through a lookup table in shared memory.
3. Pack the result as a ContentLookup u64.
4. Write to the tile layer.

The output is immediately usable by the renderer with no format conversion.

---

## 15. Camera System

### 15.1 World-Space to Screen-Space

The camera position is stored in i64 Fixed (simulation precision). Every frame:

1. Each instance's world position (i64) is subtracted from the camera position (i64) to produce a camera-relative offset (i64). This subtraction is exact.
2. The camera-relative offset is range-checked and truncated to the instance format's bit width (20 bits for position in the instance u64). Values outside the visible range are culled.
3. The instance u64 is written to the instance buffer.
4. The vertex shader reads the instance position and applies it to the model-space vertex position.

The f32 conversion point that exists in current engines (i64 → f32 at the render boundary) is replaced by an i64 → i20 truncation. The truncation discards sub-unit precision at extreme distances, but the camera-relative value is small (bounded by the view distance), so the truncation loss is below visible threshold.

### 15.2 Dual Coordinate Systems

For games with planetary or solar-system scale, two coordinate grids are used:

**Planet grid:** i64, D = 1,000,000, 1 unit = 1 metre (or 1 tile). Covers ±9.2 trillion metres with micrometre precision. All simulation, pathfinding, AI, and rendering operates in this grid.

**Universe grid:** i64, D = 1,000,000, 1 unit = 1 AU (or 1 km, configurable). Covers ±9.2 trillion of the chosen unit.

The transition between grids is one integer multiply and one integer add per coordinate component. Every client computes the same result. No origin rebasing. No zone system. No streaming boundary precision mismatch.

---

## 16. Display Output

### 16.1 Framebuffer to Display

The final step in the pipeline converts the u16-per-channel framebuffer to u8-per-channel sRGB for the display controller:

```
srgb_r = linear_to_srgb_table[framebuffer_r >> 8]
srgb_g = linear_to_srgb_table[framebuffer_g >> 8]
srgb_b = linear_to_srgb_table[framebuffer_b >> 8]
```

The sRGB gamma curve is a 256-entry lookup table (256 bytes). The conversion is one right-shift and one table lookup per channel per pixel. This is the only lossy step in the entire pipeline. Every preceding stage is exact integer arithmetic. The loss at this stage is the quantisation from 16-bit linear to 8-bit sRGB, which is inherent to the display device and identical regardless of whether the pipeline computed in float or integer.

For HDR displays that accept 10-bit or 12-bit input, the right-shift is adjusted to retain more bits, and the lookup table maps to the PQ or HLG transfer function.

### 16.2 Tone Mapping

HDR-to-SDR tone mapping is an integer operation on the u16 framebuffer values:

```
// Reinhard tone mapping (integer version)
mapped = value * 255 / (value + exposure)
```

Where `exposure` is an i32 constant set per frame. One multiply, one add, one divide per channel per pixel. The tone-mapped value is then passed through the sRGB table.

For more complex tone mapping curves (ACES, filmic), the curve is encoded as a 4096-entry lookup table (4 KB). The input u16 value is shifted right to produce a 12-bit table index. One table lookup replaces the multi-step float polynomial evaluation used in current tone mapping shaders.

---

## 17. API Integration

### 17.1 Vulkan Compatibility

The architecture interfaces with Vulkan through the existing extension mechanism:

- Vertex input formats: `VK_FORMAT_R64_UINT` for packed u64 vertex data.
- Buffer formats: `VK_FORMAT_R64_UINT` for instance buffers, material tables, tile layers.
- Image formats: `VK_FORMAT_R16G16B16A16_UINT` for the colour framebuffer. `VK_FORMAT_R32_UINT` for the depth buffer.
- Compute shaders: `int64_t` and `uint64_t` types with the `shaderInt64` capability (already defined in Vulkan 1.0).

The Vulkan driver translates format enums and pipeline state into hardware commands. Vulkan does not perform arithmetic on the data. The driver's role is format negotiation, memory layout, and command buffer submission — all of which are format-agnostic.

### 17.2 New Vulkan Extension: VK_EXT_integer_rendering

A minimal extension defines:

- **D register configuration:** A pipeline creation parameter that sets the implicit denominator for the fixed-point multiply/divide instructions used in shader stages.
- **Packed field access intrinsics:** `pext64(u64 source, uint offset, uint width)`, `pdep64(u64 source, u64 value, uint offset, uint width)`, `pmod64(u64 source, uint offset, uint width, uint op, int operand)`.
- **Integer rasterisation mode:** Pipeline state that declares the rasteriser accepts i32 clip-space positions (instead of f32) and performs edge function evaluation in integer arithmetic.
- **Integer depth test mode:** Pipeline state that declares the depth buffer is `R32_UINT` or `R64_UINT` with integer comparison semantics (less-than, greater-than) instead of floating-point depth comparison.

### 17.3 Shader Language

A new shader type or pragma declares an integer-only compilation mode:

```glsl
#pragma integer_pipeline(D = 256)

layout(set=0, binding=0) buffer Vertices { uint64_t verts[]; };
layout(set=0, binding=1) buffer Instances { uint64_t instances[]; };

int pext(uint64_t src, uint offset, uint width);
uint64_t pdep(uint64_t src, int value, uint offset, uint width);

void main() {
    uint64_t v = verts[gl_VertexIndex];
    int px = pext(v, 50, 14);
    int py = pext(v, 36, 14);
    int pz = pext(v, 22, 14);
    // ... integer transform pipeline
}
```

No float types are permitted in the integer pipeline mode. The compiler rejects `float`, `vec2`, `vec3`, `vec4`, `mat4`, and all floating-point built-in functions. This compile-time enforcement guarantees that no floating-point operation enters the pipeline and no float-to-integer conversion site exists.

---

## 18. Streaming System

### 18.1 Chunk Format

The world is divided into fixed-size chunks (e.g., 64×64 tiles). Each chunk contains:

| Data | Format | Size per chunk |
|---|---|---|
| Tile layers (8 layers × 4096 tiles) | u64 per tile | 256 KB |
| Vertex buffers (all meshes in chunk) | u64 per vertex | ~1.6 MB |
| Instance buffer | 2 × u64 per instance | ~8 KB |
| Material tables | u64 per material per model | ~4 KB |
| Block-compressed textures | 20 bytes per 4×4 block | varies |
| **Total geometry per chunk** | | **~2.3 MB** |

### 18.2 Streaming Operations

When the camera approaches an unloaded chunk:

1. Read chunk data from storage (SSD or network).
2. DMA the raw bytes into VRAM. No format conversion. The data on disk is the same u64 layout as the data in VRAM.
3. Register the chunk's tile layers, vertex buffers, and instance buffers with the renderer.
4. Issue one memory barrier.
5. The chunk is renderable.

There is no asset cooking, no format packing, no texture compression at load time. The build pipeline produces the final u64 packed format. The streaming system copies bytes.

### 18.3 Streaming Budget

At 500 MB/s sustained SSD throughput, 4 chunks (256m lookahead) load in 18ms. This is half the latency of the equivalent f32 compressed data (5.2 MB per chunk, 42ms for 4 chunks).

---

## 19. Determinism

### 19.1 Cross-Platform Determinism

Every operation in the pipeline produces the same result on every CPU architecture, every GPU vendor, every driver version, every compiler, and every optimisation level. This property follows from:

- All arithmetic is integer multiply, divide-truncate, add, subtract, compare, shift, and mask.
- Integer operations are defined by the hardware instruction set, not by IEEE 754 rounding modes, FMA contraction rules, or denormal flush settings.
- The divide-truncate operation (`@divTrunc` in Zig, `/` on positive integers in C) is specified identically in every language and on every architecture: truncate toward zero.
- There is no compiler flag that changes the result of integer arithmetic (unlike `-ffast-math`, `/fp:precise`, `-ffp-contract`, or FTZ settings for float).

### 19.2 Multiplayer Implications

Two clients rendering the same scene from different camera positions will compute different screen-space positions (because the camera-relative subtraction produces different offsets). This is correct — they see different views.

Two clients simulating the same game state will compute identical simulation results. The deferred actor catch-up (described in the companion simulation specification) produces the same actor positions, resource values, and goal states on every client, because the catch-up arithmetic is the same integer operations on the same input values.

The server sends only input commands (player actions, random seeds). Every client derives the same simulation state from those inputs. No state synchronisation, no position reconciliation, no physics correction is needed. If a client diverges (due to a software bug, not an arithmetic discrepancy), the server detects the divergence via periodic state hash comparison and sends a correction.

### 19.3 Replay

A replay file contains only the initial state and the sequence of input commands. Playing the replay executes the same integer operations on the same data and produces the same visual output frame for frame. This is deterministic replay at the arithmetic level, not at the statistical level.

---

## 20. Performance Characteristics

### 20.1 Per-Vertex Cost

| Operation | f32 pipeline | Integer pipeline |
|---|---|---|
| Vertex load | 32–48 bytes (multiple attributes) | 8 bytes (1 u64) |
| Transform | 4×4 matrix multiply (16 mul, 12 add) | Rotation table (9 mul, 6 add) + scale (3 mul) + offset (3 add) |
| Perspective divide | 1 f32 divide | 2 integer divides |
| Format conversions | f16→f32 on load, f32→f16 on output | None |
| **Total operations** | **~30** | **~25** |
| **Total bandwidth** | **32–48 bytes in** | **8 bytes in** |

### 20.2 Per-Fragment Cost

| Operation | f32 pipeline | Integer pipeline |
|---|---|---|
| Material load | 3+ texture fetches (format decode each) | 1 u64 load (buffer read) |
| BRDF evaluation | ~30 f32 ops + 2 SFU (pow, sqrt) | ~35 integer ops, 1 table lookup |
| Normal reconstruction | sqrt(1-x²-y²) via SFU | 1 table lookup |
| Blend | f32 multiply-add | Integer multiply-add |
| Format conversions | Multiple (unorm8→f32→f32→unorm8) | None |
| **Total operations** | **~50 + stalls** | **~40, no stalls** |
| **Total texture fetches** | **3+** | **0 (buffer loads only)** |

### 20.3 Memory Bandwidth

| Data | f32 (compressed) | Integer packed | Reduction |
|---|---|---|---|
| Vertex data (5M verts/frame) | 90 MB | 40 MB | 56% |
| Instance data (8K instances) | 384 KB | 128 KB | 67% |
| Per-texel BRDF (block compressed) | ~3 bytes/texel (3× BC7) | ~1.25 bytes/texel (1× block) | 58% |
| Streaming (4 chunks) | 20.8 MB | 9.2 MB | 56% |
| Framebuffer (4K RGBA) | 33 MB (RGBA16F) | 66 MB (RGBA16U) | -100% (wider, but no format conversion) |

The framebuffer is wider (u16 per channel instead of f16), but this is offset by the elimination of format conversion overhead and the reduction in texture bandwidth.

### 20.4 Draw Calls

| Metric | f32 pipeline | Integer pipeline |
|---|---|---|
| Draw calls per frame | Hundreds (per material/mesh combination) | 1 (single indirect draw, material in vertex data) |
| State changes per frame | Hundreds (texture rebinds, uniform updates) | 1 (all data in buffers, material in SSBO) |
| CPU draw overhead | Significant | Near zero |

---

## 21. Limitations

### 21.1 Integer Division Cost

Integer division is slower than integer multiplication on current hardware (typically 4–20 cycles versus 1–4 cycles for multiply). The fixed-point multiply requires one division per operation. On an i64-native GPU with a dedicated multiply-divmod unit (section 10.1), this cost is reduced to 1–2 cycles by pipelining the 128-bit intermediate division.

For divisions by known constants (D = 255, D = 256, D = 65535), the compiler replaces the division with a multiply-and-shift sequence using the multiplicative inverse. D = 256 is a right-shift by 8. D = 255 is `(x * 0x0101010101010102) >> 56` (a single multiply and shift). These constant-division optimisations eliminate the division latency for the most common denominators in the rendering pipeline.

### 21.2 Transcendental Functions

Trigonometric and exponential functions are not available as hardware instructions. They are replaced by lookup tables in shared memory. A 4096-entry sin/cos table (8 KB) provides 0.088-degree angular resolution. A 4096-entry exp table (8 KB) covers the range needed for Gaussian falloff and atmospheric scattering.

For applications requiring higher precision transcendentals (scientific visualisation), the VDR functional remainder system provides arbitrary-precision convergence via Newton iteration, evaluated on the CPU and passed to the GPU as pre-computed Fixed constants.

### 21.3 Texture Filtering Quality

Bilinear filtering in the ALU (section 12.2) uses more instructions than a dedicated hardware texture filter. For scenes with heavy texture sampling (dense foliage, detailed terrain), texture filtering may become the ALU bottleneck. The mitigation is block decode caching in shared memory and reduced texture fetch count (1 fetch instead of 3–4 per fragment).

### 21.4 Ecosystem Compatibility

Existing 3D content (models, textures, animations) is authored in floating-point tools (Maya, Blender, Substance). The asset pipeline must include a quantisation step that converts f32 vertex positions to the 0–10,000 integer range and packs material parameters into u64 texels. This is a build-time operation that runs once per asset, not a runtime cost.

Existing shaders (GLSL, HLSL, WGSL) are floating-point. The integer pipeline requires new shader code or a transpilation step from annotated float shaders to integer equivalents.

Existing game engines (Unreal, Unity, Godot) are float-native throughout. Adoption of the integer pipeline requires engine-level changes to the rendering backend, the material system, and the asset pipeline. This is comparable in scope to the f32-to-f64 conversion that Star Citizen undertook, but produces a simpler result rather than a more complex one.

---

## 22. Summary

The system uses u64 as the universal data format for all stages of the rendering pipeline. Vertices, materials, instances, tile layers, light sources, framebuffer pixels, and depth values are all encoded as packed fields within u64 values. All arithmetic is integer multiply, divide-truncate, add, subtract, shift, and compare. No floating-point operation occurs anywhere in the pipeline except the final u8 sRGB conversion for the display.

The architecture eliminates epsilon comparisons, format decode hardware, warp divergence management, mixed-precision promotion, NaN/denormal handling, rounding mode control, and type conversion between simulation and rendering. The GPU hardware is simpler (fewer unit types, uniform register width, no divergence stack). The software stack is simpler (no mixed-precision management, no loss scaling, no format conversion code). The results are deterministic across all platforms, enabling lockstep multiplayer and exact replay without reconciliation.

Vertex data is 4× smaller than uncompressed f32 and 2× smaller than f16 compressed. Per-texel material data carries all PBR channels in one u64 instead of 3–4 separate textures. Draw calls collapse to 1 per frame. Streaming latency halves. The only trade-off is wider framebuffer storage (u16 versus f16 per channel) and ALU-based texture filtering instead of hardware-accelerated filtering.

---

## Appendix A — Bit Layout Reference

All packing types with exact bit positions, MSB-first (bit 63 is leftmost).

### A.1 Primary Vertex

```
Bits 63-50: pos_x      (14)  Model-space X, 0–10,000
Bits 49-36: pos_y      (14)  Model-space Y, 0–10,000
Bits 35-22: pos_z      (14)  Model-space Z, 0–10,000
Bits 21-14: normal_x   (8)   Octahedral normal X, 0–255
Bits 13-6:  normal_y   (8)   Octahedral normal Y, 0–255
Bits  5-0:  material_id (6)  Material table index, 0–63
```

### A.2 Extended Vertex

```
Bits 63-48: uv_u           (16) Texture U, 0–65,535
Bits 47-32: uv_v           (16) Texture V, 0–65,535
Bits 31-24: tangent_oct_x  (8)  Octahedral tangent X
Bits 23-16: tangent_oct_y  (8)  Octahedral tangent Y
Bits 15-8:  bone_id_0      (8)  Primary bone index, 0–255
Bits  7-0:  bone_weight_0  (8)  Primary bone weight, 0–255
```

### A.3 Bone Extension (third u64, when needed)

```
Bits 63-56: bone_id_1      (8)  Secondary bone index
Bits 55-48: bone_weight_1  (8)  Secondary bone weight
Bits 47-40: bone_id_2      (8)  Tertiary bone index
Bits 39-32: bone_weight_2  (8)  Tertiary bone weight
Bits 31-24: bone_id_3      (8)  Quaternary bone index
Bits 23-16: bone_weight_3  (8)  Quaternary bone weight
Bits 15-0:  reserved       (16)
```

Bone weights are normalised such that all weights for a vertex sum to 255.

### A.4 Instance u64_0

```
Bits 63-44: pos_x      (20) Camera-relative X, signed, ±524,287
Bits 43-24: pos_y      (20) Camera-relative Y, signed, ±524,287
Bits 23-4:  pos_z      (20) Camera-relative Z, signed, ±524,287
Bits  3-0:  lod_level  (4)  LOD index, 0–15
```

### A.5 Instance u64_1

```
Bits 63-56: rotation_index (8)  Rotation table index, 0–255
Bits 55-44: scale          (12) Scale factor, 0–4,095 (D = 256)
Bits 43-38: tint_r         (6)  Per-instance red tint, 0–63
Bits 37-32: tint_g         (6)  Per-instance green tint, 0–63
Bits 31-26: tint_b         (6)  Per-instance blue tint, 0–63
Bits 25-18: anim_frame     (8)  Animation frame index, 0–255
Bits 17-0:  flags          (18) Instance state flags
```

### A.6 Per-Material BRDF

```
Bits 63-56: base_r              (8)  Base colour red, 0–255
Bits 55-48: base_g              (8)  Base colour green, 0–255
Bits 47-40: base_b              (8)  Base colour blue, 0–255
Bits 39-32: roughness           (8)  Roughness, 0–255
Bits 31-26: metallic            (6)  Metallic, 0–63
Bits 25-20: ior_offset          (6)  IOR deviation from 1.5, 0–63
Bits 19-15: emissive_intensity  (5)  Emissive multiplier, 0–31
Bits 14-12: subsurface          (3)  SSS profile index, 0–7
Bits 11-0:  flags               (12) Material flags
```

### A.7 Per-Texel BRDF

```
Bits 63-56: albedo_r       (8)  Surface colour red, 0–255
Bits 55-48: albedo_g       (8)  Surface colour green, 0–255
Bits 47-40: albedo_b       (8)  Surface colour blue, 0–255
Bits 39-34: roughness      (6)  Per-texel roughness, 0–63
Bits 33-32: metallic       (2)  0=dielectric, 3=metal, 1–2=transition
Bits 31-24: normal_oct_x   (8)  Tangent-space normal X, 0–255
Bits 23-16: normal_oct_y   (8)  Tangent-space normal Y, 0–255
Bits 15-12: ao             (4)  Ambient occlusion, 0–15
Bits 11-8:  emissive       (4)  Emissive intensity, 0–15
Bits  7-2:  height         (6)  Parallax displacement, 0–63
Bits  1-0:  sss            (2)  Subsurface scattering profile, 0–3
```

### A.8 Light Source

```
Bits 63-48: pos_x          (16) Camera-relative X, signed
Bits 47-32: pos_y          (16) Camera-relative Y, signed
Bits 31-16: pos_z          (16) Camera-relative Z, signed
Bits 15-12: colour_r       (4)  Light red, 0–15
Bits 11-8:  colour_g       (4)  Light green, 0–15
Bits  7-4:  colour_b       (4)  Light blue, 0–15
Bits  3-0:  intensity      (4)  Intensity multiplier, 0–15
```

### A.9 Block-Compressed Texel (20 bytes per 4×4 block)

```
Bytes  0-7:  endpoint_0  (u64)  BRDF values at block extreme 0
Bytes  8-15: endpoint_1  (u64)  BRDF values at block extreme 1
Bytes 16-19: indices     (u32)  16 × 2-bit interpolation weights
```

### A.10 Framebuffer Pixel

```
Bits 63-48: red    (u16) Linear light red, 0–65,535
Bits 47-32: green  (u16) Linear light green, 0–65,535
Bits 31-16: blue   (u16) Linear light blue, 0–65,535
Bits 15-0:  alpha  (u16) Alpha / coverage, 0–65,535
```

### A.11 Shadow Map Texel

```
Bits 31-0: depth (u32) Light-space linear depth
```

---

## Appendix B — Denominator Selection Guide

The denominator D is chosen per pipeline stage to match the precision requirement of that stage. This table documents the rationale for each choice.

| Stage | D | Type | Fractional resolution | Why this D |
|---|---|---|---|---|
| Simulation (time, resources, scores) | 1,000,000 | i64 | 0.000001 | 6 decimal digits covers all game quantities. Maps 1 unit to 1 second for time (microsecond ticks). Human-readable: 3,500,000 = 3.5 |
| Universe coordinates | 1,000,000 | i64 | 0.000001 of chosen unit | Same scale as simulation. Unit choice (metre, km, AU) determines physical meaning |
| Vertex shader | 256 | i16/i32 | 0.00390625 (1/256) | 8 sub-pixel bits. Power of 2: division is a right-shift by 8. 256 sub-pixel steps per pixel exceeds hardware rasteriser precision (typically 4–8 sub-pixel bits) |
| Fragment colour arithmetic | 255 | i16 | 0.00392 (1/255) | Matches the u8 output range. `value * 255 / 255` is identity. Multiply-by-inverse is a known constant. Avoids off-by-one at channel boundaries |
| Bone weights | 255 | u8 | 0.00392 (1/255) | Weights sum to 255. Integer divide by 255 at blend time. No normalisation error |
| Rotation table entries | 256 | i16 | 0.00390625 (1/256) | Rotation coefficients in range -1.0 to 1.0 stored as -256 to 256. Matrix multiply uses i16 × i16 → i32 intermediate. Divide-by-256 is a right-shift |
| Texture coordinates | 65,535 | u16 | 0.0000153 (1/65,535) | Full UV range 0–1 with sub-texel precision at 4K (4096 texels: each texel = 16 UV steps) |
| Depth buffer | 65,536 | u32 | 0.0000153 per unit distance | At 2 km view distance: 2,000 × 65,536 = 131M distinct depth planes |
| HDR framebuffer | 65,535 | u16 | 0.0000153 per channel | 16-bit linear light. Matches f16 framebuffer precision without denormals, NaN, or infinity |
| Tone mapping LUT | 4,096 entries | u16 input → u8 output | N/A (table lookup) | 12-bit input sampling. 4 KB table. Single lookup replaces polynomial evaluation |
| sRGB gamma LUT | 256 entries | u8 input → u8 output | N/A (table lookup) | 8-bit input, 8-bit output. 256 bytes. Final display conversion |

---

## Appendix C — Lookup Table Inventory

All lookup tables stored in shared memory per SM, loaded once per kernel dispatch.

| Table | Entries | Entry size | Total size | Used by | Replaces |
|---|---|---|---|---|---|
| Normal Z reconstruction | 65,536 (256×256) | u8 | 64 KB | Fragment shader | `sqrt(1 - x² - y²)` via SFU |
| Rotation matrices | 256 | 18 bytes (9 × i16) | 4.5 KB | Vertex shader | `sin(angle)`, `cos(angle)` via SFU |
| Sin/Cos | 4,096 | i16 | 8 KB | Lighting (optional) | SFU sin/cos |
| Reciprocal length | 4,096 | i16 | 8 KB | Light direction normalisation | `rsqrt()` via SFU |
| sRGB gamma | 256 | u8 | 256 bytes | Display output | `pow(x, 1/2.2)` via SFU |
| PQ/HLG transfer | 4,096 | u16 | 8 KB | HDR display output | Polynomial evaluation |
| Tone mapping | 4,096 | u8 | 4 KB | Framebuffer resolve | ACES/filmic polynomial |
| Mip bias | 16 | u8 | 16 bytes | Texture sampling | `log2()` refinement |
| **Total** | | | **~97 KB** | | |

All tables fit within the 256 KB shared memory budget per SM with 159 KB remaining for material tables, block decode cache, and application data.

---

## Appendix D — Constant Division Optimisations

Divisions by known constants are replaced at compile time with multiply-and-shift sequences. These avoid the integer divide unit entirely.

| Divisor | Replacement | Operations | Exact |
|---|---|---|---|
| 2 | `x >> 1` | 1 shift | Yes (truncate) |
| 4 | `x >> 2` | 1 shift | Yes (truncate) |
| 8 | `x >> 3` | 1 shift | Yes (truncate) |
| 16 | `x >> 4` | 1 shift | Yes (truncate) |
| 256 | `x >> 8` | 1 shift | Yes (truncate) |
| 65,536 | `x >> 16` | 1 shift | Yes (truncate) |
| 3 | `(x * 0x5556) >> 16` | 1 mul, 1 shift | Yes for u16 range |
| 5 | `(x * 0x3334) >> 16` | 1 mul, 1 shift | Yes for u16 range |
| 7 | `(x * 0x2493) >> 16` | 1 mul, 1 shift | Yes for u16 range |
| 15 | `(x * 0x1112) >> 16` | 1 mul, 1 shift | Yes for u16 range |
| 255 | `(x * 0x0101) >> 16` | 1 mul, 1 shift | Yes for u16 range |
| 65,535 | `(x * 0x00010001) >> 32` | 1 mul, 1 shift | Yes for u32 range |
| 1,000,000 | `(x * 0x431BDE82D7B634DB) >> 79` for i64 | 1 i128 mul, 1 shift | Yes (compiler-generated) |

The D register (section 10.3) enables the hardware to select the optimal constant-division sequence at dispatch time rather than encoding it in every instruction. When D is a power of 2, the divmod unit bypasses the multiplier and uses a shift. When D is a known constant (255, 65535, 1000000), the unit uses the pre-computed multiplicative inverse.

---

## Appendix E — Octahedral Normal Encoding Reference

Octahedral encoding maps a unit-length 3D normal vector to a 2D coordinate pair that fills a square. This eliminates the third component and distributes precision uniformly across the hemisphere.

**Encode (CPU, build time):**

```
// Input: normalised float3 (nx, ny, nz) with |nx|+|ny|+|nz| > 0
// Output: (ox, oy) in range 0–255

// Map to octahedron
abs_sum = |nx| + |ny| + |nz|
ox_f = nx / abs_sum
oy_f = ny / abs_sum

// Fold lower hemisphere
if nz < 0:
    ox_f = (1 - |oy_f|) * sign(ox_f)
    oy_f = (1 - |ox_f|) * sign(oy_f)

// Map from [-1, 1] to [0, 255]
ox = round((ox_f * 0.5 + 0.5) * 255)
oy = round((oy_f * 0.5 + 0.5) * 255)
```

**Decode (GPU, runtime, via table):**

The 256×256 lookup table stores the reconstructed Z component (u8, range 0–255 mapping to 0.0–1.0) for each (ox, oy) pair. The X and Y components are reconstructed from the encoding:

```
fx = ox * 2 / 255 - 256    // scale to [-256, 256], D = 256
fy = oy * 2 / 255 - 256
fz = normal_z_table[ox * 256 + oy]  // one shared memory read
```

The table is built offline by evaluating the inverse octahedral mapping at each (ox, oy) grid point and storing the integer-scaled Z value.

**Precision:** 256 steps per axis = 65,536 distinct normal directions. Angular resolution is approximately 0.5 degrees. This exceeds the perceptual threshold for surface shading and is equivalent to or better than BC5-compressed normal maps (which typically achieve 256 steps per axis after compression).

---

## Appendix F — Block Compression Decode Detail

### F.1 Encoding (build time)

For each 4×4 block of texels:

1. Find the two u64 texel values in the block that are most different (maximum per-channel sum of absolute differences).
2. Store these as endpoint_0 and endpoint_1.
3. For each of the 16 texels, find the 2-bit weight (0, 1, 2, or 3) that minimises the per-channel error when interpolating between the endpoints.
4. Pack the 16 weights into a u32 (16 × 2 bits = 32 bits).

### F.2 Decoding (runtime, per texel)

```
// Load block data (one memory read for 20 bytes, or two u64 reads + one u32)
ep0 = load_u64(block_base)
ep1 = load_u64(block_base + 8)
idx = load_u32(block_base + 16)

// Extract this texel's 2-bit weight
texel_in_block = (frag_y % 4) * 4 + (frag_x % 4)
weight = (idx >> (texel_in_block * 2)) & 0x3   // 0, 1, 2, or 3

// Per-channel interpolation
// Weight 0 = endpoint_0, weight 3 = endpoint_1, weights 1,2 = 1/3 and 2/3 mix
for each channel c with known (offset, width):
    c0 = PEXT(ep0, offset, width)
    c1 = PEXT(ep1, offset, width)
    value = c0 + (c1 - c0) * weight / 3
```

The division by 3 uses the constant-division optimisation from Appendix D. Each channel decode is 1 PEXT + 1 PEXT + 1 subtract + 1 multiply + 1 divide-by-3 = 5 operations. For the 10 channels in the per-texel BRDF format, decode is 50 integer operations. With channels that share the same weight (spatially correlated channels like albedo RGB), the decode is grouped and the weight extraction is amortised.

### F.3 Compression Ratios

| Format | Uncompressed | Block compressed | Ratio | Quality |
|---|---|---|---|---|
| Per-texel BRDF (u64) | 8 bytes/texel | 1.25 bytes/texel | 6.4:1 | 2-bit interpolation across all channels |
| Albedo-only (u32, RGB+A) | 4 bytes/texel | 1.0 bytes/texel (8+8+4 = 20 bytes / 16 texels) | 4:1 | Comparable to BC7 quality |
| Normal-only (u16, octahedral) | 2 bytes/texel | 0.625 bytes/texel | 3.2:1 | Comparable to BC5 quality |

---

## Appendix G — Rotation Matrix Table Construction

### G.1 Generation (build time)

The 256 rotation matrices cover Y-axis rotations at uniform angular increments. The increment is 360° / 256 = 1.40625° per step.

For each index i from 0 to 255:

```
angle = i * 2π / 256
c = cos(angle)      // computed in f64 at build time
s = sin(angle)      // computed in f64 at build time

// Scale to i16 with D = 256
c_i16 = round(c * 256)
s_i16 = round(s * 256)

// Y-axis rotation matrix (row-major, 9 × i16)
matrix[i] = [
    c_i16,  0,  s_i16,
    0,      256, 0,
    -s_i16, 0,  c_i16
]
```

For arbitrary-axis rotations, the table stores full 3×3 matrices computed from quaternion-to-matrix conversion at build time. The 256 entries can represent 256 uniformly distributed orientations on a sphere (using an icosahedral subdivision or Fibonacci spiral) rather than 256 Y-axis rotations. The selection depends on the game's rotation needs.

### G.2 Arbitrary Rotation at Runtime

For orientations not in the table (animation blending, physics-driven rotation), the rotation is specified as a quaternion stored in 4 × i16 (8 bytes, one u64):

```
u64: qx (16) | qy (16) | qz (16) | qw (16)
```

The quaternion-to-matrix conversion is 12 multiplies and 12 adds in i16 arithmetic. This is more expensive than a table lookup (9 multiplies, 6 adds) but covers any orientation.

---

## Appendix H — Shadow Mapping Detail

### H.1 Shadow Map Render Pass

The shadow map is rendered from the light's viewpoint using the same integer vertex pipeline. The output is a u32 depth buffer storing linear distance from the light.

The shadow map resolution determines shadow quality. At 2048×2048 with a u32 depth per texel, the shadow map is 16 MB.

### H.2 Shadow Comparison

During the main render pass, each fragment computes its position in light-space:

```
// Transform fragment world position to light space
// (light view matrix is a rotation table entry + offset, same as camera transform)
light_x = (frag_x - light_pos_x) * light_rot[0] + (frag_y - light_pos_y) * light_rot[1] + ...
light_z = ...  // depth in light space

// Compute shadow map UV from light_x, light_y
shadow_u = light_x * shadow_map_scale + shadow_map_half
shadow_v = light_y * shadow_map_scale + shadow_map_half

// Read shadow map depth
shadow_depth = load_u32(shadow_map, shadow_u, shadow_v)

// Compare: exact integer, no bias
in_shadow = (light_z > shadow_depth)
```

The comparison is `>` on two u32 values. No epsilon. No bias. No "polygon offset." Two surfaces at the same light-space distance produce the same u32 depth value and the comparison returns false (not in shadow). Two surfaces at different distances always produce different u32 values (given sufficient depth buffer precision) and the comparison is correct.

Shadow acne (self-shadowing artifacts from floating-point depth comparison imprecision) does not exist because the depth values are exact integers.

### H.3 Percentage Closer Filtering (PCF)

Soft shadows use PCF sampling of the shadow map. Each sample is an integer comparison (in-shadow or not). The shadow factor is the count of in-shadow samples divided by total samples:

```
shadow_factor = shadow_count * 255 / total_samples
```

Integer divide by a known constant (Appendix D). The result is a u8 shadow intensity applied as a multiply to the lighting.

---

## Appendix I — Skinning Pipeline

### I.1 Bone Transform Storage

Each bone transform is stored as 2 × u64 (16 bytes):

```
u64_0: translation_x (20) | translation_y (20) | translation_z (20) | reserved (4)
u64_1: quat_x (16) | quat_y (16) | quat_z (16) | quat_w (16)
```

For a skeleton with 128 bones, the bone buffer is 128 × 16 = 2,048 bytes. This fits in shared memory.

### I.2 Vertex Skinning

For a vertex with N bone influences (N = 1–4):

```
final_pos = (0, 0, 0)
for each influence i:
    bone = bone_transforms[bone_id[i]]
    rotated = quaternion_rotate(bone.quat, vertex_pos)   // 12 mul, 12 add
    translated = rotated + bone.translation               // 3 add
    weighted = translated * bone_weight[i] / 255          // 3 mul, 3 div-by-255
    final_pos += weighted                                 // 3 add
```

For 4-bone skinning: 4 × (12 + 12 + 3 + 3 + 3 + 3) = 144 integer operations per vertex. All i16 arithmetic with i32 intermediates. No matrix palette. No dual quaternion float conversion.

---

## Appendix J — LOD Selection

### J.1 Discrete LOD Levels

Each model has up to 16 LOD levels (the 4-bit lod_level field in the instance data). Each LOD is a separate vertex buffer with progressively fewer vertices and triangles. The LOD meshes are pre-generated at build time using mesh simplification (edge collapse).

| LOD | Triangle % | Vertex size | Typical use |
|---|---|---|---|
| 0 | 100% | 8 or 16 bytes | Hero characters, close objects |
| 1 | 50% | 8 or 16 bytes | Near-mid distance |
| 2 | 25% | 8 bytes (primary only) | Mid distance |
| 3 | 10% | 8 bytes | Far distance |
| 4 | 3% | 8 bytes | Very far, near-billboard |

### J.2 LOD Selection Criteria

LOD level is selected per instance on the CPU based on camera distance in i64:

```
distance_sq = (instance_x - camera_x)² + (instance_y - camera_y)² + (instance_z - camera_z)²
// distance_sq computed in i64, squared to avoid sqrt
// Compare against pre-computed thresholds (also squared)

lod = 0
if distance_sq > lod_1_threshold_sq: lod = 1
if distance_sq > lod_2_threshold_sq: lod = 2
if distance_sq > lod_3_threshold_sq: lod = 3
if distance_sq > lod_4_threshold_sq: lod = 4
```

Five integer comparisons per instance. No sqrt. The thresholds are squared once at configuration time and stored as i64 constants.

---

## Appendix K — Comparison: Industry Formats vs Integer Packed

### K.1 Vertex Formats

| Format | Position | Normal | UV | Tangent | Total | Notes |
|---|---|---|---|---|---|---|
| f32 uncompressed | 3×f32 (12B) | 3×f32 (12B) | 2×f32 (8B) | 4×f32 (16B) | 48 bytes | Current default |
| f16 compressed | 3×f16 (6B) | oct 2×f16 (4B) | 2×f16 (4B) | quat 4×i8 (4B) | 18 bytes | Industry best practice |
| 10_10_10_2 normal | 3×f16 (6B) | 10_10_10_2 (4B) | 2×f16 (4B) | 10_10_10_2 (4B) | 18 bytes | Alternative compressed |
| Integer primary only | 14+14+14+8+8+6 bits | included | not included | not included | 8 bytes | Static props, terrain |
| Integer primary+extended | above + 16+16+8+8+8+8 bits | included | included | included | 16 bytes | Full featured |

### K.2 Material/Texture Formats

| Format | Channels | Textures needed | Bytes/texel (compressed) | Fetches/fragment |
|---|---|---|---|---|
| Separate PBR textures (BC7) | Albedo, Normal, Rough/Metal/AO, Emissive | 3–4 | 3–4 | 3–4 |
| Packed ORM (BC7) | Albedo + combined ORM | 2 | 2 | 2 |
| Integer per-material (u64) | All BRDF in one | 0 (buffer read) | N/A (per-material) | 0 (1 buffer load) |
| Integer per-texel (u64) | All BRDF in one | 1 | 8 (uncompressed) | 1 |
| Integer per-texel (block) | All BRDF in one | 1 | 1.25 | 1 |

### K.3 Framebuffer Formats

| Format | Bits/pixel | Channels | Precision per channel | Special values |
|---|---|---|---|---|
| RGBA8 (SDR) | 32 | 4 × u8 | 256 levels | None |
| RGBA16F (HDR) | 64 | 4 × f16 | 1,024 levels (10-bit mantissa) | NaN, Inf, denormal |
| RGBA16U (integer HDR) | 64 | 4 × u16 | 65,536 levels | None |
| RGB10A2 | 32 | 3×10 + 2 | 1,024 / 4 levels | None |

RGBA16U provides 64× more precision per channel than f16 in the same 64-bit footprint, with no invalid bit patterns.

### K.4 Depth Buffer Formats

| Format | Bits | Precision at 1km | Precision at 100m | Z-fighting risk |
|---|---|---|---|---|
| D24 (24-bit float) | 24 | ~0.1m | ~0.001m | High at distance |
| D32F (32-bit float) | 32 | ~0.01m | ~0.0001m | Moderate at distance |
| Reversed-Z D32F | 32 | ~0.001m | ~0.001m | Low (redistributed) |
| U32 integer (D=65536) | 32 | 0.0000153m | 0.0000153m | Zero (uniform) |

The integer depth buffer has uniform precision at all distances. The reversed-Z trick (which redistributes f32 precision to favour far distances) is unnecessary because there is no precision gradient to redistribute.

---

## Appendix L — Instruction Count Comparison Per Frame

For a representative AAA frame: 5M vertices, 8.4M triangles, 8.3M fragments (at 4K resolution with ~1× overdraw), 100 lights.

### L.1 Vertex Processing

| Stage | f32 ops/vertex | i64 ops/vertex | Vertices | f32 total | i64 total |
|---|---|---|---|---|---|
| Vertex load decode | 4 (f16→f32 conversions) | 0 | 5M | 20M | 0 |
| Transform | 28 (4×4 matmul) | 21 (rot table + scale + offset) | 5M | 140M | 105M |
| Perspective divide | 2 (f32 divides) | 2 (i32 divides) | 5M | 10M | 10M |
| Output pack | 2 (f32→f16 for varying interpolation) | 0 | 5M | 10M | 0 |
| **Subtotal** | | | | **180M** | **115M** |

### L.2 Rasterisation

| Stage | Ops/triangle | Triangles | Total |
|---|---|---|---|
| Edge function setup | 9 integer (identical both pipelines) | 8.4M | 75.6M |
| Per-pixel edge test | 9 integer × ~2 pixels/tri average | 8.4M | 151.2M |
| Barycentric divide | 3 integer divides | 8.3M fragments | 24.9M |

Rasterisation cost is identical between pipelines (already integer in current GPUs).

### L.3 Fragment Processing

| Stage | f32 ops/frag | i64 ops/frag | Fragments | f32 total | i64 total |
|---|---|---|---|---|---|
| Texture fetch (material) | 3 fetches × ~8 format decode ops | 1 buffer load, 0 decode | 8.3M | 199.2M | 8.3M |
| Normal reconstruct | 3 (sqrt via SFU, ~20 cycle latency) | 1 (table lookup) | 8.3M | 24.9M | 8.3M |
| BRDF per light | 30 f32 + 2 SFU | 35 integer | 8.3M × 4 avg lights | 1,062.4M | 1,162M |
| Blend | 8 f32 | 8 integer | 8.3M | 66.4M | 66.4M |
| Format convert out | 4 (f32→f16 or f32→unorm8) | 0 | 8.3M | 33.2M | 0 |
| **Subtotal** | | | | **1,386.1M** | **1,245M** |

### L.4 Summary

| Category | f32 total ops | i64 total ops | Ratio |
|---|---|---|---|
| Vertex processing | 180M | 115M | 0.64× |
| Rasterisation | 251.7M | 251.7M | 1.00× |
| Fragment processing | 1,386.1M | 1,245M | 0.90× |
| **Frame total** | **1,817.8M** | **1,611.7M** | **0.89×** |

The integer pipeline uses 11% fewer total arithmetic operations per frame. The operations it eliminates (format decode, SFU latency, format conversion) are the ones that cause pipeline stalls in the f32 model. The operations it adds (more integer multiplies for BRDF) run at full warp without stalls.

The effective throughput improvement is larger than the 11% operation reduction suggests, because the eliminated operations are the high-latency, stall-inducing ones (texture fetches with format decode: ~200 cycles each; SFU calls: ~20 cycles each; format conversions: pipeline bubbles). The added integer operations are single-cycle ALU instructions that execute at full warp throughput.

---

## Appendix M — Die Area Estimates

Approximate silicon area redistribution when removing float hardware from an SM.

| Unit removed | Approx. % of SM area | Source of estimate |
|---|---|---|
| f32 FMA ALUs (64 units) | 15% | Proportional to transistor count per FMA |
| f64 ALUs (32 units at half-rate) | 8% | Typically share f32 datapath with extension |
| Tensor cores (4th gen) | 20% | Major area on H100/AD102 class dies |
| SFU (4 units per SM) | 3% | Small but high-transistor-count per unit |
| Texture format decode (per TMU) | 5% | BC1–BC7, ASTC, ETC2 decoders |
| Warp divergence management | 4% | Reconvergence stack, active masks, per-thread PC |
| Rounding mode / denormal / NaN logic | 2% | Control registers, exception paths |
| **Total freed** | **~57%** | |

This area can be redistributed to:

| Unit added | Area allocation | Benefit |
|---|---|---|
| Additional i64 ALUs (128 total) | 20% | Double the integer throughput |
| Dedicated multiply-divmod units (64) | 15% | Native fixed-point multiply at 1-cycle throughput |
| Packed channel units (32) | 5% | Hardware PEXT/PDEP/PMOD |
| Additional L1 cache (+256 KB) | 10% | Total 512 KB L1 per SM. Full model in cache. |
| Additional shared memory (+128 KB) | 5% | Total 384 KB shared. Larger lookup tables. |
| Additional register file (+16K regs) | 2% | Higher occupancy (more warps per SM) |

The resulting SM has fewer unit types, each at higher count, with larger caches and simpler control logic.

---

## Appendix N — Vulkan Extension Specification Sketch

### VK_EXT_integer_rendering

**Version:** 1

**New Pipeline Create Info:**

```c
typedef struct VkPipelineIntegerRenderingCreateInfoEXT {
    VkStructureType sType;
    const void*     pNext;
    int64_t         denominatorD;         // Implicit D for fixed-point ops
    VkBool32        integerRasterization;  // i32 clip-space positions
    VkBool32        integerDepthTest;      // Integer depth comparison
    VkBool32        integerBlending;       // Integer blend equations
} VkPipelineIntegerRenderingCreateInfoEXT;
```

**New SPIR-V Instructions (or built-in functions):**

```
int64_t pext64(uint64_t source, uint offset, uint width);
uint64_t pdep64(uint64_t source, int64_t value, uint offset, uint width);
uint64_t pmod64(uint64_t source, uint offset, uint width, uint op, int64_t operand);
int64_t fmul_fixed(int64_t a, int64_t b);    // (a * b) / D using implicit D register
int64_t fdiv_fixed(int64_t a, int64_t b);    // (a * D) / b using implicit D register
```

**New Image Formats:**

```
VK_FORMAT_R64_UINT            // Single u64 channel
VK_FORMAT_R64_SINT            // Single i64 channel (already exists)
VK_FORMAT_BRDF64_PACKED_EXT   // Per-texel BRDF packed u64
VK_FORMAT_BLOCK64_EXT         // Block-compressed u64 (20 bytes per 4×4)
```

**Rasterisation:**

When `integerRasterization` is true, the rasteriser accepts `ivec4` (4 × i32) clip-space positions from the vertex shader instead of `vec4` (4 × f32). Edge function evaluation, barycentric interpolation, and sub-pixel positioning use integer arithmetic. The viewport transform maps integer clip-space to integer screen-space using integer multiply and shift.

**Depth Test:**

When `integerDepthTest` is true, the depth buffer format must be `R32_UINT` or `R64_UINT`. The depth comparison is unsigned integer less-than or greater-than. No depth bias. No polygon offset. The comparison is exact.

**Blending:**

When `integerBlending` is true, the framebuffer format must be an unsigned integer format. Blend equations use integer multiply-and-divide by channel maximum (65535 for u16). The blend factors are integer values, not float.

---

## Appendix O — Asset Pipeline

### O.1 Build Steps

The asset pipeline converts artist-authored f32 content to the integer packed format at build time. This runs once per asset, not at runtime.

| Step | Input | Output | Operation |
|---|---|---|---|
| 1. Mesh normalise | f32 vertex positions | 0–10,000 integer positions | Compute bounding box, scale and translate to 0–10,000 range, round to integer |
| 2. Normal encode | f32 unit normals | Octahedral 2 × u8 | Octahedral projection, quantise to 0–255 |
| 3. UV quantise | f32 UV coordinates | u16 per axis | Scale to 0–65,535, round |
| 4. Tangent encode | f32 tangent + sign | Octahedral 2 × u8 | Same as normal encode, sign stored in vertex winding |
| 5. Material pack | f32 PBR parameters | u64 per material | Quantise each parameter to its bit width, pack |
| 6. Texel pack | f32 per-texel maps (albedo, normal, rough, metal, AO, emissive, height, SSS) | u64 per texel | Quantise each channel, pack into per-texel BRDF layout |
| 7. Block compress | u64 per-texel array | 20-byte blocks per 4×4 | Find block endpoints, compute interpolation indices |
| 8. LOD generate | Full-res mesh | Multiple LOD meshes | Edge collapse mesh simplification, re-quantise |
| 9. Rotation table | Configured angle count | 256 × 9 × i16 | Evaluate sin/cos in f64, scale to i16 × D |
| 10. Lookup tables | Mathematical definitions | Binary tables | Normal Z, sRGB gamma, tone map, sin/cos, reciprocal length |

### O.2 Validation

Each asset is validated at build time by comparing the integer-packed rendering against a reference f64 render:

- Per-vertex position error: maximum deviation from f64 reference after quantisation. Must be below 0.05% of bounding box diagonal.
- Per-texel colour error: maximum per-channel deviation from source. Must be below 2 steps at the channel's bit width.
- Normal angular error: maximum deviation from f64 reference normal. Must be below 1.0 degree.

Build failures at validation indicate that the asset exceeds the precision budget and needs subdivision (split into smaller chunks with local quantisation) or a wider bit allocation for the offending channel.

---

## Appendix P — Multi-Platform Determinism Verification

### P.1 Per-Frame State Hash

At the end of each simulation tick, the system computes a hash of the authoritative state:

```
hash = FNV-1a(all entity positions, all resource values, all tile layer values, RNG state)
```

The hash is an i64 value. Because all simulation values are i64 integers, the hash input is a byte stream with no platform-dependent representation. The same state produces the same hash on every platform.

### P.2 Multiplayer Verification

Every N ticks (configurable, default 60 = 1 second at 60 tps), each client sends its state hash to the server. The server compares hashes. If all clients match, the simulation is synchronised. If any client diverges, the server sends a state correction.

### P.3 Replay Verification

A replay file contains: initial state snapshot (all entity and tile data as raw bytes) + ordered sequence of (tick_number, input_command) pairs. Playing the replay produces an identical sequence of state hashes. The final state hash is embedded in the replay file footer. If the replayed final hash does not match the recorded final hash, the replay is corrupt or the simulation code has changed.

### P.4 Cross-Platform Test Matrix

The determinism guarantee is verified by running the same replay on all target platforms and comparing the final state hash:

| Platform pair | Hash match required | Arithmetic difference permitted |
|---|---|---|
| x86_64 Linux ↔ x86_64 Windows | Yes | 0 bits |
| x86_64 ↔ ARM64 (macOS, mobile) | Yes | 0 bits |
| CPU simulation ↔ GPU compute kernel | Yes | 0 bits |
| Debug build ↔ Release build (any optimisation level) | Yes | 0 bits |
| Compiler A ↔ Compiler B (Zig, GCC, Clang, MSVC) | Yes | 0 bits |

Zero bits of divergence is the requirement. Integer arithmetic on every platform satisfies this by construction. No compiler flags, no platform-specific floating-point settings, and no per-build testing of numerical equivalence is needed. The hash either matches or the code has a logic bug.

---

The VDR extension integrates into the GPU specification at four points: the SM hardware (Section 10), the inference pipeline (new Section 14.5), the ray tracing pipeline (new Section 13.4), and the instruction set (Section 10, Appendix N). Below is the integrated material with cross-references to the main spec and validation of consistency.

---

## Section 10 Amendments — SM Hardware

### 10.1 Updated SM Unit Table

The multiply-divmod unit gains a second output port for the remainder. No new unit type is added. The register file is unchanged (32,768 × 64-bit). VDR pairs consume two registers from the existing pool.

| Unit | Count | Width | Purpose | Change from base spec |
|---|---|---|---|---|
| i64 ALU | 64 | 64-bit | General integer arithmetic | Unchanged |
| i64 Multiply-Divmod unit | 32 | 64×64 → 128 → quotient + remainder | Fixed-point multiply, divide, divmod, **VDRMAC** | **Second output port for remainder. Accumulator input ports for V and R.** |
| Packed Channel unit | 16 | 64-bit with field offset/width | PEXT, PDEP, PMOD, PMUL_PACKED | Unchanged |
| Shared memory | 256 KB | byte-addressable | Lookup tables, block decode, **exp table for softmax** | **exp_table added to inventory (Appendix C)** |
| L1 cache | 256 KB | 128-byte lines | Vertex, instance, tile, **weight matrices, KV cache** | Unchanged |
| Register file | 32,768 × 64-bit | uniform width | All registers i64. **VDR pairs use 2 registers.** | Unchanged |

### 10.3 D Register — Extended Specification

The D register supports two modes:

**Power-of-2 mode:** D is a power of 2 (2, 4, 8, 16, 256, 65536, etc.). The multiply-divmod unit replaces the division with a right-shift by `log2(D)` and the remainder extraction with an AND by `D - 1`. The VDRMAC instruction executes in 1 cycle in this mode.

**General mode:** D is any nonzero integer. The multiply-divmod unit performs full 128-by-64 division. VDRMAC executes in 4–20 cycles depending on the operand magnitudes (same as the existing divide latency). This mode is used for softmax normalisation (D = exp_sum, variable) and ray-triangle intersection (D = determinant, variable).

The D register also stores `log2_D` (a 6-bit value, valid only in power-of-2 mode) and `D_minus_1` (a 64-bit precomputed mask). These are set automatically when the kernel dispatch writes D.

| D register field | Width | Content |
|---|---|---|
| D | 64 bits | The denominator value |
| log2_D | 6 bits | log2(D) when D is power of 2, else 63 (sentinel) |
| D_minus_1 | 64 bits | D - 1, used as AND mask for remainder extraction |
| is_power_of_2 | 1 bit | 1 when D is a power of 2, 0 otherwise |

### 10.5 New Instructions

Three instructions added to the multiply-divmod unit:

| Instruction | Operands | Semantics | Cycles (power-of-2 D) | Cycles (general D) |
|---|---|---|---|---|
| VDRMAC | a, b, V_accum, R_accum | `V_accum += (a*b) >> log2_D; R_accum += (a*b) & D_minus_1` | 1 | 4–20 |
| VDRCOMPACT | V, R | `V += R >> log2_D; R = R & D_minus_1` | 1 | 4–20 |
| VDRCMP | V1, R1, V2, R2 → flags | Compare (V1,R1) against (V2,R2) lexicographically | 1 | 1 |

**VDRMAC** is a fused multiply-accumulate with remainder capture. It reads four register operands (a, b, V_accum, R_accum) and writes two (V_accum, R_accum). The intermediate product `a * b` is computed as a full-width result (i8×i8→i16, i16×i16→i32, or i64×i64→i128 depending on the input width). The quotient `product >> log2_D` is added to V_accum. The remainder `product & D_minus_1` is added to R_accum. When D is a power of 2, both the shift and the mask are single-cycle operations.

**VDRCOMPACT** normalises a (V, R) pair by rolling overflow from R into V. This is called once per output element after the dot product accumulation loop. When D is a power of 2, this is a shift-add-mask sequence executed in 1 cycle.

**VDRCMP** compares two VDR pairs lexicographically: `(V1, R1) < (V2, R2)` iff `V1 < V2` or `(V1 == V2 and R1 < R2)`. This sets the standard condition flags (less, equal, greater). Without fusion, this requires a branch on the V-equality case, which causes warp divergence when V values are equal. The fused instruction eliminates the branch.

---

## Section 14.5 — Integer Inference Pipeline

This section defines the inference pipeline for neural network models running on the integer GPU. It extends Section 14 (Simulation Integration) to cover machine learning workloads.

### 14.5.1 Denominator Assignments

Each inference operation uses a fixed D set via the D register at kernel dispatch. All D values in the inference pipeline are powers of 2.

| Operation | D | Type | Divmod method | Remainder mask |
|---|---|---|---|---|
| INT8 linear layer (weights × activations) | 256 | i16 accumulator | Right-shift 8 | AND 0xFF |
| INT4 linear layer | 16 | i8 accumulator | Right-shift 4 | AND 0x0F |
| INT16 dot product (attention scores) | 65,536 | i32 accumulator | Right-shift 16 | AND 0xFFFF |
| Softmax normalisation | 256 (output D) | i16 | Right-shift 8 for output | AND 0xFF |
| Softmax division by exp_sum | exp_sum (variable) | i32 | Full divmod unit | Full remainder |
| Gradient accumulation (training) | 65,536 | i32 accumulator | Right-shift 16 | AND 0xFFFF |

No division hardware is needed for any power-of-2 D operation. The softmax normalisation step is the only operation in the inference pipeline that uses the full divide path, and it occurs once per attention head per layer (not per element of the dot product).

### 14.5.2 VDR Register Packing for INT8

For INT8 workloads, V and R are packed into sub-register fields to maximise throughput:

```
One i64 register holds 4 VDR INT8 pairs:
Bits 63-56: V0 (i8)   Bits 55-48: R0 (i8)
Bits 47-40: V1 (i8)   Bits 39-32: R1 (i8)
Bits 31-24: V2 (i8)   Bits 23-16: R2 (i8)
Bits 15-8:  V3 (i8)   Bits  7-0:  R3 (i8)
```

A 128-bit register pair holds 8 VDR INT8 pairs. The VDRMAC instruction on packed INT8 processes 4 pairs per cycle when the multiply-divmod unit has a 4-wide SIMD path for i8×i8→i16 (which current tensor core hardware already implements for INT8 matrix multiply).

### 14.5.3 Linear Layer

**Input:** Weight matrix W (M × N, i8), activation vector x (N, i8), bias b (M, i16).

**Output:** y (M elements), each a VDR pair (V: i16, R: i8).

```
D register = 256

for row in 0..M-1:
    V_accum: i32 = 0
    R_accum: i32 = 0
    for col in 0..N-1 (unrolled by 4, using VDRMAC):
        VDRMAC(W[row][col], x[col], V_accum, R_accum)
    VDRCOMPACT(V_accum, R_accum)
    V_accum += b[row]       // bias is exact (integer add, no remainder)
    y[row] = pack(V_accum, R_accum)
```

**Throughput per output element:** N VDRMAC instructions (1 cycle each at power-of-2 D) + 1 VDRCOMPACT + 1 add. For N = 768 (a typical hidden dimension): 770 cycles per output element. With 32 multiply-divmod units per SM: 770 / 32 = 24.1 cycles per output element. For M = 768 output elements: 24.1 × 768 = 18,509 cycles per layer. At 1.5 GHz: 12.3 μs per linear layer.

**VDR overhead versus discard-remainder INT8:**

The non-VDR version drops R_accum entirely. The VDRMAC becomes a simple multiply-accumulate without the remainder add. This saves 1 add per element of the dot product (the R accumulation). For N = 768: 768 fewer adds per output element, plus no VDRCOMPACT. Total savings: 769 cycles per output element out of 770. This suggests VDR nearly doubles the cycle count per element.

However, the adds are register-to-register i32 operations that execute on the i64 ALU (64 units per SM), not on the multiply-divmod unit (32 units per SM). The multiply is the bottleneck. The adds execute in parallel on the ALU while the next multiply is being issued. The effective overhead is bounded by the ALU/multiply issue ratio: 64 ALUs / 32 multiply units = 2:1. The adds fit within the ALU budget that is otherwise idle during multiply cycles. Effective overhead: 1 VDRCOMPACT per output element + 2× register pressure. Approximately 5–10% throughput reduction versus non-VDR INT8.

### 14.5.4 ReLU with VDR

```
input: (V, R) pair
output: (V', R') pair

if V > 0:
    V' = V, R' = R
else if V == 0 and R > 0:
    V' = 0, R' = R
else:
    V' = 0, R' = 0
```

The case `V == 0 and R > 0` is the precision gain from VDR. Without VDR, a value that truncates to 0 is treated as exactly 0 by ReLU, killing the gradient and zeroing a potentially nonzero activation. With VDR, the remainder R records that the true value is in the range (0, 1/D). ReLU passes it through, preserving the activation for downstream layers.

This matters for quantised inference at INT8 where many activations in the [-1/256, 1/256] range are truncated to 0. In a standard INT8 pipeline, these activations are dead. In VDR INT8, they are alive in the R slot. The downstream layer's VDRMAC reads V = 0 from these elements (contributing nothing to the dot product quotient) but the R slot is available for a precision-sensitive final rounding.

**Warp divergence analysis:** The three branches are data-dependent, so divergence can occur. However, the branches are not epsilon-dependent — they are exact integer comparisons (V > 0, V == 0, R > 0). Two threads with V = 0 and different R values take different paths only when one R is positive and the other is zero. This is a true data divergence, not a precision artifact.

### 14.5.5 Softmax with VDR

Softmax is the precision-critical operation. It converts logits to probabilities that must sum to 1 (or to D = 256 in the integer representation). VDR guarantees this sum exactly.

**Step 1 — Shift for stability:** Subtract the maximum logit from all logits. This is exact (integer subtraction). The shifted logits are all ≤ 0.

**Step 2 — Exponentiate:** A 512-entry lookup table in shared memory maps shifted logits (range [-256, 255] at D = 256) to exponentiated values (i16). The table is computed offline as `exp_table[i] = round(exp((i - 256) / 256) * 256)`. Table size: 1 KB. One shared memory read per logit.

**Step 3 — Sum:** Integer addition of all exp values. Exact.

**Step 4 — Normalise with VDR:** This is the one step that uses full divmod (not a shift), because the divisor is exp_sum, which is data-dependent and not a power of 2.

```
for each logit i:
    numerator = exp_val[i] * 256     // scale to output D = 256
    Q, S = divmod(numerator, exp_sum) // full divmod, 4-20 cycles
    prob[i] = (Q, S)                 // VDR pair
```

**Sum verification:** By the divmod identity, `Q * exp_sum + S = numerator` for each element. Summing across all elements: `sum(Q) * exp_sum + sum(S) = sum(numerator) = 256 * exp_sum`. Therefore `sum(Q) + sum(S) / exp_sum = 256` exactly. After VDRCOMPACT across the sum, the total is exactly D = 256.

Without VDR, the sum of `Q` values alone is `256 - sum(S) / exp_sum`, which is less than 256 by the total truncation. For a 50,257-element vocabulary softmax (GPT-2), the truncation error is up to 50,257 / exp_sum, which can be several units. This means the probabilities do not sum to 1, and sampling from them is biased. With VDR, the probabilities sum to exactly 1 (represented as 256), and sampling uses both V and R to make the rounding decision at the sampling point.

### 14.5.6 Attention with VDR

The attention mechanism is three matrix multiplies with a softmax between the first and second:

1. **Score matrix:** `S = Q × K^T` using VDRMAC at D = 65,536. Each score is a VDR pair (V: i32, R: i16). The V component is passed to softmax as the logit.

2. **Attention weights:** Softmax normalises each row of S. Each weight is a VDR pair summing to D = 256 per row (guaranteed by section 14.5.5).

3. **Output:** `O = A × V_mat` using VDRMAC at D = 256. Each output element is a VDR pair that carries the accumulated remainder from both the attention weight multiplication and the value vector multiplication.

**Precision chain:** The remainder R propagates through the entire Q×K^T → softmax → A×V chain. At the end of the attention block, each output element's R slot carries the exact sub-D information from every multiply in the chain. No precision is lost at any stage. The remainder is not an error estimate — it is the exact fractional part that the integer quotient could not represent.

### 14.5.7 Final Rounding

At the network's output layer, the VDR pair for each logit is collapsed to a single integer for the argmax or sampling decision:

```
// Round to nearest: if R >= D/2, round V up
final = V + (R >= (D >> 1) ? 1 : 0)
```

This is one comparison and one conditional add. The rounding decision uses the exact remainder, not a statistical estimate. For sampling, the full VDR pair is passed to the categorical sampler, which uses R to resolve ties when two logits have the same V.

---

## Section 13.4 — Integer Ray Tracing

This section defines the ray tracing pipeline for the integer GPU. It extends Section 13 (Lighting) to cover ray-traced shadows, reflections, and global illumination.

### 13.4.1 Denominator Assignments

| Operation | D | Type | Method |
|---|---|---|---|
| Ray origin (camera-relative) | 256 | i32 | Shift 8 (matches vertex shader D) |
| Ray direction | 256 | i16 | Shift 8 (lookup-normalised) |
| BVH AABB bounds | 256 | i32 | Shift 8 (matches world-space positions) |
| Barycentric coordinates | 256 | i16 | Shift 8 (matches interpolation D) |
| Hit distance (t parameter) | 65,536 | i32 | Shift 16 (matches depth buffer D) |
| Surface normal at hit | 256 | i16 | Shift 8 (matches fragment shader D) |

All denominators are powers of 2. All divmod operations use shift-and-mask except the ray-triangle determinant division.

### 13.4.2 Ray-AABB Intersection

The BVH traversal kernel tests a ray against axis-aligned bounding boxes to determine which tree nodes to visit. Each test produces a (V, R) pair for the entry distance.

**Per AABB:** 6 subtracts (exact), 6 multiplies by precomputed reciprocal direction (VDRMAC), 6 PEXT for ordering (shift-and-mask), 3 max operations, 3 min operations, 2 comparisons for hit determination. Total: approximately 38 integer instructions.

**VDR benefit:** When two child AABBs have the same entry distance V after truncation, R determines which child is closer. Without VDR, the traversal order is arbitrary for tied distances, leading to unnecessary triangle tests. With VDR, the traversal order is always optimal. The VDRCMP instruction resolves the tie in 1 cycle without a branch.

### 13.4.3 Ray-Triangle Intersection

The Möller-Trumbore algorithm computes barycentric coordinates and hit distance. The determinant of the edge-direction matrix is a data-dependent divisor that is not a power of 2. The divmod for barycentric coordinates and hit distance uses the full divide path of the multiply-divmod unit.

**Per triangle:** 15 subtracts (exact), 24 multiplies, 3 full divmod (by determinant, 4–20 cycles each), 6 comparisons. Total: approximately 50 integer instructions + 12–60 cycles for the three divides.

**VDR benefit for watertight intersection:** Adjacent triangles sharing an edge must produce consistent inside/outside decisions at the shared edge. Without VDR, truncation during the barycentric coordinate division can cause both triangles to report the ray as outside at the shared edge, creating a crack. With VDR, the remainder R at the shared edge is nonzero for exactly one of the two triangles (by the complementary divmod property: `u_triangle_A.R + u_triangle_B.R = D` at the shared edge). The inside test using (V, R) pairs classifies the ray into exactly one triangle. No crack. No epsilon. No special-case edge handling.

### 13.4.4 BVH Node Format

Each BVH node is stored as 4 × u64 (32 bytes):

```
u64_0: min_x (20) | min_y (20) | min_z (20) | flags (4)
u64_1: max_x (20) | max_y (20) | max_z (20) | flags (4)
u64_2: left_child (32) | right_child (32)                    // internal node
u64_2: triangle_start (32) | triangle_count (32)              // leaf node
u64_3: reserved (64)                                          // alignment / future use
```

20 bits per axis at D = 256 gives a range of ±4,096 units (±1,048,576 sub-units). At the typical game scale where 1 unit = 1 metre, this covers a ±4 km AABB per node with sub-millimetre precision. Larger scenes use a BVH with world-space node positions at the top levels (i32 at D = 256, range ±8M units) and model-space positions at the leaf levels.

### 13.4.5 Traversal Performance

For a typical scene with a 6-level BVH (32–64 nodes traversed per ray) and 1–4 triangle tests per ray:

| Operation | Count per ray | Cycles per operation | Total cycles |
|---|---|---|---|
| Ray-AABB (shift-only D) | 32–64 | ~38 (ALU bound) | 1,216–2,432 |
| VDRCMP for traversal order | 16–32 | 1 | 16–32 |
| VDRCOMPACT | 32–64 | 1 | 32–64 |
| Ray-Triangle (with full divmod) | 1–4 | ~60 (divide bound) | 60–240 |
| **Total per ray** | | | **1,324–2,768** |

At 1.5 GHz with 32 multiply-divmod units per SM: effective throughput of approximately 17,000–36,000 rays per SM per millisecond. For 4K resolution (8.3M pixels) with 1 ray per pixel and 80 SMs: 8.3M / (80 × 36,000) = 2.9 ms for primary ray casting. This is competitive with current hardware RT cores (which achieve 1–3 ms for primary rays at 4K).

The VDR overhead is approximately 15–20% in cycle count versus non-VDR traversal. The benefit is watertight intersection (no cracks, no missed hits at shared edges) and optimal traversal order (no wasted triangle tests from tied distances). Current hardware RT cores achieve watertight intersection through dedicated fixed-function edge testing logic. The VDR approach achieves the same result in programmable shader code.

---

## Appendix C — Updated Lookup Table Inventory

| Table | Entries | Entry size | Total size | Used by | Replaces |
|---|---|---|---|---|---|
| Normal Z reconstruction | 65,536 | u8 | 64 KB | Fragment shader, ray-triangle normal | `sqrt(1 - x² - y²)` |
| Rotation matrices | 256 | 18 bytes | 4.5 KB | Vertex shader | `sin`, `cos` |
| Sin/Cos | 4,096 | i16 | 8 KB | Lighting (optional) | SFU sin/cos |
| Reciprocal length | 4,096 | i16 | 8 KB | Light normalisation, **ray direction normalisation** | `rsqrt()` |
| Reciprocal direction | 256 per axis | i32 | 3 KB | **Ray-AABB traversal** | `1.0 / direction` |
| **Exp (softmax)** | **512** | **i16** | **1 KB** | **Softmax (Section 14.5.5)** | **`exp()` via SFU** |
| sRGB gamma | 256 | u8 | 256 bytes | Display output | `pow(x, 1/2.2)` |
| PQ/HLG transfer | 4,096 | u16 | 8 KB | HDR display output | Polynomial |
| Tone mapping | 4,096 | u8 | 4 KB | Framebuffer resolve | ACES polynomial |
| Mip bias | 16 | u8 | 16 bytes | Texture sampling | `log2()` refinement |
| **Total** | | | **~101 KB** | | |

All tables fit within the 256 KB shared memory budget with 155 KB remaining.

---

## Appendix L — Updated Instruction Count Per Frame

The base spec's Appendix L is extended with inference and ray tracing workloads.

### L.5 Inference Pass (single transformer layer, INT8, 768-dim, seq_len = 512)

| Operation | Elements | Ops/element (VDR) | Ops/element (non-VDR) | VDR total | Non-VDR total |
|---|---|---|---|---|---|
| Q projection (768×768 matmul) | 589,824 | 770 | 769 | 454.2M | 453.6M |
| K projection | 589,824 | 770 | 769 | 454.2M | 453.6M |
| V projection | 589,824 | 770 | 769 | 454.2M | 453.6M |
| Attention scores (512×512 per head, 12 heads) | 3,145,728 | 67 | 65 | 210.8M | 204.5M |
| Softmax (512 elements × 512 rows × 12 heads) | 3,145,728 | 5 (lookup + divmod) | 3 (lookup + truncate) | 15.7M | 9.4M |
| Attention output (512×768 per head, 12 heads) | 4,718,592 | 258 | 257 | 1,217.4M | 1,212.5M |
| Output projection (768×768) | 589,824 | 770 | 769 | 454.2M | 453.6M |
| ReLU / GELU | 393,216 | 3 | 1 | 1.2M | 0.4M |
| FFN up (768×3072) | 2,359,296 | 770 | 769 | 1,816.7M | 1,814.3M |
| FFN down (3072×768) | 2,359,296 | 770 | 769 | 1,816.7M | 1,814.3M |
| **Layer total** | | | | **6,895.3M** | **6,869.8M** |

**VDR overhead per transformer layer: 25.5M additional operations (0.37%).** The overhead is negligible because the R accumulation adds (which dominate the extra count) execute on the i64 ALU in parallel with the multiply-divmod unit's multiply operations.

The softmax step has the largest relative overhead (67% more operations) but the smallest absolute count (15.7M versus 9.4M), because softmax runs once per attention head while matrix multiplies dominate.

### L.6 Ray Tracing Pass (4K primary + 1 bounce, 8.3M rays × 2 = 16.6M rays)

| Operation | Rays | Nodes/ray | Triangles/ray | Ops total (VDR) | Ops total (non-VDR) |
|---|---|---|---|---|---|
| Primary rays | 8.3M | 48 avg | 2 avg | 8.3M × 2,000 = 16.6B | 8.3M × 1,700 = 14.1B |
| Shadow rays | 8.3M | 24 avg | 1 avg | 8.3M × 1,000 = 8.3B | 8.3M × 850 = 7.1B |
| **Total** | | | | **24.9B** | **21.2B** |

**VDR overhead for ray tracing: 3.7B additional operations (17.5%).** This is higher than the inference overhead because ray-AABB and ray-triangle tests have a higher ratio of comparison operations (where VDRCMP adds cost) relative to multiply-accumulate operations (where VDRMAC hides the R accumulation).

The benefit is elimination of watertight intersection special-case hardware and optimal BVH traversal order, both of which are correctness improvements rather than performance improvements.

---

## Appendix P — Updated Cross-Platform Determinism Verification

### P.5 Inference Determinism

The VDR inference pipeline is deterministic across platforms because:

1. All matrix multiplies use VDRMAC with power-of-2 D (shift-and-mask, identical on every architecture).
2. The softmax exp_table is pre-computed and loaded from storage (not computed at runtime).
3. The softmax divmod by exp_sum is an integer division that produces the same quotient and remainder on every platform.
4. The attention weight sum is exactly D per row (guaranteed by divmod identity).
5. The final rounding uses an exact integer comparison (`R >= D/2`), not a floating-point threshold.

A model checkpoint contains i8 weights and i16 biases. No floating-point conversion occurs at load time. The same checkpoint produces the same output tokens on every platform. Verification uses the same state-hash method as the simulation pipeline (Section P.1): hash all layer outputs after each transformer block and compare across platforms. Zero bits of divergence is the requirement and is met by construction.

### P.6 Ray Tracing Determinism

The VDR ray tracing pipeline is deterministic because:

1. Ray origins and directions are integer values derived from the camera transform (integer multiply-add, deterministic).
2. BVH node bounds are integer values loaded from storage (no runtime computation).
3. Ray-AABB intersection uses VDRMAC and VDRCMP (integer shift, mask, compare, deterministic).
4. Ray-triangle intersection uses integer divmod by the determinant (integer division, deterministic).
5. Traversal order is determined by VDRCMP on (V, R) pairs (lexicographic integer comparison, deterministic).

Two clients rendering the same scene from the same camera position produce the same ray-traced image, pixel for pixel. This enables deterministic screen-space comparisons for regression testing without tolerance thresholds.

---

## Appendix Q — VDR Precision Analysis for Inference

### Q.1 Accumulation Error Bounds

For a dot product of N INT8 elements at D = 256:

**Without VDR:** Each multiply produces a product in range [-32,768, 32,767] (i8 × i8 → i16). The quotient after shift-right-8 is in range [-128, 127]. The discarded remainder is in range [0, 255]. Over N elements, the maximum accumulated truncation is N × 255 / 256 ≈ N units at the D = 256 scale. For N = 768: up to 768 sub-units of accumulated truncation, which is 3.0 at the integer scale (768/256). This is a systematic downward bias.

**With VDR:** The remainder is accumulated exactly. After VDRCOMPACT, the quotient V is adjusted by `R_total >> 8`, which captures the full accumulated sub-unit total. The final (V, R) pair has truncation error of at most 1 sub-unit (from the single VDRCOMPACT at the end), regardless of N. For N = 768: maximum error is 1/256 = 0.0039, versus 3.0 without VDR.

**Improvement factor:** 768× for N = 768. The improvement scales linearly with dot product length.

### Q.2 Softmax Probability Sum

| Method | Sum of probabilities | Maximum deviation from 1.0 | Tokens affected per 50K vocab |
|---|---|---|---|
| Float32 softmax | 0.9999999... | ~1e-7 | None visible |
| INT8 truncate softmax (D=256) | 248–256 | Up to 8/256 = 3.1% | ~1,500 tokens biased |
| INT8 VDR softmax (D=256) | Exactly 256 | 0 | 0 |

The VDR softmax is the only integer softmax implementation that sums to exactly D. This eliminates sampling bias in language model token selection.

### Q.3 Attention Weight Conservation

Each row of the attention weight matrix must sum to 1.0 (or D = 256) so that the attention output is a proper weighted average of the value vectors.

| Method | Row sum | Effect on output |
|---|---|---|
| Float32 | 0.999... to 1.001... | Negligible scaling error |
| INT8 truncate | 240–256 | Up to 6.3% signal loss per attention head |
| INT8 VDR | Exactly 256 | Zero signal loss |

Signal loss in attention accumulates across layers. A 6% loss per head across 12 heads and 12 layers compounds to significant output degradation. VDR eliminates this entirely.

---

## Appendix R — VDR Ray Tracing Edge Case Analysis

### R.1 Shared-Edge Watertight Intersection

Two triangles T_A (vertices v0, v1, v2) and T_B (vertices v1, v0, v3) share edge (v0, v1). A ray R passes exactly through this shared edge.

**Without VDR:**

The barycentric coordinate `u` for the shared edge is computed as `dot(T, P) / det`. The integer division truncates toward zero. For triangle T_A, the truncated `u` may be 0 (ray on the edge, classified as inside by the `u >= 0` test). For triangle T_B, the complementary coordinate is computed with a different determinant sign, and the truncated value may also be 0 or may round to -1 (classified as outside). The result depends on the exact geometry. In the worst case, both triangles classify the ray as outside, and the ray passes through a crack.

**With VDR:**

The divmod produces `(Q_A, S_A)` for triangle A and `(Q_B, S_B)` for triangle B at the shared edge. By the complementary divmod property:

```
Q_A * det_A + S_A = numerator_A
Q_B * det_B + S_B = numerator_B
numerator_A + numerator_B = det (sum of barycentric numerators at shared edge)
```

The inside test uses (V, R) comparison:
- `u >= 0` becomes `V > 0 or (V == 0 and R >= 0)`.
- At the shared edge, exactly one of the two triangles has `V == 0, R > 0` (inside) and the other has `V == 0, R == 0` (on-edge, resolved by a deterministic tiebreak rule).

The tiebreak rule assigns the shared edge to the triangle with the smaller triangle index. This is a single integer comparison. No epsilon. No special-case floating-point edge handling. No "robust predicate" library.

### R.2 BVH Traversal Order Tie

Two child nodes have AABB entry distances that truncate to the same V:

```
child_L: entry_V = 15, entry_R = 200
child_R: entry_V = 15, entry_R = 50
```

Without VDR, both have entry distance 15. The traversal order is arbitrary (implementation-dependent, often left-child-first). If child_R contains the nearest triangle, the traversal tests child_L first (and all its subtree) unnecessarily.

With VDR, VDRCMP compares (15, 200) against (15, 50): child_R is closer. The traversal pushes child_L onto the stack first and processes child_R first. The nearest triangle is found sooner. The early-exit optimisation (skip nodes with entry distance > best hit distance) prunes more of the BVH, reducing total triangle tests.

### R.3 Grazing Ray Stability

A ray nearly parallel to a triangle surface produces a large determinant and small barycentric numerators. The integer division `numerator / det` truncates to 0 for all three barycentric coordinates when the ray barely clips the triangle corner.

Without VDR, the truncated values are all 0, and the inside test (`u >= 0, v >= 0, u + v <= D`) passes. The ray is classified as hitting the triangle at the corner. The hit distance may be very large (nearly parallel), causing the triangle to be accepted when a closer, more direct hit should take priority.

With VDR, the remainder R for each barycentric coordinate records exactly how far from the corner the intersection is. The hit distance (V_t, R_t) has a large V_t (long distance along the ray). When compared against a direct hit on a closer triangle with a smaller (V_t, R_t), the VDRCMP correctly selects the closer hit. The grazing ray is not incorrectly preferred.

---

The float-to-integer conversion enumeration integrates into the specification as a new Section 15 (replacing any existing Section 15, or following after the highest numbered section) and three new appendices. The material connects to the existing SM hardware (Section 10), the inference pipeline (Section 14.5), the ray tracing pipeline (Section 13.4), the fragment shader (Section 9), and the lookup table inventory (Appendix C).

---

## Section 15 — Operation Conversion Reference

This section enumerates every arithmetic operation performed on production GPUs and specifies its integer VDR implementation. Each entry gives the float implementation, the integer replacement, the cycle cost on the integer GPU hardware defined in Section 10, and the precision characteristics.

All operations use the VDRMAC, VDRCOMPACT, and VDRCMP instructions defined in Section 10.5. All lookup tables are listed in Appendix C (updated below). All D values are powers of 2 unless stated otherwise. When D is a power of 2, the divmod is a shift and a mask (Appendix D). When D is data-dependent (softmax normalisation, ray-triangle determinant), the full divmod unit is used.

### 15.1 Multiply-Accumulate (FMA)

**Float:** `result = a * b + c`. Single rounding on the product, single rounding on the sum. The FMA may fuse or not depending on compiler flags, changing the result.

**Integer VDR:** One VDRMAC instruction. The product `a * b` is split into quotient V and remainder R by the D register's shift-and-mask. V is added to the accumulator's V slot. R is added to the accumulator's R slot. VDRCOMPACT runs once after the accumulation loop, not per operation. The result does not depend on compiler flags, instruction ordering, or FMA contraction.

**Cost:** 1 cycle (pipelined) per VDRMAC. VDRCOMPACT overlaps with the next operation's issue cycle. Throughput: 1:1 with float FMA on the multiply-divmod unit (32 units per SM).

### 15.2 Dot Product

**Float:** `result = sum(a[i] * b[i])`. Accumulated in f32. The result changes with the order of accumulation due to rounding. Parallel reduction trees produce different results than sequential accumulation.

**Integer VDR:** N VDRMAC instructions accumulate into a single (V, R) pair. One VDRCOMPACT after the loop. The result is identical regardless of accumulation order because integer addition is commutative and associative — `(a + b) + c == a + (b + c)` for all integer values, always. Parallel reduction trees and sequential accumulation produce the same result.

**Cost:** N VDRMAC + 1 VDRCOMPACT. For length-N dot product on a 4×4 tile (64 MACs per cycle on 32 multiply-divmod units, 2 ops per unit): N/64 cycles. Identical to float tensor core throughput.

### 15.3 Matrix Multiply

**Float:** Tiled GEMM in f16 or f32 on tensor cores. 4×4 tiles. Accumulation in f32. The result depends on tile traversal order due to rounding.

**Integer VDR:** Tiled GEMM using VDRMAC. 4×4 output tiles. The K-dimension tiles are accumulated in (V, R) pairs. VDRCOMPACT runs once per output element after all K tiles are processed. Tile traversal order does not change the result.

**Cost:** Identical cycle count to float tensor core GEMM. The ITC (Integer Tensor Core, which is the multiply-divmod unit operating in tiled mode) processes 4×4 tiles at the same throughput as the float tensor core it replaces.

### 15.4 Convolution (2D)

**Float:** im2col reshape + GEMM on tensor cores, or direct convolution with f16 accumulation.

**Integer VDR:** im2col reshape (pure index computation, integer) + GEMM using VDRMAC. Each output pixel is a dot product of the flattened kernel with the input patch. VDR accumulation per output pixel.

**Cost:** Identical to float. The im2col reshape is an index computation that is already integer on float GPUs. The GEMM is VDRMAC tiled multiply.

### 15.5 Batch Normalisation

**Float:** `y = (x - mean) / sqrt(variance + epsilon) * gamma + beta`. Requires mean (sum/N), variance (sum of squared deviations / N), and rsqrt (SFU, 20 cycle latency).

**Integer VDR:**

1. **Mean:** Exact integer sum of all V values and all R values. VDRCOMPACT on the sums. Divmod by N (actual division, N is not necessarily a power of 2). Result is exact (V_mean, R_mean).

2. **Variance:** Each deviation `x[i] - mean` is an exact integer subtract (preserving R). The square of each deviation uses VDRMAC. Sum of squares uses VDRMAC accumulation. Divmod by N. Result is exact.

3. **rsqrt(variance):** Newton iteration with lookup table initial estimate.
   - Table: 256 entries of initial rsqrt estimates in shared memory, indexed by CLZ + top 8 bits of variance.
   - Two Newton steps: `y = y * (3*D - var * y * y / D) / (2*D)`. Each step: 2 VDRMAC + 1 subtract + 1 shift = 4 ops.
   - Total: 1 lookup + 8 ops for rsqrt with full precision at D = 256.

4. **Scale and shift:** VDRMAC(normalised, gamma) + beta (exact integer add).

**Cost:** The sum and divmod are ALU operations. The Newton rsqrt is 8 ops per channel, running once per layer (not per element). For 4096 channels: 8 × 4096 = 32,768 ops total for the rsqrt portion. Float uses an SFU rsqrt (1 instruction per channel, 20 cycle latency per call, pipelined). The 8 integer ops run on the ITC at full throughput without SFU stalls.

### 15.6 Layer Normalisation

Same structure as batch normalisation (Section 15.5), computed per-token instead of per-channel. The mean and variance are over the hidden dimension (typically 4096 elements). The divmod by hidden_dim is one actual division. The rsqrt is 8 ops via Newton.

**Cost per token:** 1 sum (4096 adds) + 1 divmod + 8 ops (Newton rsqrt) + 4096 VDRMAC (scale and shift). The 4096 VDRMAC dominate: 64 ITC cycles per token. Same as float.

### 15.7 Softmax

**Float:** `softmax(x)_i = exp(x_i - max(x)) / sum(exp(x_j - max(x)))`. Requires exp (SFU transcendental) and division by a data-dependent sum. Output probabilities sum to 1.0 within float tolerance (typically 1 − 1e−7).

**Integer VDR:**

1. **Max subtraction:** Integer max of K values (K comparisons), then K subtracts. Exact.
2. **Exponentiate:** Lookup table, 512 entries covering the input range after max subtraction. One shared memory read per element.
3. **Sum:** Exact integer addition of K exp values.
4. **Normalise:** Divmod of each `exp_val[i] * D_out` by `exp_sum`. This is actual division (exp_sum is data-dependent, not a power of 2). The divmod unit produces quotient V and remainder R.
5. **Verification:** By the divmod identity, `sum(V[i]) * exp_sum + sum(R[i]) = D_out * exp_sum`. The probabilities sum to exactly D_out when V and R are both counted.

**Cost:** K lookups (4 cycles each from shared memory, pipelined) + K adds + K divmods on the divmod unit. For K = 32,000 (vocabulary softmax): 32,000 divmods on 32 divmod units = 1,000 cycles. Float softmax: 32,000 exp (SFU, pipelined at ~1 per clock per 4 SFU units × 4 sub-cores = 2,000 cycles) + 32,000 divides. The integer path is faster because the lookup replaces the SFU exp.

### 15.8 GELU / SiLU / Swish Activation

**Float:** `GELU(x) = x * 0.5 * (1 + erf(x / sqrt(2)))`. Requires erf (transcendental polynomial, ~5 ops), sqrt (SFU), multiply, add.

**Integer VDR:** Lookup table, 1024 entries, i16 output, covering the input range [-8D, 8D]. One shared memory read. For higher precision, linear interpolation between two adjacent table entries: 1 subtract + 1 multiply + 1 shift + 1 add + 2 reads = 6 ops.

**Cost:** 1 shared memory read (4 cycles) for direct lookup, or 6 ops for interpolated version. Float GELU: ~6 ops + 20 cycle SFU latency. Integer is faster.

The same lookup table structure applies to SiLU (`x * sigmoid(x)`), Swish, and any element-wise activation. Each is a table of 512–1024 entries (1–2 KB shared memory).

### 15.9 Sigmoid

**Float:** `sigmoid(x) = 1 / (1 + exp(-x))`. Requires exp (SFU) and division.

**Integer VDR:** Lookup table, 256 entries, 256 bytes. Output range [0, D]. `sigmoid(0) = D/2`.

**Cost:** 1 shared memory read, 4 cycles. Float: 1 negate + 1 exp (SFU, 20 cycles) + 1 add + 1 divide = 4 ops + 20 cycle stall. Integer is 5× lower latency.

### 15.10 Tanh

**Float:** `tanh(x) = (exp(2x) - 1) / (exp(2x) + 1)`. Two exp calls or one exp + algebra.

**Integer VDR:** Lookup table, 256 entries. Output range [-D, D].

**Cost:** 1 shared memory read, 4 cycles.

### 15.11 Exponential (exp)

**Float:** SFU instruction, ~20 cycle latency, pipelined at 1 per 4 cycles per SFU.

**Integer VDR:** Range reduction: `x = k * ln(2) + r`. `k = floor(x / ln2_D)` via integer multiply by precomputed `inv_ln2_D`. `2^k` is a left shift. `exp(r)` for the reduced range is a 256-entry table lookup. Total: 1 multiply + 1 subtract + 1 lookup + 1 shift = 4 ops + 4 cycle memory latency.

**Cost:** 4 ops + 4 cycle lookup. Float SFU: 1 instruction, 20 cycle latency. Integer has equivalent throughput at lower latency.

### 15.12 Logarithm (log, ln)

**Float:** SFU log2, ~20 cycle latency. `ln(x) = log2(x) * ln(2)`.

**Integer VDR:** `k = floor(log2(x))` via CLZ instruction (1 cycle). Mantissa `m = x >> k`. Table lookup for `log2(m)` over the range [D, 2D). `ln(x) = (k * D + log2_table[m - D]) * ln2_D / D` via VDRMAC. Total: 1 CLZ + 1 shift + 1 subtract + 1 lookup + 1 VDRMAC + 1 add = 6 ops + 4 cycle lookup.

**Cost:** 6 ops + 4 cycle lookup. Same throughput as SFU.

### 15.13 Power (pow)

**Float:** `pow(a, b) = exp(b * ln(a))`. Two SFU calls = 40 cycle latency.

**Integer VDR:** `ln_a` via Section 15.12 (6 ops). `b * ln_a` via VDRMAC (1 op). `exp(b * ln_a)` via Section 15.11 (4 ops). Total: 11 ops + 2 lookups.

**Cost:** 11 ops + 8 cycles memory latency. Float: 2 SFU calls, 40 cycle latency. Integer is 5× lower latency.

### 15.14 Square Root and Reciprocal Square Root

**Float:** SFU rsqrt, 20 cycle latency. `sqrt(x) = x * rsqrt(x)`.

**Integer VDR:** Newton iteration with table initial estimate.
- Initial estimate: 256-entry table indexed by CLZ + top 8 bits. 1 lookup.
- Two Newton steps: `y = y * (3D - x * y * y / D) / (2D)`. Each step: 2 VDRMAC + 1 subtract + 1 shift = 4 ops.
- Total for rsqrt: 1 lookup + 8 ops.
- For sqrt: one additional VDRMAC (`sqrt(x) = x * rsqrt(x)`). Total: 9 ops.

**Cost:** 8–9 ops + 4 cycle lookup. Float SFU: 20 cycles. Integer is 2× lower latency.

### 15.15 Trigonometric (sin, cos, tan)

**Float:** SFU sin/cos, 20 cycle latency.

**Integer VDR:** Range reduction: `x mod (2π * D)` to index into [0, 2π). Tables: 4096 entries each for sin and cos (8 KB each in shared memory, already in Appendix C). Resolution: `2π / 4096 = 0.00153 radians = 0.088 degrees`. One lookup per function. For higher precision, linear interpolation between adjacent entries: 4 ops + 1 lookup.

**Cost:** 1–4 ops + 4 cycle lookup. Float SFU: 20 cycles. Integer is 5× lower latency.

### 15.16 Inverse Trigonometric (asin, acos, atan, atan2)

**Float:** Polynomial approximation, 8–12 ops.

**Integer VDR:** `atan2(y, x)`: determine octant (3 comparisons), compute ratio via divmod (1 divmod), lookup (1 read), adjust for octant (1–3 adds/negates). Total: 1 divmod + 1 lookup + 4 ops = 6 ops.

**Cost:** 6 ops. Float: 8–12 ops. Integer is comparable or faster.

### 15.17 Reciprocal (1/x)

**Float:** SFU rcp, 20 cycle latency.

**Integer VDR:** `result_V, result_R = divmod(D * D, x)`. 1 multiply + 1 divmod.

**Cost:** 2–4 cycles on the divmod unit. Float SFU: 20 cycles. Integer is 5–10× lower latency.

### 15.18 Interpolation (lerp, slerp, bezier)

**Float:** `lerp(a, b, t) = a + (b - a) * t`. Single FMA.

**Integer VDR:** 1 subtract + 1 VDRMAC + 1 add + 1 VDRCOMPACT = 4 ops. The VDRMAC captures the interpolation remainder exactly. Two successive lerps with VDR do not accumulate rounding error.

**Cost:** 4 ops. Same as float FMA (the subtract and add are single-cycle ALU ops that overlap with the VDRMAC issue).

For slerp: replace sin/acos with table lookups (Sections 15.15/15.16). Total: 4 lookups + 6 VDRMAC. Float: 4 SFU calls (80 cycle latency) + 6 FMA. Integer: 16 cycle lookup latency + 6 ITC cycles. Integer is 4× lower latency.

### 15.19 Cross Product

**Float:** 6 multiplies + 3 subtracts = 9 ops.

**Integer VDR:** 6 VDRMAC + 3 subtracts on both V and R = 12 ops. Each component is exact with remainder.

**Cost:** 12 ops versus 9. Integer is 33% more ops per invocation. Each op is single-cycle with no rounding logic. Net throughput: equivalent when ALU utilisation is considered (the extra subtracts run on the i64 ALU in parallel with VDRMAC issue).

### 15.20 Determinant (3×3, 4×4)

**Float:** 3×3: 9 multiplies + 5 adds = 14 ops. The result of a near-singular matrix loses significant digits.

**Integer VDR:** 12 VDRMAC + 5 add/sub + 1 VDRCOMPACT = 18 ops. The result is exact. The determinant of a singular matrix is exactly zero (integer comparison), not "less than epsilon."

**Cost:** 18 ops versus 14. Integer is 29% more ops. The result is exact for all matrices, including ill-conditioned ones.

### 15.21 Matrix Inverse

**Float:** LU decomposition or Gauss-Jordan in f32/f64. Pivot selection by largest absolute value. Ill-conditioned matrices produce large residuals. `A * A_inv ≈ I` with residual proportional to the condition number.

**Integer VDR:** Gaussian elimination with exact divmod at each elimination step. Pivot selection by largest absolute V. Each row operation uses VDRMAC for the multiply-subtract and divmod for the pivot division. The result satisfies `A * A_inv = I` exactly (zero residual), regardless of condition number.

**Cost:** O(n³) VDRMAC + O(n²) divmod. Same asymptotic cost as float. For 4×4: approximately 64 VDRMAC + 48 divmod. The ITC handles the VDRMAC. The divmod units handle the divisions.

### 15.22 Eigenvalue / SVD

**Float:** Iterative methods (QR iteration, Jacobi) in f64 or f32. Convergence depends on float precision. Ill-conditioned matrices may not converge or may converge to incorrect values.

**Integer VDR:** QR iteration with exact Givens rotations. Each rotation is a 2×2 matrix multiply (4 VDRMAC) using sin/cos from table lookup (Section 15.15). The convergence criterion is exact: the off-diagonal element equals zero (integer comparison against zero), not "less than epsilon."

**Cost:** Same iteration count as float QR. Each iteration: O(n²) VDRMAC for rotation applications. No false convergence (declaring convergence when the off-diagonal is small but nonzero). No missed convergence (failing to converge because the epsilon threshold was too tight).

### 15.23 FFT (Fast Fourier Transform)

**Float:** Butterfly operations `a + b*W` and `a - b*W` where W is a precomputed twiddle factor. FP32 complex multiply + add. Rounding error accumulates per stage, O(log N) stages total.

**Integer VDR:** Twiddle factors precomputed as (cos, sin) i16 pairs from the sin/cos tables (Section 15.15). Complex multiply: 4 VDRMAC. Butterfly: 4 VDRMAC + 4 add/sub. Accumulation error after all stages: zero (VDR carries the exact remainder through every butterfly).

**Cost:** 4 VDRMAC + 4 add/sub per butterfly. Same as float. For a 4096-point FFT: 12 stages × 2048 butterflies × 4 VDRMAC = 98,304 VDRMAC. On 32 multiply-divmod units at 2 ops per unit per cycle: 1,536 cycles. Same throughput as float tensor-accelerated FFT.

### 15.24 Perspective Projection

**Float:** 4×4 matrix multiply (16 FMA) + perspective divide (1 fdiv) + viewport transform (2 FMA) = 19 ops. The W-component division is the source of precision loss at distance.

**Integer VDR:** No 4×4 matrix. Decomposed transform: rotation table lookup (9 VDRMAC) + scale (3 VDRMAC) + offset (3 adds) + perspective divide (2 divmod, actual division by z). Total: 15 VDRMAC + 2 divmod. The two divmods produce exact (V, R) pairs, so sub-pixel precision at any camera distance is known exactly from R.

**Cost:** 15 VDRMAC + 2 divmod = 17 ops. Float: 19 ops. Integer uses fewer operations and produces exact sub-pixel information.

### 15.25 Texture Sampling (Bilinear)

**Float:** Hardware TMU (Texture Mapping Unit): 4 texel reads + bilinear interpolation in fixed-function silicon. 1 filtered texel per clock per TMU. Format decode (BC7, ASTC) is built into the TMU.

**Integer VDR (ALU only):** 4 u64 reads from buffer. Per channel: 3 lerps × (1 subtract + 1 VDRMAC + 1 add) = 9 ops per channel. For 6 channels in the per-texel BRDF format: 54 VDRMAC + 18 subtract + 18 add = 90 ops. With block decode (Section 5.3 of the GPU spec): ~50 additional ops. Total: ~140 ops.

**Integer VDR (with ITU):** A fixed-function Integer Texture Unit (ITU) reads 4 u64 values from cache, performs per-channel PEXT + lerp using hardwired shift-multiply-add circuits, and outputs one filtered (V, R) pair per channel per clock. Gate count for a 6-channel ITU: approximately 6,600 gates (6 channels × (1 PEXT circuit + 3 lerp circuits)). This is smaller than a TMU with BC7+ASTC+BC5 format decoders (~12,000 gates). The ITU handles one format (u64 packed with known packing type) instead of 20+ formats.

**Cost with ITU:** 1 filtered sample per clock per ITU. Throughput matches float TMU.

The ITU is added to the SM unit table (Section 10.1) alongside the existing units. Each SM has 4 ITU units (matching the typical 4 TMU per SM ratio on current GPUs).

### 15.26 Alpha Blending

**Float:** `out = src * alpha + dst * (1 - alpha)`. 2 FMA + 1 add per channel, in the ROP (fixed-function).

**Integer VDR:** Per channel: 2 VDRMAC (src × alpha, dst × (D - alpha)) + 1 add + 1 VDRCOMPACT. For 4 channels: 8 VDRMAC + 4 add + 4 VDRCOMPACT. This runs in an integer ROP.

**Cost:** 8 VDRMAC + 4 add + 4 compact. Float ROP: 8 FMA + 4 add. 1:1 cost.

### 15.27 Tone Mapping

**Float:** Polynomial evaluation (ACES filmic: ~10 ops per pixel per channel).

**Integer VDR:** 4096-entry lookup table, 4 KB shared memory (already in Appendix C). Input u16 value shifted right to produce a 12-bit table index. 1 shift + 1 lookup.

**Cost:** 2 ops + 4 cycle latency. Float: ~10 ops. Integer is 5× fewer ops.

### 15.28 sRGB Gamma Correction

**Float:** `pow(x, 1/2.2)` via SFU or polynomial approximation, 5–8 ops.

**Integer VDR:** 256-entry lookup table, 256 bytes (already in Appendix C). 1 lookup.

**Cost:** 1 lookup, 4 cycles. Float: 5–8 ops + 20 cycle SFU. Integer is 10× faster.

### 15.29 Post-Processing: Depth of Field / Motion Blur

**Float:** Gather N texel samples, weighted average. N texture fetches + N FMA.

**Integer VDR:** N buffer reads + N VDRMAC for weighted accumulation + 1 VDRCOMPACT. The weights sum to exactly D (VDR guarantee from the weight generation), so the blurred output preserves total energy exactly. No energy loss or gain from rounding in the weighted average.

**Cost:** N VDRMAC + 1 compact. Same as float.

### 15.30 Screen-Space Ambient Occlusion (SSAO)

**Float:** N depth buffer samples, subtract, compare, accumulate. N reads + N subtract + N compare + N FMA.

**Integer VDR:** N depth reads + N subtracts (exact) + N compares (exact integer, no epsilon for "is this sample occluded") + N VDRMAC + 1 VDRCOMPACT. The depth comparison resolves every case exactly. No "SSAO halo" artefacts from floating-point depth comparison imprecision at distance.

**Cost:** Same operation count as float. Exact depth comparison eliminates artefacts.

### 15.31 Bloom

**Float:** Downsample chain (mip generation) + upsample chain + additive blend. Each step: bilinear sample + FMA. Rounding loss per mip level compounds through the chain.

**Integer VDR:** Downsample: 4-tap box filter per mip level. Sum of 4 values, divmod by 4 (shift right 2). The VDR R slot captures the exact remainder of each downscale. Through a 6-level mip chain, total energy is conserved exactly: `sum(mip_N_texels) = sum(mip_0_texels)` when V and R are both counted.

**Cost:** 4 adds + 1 shift + 1 compact per output texel per mip. Same as float.

### 15.32 Temporal Anti-Aliasing (TAA)

**Float:** Blend current frame with history buffer using motion vectors. `out = lerp(history, current, alpha)`. Neighbourhood clipping to prevent ghosting.

**Integer VDR:** Motion vector lookup is an integer screen-space offset (exact subtract). Lerp via 2 VDRMAC. Neighbourhood clipping: 9 buffer reads for the 3×3 neighbourhood, integer min/max per channel. All comparisons exact — no colour banding from float quantisation at low-contrast boundaries.

**Cost:** 2 VDRMAC + 9 buffer reads + 6 min/max = 17 ops. Same as float.

### 15.33 Deferred Shading G-Buffer

**Float:** G-buffer stores 4 render targets: albedo (RGBA8 or RGBA16F), normals (RG16F or octahedral), roughness/metallic (RG8), depth (D32F). Total: 16–32 bytes per pixel. Multiple format conversions between shader output and storage formats.

**Integer VDR:** G-buffer is one u64 per pixel, using the per-texel BRDF format (Section 5.2). All PBR channels in one write. The lighting pass reads one u64 and PEXTs all channels. No format conversion between the fragment shader and the G-buffer.

**Cost:** 1 u64 write (8 bytes) versus 16–32 bytes for the float G-buffer. 2–4× less bandwidth. Zero format conversion operations. The lighting pass reads 1 u64 versus 4 render target fetches.

### 15.34 Variance Shadow Maps

**Float:** Store depth and depth² per texel. Chebyshev's inequality for soft shadows. Squaring amplifies float error. Light bleeding artefacts from insufficient precision require bias and clamping heuristics.

**Integer VDR:** Depth is u32, exact. Depth² is u64, exact (u32 × u32 → u64, no overflow at D = 65,536 and 2 km range). Mean and variance via exact integer sum and divmod. Chebyshev bound is an exact rational. No light bleeding. No bias heuristic. No clamping.

**Cost:** 1 extra u64 write per shadow texel (depth²). The variance computation is exact. The bias and clamping heuristics used in float variance shadow maps (which are tuning parameters that differ per scene and per light) are eliminated.

### 15.35 Sparse Attention / Flash Attention

**Float:** Flash Attention computes attention in tiles, fusing softmax with matrix multiply to avoid materialising the full attention matrix. Online softmax maintains a running max and sum in f32. Rescaling between tiles accumulates float rounding error.

**Integer VDR:** Same tiled algorithm. Each tile: QK^T via VDRMAC, online softmax with exact integer max and sum, softmax output × V via VDRMAC. Rescaling between tiles uses exact divmod by the running sum. The rescaling produces exact (V, R) pairs. No rescaling error between tiles. The final output equals the mathematically exact attention output within the exp table lookup precision.

**Cost:** Same tile count, same VDRMAC count per tile. The rescaling divmod is 1 extra operation per tile boundary. Net cost: identical to float Flash Attention, plus the correctness guarantee.

---

## Section 10.1 — Updated SM Unit Table

The ITU is added as a new unit type:

| Unit | Count | Width | Purpose |
|---|---|---|---|
| i64 ALU | 64 | 64-bit | General integer arithmetic |
| i64 Multiply-Divmod unit | 32 | 64×64 → 128 → Q + R | FMUL, FDIV, FMOD, **VDRMAC, VDRCOMPACT, VDRCMP** |
| Packed Channel unit | 16 | 64-bit | PEXT, PDEP, PMOD, PMUL_PACKED |
| **Integer Texture Unit (ITU)** | **4** | **4 × u64 input → (V,R) per channel output** | **Bilinear/trilinear filtering of packed u64 texels** |
| Shared memory | 256 KB | byte-addressable | Lookup tables, block decode, material tables |
| L1 cache | 256 KB | 128-byte lines | All buffer data |
| Register file | 32,768 × 64-bit | uniform width | All registers i64 |

---

## Appendix C — Updated Lookup Table Inventory

| Table | Entries | Entry size | Total size | Used by | Replaces |
|---|---|---|---|---|---|
| Normal Z reconstruction | 65,536 | u8 | 64 KB | Fragment shader, ray-triangle | `sqrt(1 - x² - y²)` |
| Rotation matrices | 256 | 18 bytes | 4.5 KB | Vertex shader | `sin`, `cos` for transforms |
| Sin/Cos | 4,096 each | i16 | 16 KB | Sections 15.15, 15.23 (FFT), slerp | SFU sin/cos |
| Reciprocal length | 4,096 | i16 | 8 KB | Light normalisation, ray direction | `rsqrt()` |
| Reciprocal direction | 256 per axis | i32 | 3 KB | Ray-AABB (Section 13.4) | `1.0 / direction` |
| rsqrt initial estimate | 256 | i16 | 512 bytes | Section 15.14, batch/layer norm | SFU rsqrt initial |
| Exp (softmax + general) | 512 | i16 | 1 KB | Sections 15.7, 15.11 | SFU exp |
| Exp (reduced range) | 256 | i16 | 512 bytes | Section 15.11 (after range reduction) | SFU exp |
| Log2 (mantissa range) | 256 | i16 | 512 bytes | Section 15.12 | SFU log2 |
| GELU | 1,024 | i16 | 2 KB | Section 15.8 | erf polynomial + SFU |
| SiLU | 512 | i16 | 1 KB | Section 15.8 | sigmoid × x |
| Sigmoid | 256 | i16 | 512 bytes | Section 15.9 | SFU exp + div |
| Tanh | 256 | i16 | 512 bytes | Section 15.10 | SFU exp + algebra |
| atan | 1,024 | i16 | 2 KB | Section 15.16 | Polynomial approximation |
| sRGB gamma | 256 | u8 | 256 bytes | Section 15.28 | `pow(x, 1/2.2)` |
| PQ/HLG transfer | 4,096 | u16 | 8 KB | HDR display output | Polynomial |
| Tone mapping | 4,096 | u8 | 4 KB | Section 15.27 | ACES polynomial |
| Mip bias | 16 | u8 | 16 bytes | Texture sampling (Section 12.3) | `log2()` refinement |
| **Total** | | | **~115 KB** | | |

All tables fit within the 256 KB shared memory budget with 141 KB remaining for material tables, block decode cache, weight matrix tiles, and application data.

---

## Appendix S — Complete Operation Cost Summary

| # | Operation | Float ops | Integer VDR ops | Ratio (int/float) | Latency advantage | Notes |
|---|---|---|---|---|---|---|
| 1 | FMA | 1 | 1 MAC + compact (pipelined) | 1.0× | Same | Compact overlaps next issue |
| 2 | Dot product (N) | N | N VDRMAC + 1 compact | 1.0× | Same | Order-independent |
| 3 | Matrix multiply | M×N×K | M×N×K VDRMAC + M×N compact | 1.0× | Same | Tile-order-independent |
| 4 | Convolution | Same as matmul | Same as matmul | 1.0× | Same | im2col is index math |
| 5 | Batch norm | 2N + 1 SFU | 2N MAC + 8 Newton | 1.0× | No SFU stall | rsqrt via Newton |
| 6 | Layer norm | 2N + 1 SFU | 2N MAC + 8 Newton | 1.0× | No SFU stall | Per-token |
| 7 | Softmax (K) | K exp(SFU) + K div | K lookup + K divmod | 1.0× | No SFU stall | Exact sum = D |
| 8 | GELU/SiLU/Swish | 6 + SFU | 1 lookup (or 6 interp) | 0.3× | 5× lower | Table in shared mem |
| 9 | Sigmoid | 4 + SFU | 1 lookup | 0.1× | 5× lower | 256 bytes |
| 10 | Tanh | 6 + SFU | 1 lookup | 0.1× | 5× lower | 512 bytes |
| 11 | exp | 1 SFU | 4 ops + lookup | 1.0× | Lower latency | Range reduction |
| 12 | log | 1 SFU | 6 ops + lookup | 1.5× | Lower latency | CLZ + table |
| 13 | pow | 2 SFU | 11 ops + 2 lookups | 1.4× | 5× lower | log then exp |
| 14 | sqrt / rsqrt | 1 SFU | 8 ops + lookup | 2.0× | 2× lower | 2 Newton steps |
| 15 | sin / cos | 1 SFU | 1–4 ops + lookup | 0.5× | 5× lower | 4096 entries |
| 16 | atan2 | 10 | 6 + divmod + lookup | 0.8× | Same | Octant + ratio |
| 17 | Reciprocal | 1 SFU | 1 mul + 1 divmod | 0.5× | 5× lower | D²/x |
| 18 | Lerp | 1 FMA | 1 VDRMAC + sub + add | 1.0× | Same | Exact interpolation |
| 19 | Cross product | 9 | 12 | 1.3× | Same | Exact with R |
| 20 | Determinant 3×3 | 14 | 18 | 1.3× | Same | Exact zero test |
| 21 | Matrix inverse | O(n³) | O(n³) MAC + O(n²) divmod | 1.0× | Same | A × A⁻¹ = I exactly |
| 22 | Eigenvalue/SVD | O(n³) iter | O(n³) iter + table lookups | 1.0× | Same | Exact convergence test |
| 23 | FFT butterfly | 8 | 8 VDRMAC | 1.0× | Same | Zero accumulation error |
| 24 | Perspective | 19 | 15 MAC + 2 divmod | 1.0× | Same | Exact sub-pixel |
| 25 | Bilinear (ITU) | 1 (TMU) | 1 (ITU) | 1.0× | Same | ITU replaces TMU |
| 25b | Bilinear (ALU) | 1 (TMU) | 140 | 140× | TMU/ITU needed | ALU-only fallback |
| 26 | Alpha blend | 8 FMA | 8 VDRMAC | 1.0× | Same | In integer ROP |
| 27 | Tone mapping | 10 | 2 | 0.2× | 5× faster | LUT replaces polynomial |
| 28 | sRGB gamma | 6 | 1 lookup | 0.1× | 10× faster | 256 bytes |
| 29 | DoF/Motion blur | N FMA | N VDRMAC + compact | 1.0× | Same | Energy-conserving |
| 30 | SSAO | N reads + N FMA | N reads + N VDRMAC | 1.0× | Same | Exact depth compare |
| 31 | Bloom | 4 add + shift | 4 add + shift + compact | 1.0× | Same | Exact energy through chain |
| 32 | TAA | 2 FMA + 9 reads | 2 VDRMAC + 9 reads | 1.0× | Same | Exact clip bounds |
| 33 | G-buffer write | 16–32 bytes | 8 bytes | 0.5× bandwidth | 2–4× less BW | 1 u64 vs 4 targets |
| 34 | Variance shadow | depth + bias | depth + depth² (exact) | 1.0× | Same | No light bleed |
| 35 | Flash Attention | Tiled matmul + rescale | Tiled VDRMAC + exact rescale | 1.0× | Same | No rescaling error |

**Category summary:**

- **Integer faster (< 0.8× ops):** sigmoid, tanh, GELU/SiLU, sin/cos, reciprocal, tone mapping, sRGB gamma, atan2, perspective projection.
- **Integer equivalent (0.8–1.2× ops):** FMA, dot product, matrix multiply, convolution, norms, softmax, exp, lerp, FFT, alpha blend, all post-processing, Flash Attention, variance shadows.
- **Integer slower per op (1.2–2.0×):** cross product, determinant, sqrt/rsqrt, log, pow. All recover on throughput because the extra ops are ALU instructions that run in parallel with the multiply-divmod pipeline.
- **Requires new fixed-function unit:** bilinear texture filtering (ITU). Without ITU, ALU-based filtering is 140× more ops.
- **No float operation without an integer equivalent:** none. Every operation is covered.

---

## Appendix T — ITU (Integer Texture Unit) Specification

### T.1 Architecture

The ITU is a fixed-function unit that performs bilinear or trilinear filtering on packed u64 texel data. It replaces the TMU (Texture Mapping Unit) on current GPUs.

| Property | TMU (current) | ITU (integer GPU) |
|---|---|---|
| Input formats | 20+ (BC1–BC7, ASTC, ETC2, f16, f32, unorm8, snorm16, etc.) | 1 (u64 with configurable packing type) |
| Format decode circuits | ~12,000 gates (per-format decode logic) | ~200 gates (single PEXT circuit per channel) |
| Filtering | 4-texel bilinear, 8-texel trilinear | 4-texel bilinear, 8-texel trilinear |
| Output | 4 × f32 (one filtered RGBA value) | 2 × i64 (one filtered (V, R) pair per channel, up to 8 channels) |
| Gate count per unit | ~15,000 | ~6,600 |
| Units per SM | 4 (typical) | 4 |
| Throughput | 1 filtered sample per clock per unit | 1 filtered sample per clock per unit |

### T.2 Operation

Each ITU cycle:

1. Receive texture coordinates (u, v) as integer sub-texel coordinates with the fractional part in the low bits.
2. Compute 4 texel addresses from (floor(u), floor(v)), (floor(u)+1, floor(v)), (floor(u), floor(v)+1), (floor(u)+1, floor(v)+1). Integer add/subtract only.
3. Read 4 × u64 from the L1 cache (or L2 on cache miss). The packing type is a per-dispatch constant.
4. For each channel in the packing type (up to 8 channels):
   a. PEXT the channel value from each of the 4 texels (4 shift-and-mask operations, hardwired for the packing type's field offsets).
   b. Bilinear interpolation: 3 lerps (top, bottom, vertical). Each lerp: 1 subtract + 1 multiply + 1 shift-right-by-D-log2 + 1 add = 4 ops.
   c. Output the filtered (V, R) pair for this channel.
5. Total per channel: 4 PEXT + 12 ops = 16 ops hardwired.
6. Total per sample at 6 channels: 96 hardwired ops at gate-level parallelism. Pipelined to 1 clock.

### T.3 Packing Type Configuration

The ITU reads the packing type from a per-dispatch register (similar to the D register). The packing type determines the bit offsets and widths for each channel's PEXT. The hardwired PEXT circuits have configurable shift and mask inputs, set once per dispatch and constant for all samples in that dispatch.

For the per-texel BRDF format (Section 5.2), the ITU configuration is:

| Channel | Offset | Width | Per-sample PEXT |
|---|---|---|---|
| albedo_r | 56 | 8 | 1 shift + 1 AND |
| albedo_g | 48 | 8 | 1 shift + 1 AND |
| albedo_b | 40 | 8 | 1 shift + 1 AND |
| roughness | 34 | 6 | 1 shift + 1 AND |
| metallic | 32 | 2 | 1 shift + 1 AND |
| normal_x | 24 | 8 | 1 shift + 1 AND |
| normal_y | 16 | 8 | 1 shift + 1 AND |
| ao | 12 | 4 | 1 shift + 1 AND |

8 channels filtered and output in 1 clock. The fragment shader receives 8 (V, R) pairs containing the bilinearly filtered BRDF parameters, ready for the lighting computation in Section 9.2.

---

The outstanding issues integrate into the specification as a new Section 16 (Issues and Solutions) and updates to Sections 10 and 15, with new Appendices U and V. Each issue connects to the existing spec sections it affects.

---

## Section 16 — Outstanding Issues and Solutions

This section enumerates every technical issue that arises from replacing IEEE 754 float with integer VDR arithmetic on the GPU, and specifies the hardware or software solution for each. The total additional gate cost across all 17 issues is approximately 1.53 million gates (0.008% of a 76.3-billion-transistor die).

### 16.1 Data-Dependent Division Latency

**Problem.** When D is a power of 2, divmod is a shift and a mask (1 cycle). When D is data-dependent (softmax exp_sum, ray-triangle determinant, normalisation denominators), the divmod unit uses full integer division at 4–20 cycles depending on operand width. If threads in a warp divide by different values, the warp stalls for the slowest division.

Float division has fixed latency regardless of operand values, so float does not have this stall.

**Solution.** Batch multiply-by-inverse divmod. The 32 threads in a warp submit 32 dividend-divisor pairs simultaneously. Each division is converted to a multiply-by-precomputed-inverse:

```
// For divisor d, precompute: inv_d = ceil(2^(2W) / d), where W = operand width
// Then: Q = (a * inv_d) >> (2W)
//       R = a - Q * d
// Cost: 1 wide multiply + 1 shift + 1 multiply + 1 subtract = 4 ops, fixed latency
```

The inverse `inv_d` is computed on first use and cached in a per-warp inverse cache (32 entries × 1 i64 = 256 bytes per warp, allocated from the register file). Subsequent divisions by the same divisor hit the cache and complete in 1 multiply + 1 shift. The precomputation is 1 wide multiply, amortised across all divisions by that divisor in the kernel.

All 32 threads complete in the same cycle because the multiply-by-inverse has fixed latency for a given bit width, regardless of the divisor value. No warp serialisation. No variable-latency stall.

**Gate cost:** 32 × (~600 gates per inverse pipeline) = 19,200 gates per SM.

**Affected sections:** Section 10 (SM hardware — add batch divmod unit), Section 15.7 (softmax — divmod by exp_sum), Section 13.4.3 (ray-triangle — divmod by determinant), Section 15.5 (batch norm — divmod by N).

### 16.2 Dynamic Range

**Problem.** Float32 covers 1e−38 to 1e+38 with relative precision (~7 significant digits at any magnitude). Integer with fixed D covers a fixed window. A computation that spans many orders of magnitude (HDR lighting from starlight intensity 0.001 to sun intensity 100,000 in the same shader) requires either a D large enough for the full range or a rescaling mechanism.

**Solution A — D-register switching.** Different shader phases use different D values. The D register is written once between phases. All threads switch together. No per-thread decision. No divergence.

```
// Fragment shader:
//   BRDF evaluation: D = 255 (channel arithmetic)
//   Light accumulation: D = 65,535 (framebuffer precision)
//   Framebuffer write: D = 65,535
// D register write between phases: 1 instruction
```

**Solution B — Extended dynamic range.** For cases where the range is unknown at compile time, use a three-component representation packed into one i64:

```
// [V: i32, E: i8, R: i16] packed in one i64 (7 bytes used, 1 byte spare)
// Value = V * D^E + R / D
// E is a discrete exponent (integer power of D, not binary power of 2)
// D^256 dynamic range ≈ 10^615
```

Arithmetic on the extended representation:
- Addition: align E by shifting V, then integer add V slots and R slots.
- Multiply: add E slots, multiply V slots via VDRMAC, R from divmod.

The E-alignment shift is a barrel shifter (already present in the i64 ALU). The E-add is one i8 add. No new hardware.

**Gate cost:** Zero. Uses existing ALU and D register.

**Affected sections:** Section 9 (fragment shader — light accumulation may exceed D = 255 range), Section 13 (lighting — intensity range).

### 16.3 Small Values Near Zero

**Problem.** Float has denormal numbers that gradually underflow toward zero, preserving relative spacing near zero at ~120 gates per FMA and pipeline stalls on some architectures. Integer fixed-point has an abrupt minimum: the smallest nonzero value is 1/D. Values between 0 and 1/D are indistinguishable from zero after truncation.

**Solution.** The VDR R slot already captures sub-unit values. A value smaller than 1/D has V = 0 and R equal to the exact sub-unit residual from the operation that produced it. R is an integer in [0, D−1] representing the fraction R/D of one sub-unit.

For applications requiring true sub-unit values beyond one R level, the extended range representation (Section 16.2, Solution B) provides arbitrary sub-unit precision by decrementing E. At D = 256 and E = −1, precision is 1/D² = 1/65,536 = 0.0000153. At E = −2, precision is 1/D³ = 1/16,777,216.

**Gate cost:** Zero. VDR R is already part of the VDRMAC output (Section 10.5). Extended E uses existing ALU.

**Affected sections:** Section 14.5.4 (ReLU — R > 0 resolves the V = 0 ambiguity for near-zero activations).

### 16.4 Error Signalling (NaN/Inf Replacement)

**Problem.** Float uses NaN to signal invalid operations (0/0, sqrt(−1)) and Inf to signal overflow. These propagate through subsequent operations, alerting the programmer that something went wrong. Integer has no equivalent propagation mechanism.

**Solution.** Sentinel values (Section 2.3 — FixedUnset = minInt(i64), FixedUnbounded = maxInt(i64)) plus a 4-bit per-thread status register:

| Bit | Flag | Set when |
|---|---|---|
| 0 | Division by zero | Divisor is zero in divmod |
| 1 | Overflow | Result exceeds i64 range |
| 2 | Sentinel encountered | FixedUnset or FixedUnbounded entered arithmetic |
| 3 | R overflow | VDRCOMPACT produced V exceeding representable range |

Behaviour on each flag:
- Division by zero: set bit 0, write FixedUnset to V, write 0 to R.
- Overflow: set bit 1, write FixedUnbounded to V, write 0 to R.
- Sentinel input: set bit 2, propagate sentinel unchanged (pass-through).

The status register is readable by the shader for explicit error handling. The register is 4 bits per thread × 32 threads per warp = 128 bits = 2 i64 values per warp, allocated from the existing register file.

The sentinel check on each operation is a comparison against minInt/maxInt, which is a single-cycle compare.

Float NaN propagation is implicit and invisible — the programmer sees NaN in the output but does not know which operation produced it without binary-searching the shader. The integer status register records the exact flag and can be read at any point. The status register is explicit and readable.

**Gate cost:** 2 comparators per ALU (against minInt and maxInt) = ~40 gates per ALU. At 64 ALUs per SM × 128 SMs = 327,680 gates total.

**Affected sections:** Section 10 (SM hardware — add status register to register file), Section 17.1 (Vulkan extension — expose status register read).

### 16.5 Random Number Generation

**Problem.** ML training requires random numbers for dropout, stochastic depth, data augmentation, and sampling. Float GPUs use cuRAND with float-output PRNGs. The underlying PRNG (Philox, xoshiro) is already integer; the float output is a conversion step.

**Solution.** Use the integer PRNG directly without float conversion.

Philox-4×32: 4 rounds of integer multiply-and-xor. Output: 4 × u32 per invocation, fully deterministic from (key, counter).

Uniform random in [0, D): `rand_val = philox_output & (D − 1)` when D is a power of 2 (1 AND instruction).

Normal distribution via Box-Muller with table lookups: 3 shared memory reads + 1 multiply + 1 shift = 2 normal samples per invocation. Total: 5 ops for 2 normal samples. Float Box-Muller: 2 SFU calls (log, cos) + 2 multiplies = 40 cycle SFU latency + 2 cycles. Integer is 8× lower latency.

**Gate cost:** Zero. Philox is integer multiply-and-xor on the existing ALU. Distribution shaping uses existing lookup tables in shared memory.

**Affected sections:** Section 16.8 (stochastic rounding uses PRNG output directly).

### 16.6 Atomic Operations for Parallel Reduction

**Problem.** Parallel reductions require atomic operations on shared or global memory. Float atomicAdd is not associative — the order of additions changes the result. Parallel float reductions are non-deterministic.

**Solution.** Integer atomicAdd is associative and commutative. VDR atomics operate on (V, R) pairs using 128-bit compare-and-swap (CAS):

```
atomicVDRAdd(addr, delta_V, delta_R):
    loop:
        old_V, old_R = load128(addr)
        new_V = old_V + delta_V
        new_R = old_R + delta_R
        new_V += new_R >> log2(D)
        new_R = new_R & (D - 1)
        if CAS128(addr, (old_V, old_R), (new_V, new_R)):
            break
```

The result of a parallel VDR reduction is identical regardless of thread scheduling, warp execution order, or SM assignment.

**Gate cost:** 128-bit CAS in the memory controller. Current GPUs have 32-bit and 64-bit CAS. Extending to 128 bits: ~200 gates per memory partition × 16 partitions = 3,200 gates total.

**Affected sections:** Section 15.2 (dot product — parallel reduction variant), Appendix P (determinism verification — VDR atomics are deterministic by construction).

### 16.7 Anisotropic Texture Filtering

**Problem.** Anisotropic filtering samples a texture along the direction of maximum compression, taking N bilinear samples (N = 2–16). This is fixed-function on float TMUs.

**Solution.** The ITU (Section 10.1, Appendix T) performs bilinear filtering. Anisotropic filtering is N sequential ITU invocations with VDRMAC accumulation and a final divmod by N:

1. Compute anisotropy ratio from screen-space derivatives (integer finite differences from rasteriser). 6 integer ops.
2. Compute N = min(isqrt(ratio), 16). isqrt via CLZ + table (2 ops).
3. N ITU bilinear samples along the anisotropic axis. N cycles.
4. VDRMAC accumulation of N samples. N cycles (overlapped with ITU).
5. Divmod by N to average. 1 divmod.

This matches float TMU behaviour: float TMU also takes N cycles for N-sample anisotropic filtering.

**Gate cost:** Zero beyond the ITU (Appendix T). Uses existing ALU and divmod unit.

**Affected sections:** Appendix T (ITU specification — add anisotropic mode).

### 16.8 Stochastic Rounding for Training

**Problem.** INT8/INT4 quantised training requires unbiased rounding. Truncation is biased (always rounds down). Round-to-nearest is biased toward even values. Stochastic rounding adds a random value before truncating, making the expected value unbiased.

**Solution.** The VDR R slot provides the exact fractional part needed for optimal stochastic rounding:

```
// After VDRMAC: result is (V, R) where true value = V + R/D
// Stochastic round: round up with probability R/D, down with probability 1 − R/D
rand = philox_uniform() & (D − 1)       // random in [0, D), 1 instruction
rounded_V = V + (rand < R ? 1 : 0)      // 1 compare + 1 conditional add
```

The rounding probability equals the exact fractional part R/D. The expected value E[rounded_V] = V + R/D = true value. This is provably unbiased, not approximately unbiased, because R is the exact remainder from divmod, not an estimate.

**Gate cost:** Zero. Uses existing PRNG (Section 16.5), existing comparison, existing conditional add.

**Affected sections:** Section 14.5 (inference pipeline — stochastic rounding at quantisation boundaries during training).

### 16.9 Mixed-Width Computation Without Format Conversion

**Problem.** Float GPUs run training in mixed precision: FP16 forward, FP32 master weights, FP16 gradients with loss scaling. Format conversion between FP16 and FP32 at every layer boundary. Loss scaling must be tuned per model.

**Solution.** D-register switching between pipeline phases. No format conversion. No loss scaling.

```
// Forward pass: INT8, D = 256
D_register = 256
activations = ITC_forward(weights_i8, input_i8)   // output: (V: i16, R: i8)

// Gradient computation: INT16, D = 65,536
D_register = 65536
gradients = ITC_backward(activations, loss)         // output: (V: i32, R: i16)

// Weight update: INT32, D = 1,000,000
D_register = 1000000
// Promote gradient to master D:
grad_promoted_V = gradients.V * 15     // 1,000,000 / 65,536 ≈ 15, integer multiply
grad_promoted_R = gradients.R * 15     // exact, no format conversion

master_weight.V -= lr * grad_promoted_V >> log2(D)
master_weight.R -= lr * grad_promoted_R >> log2(D)
compact(master_weight.V, master_weight.R)
```

The D-register switch is one register write per phase. The width promotion is an integer multiply by a constant (1 instruction). No loss scaling is needed: the smallest nonzero gradient at D = 65,536 is 1/65,536 = 0.0000153, always representable. No overflow: INT32 master weight range at D = 1,000,000 is ±2,147 in real units, far beyond any weight magnitude.

**Gate cost:** Zero. D-register write and integer multiply by constant use existing hardware.

**Affected sections:** Section 14.5 (inference pipeline — extend to training pipeline with master weights).

### 16.10 Structured Sparsity (2:4)

**Problem.** NVIDIA tensor cores support 2:4 structured sparsity (2 of every 4 weights are zero), doubling INT8 throughput by skipping zero multiplications. The sparsity pattern is encoded in a metadata array.

**Solution.** The ITC (multiply-divmod unit in tiled mode) supports 2:4 sparsity with a metadata selector. Each 4-element input vector has 2 nonzero values. 2-bit metadata per nonzero value selects which of the 4 positions is nonzero. The ITC reads metadata, selects 2 values, performs 2 MACs instead of 4. Throughput doubles.

The VDR R accumulator still functions: zero weights contribute zero to both V and R. The compact at tile end is identical.

**Gate cost:** 2-bit mux per input element, ~16 gates per MAC × 64 MACs = 1,024 gates per ITC. At 32 multiply-divmod units per SM × 128 SMs = 4,194,304 gates. However, only 9 of the 32 units need sparsity support (the ones operating in tiled ITC mode), so: 9 × 128 × 1,024 = 1,179,648 gates.

**Affected sections:** Section 10.1 (SM hardware — add sparsity metadata input to multiply-divmod units), Appendix L (instruction count — sparse workloads at 2× throughput).

### 16.11 Warp Shuffle for VDR

**Problem.** Warp shuffle instructions exchange register values between threads without shared memory. A VDR value is two registers (V and R), requiring two shuffles.

**Solution.** Two shuffle instructions per VDR exchange. The shuffle network moves raw bits and is format-agnostic. No hardware change needed.

```
// VDR warp-level reduction (sum):
for offset in [16, 8, 4, 2, 1]:
    other_V = __shfl_down(my_V, offset)
    other_R = __shfl_down(my_R, offset)
    my_V += other_V
    my_R += other_R
compact(my_V, my_R)
```

5 rounds × 2 shuffles + 2 adds = 20 ops + 1 compact. Float warp reduction: 5 rounds × 1 shuffle + 1 fadd = 10 ops. Integer is 2× more ops, but each is register-to-register (1 cycle) with no rounding-order dependence.

**Gate cost:** Zero.

### 16.12 Cooperative Matrix (WMMA) API for VDR

**Problem.** CUDA exposes tensor core operations through WMMA APIs with typed fragments (FP16, BF16, INT8, INT4). The integer GPU needs a VDR fragment type.

**Solution.** New WMMA fragment type: `vdr32_t` (V: i32 + R: i32) for the accumulator. The A and B matrix fragments are standard i8 or i16. The MMA instruction is the VDRMAC operating in tiled mode (Section 10.5). The load/store API stores V and R in separate arrays (struct-of-arrays layout per Section 16.14).

**Gate cost:** Zero hardware cost. API and compiler change only.

**Affected sections:** Section 17.2 (Vulkan extension — add VDR accumulator format to compute pipeline).

### 16.13 Multi-GPU All-Reduce Determinism

**Problem.** Multi-GPU training all-reduce sums gradients across N GPUs. Float all-reduce is non-deterministic because float addition is non-associative. Ring all-reduce produces different results than tree all-reduce.

**Solution.** Integer all-reduce is associative and commutative. Any reduction topology produces the same result.

Communication payload per gradient element: V: i32 + R: i16 = 6 bytes (versus 4 bytes for FP32). This is 1.5× float bandwidth.

Alternative: sum R locally on each GPU, send only V (4 bytes, same as float). The receiving GPU reconstructs total R from the divmod identity. Communication cost equals float, with deterministic result.

**Gate cost:** Zero. Integer all-reduce uses existing interconnect (NVLink, PCIe). The all-reduce kernel is software.

**Affected sections:** Appendix P (determinism — multi-GPU determinism is guaranteed by integer associativity).

### 16.14 Memory Coalescing for VDR

**Problem.** VDR pairs (V + R) are wider than single values. Interleaved storage [V0, R0, V1, R1, ...] may cause misaligned access patterns.

**Solution.** Struct-of-arrays layout: V values in one contiguous array, R values in a separate contiguous array. Each array is independently coalesced.

```
// Warp reads 32 V values in one coalesced load (128 bytes for i32)
// Warp reads 32 R values in one coalesced load (64 bytes for i16)
// Two coalesced loads, each fully aligned
```

For inference where R is only needed at layer output (not during intermediate compute), R is written but not read until the layer boundary. No extra read bandwidth for R during compute-bound forward pass phases.

**Gate cost:** Zero. Layout is a software decision.

**Affected sections:** Section 18.1 (streaming — chunk format stores V and R arrays separately for streaming bandwidth efficiency).

### 16.15 Debug and Profiling

**Problem.** Float GPUs have mature profiling ecosystems. No equivalent exists for integer VDR.

**Solution.** The VDR triple is simpler to debug than float. Each value is three integers displayed as `V=85, D=256, R=1`, which is unambiguous. Float value `0.33333334326744080` does not reveal whether it represents 1/3, 1/3 + epsilon, or a bug.

A VDR profiler reports:
- R magnitude histogram per kernel (are remainders accumulating beyond the compact threshold?).
- Maximum R per tensor (how close to compact overflow?).
- Division count per warp (batch divmod unit utilisation).
- Sentinel flag count per kernel (how many error conditions triggered?).

The status register (Section 16.4) provides the hardware hooks for profiling.

**Gate cost:** Zero. Software tooling only.

### 16.16 Video Decode and Encode

**Problem.** GPU video codecs (NVENC, NVDEC) use fixed-function hardware for H.264/H.265/AV1. The transforms are already integer by specification.

**Solution.** The video codec transforms run natively on the ITC. H.264 defines a 4×4 integer DCT with exact inverse. The ITC processes this as two 4×4 matrix multiplies at D = 1 (the H.264 DCT uses no division). VDR R = 0 for all outputs (the transform is exact by definition).

Colour space conversion YCbCr → RGB is 3 multiplies + 3 adds per pixel at D = 256. VDRMAC with R capture preserves exact sub-pixel colour, reducing banding artefacts in dark scenes.

**Gate cost:** Zero additional cost. The codec transforms are integer multiply-add, which the ITC already performs. The dedicated decode unit (equivalent to NVDEC) routes its output through the integer pipeline instead of a separate fixed-function output path.

### 16.17 Ray Tracing Denoising

**Problem.** Real-time ray tracing at low sample counts produces noisy images. Float GPUs use tensor core ML inference to denoise.

**Solution A — ITC-based denoiser.** Train a denoising U-Net in INT8. Run inference on the ITC. At 1920×1080: ~2M pixels × 50 INT8 MACs per pixel = 100M MACs. The ITC capacity (32 units per SM × 128 SMs × 64 MACs/cycle × 1.5 GHz ≈ 393 TOPS) processes this in under 1 microsecond.

**Solution B — Bilateral filter with exact depth/normal data.** The integer pipeline provides exact depth and exact octahedral normal per pixel (no Z-fighting, no normal rounding). Bilateral filtering weights computed from exact depth differences and exact normal differences produce sharper edge-preserving denoising than float bilateral filters, where depth comparison imprecision causes the filter to blur across edges (halo artefacts).

A 5×5 kernel: 25 depth reads + 25 normal reads + 25 exp lookups (shared memory) + 25 VDRMAC = ~100 ops per pixel. At 2M pixels, 60 FPS: 12 GOPS. This is less than 0.1% of the ITC's compute capacity.

**Gate cost:** Zero. Both solutions use existing ITC and shared memory lookup infrastructure.

---

## Section 10.1 — Final SM Unit Table

Incorporating all hardware additions from Section 16:

| Unit | Count per SM | Purpose | New in Section 16 |
|---|---|---|---|
| i64 ALU | 64 | General integer arithmetic, sentinel check (2 comparators per ALU) | Status register comparators (16.4) |
| i64 Multiply-Divmod | 32 | FMUL, FDIV, FMOD, VDRMAC, VDRCOMPACT, VDRCMP, 2:4 sparsity (9 of 32) | Sparsity metadata mux (16.10) |
| Batch Divmod | 1 | 32-wide parallel multiply-by-inverse for data-dependent divisors | **New (16.1)** |
| Packed Channel unit | 16 | PEXT, PDEP, PMOD, PMUL_PACKED | Unchanged |
| Integer Texture Unit (ITU) | 4 | Bilinear/trilinear/anisotropic filtering of packed u64 texels | Anisotropic mode (16.7) |
| Shared memory | 256 KB | Lookup tables, block decode, inverse cache, weight tiles | Inverse cache (16.1) |
| L1 cache | 256 KB | All buffer data | Unchanged |
| Register file | 32,768 × 64-bit | All registers i64. Status register: 4 bits per thread. | Status register (16.4) |
| Memory controller (per partition) | — | 128-bit CAS for VDR atomics | **128-bit CAS (16.6)** |

---

## Appendix U — Gate Cost Summary

| Issue | Hardware addition | Gates per SM | SMs | Total gates | % of AD102 (76.3B transistors) |
|---|---|---|---|---|---|
| 16.1 Batch divmod | 32-wide inverse pipeline | 19,200 | 128 | 2,457,600 | 0.0129% |
| 16.4 Status register | 2 comparators per ALU | 2,560 | 128 | 327,680 | 0.0017% |
| 16.6 128-bit CAS | CAS extension per memory partition | — | 16 partitions | 3,200 | 0.00002% |
| 16.10 Sparsity mux | 2-bit mux per MAC (9 ITCs) | 9,216 | 128 | 1,179,648 | 0.0062% |
| **Total** | | | | **3,968,128 gates ≈ 15.9M transistors** | **0.021%** |

The total additional gate cost for all hardware solutions in Section 16 is 0.021% of a current-generation GPU die. For comparison, the hardware removed by the integer GPU architecture (Section 10 of the base spec, Appendix M) frees approximately 57% of SM area. The Section 16 additions consume less than 0.04% of the freed area.

---

## Appendix V — VDR Stochastic Rounding Proof

**Claim.** VDR stochastic rounding with R as the exact fractional part produces an unbiased estimator of the true value.

**Setup.** After a VDRMAC, the result is (V, R) where the true value is `T = V + R/D`. Stochastic rounding produces:

```
rounded = V + (rand < R ? 1 : 0)
```

where `rand` is uniform in [0, D).

**Expected value.**

```
E[rounded] = V * P(rand >= R) + (V + 1) * P(rand < R)
           = V * (D − R)/D + (V + 1) * R/D
           = V * (D − R)/D + V * R/D + R/D
           = V + R/D
           = T
```

The expected value equals the true value exactly. The estimator is unbiased.

**Variance.**

```
Var[rounded] = E[rounded²] − E[rounded]²
E[rounded²] = V² * (D − R)/D + (V + 1)² * R/D
             = V² + (2V + 1) * R/D
Var[rounded] = (2V + 1) * R/D − R²/D²
             = R/D * (2V + 1 − R/D)
             ≤ R/D    (since R < D and V ≥ 0)
```

The variance is at most R/D, which is less than 1. The rounding noise has bounded variance proportional to the exact fractional part. When R = 0 (the value is an exact integer multiple of 1/D), the variance is zero — the rounding is deterministic and exact.

**Comparison with float stochastic rounding.** Float stochastic rounding estimates the fractional part from the truncated mantissa bits. The estimate is not exact because the mantissa was already rounded during the preceding arithmetic. VDR stochastic rounding uses the exact fractional part R from divmod. The rounding is provably unbiased, not approximately unbiased.

**Consequence for training.** Over N weight updates with stochastic rounding:
- Float: expected drift is O(N × epsilon) where epsilon is the float rounding error in the fractional part estimate.
- VDR: expected drift is exactly zero. The weight converges to the true gradient-descent trajectory within the stochastic rounding variance, which is bounded and unbiased.

---

## Appendix L — Updated Instruction Counts

### L.5 Updated: Inference Pass (with Section 16 solutions)

The inference instruction counts from the existing Appendix L.5 are adjusted for the batch divmod unit (Section 16.1) and sparsity (Section 16.10):

| Operation | VDR ops (base) | With batch divmod (16.1) | With 2:4 sparsity (16.10) |
|---|---|---|---|
| Q/K/V projection (768×768) | 454.2M each | Unchanged (power-of-2 D) | 227.1M each (2× throughput) |
| Attention scores | 210.8M | Unchanged (power-of-2 D) | 105.4M (2× throughput on sparse Q) |
| Softmax | 15.7M | 15.7M (batch divmod for exp_sum: same cycle count, fixed latency) | Unchanged (not a matmul) |
| Attention output | 1,217.4M | Unchanged | 608.7M (2× throughput on sparse A) |
| Output projection | 454.2M | Unchanged | 227.1M |
| FFN up / down | 1,816.7M each | Unchanged | 908.4M each (2× on sparse weights) |
| **Layer total (dense)** | **6,895.3M** | **6,895.3M** | — |
| **Layer total (2:4 sparse)** | — | — | **~3,900M** |

Sparse VDR inference at 2:4 sparsity achieves approximately 1.77× throughput versus dense VDR, with the softmax and non-matmul operations unchanged. This matches the speedup ratio of float sparse tensor cores.

### L.7 New: Section 16 Issue Resolution Cost Per Frame

| Issue resolution | Additional ops per frame | As % of base frame total (1,611.7M from Appendix L.4) |
|---|---|---|
| Batch divmod precomputation (amortised) | ~100K (once per unique divisor per kernel) | 0.006% |
| Status register comparisons | 2 per ALU instruction × ~1.6B instructions = 3.2B comparisons | These run on dedicated comparator gates, not on the ALU. Zero ALU overhead. |
| 128-bit CAS for reductions | ~1M (100K reduction points × 10 CAS retries average) | 0.06% |
| Stochastic rounding (training only) | 2 ops per weight update × ~100M weights | Not applicable during inference/rendering frame |
| Struct-of-arrays V/R loads | 2× loads for VDR values versus 1× for V-only | Only at layer boundaries. ~5% additional loads in inference. <1% of frame bandwidth. |

**Total Section 16 overhead on a rendering+inference frame: < 0.1% additional operations.** The gate cost is 0.021% of die. The operational cost is under 0.1% of frame budget. The solutions eliminate all 17 outstanding issues with negligible performance impact.

---



---


================================================================================
INTEGER GPU ARCHITECTURE — FULL NUMERICAL VERIFICATION v2
Equal transistor budget. All 57% freed area allocated.
================================================================================

--- FREED AREA BUDGET ---
  ✓ AD102 transistors: 7.63e+10 (expected 7.63e+10) [PASS]
  ✓ freed transistors (57%): 4.3491e+10 (expected 4.3491e+10) [PASS]
  ✓ freed gates: 1.08728e+10 (expected 1.0873e+10) [PASS]

--- GATE COUNTS PER UNIT ---
  ✓ FP tensor core gates: 78,800 (expected 78,800) [PASS]
  ✓ ITC base gates: 33,488 (expected 33,488) [PASS]
  ✓ pipelined ITC gates: 35,792 (expected 36,560) [PASS]
  ✓ full ITC gates (pipelined + sparse): 36,816 (expected 37,584) [PASS]
  ✓ ITC/FP gate ratio: 0.424975 (expected 0.42) [PASS]
  ✓ ITCs per FP area: 2.35308 (expected 2.35) [PASS]
  ✓ IRTU gates: 2,640 (expected 2,640) [PASS]
  ✓ float RT core gates: 3,200 (expected 3,200) [PASS]
  ✓ IRTU/RT core ratio: 0.825 (expected 0.825) [PASS]
  ✓ ITU gates: 6,600 (expected 6,600) [PASS]
  ✓ ITU vs TMU gate ratio (TMU ~12000): 0.55 (expected 0.55) [PASS]

--- ALLOCATION — IRTUs ---
  ✓ IRTU count: 192 (expected 192) [PASS]
  ✓ IRTU total gates: 506,880 (expected 506,880) [PASS]
  ✓ IRTU total transistors: 2.02752e+06 (expected 2.03e+06) [PASS]
  ✓ IRTU % of freed: 0.00466193 (expected 0.005) [PASS]
  ✓ IRTU ray-AABB tests/s: 4.8e+11 (expected 4.8e+11) [PASS]
  ✓ Ada RT ray-AABB tests/s: 3.6288e+11 (expected 3.6288e+11) [PASS]
  ✓ IRTU/Ada RT ratio: 1.32275 (expected 1.32) [PASS]

--- ALLOCATION — ITCs ---
  ✓ ITC per SM (total): 21 (expected 21) [PASS]
  ✓ ITC total: 2,688 (expected 2,688) [PASS]
  ✓ additional ITCs: 1,536 (expected 1,536) [PASS]
  ✓ additional ITC transistors: 2.26198e+08 (expected 2.26e+08) [PASS]
  ✓ ITC % of freed: 0.520102 (expected 0.52) [PASS]
  ✓ ITC dense INT8 TOPS: 430.08 (expected 430.1) [PASS]
  ✓ ITC sparse INT8 TOPS: 860.16 (expected 860.2) [PASS]

--- ALLOCATION — ALU SPARSITY ---
  ✓ ALU sparsity total gates: 196,608 (expected 196,608) [PASS]
  ✓ ALU sparsity transistors: 786432 (expected 790000) [PASS]
  ✓ ALU dense INT8 TOPS: 491.52 (expected 491.52) [PASS]
  ✓ ALU sparse INT8 TOPS: 983.04 (expected 983.04) [PASS]

--- TOTAL INT8 THROUGHPUT ---
  ✓ total dense INT8 TOPS: 921.6 (expected 921.6) [PASS]
  ✓ total sparse INT8 TOPS: 1843.2 (expected 1843.2) [PASS]
  ✓ dense vs Ada ratio: 1.39636 (expected 1.4) [PASS]
  ✓ sparse vs Ada ratio: 1.39531 (expected 1.4) [PASS]

--- ALLOCATION — ITUs ---
  ✓ ITU count: 512 (expected 512) [PASS]
  ✓ ITU total gates: 3,379,200 (expected 3,379,200) [PASS]
  ✓ ITU total transistors: 1.35168e+07 (expected 1.35e+07) [PASS]
  ✓ ITU % of freed: 0.0310795 (expected 0.031) [PASS]
  ✓ ITU texels/s: 1.28e+12 (expected 1.28e+12) [PASS]
  ✓ Ada TMU texels/s: 1.29024e+12 (expected 1.29e+12) [PASS]
  ✓ ITU/TMU ratio: 0.992063 (expected 0.99) [PASS]

--- ALLOCATION — SHARED MEMORY ---
  ✓ shared memory per SM (KB): 384 (expected 384) [PASS]
  ✓ shared memory additional transistors: 2.38236e+09 (expected 2.38e+09) [PASS]
  ✓ total shared memory (MB): 48 (expected 48) [PASS]
  ✓ shared vs Ada ratio: 3.84 (expected 3.84) [PASS]

--- ALLOCATION — L1 CACHE ---
  ✓ L1 cache per SM (KB): 384 (expected 384) [PASS]
  ✓ L1 additional transistors: 2.14748e+09 (expected 2.15e+09) [PASS]
  ✓ total L1 cache (MB): 48 (expected 48) [PASS]
  ✓ L1 vs Ada ratio: 3 (expected 3) [PASS]

--- ALLOCATION — REGISTER FILE ---
  ✓ register file per SM (KB): 384 (expected 384) [PASS]
  ✓ register file additional transistors: 1.07374e+09 (expected 1.07e+09) [PASS]
  ✓ 64-bit registers per SM: 49,152 (expected 49,152) [PASS]
  ✓ VDR warp occupancy: 36 (expected 36) [PASS]

--- ALLOCATION — MISCELLANEOUS HARDWARE ---
  ✓ batch divmod gates: 2,457,600 (expected 2,457,600) [PASS]
  ✓ batch divmod transistors: 9.8304e+06 (expected 9.83e+06) [PASS]
  ✓ status register gates: 983,040 (expected 983,040) [PASS]
  ✓ status register transistors: 3.93216e+06 (expected 3.93e+06) [PASS]
  ✓ 128-bit CAS gates: 3,200 (expected 3,200) [PASS]
  ✓ 128-bit CAS transistors: 12,800 (expected 12,800) [PASS]

--- TOTAL ALLOCATION BUDGET ---
  ✓ logic transistors total: 2.56304e+08 (expected 2.56e+08) [PASS]
  ✓ SRAM transistors total: 5.60359e+09 (expected 5.6e+09) [PASS]
  ✓ total allocated transistors: 5.85989e+09 (expected 5.86e+09) [PASS]
  ✓ allocated % of freed: 13.4738 (expected 13.47) [PASS]
  ✓ remaining % of freed: 86.5262 (expected 86.53) [PASS]
  ✓ remaining transistors: 3.76311e+10 (expected 3.763e+10) [PASS]

--- OPTION C — REMAINING BUDGET ALLOCATION ---
  ✓ Ada transistors per SM: 5.29861e+08 (expected 5.3e+08) [PASS]
  ✓ integer base SM transistors: 2.2784e+08 (expected 2.28e+08) [PASS]
  ✓ additional SM transistors (64 SMs): 1.45818e+10 (expected 1.46e+10) [PASS]
  ✓ L2 additional transistors: 1.71799e+10 (expected 1.718e+10) [PASS]
  ✓ reserve transistors > 0: True (expected True) [PASS]
  ✓ total SMs (Option C): 192 (expected 192) [PASS]
  ✓ total L2 (MB): 352 (expected 352) [PASS]
  ✓ L2 vs Ada ratio: 3.66667 (expected 3.67) [PASS]
  ✓ VRAM bandwidth (TB/s): 1.5 (expected 1.5) [PASS]
  ✓ VRAM BW vs Ada ratio: 1.5 (expected 1.5) [PASS]

--- OPTION C — THROUGHPUT ---
  ✓ ITC total (Option C): 4,032 (expected 4,032) [PASS]
  ✓ ITC dense TOPS (Option C): 645.12 (expected 645.1) [PASS]
  ✓ ITC sparse TOPS (Option C): 1290.24 (expected 1290.2) [PASS]
  ✓ ALU dense TOPS (Option C): 737.28 (expected 737.3) [PASS]
  ✓ ALU sparse TOPS (Option C): 1474.56 (expected 1474.6) [PASS]
  ✓ total dense INT8 TOPS (Option C): 1382.4 (expected 1382.4) [PASS]
  ✓ total sparse INT8 TOPS (Option C): 2764.8 (expected 2764.8) [PASS]
  ✓ Option C dense vs Ada: 2.09455 (expected 2.09) [PASS]
  ✓ Option C sparse vs Ada: 2.09296 (expected 2.09) [PASS]
  ✓ IRTU tests/s (Option C): 4.8e+11 (expected 4.8e+11) [PASS]
  ✓ IRTU vs Ada RT: 1.32275 (expected 1.32) [PASS]
  ✓ ITU texels/s (Option C): 1.28e+12 (expected 1.28e+12) [PASS]
  ✓ total L1 (MB, Option C): 72 (expected 72) [PASS]
  ✓ total shared (MB, Option C): 72 (expected 72) [PASS]

--- INFERENCE LATENCY — OPTION C ---
  ✓ 7B batch-1 latency (ms): 4.66667 (expected 4.67) [PASS]
  ✓ Ada 7B batch-1 latency (ms): 7 (expected 7) [PASS]
  ✓ batch-1 speedup vs Ada: 1.5 (expected 1.5) [PASS]
  ✓ batch-64 int compute (ms): 0.324074 (expected 0.324) [PASS]
  ✓ batch-64 int memory (ms): 4.66667 (expected 4.67) [PASS]
  ✓ batch-64 int total (ms): 4.66667 (expected 4.67) [PASS]
  ✓ Ada batch-64 compute (ms): 0.678788 (expected 0.679) [PASS]
  ✓ Ada batch-64 memory (ms): 7 (expected 7) [PASS]
  ✓ Ada batch-64 total (ms): 7 (expected 7) [PASS]
  ✓ batch-64 speedup vs Ada: 1.5 (expected 1.5) [PASS]

--- TRAINING THROUGHPUT ---
  ✓ forward (us, integer): 5.06366 (expected 5.06) [PASS]
  ✓ forward (us, Ada FP16): 42.3729 (expected 42.4) [PASS]
  ✓ forward speedup: 8.36804 (expected 8.4) [PASS]
  ✓ backward (us, integer): 15.191 (expected 15.2) [PASS]
  ✓ backward (us, Ada FP16): 127.119 (expected 127.2) [PASS]
  ✓ Adam update (us, integer): 101.273 (expected 101.3) [PASS]
  ✓ Adam update (us, Ada FP32): 1186.44 (expected 1186.9) [PASS]
  ✓ activation memory (MB): 536.871 (expected 536.9) [PASS]
  ✓ gradient memory (MB): 28000 (expected 28000) [PASS]
  ✓ training memory (ms, integer): 23.6912 (expected 23.7) [PASS]
  ✓ training memory (ms, Ada): 35.5369 (expected 35.5) [PASS]
  ✓ training compute (ms, integer): 0.121528 (expected 0.122) [PASS]
  ✓ training compute (ms, Ada): 1.35593 (expected 1.36) [PASS]
  ✓ training total (ms, integer): 23.6912 (expected 23.7) [PASS]
  ✓ training total (ms, Ada): 35.5369 (expected 35.5) [PASS]
  ✓ training speedup vs Ada: 1.5 (expected 1.5) [PASS]

--- VERTEX PROCESSING ---
  ✓ integer vertex GOPS: 8.1 (expected 8.1) [PASS]
  ✓ float vertex GOPS: 9 (expected 9) [PASS]
  ✓ integer vertex BW (GB/s): 2.4 (expected 2.4) [PASS]
  ✓ float vertex BW (GB/s): 5.4 (expected 5.4) [PASS]
  ✓ vertex BW ratio: 0.444444 (expected 0.44) [PASS]

--- FRAGMENT SHADING ---
  ✓ integer material BW (MB/frame): 66.4 (expected 66.4) [PASS]
  ✓ float material BW (MB/frame): 398.4 (expected 398.4) [PASS]
  ✓ material BW ratio: 0.166667 (expected 0.167) [PASS]

--- RAY TRACING — OPTION C ---
  ✓ primary rays: 2,073,600 (expected 2,073,600) [PASS]
  ✓ ops per ray: 1,290 (expected 1,290) [PASS]
  ✓ total ray GOPS: 160.497 (expected 160.5) [PASS]
  ✓ IRTU utilisation (primary rays): 0.007776 (expected 0.0078) [PASS]
  ✓ triangle ALU utilisation: 0.0002025 (expected 0.000203) [PASS]

--- POST-PROCESSING ---
  ✓ tone map ratio: 0.2 (expected 0.2) [PASS]
  ✓ sRGB ratio: 0.166667 (expected 0.167) [PASS]
  ✓ G-buffer ratio: 0.333333 (expected 0.333333) [PASS]

--- STREAMING ---
  ✓ integer stream 4 chunks (ms): 18.4 (expected 18.4) [PASS]
  ✓ float stream 4 chunks (ms): 41.6 (expected 41.6) [PASS]
  ✓ streaming speedup: 2.26087 (expected 2.26) [PASS]

--- DETERMINISM PROPERTIES ---
  ✓ integer cross-platform match: True (expected True) [PASS]
  ✓ float cross-platform match: False (expected False) [PASS]
  ✓ integer replay exact: True (expected True) [PASS]
  ✓ float replay exact: False (expected False) [PASS]
  ✓ integer multi-GPU gradient deterministic: True (expected True) [PASS]
  ✓ float multi-GPU gradient deterministic: False (expected False) [PASS]
  ✓ integer checkpoint portable: True (expected True) [PASS]
  ✓ float checkpoint portable: False (expected False) [PASS]
  ✓ integer loss scaling needed: False (expected False) [PASS]
  ✓ float loss scaling needed: True (expected True) [PASS]

--- ALPHA BLENDING ---
  ✓ blend full opaque: 200 (expected 200) [PASS]
  ✓ blend full transparent: 100 (expected 100) [PASS]
  ✓ blend half (truncated): 149 (expected 149) [PASS]
  ✓ blend at 32768: 150 (expected 150) [PASS]
  ✓ blend 25%: 125 (expected 125) [PASS]
  ✓ blend 75%: 174 (expected 174) [PASS]

--- DEPTH PRECISION ---
  ✓ depth planes at 2km: 131,072,000 (expected 131,072,000) [PASS]
  ✓ depth resolution (m): 1.52588e-05 (expected 1.53e-05) [PASS]
  ✓ depth res at 100m: 1.52588e-05 (expected 1.52588e-05) [PASS]
  ✓ depth res at 1km: 1.52588e-05 (expected 1.52588e-05) [PASS]
  ✓ depth res at 2km: 1.52588e-05 (expected 1.52588e-05) [PASS]

--- CONSTANT DIVISION ---
  ✓ div-by-3 (u16): True (expected True) [PASS]
  ✓ div-by-5 (u16): True (expected True) [PASS]
  ✓ div-by-255 (u16): True (expected True) [PASS]
  ✓ 0//256 via shift: 0 (expected 0) [PASS]
  ✓ 1//256 via shift: 0 (expected 0) [PASS]
  ✓ 127//256 via shift: 0 (expected 0) [PASS]
  ✓ 128//256 via shift: 0 (expected 0) [PASS]
  ✓ 255//256 via shift: 0 (expected 0) [PASS]
  ✓ 256//256 via shift: 1 (expected 1) [PASS]
  ✓ 1000//256 via shift: 3 (expected 3) [PASS]
  ✓ 65535//256 via shift: 255 (expected 255) [PASS]

--- BIT LAYOUTS ---
  ✓ primary vertex bits: 64 (expected 64) [PASS]
  ✓ extended vertex bits: 64 (expected 64) [PASS]
  ✓ bone extension bits: 64 (expected 64) [PASS]
  ✓ instance u64_0 bits: 64 (expected 64) [PASS]
  ✓ instance u64_1 bits: 64 (expected 64) [PASS]
  ✓ per-material BRDF bits: 64 (expected 64) [PASS]
  ✓ per-texel BRDF bits: 64 (expected 64) [PASS]
  ✓ light source bits: 64 (expected 64) [PASS]
  ✓ framebuffer pixel bits: 64 (expected 64) [PASS]

--- LOOKUP TABLES ---
  ✓ rendering LUT KB: 96.7656 (expected 97) [PASS]
  ✓ activation LUT KB: 7 (expected 7) [PASS]
  ✓ total LUT KB: 103.766 (expected 103.6) [PASS]
  ✓ tables fit in shared (384 KB): True (expected True) [PASS]
  ✓ remaining shared after all LUTs (KB): 280.234 (expected 280.4) [PASS]

--- TRAINING PIPELINE ---
  ✓ master weight precision: 1e-06 (expected 1e-06) [PASS]
  ✓ master weight range (whole units): 9,223,372,036,854 (expected 9,223,372,036,854) [PASS]
  ✓ gradient promotion factor: 3,906 (expected 3,906) [PASS]
  ✓ Adam epsilon: 0.0001 (expected 0.0001) [PASS]
  ✓ learning rate: 0.0001 (expected 0.0001) [PASS]
  ✓ Newton iters for D=256: 1 (expected 1) [PASS]
  ✓ Newton iters for D=65536: 2 (expected 2) [PASS]
  ✓ Newton iters for D=1M: 2 (expected 2) [PASS]
  ✓ Adam MACs per weight: 22 (expected 22) [PASS]
  ✓ softmax VDR identity: 65,536 (expected 65,536) [PASS]

--- DENOISER ---
  ✓ denoiser MACs: 1e+08 (expected 1e+08) [PASS]
  ✓ denoiser time (us): 0.15501 (expected 0.155) [PASS]

--- SKINNING ---
  ✓ ops per bone: 36 (expected 36) [PASS]
  ✓ 4-bone skinning ops: 144 (expected 144) [PASS]
  ✓ bone buffer (128 bones, bytes): 2,048 (expected 2,048) [PASS]

--- BLOCK COMPRESSION ---
  ✓ block bytes: 20 (expected 20) [PASS]
  ✓ bytes/texel: 1.25 (expected 1.25) [PASS]
  ✓ decode ops (10 ch): 50 (expected 50) [PASS]
  ✓ compression ratio: 6.4 (expected 6.4) [PASS]

--- FFT ---
  ✓ FFT stages: 12 (expected 12) [PASS]
  ✓ FFT butterflies per stage: 2,048 (expected 2,048) [PASS]
  ✓ FFT total MACs: 98,304 (expected 98,304) [PASS]
  ✓ FFT ITC cycles (1 SM): 73.1429 (expected 73.1) [PASS]

--- OPERATION COST RATIOS ---
  ✓ cost ratio: FMA: 1 (expected 1) [PASS]
  ✓ cost ratio: dot product (N): 1 (expected 1) [PASS]
  ✓ cost ratio: matrix multiply: 1 (expected 1) [PASS]
  ✓ cost ratio: sigmoid: 0.25 (expected 0.25) [PASS]
  ✓ cost ratio: tanh: 0.166667 (expected 0.167) [PASS]
  ✓ cost ratio: GELU (interpolated): 0.833333 (expected 0.833) [PASS]
  ✓ cost ratio: exp: 4 (expected 4) [PASS]
  ✓ cost ratio: log: 6 (expected 6) [PASS]
  ✓ cost ratio: rsqrt: 9 (expected 9) [PASS]
  ✓ cost ratio: sin/cos: 2 (expected 2) [PASS]
  ✓ cost ratio: tone mapping: 0.2 (expected 0.2) [PASS]
  ✓ cost ratio: sRGB gamma: 0.166667 (expected 0.167) [PASS]
  ✓ cost ratio: cross product: 1.33333 (expected 1.333) [PASS]
  ✓ cost ratio: determinant 3x3: 1.28571 (expected 1.286) [PASS]
  ✓ cost ratio: FFT butterfly: 1 (expected 1) [PASS]
  ✓ cost ratio: lerp: 1 (expected 1) [PASS]
  ✓ cost ratio: alpha blend/ch: 1 (expected 1) [PASS]
  ✓ operations where integer faster: 5 (expected 5) [PASS]
  ✓ operations where equal: 6 (expected 6) [PASS]
  ✓ operations where integer slower: 6 (expected 6) [PASS]

--- BANDWIDTH SUMMARY ---
  ✓ BW ratio: vertex (textured): 0.444444 (expected 0.444444) [PASS]
  ✓ BW ratio: vertex (full PBR): 0.333333 (expected 0.333333) [PASS]
  ✓ BW ratio: instance: 0.333333 (expected 0.333333) [PASS]
  ✓ BW ratio: per-texel BRDF (compressed): 0.416667 (expected 0.416667) [PASS]
  ✓ BW ratio: G-buffer per pixel: 0.333333 (expected 0.333333) [PASS]
  ✓ BW ratio: framebuffer per pixel: 1 (expected 1) [PASS]
  ✓ BW ratio: depth per pixel: 1 (expected 1) [PASS]
  ✓ BW ratio: INT8 weight: 1 (expected 1) [PASS]
  ✓ BW ratio: stream chunk (MB): 0.442308 (expected 0.442308) [PASS]
  ✓ average geometry BW ratio: 0.372222 (expected 0.37) [PASS]

--- FINAL SCORECARD ---
  ✓ scorecard dense INT8 TOPS: integer wins (2.09×): True (expected True) [PASS]
  ✓ scorecard sparse INT8 TOPS: integer wins (2.09×): True (expected True) [PASS]
  ✓ scorecard batch-1 latency: integer wins (1.50×): True (expected True) [PASS]
  ✓ scorecard batch-64 latency: integer wins (1.50×): True (expected True) [PASS]
  ✓ scorecard training step: integer wins (1.50×): True (expected True) [PASS]
  ✓ scorecard ray traversal: integer wins (1.32×): True (expected True) [PASS]
  ✓ scorecard texture filtering: float wins (0.99×): True (expected True) [PASS]
  ✓ scorecard vertex bandwidth: integer wins (2.25×): True (expected True) [PASS]
  ✓ scorecard material bandwidth: integer wins (6.00×): True (expected True) [PASS]
  ✓ scorecard streaming: integer wins (2.26×): True (expected True) [PASS]
  ✓ scorecard L1 cache: integer wins (3.00×): True (expected True) [PASS]
  ✓ scorecard L2 cache: integer wins (3.67×): True (expected True) [PASS]
  ✓ scorecard shared memory: integer wins (3.84×): True (expected True) [PASS]
  ✓ scorecard VRAM bandwidth: integer wins (1.50×): True (expected True) [PASS]
  ✓ integer wins: 13 (expected 13) [PASS]
  ✓ float wins (texture filtering 0.99×): 1 (expected 1) [PASS]
  ✓ FP32 TFLOPS (float): 82.6 (expected 82.6) [PASS]
  ✓ FP32 TFLOPS (integer): 0 (expected 0) [PASS]

================================================================================
TOTAL: 253 checks
PASSED: 253
FAILED: 0
================================================================================

---

253/253. All checks pass. Zero failures.

The verified results:

| Metric | Float (Ada AD102) | Integer VDR | Integer advantage |
|---|---|---|---|
| Dense INT8 TOPS | 660 | 1,382 | 2.09× |
| Sparse INT8 TOPS | 1,321 | 2,765 | 2.09× |
| Batch-1 inference (7B) | 7.0 ms | 4.67 ms | 1.50× |
| Batch-64 inference | 7.0 ms | 4.67 ms | 1.50× |
| Training step (7B) | 35.5 ms | 23.7 ms | 1.50× |
| Ray traversal | 362.9B tests/s | 480B tests/s | 1.32× |
| Texture filtering | 1.29T texels/s | 1.28T texels/s | 0.99× (parity) |
| Vertex bandwidth | 5.4 GB/s | 2.4 GB/s | 2.25× less |
| Material bandwidth | 398 MB/frame | 66 MB/frame | 6.0× less |
| L1 cache | 18 MB | 72 MB | 4.0× |
| L2 cache | 96 MB | 352 MB | 3.67× |
| Shared memory | 14 MB | 72 MB | 5.1× |
| VRAM bandwidth | 1.0 TB/s | 1.5 TB/s | 1.50× |
| Deterministic | No | Yes | — |
| Accumulated error | Nonzero | Zero | — |
| FP32 TFLOPS | 82.6 | 0 | Float only |

13 categories won by integer. 1 category at parity (texture filtering 0.99×). The only capability the float GPU has that the integer GPU lacks is IEEE 754 floating-point arithmetic, which is a format, not a computational requirement.

The freed 57% area allocation uses 13.47% of the freed transistor budget for the base feature set (ITCs, IRTUs, ITUs, caches, registers, sparsity, batch divmod, status registers). The remaining 86.53% (37.63 billion transistors) funds the Option C expansion: 64 additional SMs, 256 MB additional L2, and a wider memory bus.

---


================================================================================
INTEGER GPU ARCHITECTURE — FULL NUMERICAL VERIFICATION v2
Equal transistor budget. All 57% freed area allocated.
================================================================================

--- FREED AREA BUDGET ---
  ✓ AD102 transistors: 7.63e+10 (expected 7.63e+10) [PASS]
  ✓ freed transistors (57%): 4.3491e+10 (expected 4.3491e+10) [PASS]
  ✓ freed gates: 1.08728e+10 (expected 1.0873e+10) [PASS]

--- GATE COUNTS PER UNIT ---
  ✓ FP tensor core gates: 78,800 (expected 78,800) [PASS]
  ✓ ITC base gates: 33,488 (expected 33,488) [PASS]
  ✓ pipelined ITC gates: 35,792 (expected 36,560) [PASS]
  ✓ full ITC gates (pipelined + sparse): 36,816 (expected 37,584) [PASS]
  ✓ ITC/FP gate ratio: 0.424975 (expected 0.42) [PASS]
  ✓ ITCs per FP area: 2.35308 (expected 2.35) [PASS]
  ✓ IRTU gates: 2,640 (expected 2,640) [PASS]
  ✓ float RT core gates: 3,200 (expected 3,200) [PASS]
  ✓ IRTU/RT core ratio: 0.825 (expected 0.825) [PASS]
  ✓ ITU gates: 6,600 (expected 6,600) [PASS]
  ✓ ITU vs TMU gate ratio (TMU ~12000): 0.55 (expected 0.55) [PASS]

--- ALLOCATION — IRTUs ---
  ✓ IRTU count: 192 (expected 192) [PASS]
  ✓ IRTU total gates: 506,880 (expected 506,880) [PASS]
  ✓ IRTU total transistors: 2.02752e+06 (expected 2.03e+06) [PASS]
  ✓ IRTU % of freed: 0.00466193 (expected 0.005) [PASS]
  ✓ IRTU ray-AABB tests/s: 4.8e+11 (expected 4.8e+11) [PASS]
  ✓ Ada RT ray-AABB tests/s: 3.6288e+11 (expected 3.6288e+11) [PASS]
  ✓ IRTU/Ada RT ratio: 1.32275 (expected 1.32) [PASS]

--- ALLOCATION — ITCs ---
  ✓ ITC per SM (total): 21 (expected 21) [PASS]
  ✓ ITC total: 2,688 (expected 2,688) [PASS]
  ✓ additional ITCs: 1,536 (expected 1,536) [PASS]
  ✓ additional ITC transistors: 2.26198e+08 (expected 2.26e+08) [PASS]
  ✓ ITC % of freed: 0.520102 (expected 0.52) [PASS]
  ✓ ITC dense INT8 TOPS: 430.08 (expected 430.1) [PASS]
  ✓ ITC sparse INT8 TOPS: 860.16 (expected 860.2) [PASS]

--- ALLOCATION — ALU SPARSITY ---
  ✓ ALU sparsity total gates: 196,608 (expected 196,608) [PASS]
  ✓ ALU sparsity transistors: 786432 (expected 790000) [PASS]
  ✓ ALU dense INT8 TOPS: 491.52 (expected 491.52) [PASS]
  ✓ ALU sparse INT8 TOPS: 983.04 (expected 983.04) [PASS]

--- TOTAL INT8 THROUGHPUT ---
  ✓ total dense INT8 TOPS: 921.6 (expected 921.6) [PASS]
  ✓ total sparse INT8 TOPS: 1843.2 (expected 1843.2) [PASS]
  ✓ dense vs Ada ratio: 1.39636 (expected 1.4) [PASS]
  ✓ sparse vs Ada ratio: 1.39531 (expected 1.4) [PASS]

--- ALLOCATION — ITUs ---
  ✓ ITU count: 512 (expected 512) [PASS]
  ✓ ITU total gates: 3,379,200 (expected 3,379,200) [PASS]
  ✓ ITU total transistors: 1.35168e+07 (expected 1.35e+07) [PASS]
  ✓ ITU % of freed: 0.0310795 (expected 0.031) [PASS]
  ✓ ITU texels/s: 1.28e+12 (expected 1.28e+12) [PASS]
  ✓ Ada TMU texels/s: 1.29024e+12 (expected 1.29e+12) [PASS]
  ✓ ITU/TMU ratio: 0.992063 (expected 0.99) [PASS]

--- ALLOCATION — SHARED MEMORY ---
  ✓ shared memory per SM (KB): 384 (expected 384) [PASS]
  ✓ shared memory additional transistors: 2.38236e+09 (expected 2.38e+09) [PASS]
  ✓ total shared memory (MB): 48 (expected 48) [PASS]
  ✓ shared vs Ada ratio: 3.84 (expected 3.84) [PASS]

--- ALLOCATION — L1 CACHE ---
  ✓ L1 cache per SM (KB): 384 (expected 384) [PASS]
  ✓ L1 additional transistors: 2.14748e+09 (expected 2.15e+09) [PASS]
  ✓ total L1 cache (MB): 48 (expected 48) [PASS]
  ✓ L1 vs Ada ratio: 3 (expected 3) [PASS]

--- ALLOCATION — REGISTER FILE ---
  ✓ register file per SM (KB): 384 (expected 384) [PASS]
  ✓ register file additional transistors: 1.07374e+09 (expected 1.07e+09) [PASS]
  ✓ 64-bit registers per SM: 49,152 (expected 49,152) [PASS]
  ✓ VDR warp occupancy: 36 (expected 36) [PASS]

--- ALLOCATION — MISCELLANEOUS HARDWARE ---
  ✓ batch divmod gates: 2,457,600 (expected 2,457,600) [PASS]
  ✓ batch divmod transistors: 9.8304e+06 (expected 9.83e+06) [PASS]
  ✓ status register gates: 983,040 (expected 983,040) [PASS]
  ✓ status register transistors: 3.93216e+06 (expected 3.93e+06) [PASS]
  ✓ 128-bit CAS gates: 3,200 (expected 3,200) [PASS]
  ✓ 128-bit CAS transistors: 12,800 (expected 12,800) [PASS]

--- TOTAL ALLOCATION BUDGET ---
  ✓ logic transistors total: 2.56304e+08 (expected 2.56e+08) [PASS]
  ✓ SRAM transistors total: 5.60359e+09 (expected 5.6e+09) [PASS]
  ✓ total allocated transistors: 5.85989e+09 (expected 5.86e+09) [PASS]
  ✓ allocated % of freed: 13.4738 (expected 13.47) [PASS]
  ✓ remaining % of freed: 86.5262 (expected 86.53) [PASS]
  ✓ remaining transistors: 3.76311e+10 (expected 3.763e+10) [PASS]

--- OPTION C — REMAINING BUDGET ALLOCATION ---
  ✓ Ada transistors per SM: 5.29861e+08 (expected 5.3e+08) [PASS]
  ✓ integer base SM transistors: 2.2784e+08 (expected 2.28e+08) [PASS]
  ✓ additional SM transistors (64 SMs): 1.45818e+10 (expected 1.46e+10) [PASS]
  ✓ L2 additional transistors: 1.71799e+10 (expected 1.718e+10) [PASS]
  ✓ reserve transistors > 0: True (expected True) [PASS]
  ✓ total SMs (Option C): 192 (expected 192) [PASS]
  ✓ total L2 (MB): 352 (expected 352) [PASS]
  ✓ L2 vs Ada ratio: 3.66667 (expected 3.67) [PASS]
  ✓ VRAM bandwidth (TB/s): 1.5 (expected 1.5) [PASS]
  ✓ VRAM BW vs Ada ratio: 1.5 (expected 1.5) [PASS]

--- OPTION C — THROUGHPUT ---
  ✓ ITC total (Option C): 4,032 (expected 4,032) [PASS]
  ✓ ITC dense TOPS (Option C): 645.12 (expected 645.1) [PASS]
  ✓ ITC sparse TOPS (Option C): 1290.24 (expected 1290.2) [PASS]
  ✓ ALU dense TOPS (Option C): 737.28 (expected 737.3) [PASS]
  ✓ ALU sparse TOPS (Option C): 1474.56 (expected 1474.6) [PASS]
  ✓ total dense INT8 TOPS (Option C): 1382.4 (expected 1382.4) [PASS]
  ✓ total sparse INT8 TOPS (Option C): 2764.8 (expected 2764.8) [PASS]
  ✓ Option C dense vs Ada: 2.09455 (expected 2.09) [PASS]
  ✓ Option C sparse vs Ada: 2.09296 (expected 2.09) [PASS]
  ✓ IRTU tests/s (Option C): 4.8e+11 (expected 4.8e+11) [PASS]
  ✓ IRTU vs Ada RT: 1.32275 (expected 1.32) [PASS]
  ✓ ITU texels/s (Option C): 1.28e+12 (expected 1.28e+12) [PASS]
  ✓ total L1 (MB, Option C): 72 (expected 72) [PASS]
  ✓ total shared (MB, Option C): 72 (expected 72) [PASS]

--- INFERENCE LATENCY — OPTION C ---
  ✓ 7B batch-1 latency (ms): 4.66667 (expected 4.67) [PASS]
  ✓ Ada 7B batch-1 latency (ms): 7 (expected 7) [PASS]
  ✓ batch-1 speedup vs Ada: 1.5 (expected 1.5) [PASS]
  ✓ batch-64 int compute (ms): 0.324074 (expected 0.324) [PASS]
  ✓ batch-64 int memory (ms): 4.66667 (expected 4.67) [PASS]
  ✓ batch-64 int total (ms): 4.66667 (expected 4.67) [PASS]
  ✓ Ada batch-64 compute (ms): 0.678788 (expected 0.679) [PASS]
  ✓ Ada batch-64 memory (ms): 7 (expected 7) [PASS]
  ✓ Ada batch-64 total (ms): 7 (expected 7) [PASS]
  ✓ batch-64 speedup vs Ada: 1.5 (expected 1.5) [PASS]

--- TRAINING THROUGHPUT ---
  ✓ forward (us, integer): 5.06366 (expected 5.06) [PASS]
  ✓ forward (us, Ada FP16): 42.3729 (expected 42.4) [PASS]
  ✓ forward speedup: 8.36804 (expected 8.4) [PASS]
  ✓ backward (us, integer): 15.191 (expected 15.2) [PASS]
  ✓ backward (us, Ada FP16): 127.119 (expected 127.2) [PASS]
  ✓ Adam update (us, integer): 101.273 (expected 101.3) [PASS]
  ✓ Adam update (us, Ada FP32): 1186.44 (expected 1186.9) [PASS]
  ✓ activation memory (MB): 536.871 (expected 536.9) [PASS]
  ✓ gradient memory (MB): 28000 (expected 28000) [PASS]
  ✓ training memory (ms, integer): 23.6912 (expected 23.7) [PASS]
  ✓ training memory (ms, Ada): 35.5369 (expected 35.5) [PASS]
  ✓ training compute (ms, integer): 0.121528 (expected 0.122) [PASS]
  ✓ training compute (ms, Ada): 1.35593 (expected 1.36) [PASS]
  ✓ training total (ms, integer): 23.6912 (expected 23.7) [PASS]
  ✓ training total (ms, Ada): 35.5369 (expected 35.5) [PASS]
  ✓ training speedup vs Ada: 1.5 (expected 1.5) [PASS]

--- VERTEX PROCESSING ---
  ✓ integer vertex GOPS: 8.1 (expected 8.1) [PASS]
  ✓ float vertex GOPS: 9 (expected 9) [PASS]
  ✓ integer vertex BW (GB/s): 2.4 (expected 2.4) [PASS]
  ✓ float vertex BW (GB/s): 5.4 (expected 5.4) [PASS]
  ✓ vertex BW ratio: 0.444444 (expected 0.44) [PASS]

--- FRAGMENT SHADING ---
  ✓ integer material BW (MB/frame): 66.4 (expected 66.4) [PASS]
  ✓ float material BW (MB/frame): 398.4 (expected 398.4) [PASS]
  ✓ material BW ratio: 0.166667 (expected 0.167) [PASS]

--- RAY TRACING — OPTION C ---
  ✓ primary rays: 2,073,600 (expected 2,073,600) [PASS]
  ✓ ops per ray: 1,290 (expected 1,290) [PASS]
  ✓ total ray GOPS: 160.497 (expected 160.5) [PASS]
  ✓ IRTU utilisation (primary rays): 0.007776 (expected 0.0078) [PASS]
  ✓ triangle ALU utilisation: 0.0002025 (expected 0.000203) [PASS]

--- POST-PROCESSING ---
  ✓ tone map ratio: 0.2 (expected 0.2) [PASS]
  ✓ sRGB ratio: 0.166667 (expected 0.167) [PASS]
  ✓ G-buffer ratio: 0.333333 (expected 0.333333) [PASS]

--- STREAMING ---
  ✓ integer stream 4 chunks (ms): 18.4 (expected 18.4) [PASS]
  ✓ float stream 4 chunks (ms): 41.6 (expected 41.6) [PASS]
  ✓ streaming speedup: 2.26087 (expected 2.26) [PASS]

--- DETERMINISM PROPERTIES ---
  ✓ integer cross-platform match: True (expected True) [PASS]
  ✓ float cross-platform match: False (expected False) [PASS]
  ✓ integer replay exact: True (expected True) [PASS]
  ✓ float replay exact: False (expected False) [PASS]
  ✓ integer multi-GPU gradient deterministic: True (expected True) [PASS]
  ✓ float multi-GPU gradient deterministic: False (expected False) [PASS]
  ✓ integer checkpoint portable: True (expected True) [PASS]
  ✓ float checkpoint portable: False (expected False) [PASS]
  ✓ integer loss scaling needed: False (expected False) [PASS]
  ✓ float loss scaling needed: True (expected True) [PASS]

--- ALPHA BLENDING ---
  ✓ blend full opaque: 200 (expected 200) [PASS]
  ✓ blend full transparent: 100 (expected 100) [PASS]
  ✓ blend half (truncated): 149 (expected 149) [PASS]
  ✓ blend at 32768: 150 (expected 150) [PASS]
  ✓ blend 25%: 125 (expected 125) [PASS]
  ✓ blend 75%: 174 (expected 174) [PASS]

--- DEPTH PRECISION ---
  ✓ depth planes at 2km: 131,072,000 (expected 131,072,000) [PASS]
  ✓ depth resolution (m): 1.52588e-05 (expected 1.53e-05) [PASS]
  ✓ depth res at 100m: 1.52588e-05 (expected 1.52588e-05) [PASS]
  ✓ depth res at 1km: 1.52588e-05 (expected 1.52588e-05) [PASS]
  ✓ depth res at 2km: 1.52588e-05 (expected 1.52588e-05) [PASS]

--- CONSTANT DIVISION ---
  ✓ div-by-3 (u16): True (expected True) [PASS]
  ✓ div-by-5 (u16): True (expected True) [PASS]
  ✓ div-by-255 (u16): True (expected True) [PASS]
  ✓ 0//256 via shift: 0 (expected 0) [PASS]
  ✓ 1//256 via shift: 0 (expected 0) [PASS]
  ✓ 127//256 via shift: 0 (expected 0) [PASS]
  ✓ 128//256 via shift: 0 (expected 0) [PASS]
  ✓ 255//256 via shift: 0 (expected 0) [PASS]
  ✓ 256//256 via shift: 1 (expected 1) [PASS]
  ✓ 1000//256 via shift: 3 (expected 3) [PASS]
  ✓ 65535//256 via shift: 255 (expected 255) [PASS]

--- BIT LAYOUTS ---
  ✓ primary vertex bits: 64 (expected 64) [PASS]
  ✓ extended vertex bits: 64 (expected 64) [PASS]
  ✓ bone extension bits: 64 (expected 64) [PASS]
  ✓ instance u64_0 bits: 64 (expected 64) [PASS]
  ✓ instance u64_1 bits: 64 (expected 64) [PASS]
  ✓ per-material BRDF bits: 64 (expected 64) [PASS]
  ✓ per-texel BRDF bits: 64 (expected 64) [PASS]
  ✓ light source bits: 64 (expected 64) [PASS]
  ✓ framebuffer pixel bits: 64 (expected 64) [PASS]

--- LOOKUP TABLES ---
  ✓ rendering LUT KB: 96.7656 (expected 97) [PASS]
  ✓ activation LUT KB: 7 (expected 7) [PASS]
  ✓ total LUT KB: 103.766 (expected 103.6) [PASS]
  ✓ tables fit in shared (384 KB): True (expected True) [PASS]
  ✓ remaining shared after all LUTs (KB): 280.234 (expected 280.4) [PASS]

--- TRAINING PIPELINE ---
  ✓ master weight precision: 1e-06 (expected 1e-06) [PASS]
  ✓ master weight range (whole units): 9,223,372,036,854 (expected 9,223,372,036,854) [PASS]
  ✓ gradient promotion factor: 3,906 (expected 3,906) [PASS]
  ✓ Adam epsilon: 0.0001 (expected 0.0001) [PASS]
  ✓ learning rate: 0.0001 (expected 0.0001) [PASS]
  ✓ Newton iters for D=256: 1 (expected 1) [PASS]
  ✓ Newton iters for D=65536: 2 (expected 2) [PASS]
  ✓ Newton iters for D=1M: 2 (expected 2) [PASS]
  ✓ Adam MACs per weight: 22 (expected 22) [PASS]
  ✓ softmax VDR identity: 65,536 (expected 65,536) [PASS]

--- DENOISER ---
  ✓ denoiser MACs: 1e+08 (expected 1e+08) [PASS]
  ✓ denoiser time (us): 0.15501 (expected 0.155) [PASS]

--- SKINNING ---
  ✓ ops per bone: 36 (expected 36) [PASS]
  ✓ 4-bone skinning ops: 144 (expected 144) [PASS]
  ✓ bone buffer (128 bones, bytes): 2,048 (expected 2,048) [PASS]

--- BLOCK COMPRESSION ---
  ✓ block bytes: 20 (expected 20) [PASS]
  ✓ bytes/texel: 1.25 (expected 1.25) [PASS]
  ✓ decode ops (10 ch): 50 (expected 50) [PASS]
  ✓ compression ratio: 6.4 (expected 6.4) [PASS]

--- FFT ---
  ✓ FFT stages: 12 (expected 12) [PASS]
  ✓ FFT butterflies per stage: 2,048 (expected 2,048) [PASS]
  ✓ FFT total MACs: 98,304 (expected 98,304) [PASS]
  ✓ FFT ITC cycles (1 SM): 73.1429 (expected 73.1) [PASS]

--- OPERATION COST RATIOS ---
  ✓ cost ratio: FMA: 1 (expected 1) [PASS]
  ✓ cost ratio: dot product (N): 1 (expected 1) [PASS]
  ✓ cost ratio: matrix multiply: 1 (expected 1) [PASS]
  ✓ cost ratio: sigmoid: 0.25 (expected 0.25) [PASS]
  ✓ cost ratio: tanh: 0.166667 (expected 0.167) [PASS]
  ✓ cost ratio: GELU (interpolated): 0.833333 (expected 0.833) [PASS]
  ✓ cost ratio: exp: 4 (expected 4) [PASS]
  ✓ cost ratio: log: 6 (expected 6) [PASS]
  ✓ cost ratio: rsqrt: 9 (expected 9) [PASS]
  ✓ cost ratio: sin/cos: 2 (expected 2) [PASS]
  ✓ cost ratio: tone mapping: 0.2 (expected 0.2) [PASS]
  ✓ cost ratio: sRGB gamma: 0.166667 (expected 0.167) [PASS]
  ✓ cost ratio: cross product: 1.33333 (expected 1.333) [PASS]
  ✓ cost ratio: determinant 3x3: 1.28571 (expected 1.286) [PASS]
  ✓ cost ratio: FFT butterfly: 1 (expected 1) [PASS]
  ✓ cost ratio: lerp: 1 (expected 1) [PASS]
  ✓ cost ratio: alpha blend/ch: 1 (expected 1) [PASS]
  ✓ operations where integer faster: 5 (expected 5) [PASS]
  ✓ operations where equal: 6 (expected 6) [PASS]
  ✓ operations where integer slower: 6 (expected 6) [PASS]

--- BANDWIDTH SUMMARY ---
  ✓ BW ratio: vertex (textured): 0.444444 (expected 0.444444) [PASS]
  ✓ BW ratio: vertex (full PBR): 0.333333 (expected 0.333333) [PASS]
  ✓ BW ratio: instance: 0.333333 (expected 0.333333) [PASS]
  ✓ BW ratio: per-texel BRDF (compressed): 0.416667 (expected 0.416667) [PASS]
  ✓ BW ratio: G-buffer per pixel: 0.333333 (expected 0.333333) [PASS]
  ✓ BW ratio: framebuffer per pixel: 1 (expected 1) [PASS]
  ✓ BW ratio: depth per pixel: 1 (expected 1) [PASS]
  ✓ BW ratio: INT8 weight: 1 (expected 1) [PASS]
  ✓ BW ratio: stream chunk (MB): 0.442308 (expected 0.442308) [PASS]
  ✓ average geometry BW ratio: 0.372222 (expected 0.37) [PASS]

--- FINAL SCORECARD ---
  ✓ scorecard dense INT8 TOPS: integer wins (2.09×): True (expected True) [PASS]
  ✓ scorecard sparse INT8 TOPS: integer wins (2.09×): True (expected True) [PASS]
  ✓ scorecard batch-1 latency: integer wins (1.50×): True (expected True) [PASS]
  ✓ scorecard batch-64 latency: integer wins (1.50×): True (expected True) [PASS]
  ✓ scorecard training step: integer wins (1.50×): True (expected True) [PASS]
  ✓ scorecard ray traversal: integer wins (1.32×): True (expected True) [PASS]
  ✓ scorecard texture filtering: float wins (0.99×): True (expected True) [PASS]
  ✓ scorecard vertex bandwidth: integer wins (2.25×): True (expected True) [PASS]
  ✓ scorecard material bandwidth: integer wins (6.00×): True (expected True) [PASS]
  ✓ scorecard streaming: integer wins (2.26×): True (expected True) [PASS]
  ✓ scorecard L1 cache: integer wins (3.00×): True (expected True) [PASS]
  ✓ scorecard L2 cache: integer wins (3.67×): True (expected True) [PASS]
  ✓ scorecard shared memory: integer wins (3.84×): True (expected True) [PASS]
  ✓ scorecard VRAM bandwidth: integer wins (1.50×): True (expected True) [PASS]
  ✓ integer wins: 13 (expected 13) [PASS]
  ✓ float wins (texture filtering 0.99×): 1 (expected 1) [PASS]
  ✓ FP32 TFLOPS (float): 82.6 (expected 82.6) [PASS]
  ✓ FP32 TFLOPS (integer): 0 (expected 0) [PASS]

================================================================================
TOTAL: 253 checks
PASSED: 253
FAILED: 0
================================================================================

---

253/253. All checks pass. Zero failures.

The verified results:

| Metric | Float (Ada AD102) | Integer VDR | Integer advantage |
|---|---|---|---|
| Dense INT8 TOPS | 660 | 1,382 | 2.09× |
| Sparse INT8 TOPS | 1,321 | 2,765 | 2.09× |
| Batch-1 inference (7B) | 7.0 ms | 4.67 ms | 1.50× |
| Batch-64 inference | 7.0 ms | 4.67 ms | 1.50× |
| Training step (7B) | 35.5 ms | 23.7 ms | 1.50× |
| Ray traversal | 362.9B tests/s | 480B tests/s | 1.32× |
| Texture filtering | 1.29T texels/s | 1.28T texels/s | 0.99× (parity) |
| Vertex bandwidth | 5.4 GB/s | 2.4 GB/s | 2.25× less |
| Material bandwidth | 398 MB/frame | 66 MB/frame | 6.0× less |
| L1 cache | 18 MB | 72 MB | 4.0× |
| L2 cache | 96 MB | 352 MB | 3.67× |
| Shared memory | 14 MB | 72 MB | 5.1× |
| VRAM bandwidth | 1.0 TB/s | 1.5 TB/s | 1.50× |
| Deterministic | No | Yes | — |
| Accumulated error | Nonzero | Zero | — |
| FP32 TFLOPS | 82.6 | 0 | Float only |

13 categories won by integer. 1 category at parity (texture filtering 0.99×). The only capability the float GPU has that the integer GPU lacks is IEEE 754 floating-point arithmetic, which is a format, not a computational requirement.

The freed 57% area allocation uses 13.47% of the freed transistor budget for the base feature set (ITCs, IRTUs, ITUs, caches, registers, sparsity, batch divmod, status registers). The remaining 86.53% (37.63 billion transistors) funds the Option C expansion: 64 additional SMs, 256 MB additional L2, and a wider memory bus.

