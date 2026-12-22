"""Regenerate the result graphs of the RASB paper (Figs. 6-10).

Usage:  python make_graphs.py            -> PNG files in ./figures
"""
import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import plot_style as ps
import paper_data as D

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
os.makedirs(OUT, exist_ok=True)
ps.apply()

def shared_legend(fig, handles, ncol, y=1.02):
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, y),
               ncol=ncol, frameon=False, handlelength=2.2, columnspacing=1.4)

def fig6_bsc():
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 2.6))
    for name in ["Cascade", "LDPC-RA", "Blind LDPC"]:
        a.plot(D.QBER_PCT, D.BSC_EFF[name], **ps.style(name))
        b.plot(D.QBER_PCT, D.BSC_FER[name], **ps.style(name))
    a.set_xlabel("QBER (%)"); a.set_ylabel("Efficiency f (successful frames)")
    b.set_xlabel("QBER (%)"); b.set_ylabel("Frame error rate")
    b.set_ylim(-0.04, 1.06)
    for ax, t in [(a, "(a) Efficiency"), (b, "(b) Frame error rate")]:
        ax.set_xticks(D.QBER_PCT); ps.panel_label(ax, t)
    h, _ = a.get_legend_handles_labels(); shared_legend(fig, h, 3)
    fig.tight_layout(w_pad=2.0)
    fig.savefig(os.path.join(OUT, "fig6_bsc_baseline.png")); plt.close(fig)

def _fail_marks(ax, data, y):
    k = 0
    for name, vals in data.items():
        if any(np.isnan(v) for v in vals) and name != "Oracle (bound)":
            k += 1
        for d, v in zip(D.DIST, vals):
            if np.isnan(v) and name != "Oracle (bound)":
                ax.plot(d, y - 0.032*(k-1), marker="x", color=ps.COLORS[name], ms=6, mew=1.6,
                        ls="none", clip_on=False, zorder=6)

def fig7_efficiency():
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.75), sharey=True)
    for ax, data, t in [(axes[0], D.EFF_FILTERED, "(a) Noise-filtered keys"),
                        (axes[1], D.EFF_UNFILTERED, "(b) Unfiltered keys")]:
        ax.axhline(1.0, color="#9A9A9A", lw=0.8, ls=":")
        for name, vals in data.items():
            ax.plot(D.DIST, vals, **ps.style(name))
        _fail_marks(ax, data, 0.565)
        ax.set_xlabel("Fibre distance (km)"); ax.set_xticks(D.DIST[::2])
        ps.panel_label(ax, t)
    axes[0].set_ylabel("Efficiency f = leak / n h(Q)")
    axes[0].set_ylim(0.47, 1.42)
    h, _ = axes[0].get_legend_handles_labels()
    h.append(Line2D([], [], color="#444444", marker="x", ls="none", mew=1.6,
                    label="FER ≥ 0.5 (no key)"))
    shared_legend(fig, h, 6)
    fig.tight_layout(w_pad=1.2)
    fig.savefig(os.path.join(OUT, "fig7_efficiency_distance.png")); plt.close(fig)

def fig8_entropy():
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 2.75))
    a.plot(D.DIST, D.HQ_UNFILTERED, color=ps.COLORS["Blind LDPC"], marker="o",
           label="h(Q), unfiltered")
    a.plot(D.DIST, D.HHAT_UNFILTERED, color=ps.COLORS["RASB"], marker="s",
           label="mean h(p̂ᵢ), unfiltered")
    a.plot(D.DIST, D.HQ_FILTERED, color=ps.COLORS["Blind LDPC"], marker="o",
           ls="--", mfc="white", label="h(Q), filtered")
    a.plot(D.DIST, D.HHAT_FILTERED, color=ps.COLORS["RASB"], marker="s",
           ls="--", mfc="white", label="mean h(p̂ᵢ), filtered")
    a.set_xlabel("Fibre distance (km)"); a.set_ylabel("Entropy per key bit (bit)")
    a.set_xticks(D.DIST[::2]); a.legend(loc="upper left", frameon=False)
    ps.panel_label(a, "(a) Entropy per key bit")
    gu = 100*(np.array(D.HHAT_UNFILTERED)/np.array(D.HQ_UNFILTERED) - 1)
    gf = 100*(np.array(D.HHAT_FILTERED)/np.array(D.HQ_FILTERED) - 1)
    x = np.arange(len(D.DIST)); w = 0.38
    b.bar(x - w/2, gu, w, color=ps.COLORS["RASB"], label="Unfiltered keys")
    b.bar(x + w/2, gf, w, color=ps.COLORS["RASB w/o mapping"], label="Filtered keys")
    b.axhline(0, color="#444444", lw=0.8)
    b.set_xticks(x); b.set_xticklabels(D.DIST)
    b.set_xlabel("Fibre distance (km)")
    b.set_ylabel("Gap  Ĥ / h(Q) − 1  (%)")
    b.grid(axis="x", visible=False); b.legend(loc="lower left", frameon=False)
    ps.panel_label(b, "(b) Conditional-entropy gap")
    fig.tight_layout(w_pad=2.0)
    fig.savefig(os.path.join(OUT, "fig8_entropy_gap.png")); plt.close(fig)

def fig9_relative_skr():
    d = D.DIST[:-1]
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.75), sharey=True)
    for ax, data, t in [(axes[0], D.REL_FILTERED, "(a) Noise-filtered keys"),
                        (axes[1], D.REL_UNFILTERED, "(b) Unfiltered keys")]:
        for name, vals in data.items():
            st = ps.style(name)
            if name == "RASB w/o mapping":
                st["label"] = "RASB, soft priors only"
            ax.plot(d, vals, **st)
        ax.set_xlabel("Fibre distance (km)"); ax.set_xticks(d[::2])
        ps.panel_label(ax, t)
    axes[0].set_ylabel("SKR / best method at that distance")
    axes[0].set_ylim(-0.03, 1.06)
    h, _ = axes[0].get_legend_handles_labels(); shared_legend(fig, h, 4)
    fig.tight_layout(w_pad=1.2)
    fig.savefig(os.path.join(OUT, "fig9_relative_skr.png")); plt.close(fig)

def fig10_pipelines():
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 2.75))
    spec = {"Filter + Cascade": ("Cascade", "-"), "Filter + blind LDPC": ("Blind LDPC", "-"),
            "Filter + RASB": ("RASB", "-"), "No filter + Cascade": ("Cascade", "--"),
            "No filter + blind LDPC": ("Blind LDPC", "--"),
            "No filter + RASB w/o map.": ("RASB w/o mapping", "--")}
    for lab, (m, ls) in spec.items():
        a.plot(D.PIPE_DIST, D.PIPELINES[lab], color=ps.COLORS[m], marker=ps.MARKERS[m],
               ls=ls, mfc=ps.COLORS[m] if ls == "-" else "white", label=lab,
               lw=2.0 if m == "RASB" else 1.4)
    a.set_yscale("log"); a.set_xticks(D.PIPE_DIST)
    a.set_xlabel("Fibre distance (km)"); a.set_ylabel("Secret key rate (bit/s)")
    a.legend(loc="lower left", frameon=False, fontsize=7.2)
    ps.panel_label(a, "(a) End-to-end key rate")
    x = np.arange(8); w = 0.27
    for k, name in enumerate(["Cascade", "Blind LDPC", "RASB"]):
        lab = name + (" (round trips)" if name == "Cascade" else " (attempts)")
        b.bar(x + (k-1)*w, D.EXCHANGES_FILTERED[name], w, color=ps.COLORS[name], label=lab)
    b.set_xticks(x); b.set_xticklabels(D.DIST[:-1]); b.set_ylim(0, 40)
    b.set_xlabel("Fibre distance (km)"); b.set_ylabel("Network exchanges per frame")
    b.grid(axis="x", visible=False); b.legend(loc="upper center", ncol=1, frameon=False, fontsize=7.4)
    ps.panel_label(b, "(b) Interactivity, noise-filtered keys")
    fig.tight_layout(w_pad=2.0)
    fig.savefig(os.path.join(OUT, "fig10_pipelines.png")); plt.close(fig)

if __name__ == "__main__":
    fig6_bsc(); fig7_efficiency(); fig8_entropy(); fig9_relative_skr(); fig10_pipelines()
    print("graphs written to", OUT)
