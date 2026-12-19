"""Plot Na-22 and Co-60 MCA8000D spectra on one graph, in keV, and save as SVG.

Energy calibration: one point, E = 511 keV * channel / (channel of the Na-22
annihilation peak), i.e. linear through zero.

Usage:
    python plot_Na22_Co60_spectra.py det_2_all.mcs cobalt.mca
"""
import sys
import numpy as np
import matplotlib.pyplot as plt

NA_FILE = sys.argv[1] if len(sys.argv) > 1 else "Na_spectra.mcs"   # Na-22
CO_FILE = sys.argv[2] if len(sys.argv) > 2 else "cobalt_spectra.mca"      # Co-60
OUT_FILE = "Na22_Co60_spectra_keV.svg"
SIGMA = 15          # Gaussian smoothing width in channels (larger = smoother)
FIRST_CHANNEL = 96  # channels below this are empty (below threshold)
E_REF = 511.0       # keV, Na-22 annihilation line
REF_WINDOW = (1500, 2300)  # channel range searched for the 511 keV peak


def read_mca(path):
    """Return (counts per channel, live time in s) from an Amptek .mca/.mcs file."""
    lines = open(path, encoding="latin-1").read().splitlines()
    i0 = lines.index("<<DATA>>")
    i1 = lines.index("<<END>>")
    live_time = float([l for l in lines if l.startswith("LIVE_TIME")][0].split("-")[1])
    counts = np.array([int(x) for x in lines[i0 + 1:i1]], dtype=float)
    return counts, live_time


def smooth(y, sigma):
    """Area-preserving Gaussian smoothing."""
    k = np.arange(-4 * sigma, 4 * sigma + 1)
    g = np.exp(-0.5 * (k / sigma) ** 2)
    g /= g.sum()
    return np.convolve(y, g, mode="same")


def peak_channel(y, lo, hi):
    m = (ch > lo) & (ch < hi)
    return int(ch[m][np.argmax(y[m])])


na, lt_na = read_mca(NA_FILE)
co, lt_co = read_mca(CO_FILE)
ch = np.arange(len(na))

# Smooth, then normalise by live time -> counts / s / channel
rate_na = smooth(na, SIGMA) / lt_na
rate_co = smooth(co, SIGMA) / lt_co

# One-point calibration on the Na-22 511 keV peak
ch_511 = peak_channel(rate_na, *REF_WINDOW)
kev_per_ch = E_REF / ch_511
energy = ch * kev_per_ch
print(f"511 keV peak at channel {ch_511}; {kev_per_ch:.4f} keV/channel")
for name, y, windows in [("Na-22", rate_na, [(1500, 2300), (4000, 4800)]),
                         ("Co-60", rate_co, [(3800, 4300), (4400, 5000)])]:
    for lo, hi in windows:
        c = peak_channel(y, lo, hi)
        print(f"{name}: peak at channel {c} -> {c * kev_per_ch:.0f} keV")

# Rate per keV instead of per channel
dens_na = rate_na / kev_per_ch
dens_co = rate_co / kev_per_ch

plt.rcParams.update({
    "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
    "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlelocation": "left", "legend.frameon": False,
    "svg.fonttype": "path",
})

fig, ax = plt.subplots(figsize=(3.4, 2.5))  # PRL single column (8.6 cm)
for y, color, label in [(dens_co, "#C0392B", r"$^{60}$Co"),
                        (dens_na, "#1F4E9E", r"$^{22}$Na")]:
    y_plot = np.where((ch >= FIRST_CHANNEL) & (y > 0), y, np.nan)  # log axis can't show 0
    ax.plot(energy, y_plot, lw=1.2, color=color, label=label)

ax.set_yscale("log")
ax.set_xlim(0, energy[-1])
ax.set_ylim(1e-4 / kev_per_ch, 1.0 / kev_per_ch)
ax.set_xlabel("Energy (keV)")
ax.set_ylabel("Count rate (counts s$^{-1}$ keV$^{-1}$)")
ax.legend(loc="upper right")

fig.savefig(OUT_FILE, bbox_inches="tight")
print(f"saved {OUT_FILE}")
