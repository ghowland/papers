# Prologification of LLM Usage

**AI Usage Disclosure:** Only the top metadata, figures, MD to PDF conversion formatting, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

Large language models are transformers. Transformers are sequence-to-sequence translators. Current usage asks them to translate, reason, compute, and retrieve. Only the first is what the architecture does well. The other three produce hallucination, arithmetic error, and stale or fabricated facts.

This paper specifies the architecture where an LLM does only what it is structurally suited to do: translate between human language and formal structure. A prologified reasoning engine handles all reasoning, computation, and data retrieval. The LLM writes a JSON experiment file. The engine executes it against mounted data with exact arithmetic. The LLM reads the result and translates it back to natural language. Every claim in the response traces to specific data through a specific derivation chain.

The architecture is validated against the Standard Model anomaly cancellation — a constraint that requires exact rational arithmetic across five fermion fields with colour and SU(2) multiplicity. The LLM made two physics errors (using right-handed hypercharges instead of conjugate values, and inserting a nonexistent predicate). The engine returned exact results on both attempts. The LLM diagnosed its own errors from the exact non-zero values, corrected the inputs, and produced the verified result. The engine made zero errors.

The paper compares this architecture against LLM-generated Python, the current standard for LLM tool use, and identifies six structural advantages of prologified verification over code generation. It specifies the skill format that interfaces the LLM with the engine, the canonical name vocabulary that makes the interface reliable, and the replication instructions for anyone to build this workflow with prologify or their own prologified system.

---

## Howland Archive Context

This publication is part of the **Howland Archive**, a collection of research spanning information theory, computational architecture, physics, and philosophy. All work unified by axiomatic methodology: derive complex systems from minimal constraint sets with zero free parameters.

### Series Position

**Prerequisites:** None (foundation paper)

---

**Methodology Principles:**

1. **Maximum Constraints:** Start with minimal axioms
2. **Necessary Derivation:** All results follow logically from axioms
3. **Extreme Falsifiability:** Clear failure conditions
4. **Working Implementations:** Build it, don't just theorize
5. **Measured Results:** Empirical validation where possible

---

## Repository Contents

```
zenodo_package/
├── manuscript.md              # Main paper
├── README.md                  # This file
└── zenodo.json                # Zenodo metadata
```


---

## Citation
If you use this work in a pedagogical or research context, please cite:

```bibtex
@article{ HOWL-PRLG-5-2026,
  title={ Prologification of LLM Usage },
  author={Howland, Geoffrey},
  journal={Zenodo},
  year={2026},
  doi = {10.5281/zenodo.25375631},
  url = {https://zenodo.org/record/25375631},
  note={Howland Archive: HOWL-PRLG-5-2026. Prerequisites: None (foundation paper) }
}
```
---
