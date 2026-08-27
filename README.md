# Mineral Phase Quantification Agent

This repository provides a minimal implementation of a mineral-phase quantification assistant for steel raw materials and process byproducts.

## What is implemented

- Built-in reference list of 100 commonly reviewed crystalline phases.
- Required-input/unit validation (`element_composition`, `sample_type`, `process_info`, unit).
- Element grouping into main / secondary / trace classes.
- Candidate phase generation using composition + XRD detected phases.
- User include/exclude phase selection.
- Iterative threshold workflow (`calculate -> remove below threshold -> recalculate`).
- Non-negative constrained fitting and result diagnostics (RMSE, max error, element-wise residuals).
- Explicit separation of below-threshold phase removal vs amorphous handling flag.

## Quick run

```bash
python -m unittest tests/test_phase_agent.py
```
