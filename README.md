# RASB paper code

Python code for the paper *Reliability-Aware Soft Blind LDPC Reconciliation
Using Detector-Timing Side Information for Noise-Robust Quantum Key
Distribution*.

| File | What it does |
|---|---|
| `make_diagrams.py` | Draws the block diagrams, Figs. 1–5 (system, model, mapping, flowchart, message sequence) |
| `make_graphs.py` | Draws the result graphs, Figs. 6–10, from `paper_data.py` |
| `paper_data.py` | The numbers behind Figs. 6–10 (tables of the paper, and values read from the original result plots) |
| `plot_style.py` | Shared fonts, colours and markers |
| `rasb_core.py` | Reference implementation of Algorithm 1 and of the baselines |
| `run_demo.py` | Runs RASB, hard blind LDPC and Cascade on a synthetic noisy-detector channel |

## Setup

```
pip install numpy matplotlib
python make_diagrams.py      # -> figures/fig1 ... fig5
python make_graphs.py        # -> figures/fig6 ... fig10
python run_demo.py           # about 30 s for 4 frames of 14 746 bits
python run_demo.py --filtered --threshold 0.08
```

## `rasb_core.py` in brief

| Layer of the paper | Function |
|---|---|
| 1 Reliability calibration | `isotonic_fit`, `isotonic_predict` (pool-adjacent-violators, clipped to [1e-4, 0.5]) |
| 2 Code bank and selection | `CodeBank`, `build_code` (Table 2 degree distributions), `choose_code` (Eq. 5) |
| 3 Reliability-matched mapping | `reliability_mapping` |
| 4 Soft decoding with blind retries | `bp_decode` (sum-product, flooding, at most 100 iterations), `reconcile_frame` (Algorithm 1) |
| 5 Verification and privacy amplification | `poly_hash61` (GF(2^61 − 1)), `toeplitz_hash` (FFT) |
| Baselines | `reconcile_frame(..., soft=False)` = hard blind LDPC; `cascade` = original four-pass Cascade |

## Notes

* The figures in the paper were produced with `make_diagrams.py` and
  `make_graphs.py`. Values in `paper_data.py` marked READ were read from the
  original result plots (about ±0.005 in efficiency) and checked against the
  numbers in the text and tables.
* `rasb_core.py` is a clean reference implementation, not the original
  experiment code. Its LDPC codes use a structured-random construction (the
  degree-2 nodes form a chain, so no cycle consists only of degree-2 nodes)
  rather than full progressive edge growth, so its efficiencies are a few
  percent higher than those in the paper, especially at low QBER.
* `run_demo.py` uses a synthetic channel, not the gated-InGaAs digital twin.
  On unfiltered keys it shows the two main effects reported in the paper:
  soft priors bring the efficiency below 1, and the reliability-matched
  mapping fails when many near-random bits remain. The gain of the mapping
  on filtered keys depends on the noise model and code construction, and is
  not reproduced by this synthetic channel.
