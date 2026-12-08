"""Grafiklerin ortak görünümü (renkler, yazı tipi, ızgara)."""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"
NEUTRAL = "#f0efec"

# Kategorik renkler sabit sırayla; her ajan her grafikte aynı rengi taşır.
AGENT_COLORS = {
    "random": "#2a78d6",
    "hunt_target": "#eb6834",
    "hunt_target_parity": "#1baf7a",
    "hunt_target_plus": "#eda100",
    "probabilistic": "#7b4fd6",
    "oracle": "#e87ba4",
    "datagenetics": "#5d6b7c",
}
AGENT_LABELS = {
    "random": "Rastgele",
    "hunt_target": "Hunt-target (klasik)",
    "hunt_target_parity": "Hunt-target + dama",
    "hunt_target_plus": "Hunt-target + dama + batan gemi",
    "probabilistic": "Olasılıksal (CSP)",
    "oracle": "Oracle (üst sınır)",
    "datagenetics": "DataGenetics yoğunluğu",
}

# Sıralı (sequential) mavi rampa: açık = düşük olasılık, koyu = yüksek.
BLUE_RAMP = ["#f4f8fd", "#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#2a78d6", "#1c5cab", "#104281", "#0d366b"]


def apply_style() -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Segoe UI", "Helvetica Neue", "Arial", "DejaVu Sans"],
        "font.size": 10,
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "axes.edgecolor": AXIS,
        "axes.labelcolor": INK_2,
        "axes.titlecolor": INK,
        "axes.titlesize": 11,
        "axes.titleweight": "semibold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.6,
        "grid.linestyle": "-",
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelcolor": INK_2,
        "ytick.labelcolor": INK_2,
        "legend.frameon": False,
        "legend.labelcolor": INK_2,
    })
