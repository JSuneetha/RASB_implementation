"""Demonstration of RASB on a synthetic noisy-detector channel.

Each sifted bit is a noise click with a probability that depends on public
timing; a noise click is wrong with probability 1/2, a signal click with
probability e_sig.  An imperfect classifier returns a noise score for every
bit.  The script

  1. discloses 20% of the bits for parameter estimation (labels known),
  2. calibrates the scores with isotonic regression (Layer 1),
  3. reconciles frames with hard blind LDPC, RASB without mapping, full RASB
     and Cascade, and reports efficiency f = leak / (n h(Q)), decoding
     attempts and the frame error rate,
  4. verifies and privacy-amplifies one frame.

Usage:  python run_demo.py [--frames 4] [--N 16384] [--noise 0.08] [--filtered --threshold 0.08]
The absolute numbers depend on the synthetic channel and on the random code
construction; they illustrate the mechanism, not the results of the paper.
"""
import argparse
import time

import numpy as np

import rasb_core as rc


def synthetic_session(n_total, noise_frac, e_sig, rng):
    """Return (errors, noise scores) for n_total sifted bits."""
    # latent noise probability from public timing: most bits are clean,
    # a minority follow a previous click closely (afterpulse-like)
    risky = rng.random(n_total) < 2.5 * noise_frac
    pi = np.where(risky, rng.uniform(0.15, 0.6, n_total), 0.004)
    is_noise = rng.random(n_total) < pi
    p_err = np.where(is_noise, 0.5, e_sig)
    errors = (rng.random(n_total) < p_err).astype(np.uint8)
    # imperfect classifier: monotone in pi plus noise
    score = np.log(pi / (1 - pi)) + rng.normal(0, 0.6, n_total)
    return errors, score


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", type=int, default=4)
    ap.add_argument("--N", type=int, default=16384)
    ap.add_argument("--noise", type=float, default=0.08, help="approx. fraction of risky bits / 2.5")
    ap.add_argument("--esig", type=float, default=0.015)
    ap.add_argument("--filtered", action="store_true", help="discard bits with p_hat > --threshold first")
    ap.add_argument("--threshold", type=float, default=0.08)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)

    t0 = time.time()
    bank = rc.CodeBank(N=args.N, seed=args.seed)
    n = bank.n_key
    print(f"code bank: N = {bank.N}, d = {bank.d}, key bits per frame n = {n} "
          f"({time.time() - t0:.1f} s)")

    need = int(args.frames * n / 0.8 * (1.6 if args.filtered else 1.0)) + 1000
    errors, score = synthetic_session(need, args.noise, args.esig, rng)
    pe = rng.random(need) < 0.2                                # disclosed bits
    model = rc.isotonic_fit(score[pe], errors[pe])
    p_hat = rc.isotonic_predict(model, score[~pe])
    err_key = errors[~pe]
    if args.filtered:
        keep = p_hat <= args.threshold
        p_hat, err_key = p_hat[keep], err_key[keep]
    print(f"QBER of key bits = {err_key.mean():.4f}; h(Q) = {rc.h2(err_key.mean()):.4f}; "
          f"mean h(p_hat) = {rc.h2(p_hat).mean():.4f}")

    methods = {"Blind LDPC (hard)": dict(soft=False, use_mapping=False),
               "RASB w/o mapping": dict(soft=True, use_mapping=False),
               "RASB": dict(soft=True, use_mapping=True)}
    stats = {k: [] for k in list(methods) + ["Cascade"]}
    for fr in range(args.frames):
        sl = slice(fr * n, (fr + 1) * n)
        x = rng.integers(0, 2, n).astype(np.uint8)
        e = err_key[sl]
        y = x ^ e
        Q = e.mean(); hq = rc.h2(Q) * n
        for name, kw in methods.items():
            r = rc.reconcile_frame(bank, x, y, p_hat[sl], rng=np.random.default_rng(fr), **kw)
            stats[name].append((r.leak / hq, r.attempts, r.success))
        yc, leak = rc.cascade(x, y, Q, seed=fr)
        stats["Cascade"].append((leak / hq, np.nan, bool(np.array_equal(yc, x))))
        print(f"frame {fr}: " + ", ".join(f"{k}: f={v[-1][0]:.3f}" for k, v in stats.items()))

    print("\nmethod               mean f   attempts   FER")
    for k, v in stats.items():
        f = np.mean([a for a, _, s in v if s]) if any(s for *_, s in v) else np.nan
        att = np.mean([b for _, b, _ in v]) if k != "Cascade" else np.nan
        fer = 1 - np.mean([s for *_, s in v])
        print(f"{k:20s} {f:7.3f}   {att:8.1f}   {fer:4.2f}")

    # Layer 5 on the last frame
    r = rc.reconcile_frame(bank, x, y, p_hat[sl], rng=np.random.default_rng(99))
    if r.success:
        final_len = max(0, n - r.leak - 61 - int(rc.h2(Q) * n))   # illustrative length
        ka = rc.toeplitz_hash(r.key_alice, final_len, seed=7)
        kb = rc.toeplitz_hash(r.key_bob, final_len, seed=7)
        print(f"\nverification passed; privacy-amplified keys of {final_len} bits identical: "
              f"{np.array_equal(ka, kb)}")
    print(f"total time {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
