"""Regenerate the exploratory figure from the numerical snapshot and the closed-form noise curve."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.special import erf

data = json.loads(Path("population.json").read_text())
plt.rcParams.update(
    {
        "font.size": 9,
        "pdf.fonttype": 42,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.6,
    }
)
fig, (ax, bx) = plt.subplots(1, 2, figsize=(6.4, 2.48))
fig.subplots_adjust(left=0.104, bottom=0.22, right=0.975, top=0.87, wspace=0.38)
blue, red, green = "#174D82", "#AD4316", "#187366"
for axis in (ax, bx):
    axis.grid(axis="y", color=".88", linewidth=0.55)
    axis.set_axisbelow(True)
    axis.tick_params(length=3)
known = json.loads(Path("decisions.json").read_text())
x = np.linspace(0, 1.5, 301)
ax.plot(
    x,
    np.minimum(x, known["known"]["clip"]["cap"]),
    color=blue,
    lw=1.6,
    label="Clipping",
)
ax.plot(
    x, x * known["known"]["linear"]["slope"], color=red, lw=1.6, ls="--", label="Linear"
)
ax.plot(
    x,
    np.minimum(0.82 * x, known["known"]["hybrid"]["cap"]),
    color="#71368b",
    lw=1.3,
    ls=":",
    label="Clipped shrinkage",
)
ax.stairs(
    known["known_bins"]["4"]["steps"],
    np.linspace(0, 1.5, 5),
    baseline=None,
    color=green,
    lw=1.3,
    ls="-.",
    label="Four bins",
)
ax.set(
    xlim=(0, 1.5),
    ylim=(0, 1.25),
    xticks=[0, 0.5, 1, 1.5],
    xlabel="Measured magnitude",
    ylabel="Step size",
)
ax.set_title("Noisy history", loc="left", fontsize=10)
ax.legend(
    loc="upper left",
    fontsize=8,
    frameon=False,
    borderaxespad=0.1,
    handlelength=2.1,
    labelspacing=0.2,
)


def gap(s):
    def area(y):
        return 0.5 * (y * y + s * s) * erf(y / (s * np.sqrt(2))) + s * y * np.exp(
            -0.5 * (y / s) ** 2
        ) / np.sqrt(2 * np.pi)

    c = data["oracle"]["cap"]
    u = 1.5 * (1 - data["oracle"]["alpha"])
    return area(u) / u - (area(1.5 - c) + c * s * np.sqrt(2 / np.pi)) / 1.5


crossing = data["crossing_exact_history"]
np.testing.assert_allclose(gap(crossing), 0, atol=1e-9)
s = np.linspace(1e-8, 0.2, 401)
for key, v in [("oracle", s[0]), ("target_anchor", np.hypot(0.15, 0.25 / np.sqrt(12)))]:
    np.testing.assert_allclose(
        gap(v), data[key]["linear"] - data[key]["clip"], atol=1e-8
    )
bx.axhline(0, c=".3", lw=0.7)
bx.plot(s, gap(s), lw=1.7, color="#292838")
bx.scatter([crossing], [0], color="#292838", s=16, zorder=4)
bx.text(0.096, 0.002, "0.0875", fontsize=8)
bx.text(0.063, 0.021, "Clipping better", color=blue)
bx.text(0.014, -0.017, "Linear better", color=red)
bx.set(
    xlim=(0, 0.2),
    ylim=(-0.022, 0.034),
    yticks=[-0.02, 0, 0.02],
    xticks=[0, 0.05, 0.1, 0.15, 0.2],
    xlabel="Return noise SD",
    ylabel="MAE (linear − clipping)",
)
bx.set_title("Exact history", loc="left", fontsize=10)
fig.savefig("../paper/noise.pdf", metadata={"CreationDate": None, "ModDate": None})
