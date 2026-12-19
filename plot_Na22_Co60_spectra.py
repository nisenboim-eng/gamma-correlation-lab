"""Plot Na-22 and Co-60 MCA8000D spectra on one graph, in keV, and save as SVG.

Style matches the angular-correlation figure (classic matplotlib look:
boxed axes, dotted grid, framed legend, units in square brackets).

Energy calibration: one point, E = 511 keV * channel / (channel of the Na-22
annihilation peak), i.e. linear through zero.

Usage:
    python plot_Na22_Co60_spectra.py det_2_all.mcs cobalt.mca
"""
import sys
import numpy as np
import matplotlib.pyplot as plt

NA_FILE = sys.argv[1] if len(sys.argv) > 1 else "det_2_all.mcs"   # Na-22
CO_FILE = sys.argv[2] if len(sys.argv) > 2 else "cobalt.mca"      # Co-60
OUT_FILE = "Na22_Co60_spectra_keV.pdf"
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

# y axis: count rate in each channel (counts/sec), not divided by keV
dens_na = rate_na
dens_co = rate_co

# ---- style: classic matplotlib, as in the angular-correlation figure ----
plt.style.use("classic")
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "mathtext.fontset": "dejavusans",
    "font.size": 12,
    "axes.grid": True,
    "grid.linestyle": ":",
    "grid.color": "black",
    "grid.linewidth": 0.5,
    "legend.fancybox": False,
    "legend.numpoints": 1,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
    "svg.fonttype": "path",
})

fig, ax = plt.subplots(figsize=(6.4, 4.8))
ax.plot(energy, np.where((ch >= FIRST_CHANNEL) & (dens_co > 0), dens_co, np.nan),
        color="blue", lw=2, alpha=0.9, label=r"$^{60}$Co")
ax.plot(energy, np.where((ch >= FIRST_CHANNEL) & (dens_na > 0), dens_na, np.nan),
        color="green", lw=2, alpha=0.7, label=r"$^{22}$Na")

ax.set_yscale("log")
ax.set_xlim(0, 2300)
ax.set_ylim(3e-4, 1)
ax.set_xlabel("Energy [keV]")
ax.set_ylabel("Rate [counts/sec]")
ax.legend(loc="upper right", fontsize=12)

fig.savefig(OUT_FILE, bbox_inches="tight")
print(f"saved {OUT_FILE}")
