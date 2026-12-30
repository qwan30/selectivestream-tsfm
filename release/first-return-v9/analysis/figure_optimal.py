"""Generate optimal-rule.pdf from optimal_rule.json."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main() -> None:
    root = Path(__file__).resolve().parent
    data = json.loads((root / "optimal_rule.json").read_text(encoding="utf-8"))

    plt.rcParams.update(
        {
            "font.size": 9,
            "pdf.fonttype": 42,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.6,
        }
    )

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(6.4, 2.55))
    fig.subplots_adjust(left=0.105, bottom=0.21, right=0.975, top=0.87, wspace=0.38)
    blue, red, purple, dark, teal = "#174D82", "#AD4316", "#71368B", "#292838", "#187366"

    for axis in (ax, bx):
        axis.grid(axis="y", color=".88", linewidth=0.55)
        axis.set_axisbelow(True)
        axis.tick_params(length=3)

    m = np.asarray(data["m_grid"])
    c_exact = data["c_exact"]
    alpha_exact = data["alpha_exact"]

    ax.plot(m, np.minimum(m, c_exact), color=blue, lw=1.6, label="Clipping")
    ax.plot(m, alpha_exact * m, color=red, lw=1.6, ls="--", label="Linear")
    style_map = [
        ("0.010000", teal, ":", "Optimum (s=0.01)"),
        ("0.087473", purple, "-.", "Optimum (s=0.0875)"),
        ("0.350000", dark, (0, (3, 1.2, 1, 1.2)), "Optimum (s=0.35)"),
    ]
    for key, col, ls, label in style_map:
        d_m = np.asarray(data["profiles"][key]["d_m"])
        ax.plot(m, d_m, color=col, lw=1.35, ls=ls, label=label)

    ax.set(
        xlim=(0.0, 1.5),
        ylim=(0.0, 1.42),
        xticks=[0.0, 0.5, 1.0, 1.5],
        yticks=[0.0, 0.4, 0.8, 1.2],
        xlabel="Historical magnitude m",
        ylabel="Action d(m)",
    )
    ax.set_title("Exact-history actions", loc="left", fontsize=10)
    ax.legend(
        loc="upper left",
        fontsize=8.0,
        frameon=False,
        borderaxespad=0.15,
        handlelength=1.5,
        labelspacing=0.14,
    )

    curve = data["curve"]
    s_vals = np.array([0.0] + [row["s"] for row in curve])
    mae_s0_clip = data["mae_s0_clip"]
    mae_s0_lin = data["mae_s0_linear"]
    ex_clip = np.array([0.0] + [row["excess_clip"] for row in curve])
    ex_lin = np.array([mae_s0_lin - mae_s0_clip] + [row["excess_linear"] for row in curve])

    cross_row = min(curve, key=lambda r: abs(r["linear_minus_clip"]))
    s_star = 0.08747344257535218
    star_row = [r for r in data["reported"] if abs(r["s"] - s_star) < 1e-6][0]

    bx.plot(s_vals, ex_clip, color=blue, lw=1.6, label="Clipping - optimum")
    bx.plot(s_vals, ex_lin, color=red, lw=1.6, ls="--", label="Linear - optimum")
    bx.scatter([s_star], [star_row["excess_clip"]], color=dark, s=18, zorder=4)
    bx.annotate(
        f"s* = 0.0875\n(+{star_row['excess_clip']:.4f})",
        xy=(s_star, star_row["excess_clip"]),
        xytext=(0.145, 0.0082),
        fontsize=8.5,
        arrowprops={"arrowstyle": "-", "color": ".4", "lw": 0.7},
    )
    bx.set(
        xlim=(0.0, 0.35),
        ylim=(-0.001, 0.033),
        xticks=[0.0, 0.1, 0.2, 0.3],
        yticks=[0.0, 0.01, 0.02, 0.03],
        xlabel="Return noise SD s",
        ylabel="Excess MAE over optimum",
    )
    bx.set_title("Suboptimality relative to optimum", loc="left", fontsize=10)
    bx.legend(
        loc="upper right",
        fontsize=8.5,
        frameon=False,
        borderaxespad=0.15,
        handlelength=1.9,
        labelspacing=0.2,
    )

    out_pdf = root.parent / "paper/optimal-rule.pdf"
    fig.savefig(out_pdf, metadata={"CreationDate": None, "ModDate": None})
    print(f"Wrote {out_pdf}")


if __name__ == "__main__":
    main()
