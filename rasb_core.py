"""Reference implementation of RASB (Algorithm 1 of the paper).

RASB = Reliability-Aware Soft Blind LDPC reconciliation for discrete-variable
QKD.  The module contains every building block of the protocol:

    Layer 1  isotonic_fit / isotonic_predict ........ reliability calibration
    Layer 2  CodeBank, choose_code ................... code selection, Eq. (5)
    Layer 3  reliability_mapping ..................... reliability-matched mapping
    Layer 4  bp_decode, reconcile_frame .............. soft BP with blind retries
    Layer 5  poly_hash61, toeplitz_hash .............. verification and PA

plus the baselines used in the paper (hard blind LDPC = RASB with uniform
priors and code choice from h(Q); original Cascade).

Only numpy is required.  The LDPC codes are built with a randomised socket
construction that follows the degree distributions of Table 2; the paper used
progressive edge growth (PEG), which gives somewhat better short-length codes,
so absolute efficiencies from this module are slightly higher than in the paper.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

import numpy as np

# ---------------------------------------------------------------------------
# Basic functions
# ---------------------------------------------------------------------------

def h2(p):
    """Binary entropy in bits (vectorised, safe at 0 and 1)."""
    p = np.clip(np.asarray(p, float), 1e-15, 1 - 1e-15)
    return -p * np.log2(p) - (1 - p) * np.log2(1 - p)


# ---------------------------------------------------------------------------
# Layer 1 - label-free reliability calibration (isotonic regression)
# ---------------------------------------------------------------------------

def isotonic_fit(scores, labels):
    """Pool-adjacent-violators fit of P(error | score), non-decreasing in score.

    scores : noise scores of the disclosed parameter-estimation bits
    labels : 1 if that disclosed bit was in error, else 0
    Returns (score_knots, prob_knots) for use with isotonic_predict.
    """
    order = np.argsort(scores)
    s = np.asarray(scores, float)[order]
    y = np.asarray(labels, float)[order]
    # blocks: [sum_y, count, min_score, max_score]
    sums, cnts, lo, hi = [], [], [], []
    for si, yi in zip(s, y):
        sums.append(yi); cnts.append(1.0); lo.append(si); hi.append(si)
        while len(sums) > 1 and sums[-2] / cnts[-2] > sums[-1] / cnts[-1]:
            sums[-2] += sums[-1]; cnts[-2] += cnts[-1]; hi[-2] = hi[-1]
            sums.pop(); cnts.pop(); lo.pop(); hi.pop()
    means = np.array(sums) / np.array(cnts)
    knots = (np.array(lo) + np.array(hi)) / 2
    return knots, means


def isotonic_predict(model, scores, lo=1e-4, hi=0.5):
    """Map scores to calibrated error probabilities, clipped to [lo, hi]."""
    knots, means = model
    p = np.interp(scores, knots, means)
    return np.clip(p, lo, hi)


# ---------------------------------------------------------------------------
# Layer 2 - code bank and code selection
# ---------------------------------------------------------------------------

# Variable-node degree distributions of Table 2 (fraction of nodes).
DEGREE_DISTRIBUTIONS = {
    0.5: {2: 0.46, 3: 0.36, 12: 0.18},
    0.6: {2: 0.37, 3: 0.50, 20: 0.13},
    0.7: {2: 0.28, 3: 0.58, 12: 0.14},
    0.8: {2: 0.19, 3: 0.66, 8: 0.10, 20: 0.05},
    0.9: {2: 0.095, 4: 0.80, 12: 0.105},
}


@dataclass
class LDPCCode:
    """Sparse parity-check matrix stored as an edge list."""
    R0: float
    N: int
    m: int
    var_deg: np.ndarray            # degree of every variable node
    ev: np.ndarray                 # variable index of every edge
    ec: np.ndarray                 # check index of every edge (edges sorted by check)
    check_start: np.ndarray = field(repr=False, default=None)

    def syndrome(self, bits):
        """H . bits (mod 2) for a 0/1 vector of length N."""
        return (np.bincount(self.ec, weights=bits[self.ev], minlength=self.m) % 2).astype(np.uint8)


def build_code(R0, N=16384, seed=0):
    """Structured-random construction with the Table 2 degree distribution.

    Check degrees are concentrated (all within one of the mean), and repeated
    edges between the same pair of nodes are removed by local swaps.
    """
    rng = np.random.default_rng(seed)
    dist = DEGREE_DISTRIBUTIONS[R0]
    m = int(round((1 - R0) * N))
    degs = []
    for d, frac in sorted(dist.items()):
        degs += [d] * int(round(frac * N))
    degs = (degs + [min(dist)] * N)[:N]            # fix rounding
    var_deg = np.array(sorted(degs), dtype=np.int32)  # low degree first
    E = int(var_deg.sum())
    base, extra = divmod(E, m)
    cdeg = np.full(m, base); cdeg[:extra] += 1
    # Degree-2 nodes form a chain through a random check order, so that no
    # cycle consists of degree-2 nodes only (needs n2 < m, as in Table 2).
    deg2 = np.where(var_deg == 2)[0]
    assert len(deg2) < m, "fraction of degree-2 nodes must stay below 1 - R0"
    corder = rng.permutation(m)
    chain_v = np.repeat(deg2, 2)
    chain_c = np.stack([corder[:len(deg2)], corder[1:len(deg2) + 1]], 1).ravel()
    left = cdeg - np.bincount(chain_c, minlength=m)
    rest = np.where(var_deg != 2)[0]
    vs_r = np.repeat(rest, var_deg[rest])
    cs_r = np.repeat(np.arange(m), np.maximum(left, 0))
    assert len(cs_r) == len(vs_r)
    rng.shuffle(cs_r)
    # remove duplicate (v, c) pairs by swapping check sockets
    for _ in range(50):
        key = vs_r.astype(np.int64) * m + cs_r
        _, first = np.unique(key, return_index=True)
        dup = np.setdiff1d(np.arange(len(vs_r)), first)
        if len(dup) == 0:
            break
        other = rng.integers(0, len(vs_r), size=len(dup))
        cs_r[dup], cs_r[other] = cs_r[other], cs_r[dup].copy()
    vs = np.concatenate([chain_v, vs_r]); cs = np.concatenate([chain_c, cs_r])
    order = np.lexsort((vs, cs))
    ev, ec = vs[order].astype(np.int64), cs[order].astype(np.int64)
    start = np.searchsorted(ec, np.arange(m))
    return LDPCCode(R0, N, m, var_deg, ev, ec, start)


class CodeBank:
    """The five mother codes (R0 = 0.5 ... 0.9) of length N."""

    def __init__(self, N=16384, d=None, rates=(0.5, 0.6, 0.7, 0.8, 0.9), seed=0):
        self.N = N
        self.d = d if d is not None else int(0.1 * N)        # modulated symbols
        self.codes = {R: build_code(R, N, seed + i) for i, R in enumerate(rates)}

    @property
    def n_key(self):
        return self.N - self.d                                 # key bits per frame


def choose_code(bank, H_est, f_hi=1.25):
    """Eq. (5): largest R0 whose starting rate (R0 N - d)/(N - d) <= 1 - f_hi*H."""
    N, d = bank.N, bank.d
    ok = [R for R in sorted(bank.codes) if (R * N - d) / (N - d) <= 1 - f_hi * H_est]
    return bank.codes[max(ok)] if ok else bank.codes[min(bank.codes)]


# ---------------------------------------------------------------------------
# Layer 3 - reliability-matched mapping
# ---------------------------------------------------------------------------

def reliability_mapping(code, p_hat, d, use_mapping=True):
    """Return (key_positions, mod_positions).

    key_positions[j] is the variable node that carries key bit j.
    The d modulated symbols occupy the lowest-degree nodes.  With mapping, the
    least reliable key bits go to the highest-degree nodes (stable sort, so the
    tie-breaking rule is identical at Alice and Bob).
    """
    order_nodes = np.argsort(code.var_deg, kind="stable")      # low degree first
    mod_pos = order_nodes[:d]
    key_nodes = order_nodes[d:]
    if not use_mapping:
        return key_nodes.copy(), mod_pos
    key_nodes_hi_first = key_nodes[np.argsort(-code.var_deg[key_nodes], kind="stable")]
    bits_unreliable_first = np.argsort(-np.asarray(p_hat), kind="stable")
    key_pos = np.empty_like(key_nodes)
    key_pos[bits_unreliable_first] = key_nodes_hi_first
    return key_pos, mod_pos


# ---------------------------------------------------------------------------
# Layer 4 - sum-product decoding of the error pattern
# ---------------------------------------------------------------------------

def bp_decode(code, syndrome, prior_llr, max_iter=100):
    """Sum-product BP for e with H e = syndrome and priors L = ln P(e=0)/P(e=1).

    Flooding schedule; stops as soon as the hard decision satisfies all checks.
    Returns (e_hat, converged, iterations).
    """
    ev, ec, m = code.ev, code.ec, code.m
    sgn_s = 1.0 - 2.0 * syndrome.astype(float)                  # (-1)^s
    c2v = np.zeros(len(ev))
    L = prior_llr.astype(float)
    e_hat = (L < 0).astype(np.uint8)
    for it in range(1, max_iter + 1):
        total = L + np.bincount(ev, weights=c2v, minlength=code.N)
        v2c = total[ev] - c2v
        t = np.tanh(np.clip(v2c, -30, 30) / 2)
        a = np.maximum(np.abs(t), 1e-12)
        loga = np.log(a)
        neg = (t < 0).astype(np.int64)
        sum_log = np.bincount(ec, weights=loga, minlength=m)
        par = np.bincount(ec, weights=neg, minlength=m) % 2
        mag = np.exp(sum_log[ec] - loga)
        sign = sgn_s[ec] * (1.0 - 2.0 * ((par[ec] - neg) % 2))
        c2v = 2 * np.arctanh(np.clip(sign * mag, -1 + 1e-12, 1 - 1e-12))
        total = L + np.bincount(ev, weights=c2v, minlength=code.N)
        e_hat = (total < 0).astype(np.uint8)
        if np.array_equal(code.syndrome(e_hat), syndrome):
            return e_hat, True, it
    return e_hat, False, max_iter


@dataclass
class FrameResult:
    success: bool
    leak: int              # disclosed bits leak_EC = m - p_final
    attempts: int          # decoding attempts (network exchanges)
    R0: float
    key_alice: np.ndarray
    key_bob: np.ndarray


def reconcile_frame(bank, x, y, p_hat, use_mapping=True, soft=True,
                    H_for_code=None, max_iter=100, retry_frac=0.1, rng=None):
    """Algorithm 1 for one frame of n = N - d key bits.

    x, y        : Alice's and Bob's key frames (0/1 arrays, length n)
    p_hat       : calibrated error probability of every key bit
    soft=False  : hard blind LDPC baseline (uniform priors p = mean(p_hat))
    H_for_code  : entropy used for code choice (default mean h(p_hat), or h(Q)
                  when soft=False)
    """
    rng = rng or np.random.default_rng()
    N, d = bank.N, bank.d
    n = N - d
    assert len(x) == n == len(y) == len(p_hat)
    Q = float(np.mean(p_hat))
    p_used = np.asarray(p_hat, float) if soft else np.full(n, Q)
    if H_for_code is None:
        H_for_code = float(np.mean(h2(p_used))) if soft else float(h2(Q))
    code = choose_code(bank, H_for_code)                       # lines 3-4
    key_pos, mod_pos = reliability_mapping(code, p_used, d, use_mapping and soft)  # line 5

    # line 6: Alice embeds her key and random modulation bits, sends syndrome
    xa = np.zeros(N, np.uint8); xa[key_pos] = x
    xa[mod_pos] = rng.integers(0, 2, d)
    s_alice = code.syndrome(xa)

    # Bob's word: his key, unknown (0) at punctured positions
    yb = np.zeros(N, np.uint8); yb[key_pos] = y
    prior = np.zeros(N)
    prior[key_pos] = np.log((1 - p_used) / p_used)             # line 2
    punctured = list(mod_pos[rng.permutation(d)])              # reveal order
    step = max(1, int(round(retry_frac * d)))
    attempts = 0
    while True:                                                # lines 7-10
        attempts += 1
        s_diff = s_alice ^ code.syndrome(yb)
        e_hat, conv, _ = bp_decode(code, s_diff, prior, max_iter)
        if conv or not punctured:
            break
        reveal, punctured = punctured[:step], punctured[step:]
        reveal = np.array(reveal)
        yb[reveal] = xa[reveal]                                # value made public
        prior[reveal] = 13.8                                   # shortened symbol
    x_bob = (yb ^ e_hat)[key_pos]
    leak = code.m - len(punctured)                             # m - p_final
    ok = conv and poly_hash61(x_bob, seed=attempts) == poly_hash61(x, seed=attempts)
    return FrameResult(bool(ok), int(leak), attempts, code.R0, x, x_bob)


# ---------------------------------------------------------------------------
# Layer 5 - verification and privacy amplification
# ---------------------------------------------------------------------------

P61 = (1 << 61) - 1


def poly_hash61(bits, seed=0):
    """61-bit polynomial hash over GF(2^61 - 1) with a seed-derived key."""
    key = int.from_bytes(hashlib.sha256(str(seed).encode()).digest()[:8], "big") % P61
    b = np.asarray(bits, np.uint8)
    pad = (-len(b)) % 60
    words = np.packbits(np.concatenate([b, np.zeros(pad, np.uint8)]).reshape(-1, 60),
                        axis=1, bitorder="big")
    acc = 0
    for w in words:
        acc = (acc * key + int.from_bytes(w.tobytes(), "big")) % P61
    return acc


def toeplitz_hash(bits, out_len, seed=0):
    """Two-universal Toeplitz hashing computed with FFTs in O(n log n)."""
    rng = np.random.default_rng(seed)
    n = len(bits)
    t = rng.integers(0, 2, n + out_len - 1).astype(float)     # defines the matrix
    L = 1 << int(np.ceil(np.log2(n + len(t))))
    conv = np.fft.irfft(np.fft.rfft(t, L) * np.fft.rfft(np.asarray(bits, float)[::-1], L), L)
    return (np.rint(conv[n - 1:n - 1 + out_len]).astype(np.int64) % 2).astype(np.uint8)


# ---------------------------------------------------------------------------
# Baseline - original Cascade (Brassard and Salvail)
# ---------------------------------------------------------------------------

def cascade(x, y, Q, passes=4, seed=0):
    """Original Cascade with k1 = 0.73/Q and block doubling.

    Returns (corrected y, disclosed parity bits).  Every parity Alice reveals
    is counted as leakage.
    """
    rng = np.random.default_rng(seed)
    n = len(x)
    y = y.copy()
    k = max(4, int(round(0.73 / max(Q, 1e-4))))
    perms, sizes = [], []
    leak = 0

    def parity(arr, idx):
        return int(arr[idx].sum() & 1)

    def bisect(idx):
        nonlocal leak
        while len(idx) > 1:
            half = idx[: len(idx) // 2]
            leak += 1
            if parity(x, half) != parity(y, half):
                idx = half
            else:
                idx = idx[len(idx) // 2:]
        return idx[0]

    def blocks_of(p, pos):
        perm, size = perms[p], sizes[p]
        where = np.empty(n, np.int64); where[perm] = np.arange(n)
        b = where[pos] // size
        return perm[b * size: (b + 1) * size]

    for p in range(passes):
        perm = np.arange(n) if p == 0 else rng.permutation(n)
        size = k * (2 ** p)
        perms.append(perm); sizes.append(size)
        for start in range(0, n, size):
            blk = perm[start:start + size]
            leak += 1
            if parity(x, blk) != parity(y, blk):
                pos = bisect(blk)
                y[pos] ^= 1
                # cascade effect: re-check blocks of earlier passes
                stack = [(q, pos) for q in range(p)]
                while stack:
                    q, ppos = stack.pop()
                    b = blocks_of(q, ppos)
                    leak += 1
                    if parity(x, b) != parity(y, b):
                        pos2 = bisect(b)
                        y[pos2] ^= 1
                        stack += [(r, pos2) for r in range(p + 1) if r != q]
    return y, leak
