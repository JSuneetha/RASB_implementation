"""Numerical data behind the figures of the RASB paper.

Values marked TABLE are copied from the tables of the paper.  Values marked
READ were read from the original result plots (precision about +/-0.005 in
efficiency and +/-0.01 in relative key rate) and cross-checked against the
numbers quoted in the text.  NaN marks conditions in which the method failed
on at least half of the frames (FER >= 0.5).
"""
import numpy as np
nan = np.nan

# ---------------- E1: binary symmetric channel (Fig. 6) ----------------- READ
QBER_PCT = [1, 2, 3, 4, 5, 6, 8, 10]
BSC_EFF = {
    "Cascade":    [1.123, 1.139, 1.159, 1.165, 1.163, 1.191, 1.203, 1.227],
    "LDPC-RA":    [nan,   nan,   nan,   1.249, 1.242, 1.247, 1.253, 1.183],
    "Blind LDPC": [1.379, 1.355, 1.290, 1.196, 1.195, 1.157, 1.125, 1.113],
}
BSC_FER = {  # 16 frames per point
    "Cascade":    [0, 0, 0, 0, 0, 0, 0, 0],
    "LDPC-RA":    [13/16, 16/16, 10/16, 0, 0, 0, 0, 0],
    "Blind LDPC": [2/16, 0, 0, 0, 0, 0, 0, 0],
}

# ---------------- E2: gated InGaAs BB84 keys ----------------------------
DIST = [0, 25, 50, 75, 100, 125, 150, 175, 200]
QBER_FILTERED = [1.91, 2.48, 2.40, 2.38, 1.81, 1.78, 2.23, 3.97]   # TABLE 4 (0-175 km)

# Efficiency f (Fig. 7).  0-175 km of Cascade, blind LDPC, RASB, oracle on
# filtered keys: TABLE 4.  Everything else: READ.
EFF_FILTERED = {
    "Cascade":            [1.146, 1.135, 1.137, 1.138, 1.142, 1.140, 1.133, 1.163, 1.208],
    "Blind LDPC":         [1.359, 1.258, 1.282, 1.281, 1.387, 1.376, 1.281, 1.232, 1.110],
    "RASB w/o mapping":   [1.346, 1.228, 1.238, 1.213, 1.316, 1.348, 1.270, 1.210, 1.098],
    "RASB":               [1.277, 1.119, 1.123, 1.073, 1.257, 1.244, 1.209, 1.162, 1.126],
    "Oracle (bound)":     [1.086, 0.903, 0.941, 0.900, 1.098, 1.143, 0.914, 0.707, 0.618],
}
EFF_UNFILTERED = {
    "Cascade":            [1.145, 1.142, 1.155, 1.162, 1.162, 1.165, 1.153, 1.199, 1.237],
    "Blind LDPC":         [1.347, 1.240, 1.341, 1.277, 1.284, 1.240, 1.181, 1.127, nan],
    "RASB w/o mapping":   [1.305, 1.241, 1.252, 1.173, 1.060, 1.050, 0.990, 1.000, nan],
    "RASB":               [1.225, 1.145, 1.166, 1.119, nan,   1.019, 0.981, nan,   nan],
    "Oracle (bound)":     [1.062, 0.880, 0.865, 0.811, 0.800, 0.764, 0.673, 0.651, 0.611],
}

# Entropy per key bit (Fig. 8).  h(Q) of filtered keys from TABLE 4 QBER
# (0-175 km); the rest READ.
def h2(p):
    p = np.asarray(p, float)
    return -p*np.log2(p) - (1-p)*np.log2(1-p)
HQ_FILTERED = list(np.round(h2(np.array(QBER_FILTERED)/100), 4)) + [0.419]
HHAT_FILTERED = [0.151, 0.177, 0.170, 0.1625, 0.1304, 0.1325, 0.162, 0.267, 0.459]
HQ_UNFILTERED = [0.137, 0.172, 0.191, 0.202, 0.2043, 0.2186, 0.2632, 0.3557, 0.550]
HHAT_UNFILTERED = [0.151, 0.177, 0.192, 0.190, 0.178, 0.184, 0.220, 0.333, 0.534]

# Secret key rate, gated-BB84 keys, bit/s.  TABLE 4 (filtered, 0-175 km)
SKR_FILTERED = {
    "Cascade":    [5.88e6, 2.59e6, 1.104e6, 385.1e3, 132.1e3, 44.29e3, 12.69e3, 2417],
    "Blind LDPC": [5.46e6, 2.41e6, 1.026e6, 358.1e3, 120.8e3, 40.87e3, 11.85e3, 2227],
    "RASB":       [5.62e6, 2.61e6, 1.112e6, 397.3e3, 126.8e3, 42.79e3, 12.25e3, 2420],
}
EXCHANGES_FILTERED = {  # TABLE 4: round trips (Cascade) or decoding attempts
    "Cascade":    [26.2, 24.2, 26.5, 24.2, 27.7, 26.3, 26.2, 27.3],
    "Blind LDPC": [7.5, 10.5, 9.8, 9.5, 7.0, 6.7, 9.0, 7.2],
    "RASB":       [6.5, 8.3, 7.5, 6.5, 5.5, 5.2, 8.0, 5.7],
}
# Six pipelines (TABLE 5), distances 50, 100, 150, 175 km
PIPE_DIST = [50, 100, 150, 175]
PIPELINES = {
    "Filter + Cascade":          [1.104e6, 132.1e3, 12.69e3, 2417],
    "Filter + blind LDPC":       [1.026e6, 120.8e3, 11.85e3, 2227],
    "Filter + RASB":             [1.112e6, 126.8e3, 12.25e3, 2420],
    "No filter + Cascade":       [1.018e6, 92.5e3, 6.81e3, 72],
    "No filter + blind LDPC":    [0.895e6, 82.9e3, 6.60e3, 429],
    "No filter + RASB w/o map.": [0.954e6, 100.5e3, 8.62e3, 1029],
}

# Relative SKR (Fig. 9), distances 0-175 km.  Filtered Cascade / blind / RASB
# computed from TABLE 4; soft-priors-only and unfiltered READ, with the 50,
# 100, 150 and 175 km points checked against TABLE 5 and TABLE 6.
def _rel(rows):
    m = np.max(np.array(rows), axis=0)
    return [list(np.round(np.array(r)/m, 3)) for r in rows]
_c, _b, _r = _rel([SKR_FILTERED["Cascade"], SKR_FILTERED["Blind LDPC"], SKR_FILTERED["RASB"]])
REL_FILTERED = {
    "Cascade": _c, "Blind LDPC": _b,
    "RASB w/o mapping": [0.924, 0.940, 0.943, 0.934, 0.929, 0.928, 0.932, 0.946],
    "RASB": _r,
}
REL_UNFILTERED = {
    "Cascade":          [1.000, 1.000, 1.000, 0.967, 0.920, 0.876, 0.790, 0.070],
    "Blind LDPC":       [0.917, 0.779, 0.879, 0.882, 0.825, 0.813, 0.758, 0.417],
    "RASB w/o mapping": [0.937, 0.943, 0.937, 0.956, 1.000, 0.966, 0.991, 1.000],
    "RASB":             [0.970, 0.996, 0.993, 1.000, 0.490, 1.000, 1.000, 0.000],
}
