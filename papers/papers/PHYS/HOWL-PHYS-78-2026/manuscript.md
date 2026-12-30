# Lensing Predictions from the PCTRM Quiver Hierarchy
## The Double Reparenting Test Suite

**Registry:** HOWL-PHYS-78-2026

**Series Path:** [@HOWL-MATH-1-2026] → [@HOWL-MATH-11-2026] → [@HOWL-PHYS-63-2026] → [@HOWL-PHYS-66-2026] → [@HOWL-PHYS-67-2026] → [@HOWL-PHYS-71-2026] → [@HOWL-PHYS-72-2026] → [@HOWL-PHYS-73-2026] → [@HOWL-PHYS-74-2026] → [@HOWL-PHYS-75-2026] → [@HOWL-PHYS-76-2026] → [@HOWL-PHYS-77-2026] → [@HOWL-PHYS-78-2026]

**Date:** December, 2026

**DOI:** 10.5281/zenodo.25781373

**Domain:** Substrate Physics / Gravitational Lensing / Quiver Hierarchy Observables

**AI Usage Disclosure:** Only top metadata, figure captions, references, and copyright sections edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

**Abstract**

The Planck Cell-Tick Remainder Model (PCTRM) describes gravitational lensing as a photon changing parents twice — entering a massive soliton's quiver, traversing it, and exiting back into the ambient quiver. This double reparenting mechanism produces the same deflection angles as General Relativity but makes six additional predictions that GR does not. In GR, a photon traversing a static gravitational lens experiences zero net frequency change: the gravitational blueshift on entry cancels the redshift on exit. In PCTRM, the photon pays an existence cost during transit — a structural budget reduction of 1/(C+1)² = 1/49 of its interaction budget — that does not cancel. This paper enumerates six testable predictions, specifies the instruments and lens systems required to test them, and identifies the observational signatures that would distinguish a PCTRM result from a standard GR result. No new data is presented. The purpose is to define the test programme so that future observations can be designed to capture the relevant signals.

---

**I. Background**

PCTRM derives the inverse fine-structure constant as 1/α = 3/sin⁴(π/8) × 48/49 = 137.028, within 0.006% of the CODATA value 137.036 [@HOWL-PHYS-74-2026]. The correction factor 48/49 = 1 − 1/(C+1)² is the existence cost — the fraction of a soliton's remainder budget committed to the bilateral maintenance transaction with its parent's quiver before any gauge interaction occurs [@HOWL-PHYS-77-2026].

Every soliton in PCTRM exists inside a parent soliton's quiver. The parent's quiver provides the remainder budget that the child uses to maintain its inertial pattern. The boundary of the parent's quiver — the radius at which the parent's remainder dominance transitions to the grandparent's quiver — is the Hill sphere in Newtonian terminology. In PCTRM, this boundary is the quiver boundary: the set of cells on the DAG where the parent-child relationship switches.

A photon is a D = 2 soliton. When a photon propagates through intergalactic space, its parent is the intergalactic quiver. When it passes through a galaxy cluster, it enters the cluster's quiver. Its parent changes. It pays the cluster's existence cost. It propagates through the cluster's remainder gradient, which curves its path. It exits the cluster's quiver. Its parent changes back. Its path has been deflected.

This is gravitational lensing as described by PCTRM. The deflection angles are identical to GR because the remainder gradient produces the same path integral as the Schwarzschild metric. The difference is in the photon's internal state: PCTRM predicts the photon loses a small amount of remainder during transit, producing a net redshift that GR does not predict for a static lens.

---

**II. The Existence Cost During Lensing Transit**

In PCTRM, a soliton existing inside a parent's quiver pays 1/49 of its interaction budget as the existence cost. This cost is structural — it is the price of the bilateral maintenance transaction between child and parent. It is not the gravitational potential energy (which cancels on entry and exit for a symmetric transit). It is a budget reduction that occurs because the photon has a parent during transit that it did not have before entry and does not have after exit.

For a photon with frequency ν, the interaction budget is the gauge-sector fraction of its total energy. The existence cost reduces this budget by 1/49 during transit. The observable effect is a frequency shift:

    δν/ν = −1/49 × f_gauge × (t_transit / t_tick)

where f_gauge is the fraction of the photon's energy in the gauge interaction budget and t_transit is the number of ticks spent inside the cluster's quiver.

The critical feature: this shift does not cancel. The gravitational blueshift on entry and the gravitational redshift on exit cancel exactly in GR for a static, symmetric lens. The existence cost does not cancel because it is paid during transit, not at the boundary. The longer the photon spends inside the quiver, the larger the accumulated cost.

---

**III. Test 1: Static Lens Redshift Excess**

**Prediction.** A photon lensed by a cluster with zero transverse velocity (a static lens) shows a net redshift excess over the GR prediction.

**Method.** Identify a galaxy cluster with well-measured transverse velocity (from proper motion or kinematic Sunyaev-Zeldovich effect). Select a multiply-imaged background source. Measure the redshifts of all images to sub-km/s precision using emission line centroids. Subtract the predicted moving-lens frequency shift. Subtract the cosmological redshift drift between images (from time delay). The residual is the quantity of interest.

**GR prediction.** Zero residual for a static lens. All frequency differences between images are from the moving-lens effect and cosmological redshift drift during the time delay.

**PCTRM prediction.** Positive residual (net redshift), proportional to path length through the cluster's quiver. All images are redshifted relative to the unlensed prediction. Images with longer paths through the quiver are more redshifted.

**Discriminator.** Sign and magnitude of the residual. GR predicts zero. PCTRM predicts a specific nonzero value determined by the cluster's quiver depth and the photon's path length.

**Instruments.** ELT with ANDES spectrograph (R > 100,000, velocity precision < 1 m/s for bright arcs). GMT with G-CLEF. Target systems: well-studied quad lenses with measured time delays (e.g. HE 0435-1223, RXJ 1131-1231).

---

**IV. Test 2: Path-Length Dependence Within a Single Lens System**

**Prediction.** In a multiply-imaged system, the image whose photon path spends more ticks inside the cluster's quiver is more redshifted than the image whose path grazes the quiver edge.

**Method.** In a quad-lens system, model the four photon paths through the cluster using the best-fit lens model. Estimate the path length through the cluster's virial region for each image. Rank the images by path length. Independently rank them by measured redshift (after subtracting the cosmological and moving-lens contributions). Compare the rankings.

**GR prediction.** No correlation between path length through the cluster and redshift residual (for a static lens). The redshift differences between images are from time delays only.

**PCTRM prediction.** Rank-order correlation between path length through the quiver and redshift residual. The correlation coefficient should be positive and statistically significant.

**Cross-test.** Use time delay measurements as an independent proxy for path length difference. PCTRM predicts the redshift excess correlates with time delay magnitude. GR predicts the redshift difference between images equals the cosmological redshift drift during the time delay, with no additional correlation.

**Instruments.** Same as Test 1. Additional requirement: well-measured time delays from photometric monitoring (e.g. COSMOGRAIL, TDCOSMO).

---

**V. Test 3: Shear Field Boundary Feature**

**Prediction.** The weak lensing shear field around a cluster has a feature at the quiver boundary — the radius where the cluster's remainder dominance transitions to the parent (supercluster or intergalactic) quiver.

**Method.** Measure the tangential shear profile of a cluster from the centre to at least 5 × r_200 (the virial radius). Fit a smooth NFW profile. Examine the residuals. Look for a systematic steepening, step, or inflection at a specific radius beyond r_200.

**GR prediction.** Smooth NFW or similar profile determined by the enclosed mass distribution. No feature beyond r_200 that is not explained by the two-halo term (neighbouring structure).

**PCTRM prediction.** A steepening or step at the quiver boundary radius. This radius is not r_200 — it is the radius at which the cluster's remainder budget is exhausted and the parent quiver dominates. The feature should persist after subtraction of the two-halo term.

**Cross-test.** Compare clusters of similar mass at different redshifts. The quiver boundary radius in physical units should scale with cluster binding energy (remainder budget), not with angular diameter distance. If the feature radius correlates with cluster mass and binding energy but not with redshift, it is structural (PCTRM). If it scales with angular diameter distance, it is observational.

**Instruments.** Euclid wide survey (shape measurements for ~1.5 billion galaxies). Rubin LSST (deep imaging for radial shear profiles to large radii). Stacking analysis of hundreds of clusters to detect the boundary feature above shape noise.

---

**VI. Test 4: Lensing Mass vs Dynamical Mass Offset**

**Prediction.** The lensing-inferred mass of a cluster systematically exceeds the dynamical mass (from galaxy velocity dispersions and X-ray gas temperature) by an amount corresponding to the parent quiver's self-maintenance budget.

**Method.** For a sample of relaxed clusters (no recent mergers), compare the total projected mass from strong+weak lensing with the dynamical mass from the Jeans equation applied to galaxy velocities and from X-ray hydrostatic equilibrium. Compute the ratio M_lens / M_dyn for each cluster.

**GR prediction.** M_lens / M_dyn = 1 (both measure the same dark matter + baryon distribution). Systematic deviations are from hydrostatic bias (10–20% for X-ray masses) but lensing and dynamical masses from galaxy velocities should agree.

**PCTRM prediction.** M_lens / M_dyn > 1 systematically. The excess is from the parent quiver's self-maintenance budget, which contributes to the remainder gradient (and therefore to lensing) but not to the dynamical mass of the child galaxies. The excess should be consistent across clusters of similar binding structure and independent of baryon fraction.

**Cross-test.** In merging clusters, the lensing centre traces the quiver centre (remainder gradient minimum). The dynamical centre traces the galaxy distribution. PCTRM predicts the offset between lensing centre and galaxy centroid correlates with merger geometry and cluster binding energy. GR predicts it correlates with dark matter distribution and collision velocity.

**Instruments.** HST/JWST strong lensing models. Euclid/Rubin weak lensing masses. Spectroscopic surveys (DESI, 4MOST) for galaxy velocity dispersions. Chandra/eROSITA for X-ray hydrostatic masses.

---

**VII. Test 5: Lensed vs Unlensed Photon Comparison**

**Prediction.** A lensed photon from a source is slightly more redshifted than an unlensed photon from the same source, after all GR effects are accounted for.

**Method.** Identify a time-variable source (a quasar or supernova) that is multiply imaged by a foreground lens. One image arrives earlier (the leading image) and one later (the trailing image). The trailing image's photon has spent longer in the lens quiver (if the time delay is from path length through the cluster, not from geometric detour outside it). Compare the spectral features of the two images. After correcting for the cosmological redshift drift during the time delay, the residual frequency difference is the quantity of interest.

**GR prediction.** Zero residual after correcting for cosmological drift and moving-lens effect.

**PCTRM prediction.** Nonzero residual. The image with the longer path through the quiver shows a larger redshift excess. The magnitude is proportional to the path length difference through the quiver.

**Extended test: gravitational waves.** A gravitationally lensed gravitational wave (from a binary merger) traverses the same lens as an electromagnetic counterpart. PCTRM predicts that gravitational waves — which are D-type perturbations of the quiver itself, not D = 2 solitons — do not pay the same existence cost as photons during transit. GR predicts gravitational waves and photons experience identical lensing (the equivalence principle). If lensed gravitational waves show a different frequency shift than lensed photons from the same event, PCTRM is supported. If identical, GR is supported.

**Instruments.** ELT/GMT spectroscopy for electromagnetic counterparts. LISA (launch ~2035) or Einstein Telescope for gravitational wave lensing. Joint electromagnetic + gravitational wave observation of a lensed event.

---

**VIII. Test 6: Quantised Lensing Radii**

**Prediction.** If the quiver boundary is a discrete structure on the DAG, then strong lensing critical radii should cluster around preferred values when normalised by lens mass.

**Method.** Compile Einstein ring radii for a large sample of strong lenses (galaxy-scale and cluster-scale). Normalise each radius by the lens mass (from lens modelling or velocity dispersion). Plot the distribution of normalised radii. Test for clustering or multi-modality against a smooth distribution.

**GR prediction.** The normalised radii follow a continuous distribution determined by the lens mass profile, source redshift, and lens-source geometry. No preferred values.

**PCTRM prediction.** The normalised radii cluster around discrete values corresponding to quiver hierarchy levels. The spacing between preferred values is related to the existence cost structure (factors of 1/49 or related quantities from the channel budget).

**Cross-test.** Compare galaxy-scale lenses (single galaxy quiver) and cluster-scale lenses (cluster quiver). The preferred radii should shift between the two populations in a way predicted by the quiver hierarchy, not by a smooth mass scaling.

**Instruments.** Euclid strong lens catalogue (expected ~100,000 lenses). Rubin LSST strong lens catalogue. Automated lens-finding algorithms (neural networks) for uniform sample selection.

---

**IX. Summary of Predictions**

| Test | PCTRM prediction | GR prediction | Key discriminator |
|:---|:---|:---|:---|
| 1. Static lens excess | Net redshift ∝ path length | Zero | Sign of residual |
| 2. Path-length ranking | Redshift ranks with path length | No correlation | Rank-order coefficient |
| 3. Shear boundary | Step/inflection beyond r_200 | Smooth NFW | Residual structure |
| 4. M_lens / M_dyn | Systematic excess > 1 | Ratio = 1 | Offset magnitude |
| 5. Lensed vs unlensed | Nonzero residual after GR correction | Zero residual | Residual sign |
| 6. Quantised radii | Clustered normalised radii | Continuous distribution | Distribution modality |

Each test is independent. A positive result on any single test would motivate the others. A positive result on Tests 1 and 5 together (static lens excess and gravitational wave comparison) would be strong evidence for the existence cost mechanism, as no known systematic in GR produces a path-length-dependent redshift excess for a static lens combined with a photon-graviton frequency difference.

---

**X. Required Precision and Timeline**

Test 1 and 2 require sub-km/s spectroscopy of lensed arcs. ELT first light is expected 2028. ANDES spectrograph is planned for ELT Phase 2. These tests are feasible in the 2030–2035 timeframe with dedicated observations of well-studied lens systems.

Test 3 requires deep weak lensing profiles to large radii. Euclid (launched 2023) and Rubin LSST (first light 2025) will provide the shape catalogues needed for stacking analyses. This test is feasible by 2028–2030.

Test 4 requires combined lensing + spectroscopic + X-ray data for a large cluster sample. The data infrastructure is largely in place (HST archives, eROSITA, DESI). This test is feasible now with existing data, though a dedicated analysis is needed.

Test 5 (electromagnetic) requires a fortuitous strongly lensed transient with high-precision spectroscopic follow-up. Test 5 (gravitational wave) requires LISA or Einstein Telescope, expected 2035–2040.

Test 6 requires a large uniform sample of strong lenses. Euclid and Rubin will provide this by 2028–2030.

---

**XI. What This Paper Does Not Do**

This paper does not compute the numerical value of the PCTRM frequency shift for any specific lens system. That computation requires connecting the existence cost fraction (1/49) to the photon's interaction budget fraction (f_gauge), which requires a PCTRM calculation of f_gauge for a photon at a specific frequency. This calculation is deferred to a future paper.

This paper does not claim any existing observation supports or refutes these predictions. The purpose is to define the observational programme so that future data can be collected and analysed with these predictions in mind.

This paper does not propose modifications to GR. PCTRM reproduces all GR predictions at the scales where GR has been tested. The six predictions above are in the regime where PCTRM makes additional predictions that GR does not — specifically, the internal state of a photon during lensing transit.

---

**References**

[@HOWL-PHYS-74-2026] Howland, G. The Alpha-Koide Chain from D = 3. 2026.
[@HOWL-PHYS-75-2026] Howland, G. The Planck Cell-Tick Remainder Model: December 2026 Status. 2026.
[@HOWL-PHYS-76-2026] Howland, G. Gauge-Sector Splitting in Gravitational Redshift. 2026.
[@HOWL-PHYS-77-2026] Howland, G. The Existence Cost: Universal Gauge Budget Reduction and the Koide-Gauge Reciprocal Identity. 2026.
