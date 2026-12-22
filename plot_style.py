"""Shared plotting style: serif text, a small muted palette and light grids."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

COLORS = {
    "Cascade": "#C55A11",          # burnt orange
    "Blind LDPC": "#7F7F7F",       # grey
    "LDPC-RA": "#8064A2",          # muted purple
    "RASB w/o mapping": "#5B9BD5", # light blue
    "RASB": "#1F4E79",             # navy (proposed method)
    "Oracle (bound)": "#000000",
}
MARKERS = {"Cascade": "o", "Blind LDPC": "^", "LDPC-RA": "v",
           "RASB w/o mapping": "D", "RASB": "s", "Oracle (bound)": None}

def apply():
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 9, "axes.titlesize": 9.5, "axes.labelsize": 9.5,
        "legend.fontsize": 8, "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
        "axes.edgecolor": "#444444", "axes.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": "#E3E3E3", "grid.linewidth": 0.6,
        "lines.linewidth": 1.6, "lines.markersize": 5,
        "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
    })

def style(name):
    st = dict(color=COLORS[name], marker=MARKERS[name], label=name)
    if name == "Oracle (bound)":
        st.update(ls="--", lw=1.1)
    if name == "RASB":
        st.update(lw=2.1, zorder=5)
    return st

def panel_label(ax, text):
    ax.text(0.0, 1.04, text, transform=ax.transAxes, fontsize=9.5,
            fontweight="bold", ha="left", va="bottom")
