"""Generate sensitivity.pdf and PNG preview from study/results.json."""

import json
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main() -> None:
    study_dir = Path(__file__).resolve().parent
    v9_dir = study_dir.parent
    results = json.loads((study_dir / "results.json").read_text(encoding="utf8"))
    cells = results["cells"]

    plt.rcParams.update(
        {
            "font.size": 9,
            "pdf.fonttype": 42,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.6,
        }
    )

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(6.4, 2.90), sharey=True)
    fig.subplots_adjust(left=0.11, bottom=0.18, right=0.98, top=0.73, wspace=0.11)

    series = [
        ("gaussian", "gaussian", "#174D82", "o", "-", -0.0015, "Gaussian novel, Gaussian return"),
        ("gaussian", "student_t3", "#AD4316", "s", "--", -0.0005, "Gaussian novel, Student-t3 return"),
        ("laplace", "gaussian", "#187366", "^", ":", 0.0005, "Laplace novel, Gaussian return"),
        ("laplace", "student_t3", "#71368B", "D", "-.", 0.0015, "Laplace novel, Student-t3 return"),
    ]
    budgets = [0.020, 0.035, 0.050]

    for axis, key, title in [
        (ax, "low", "Low noise (s = 0.01)"),
        (bx, "high", "High noise (s = 0.35)"),
    ]:
        axis.grid(axis="y", color=".88", linewidth=0.55)
        axis.set_axisbelow(True)
        axis.axhline(0.0, color=".35", linewidth=0.8)
        axis.tick_params(length=3)

        for novel, ret, col, marker, ls, dx, label in series:
            sub = [
                next(
                    c
                    for c in cells
                    if c["novel_dist"] == novel
                    and c["return_dist"] == ret
                    and abs(c["budget"] - b) < 1e-9
                )
                for b in budgets
            ]
            xs = np.array(budgets) + dx
            ys = np.array([c[key][0] for c in sub])
            yerr_lo = ys - np.array([c[key][1] for c in sub])
            yerr_hi = np.array([c[key][2] for c in sub]) - ys
            axis.errorbar(
                xs,
                ys,
                yerr=[yerr_lo, yerr_hi],
                color=col,
                marker=marker,
                markersize=4.2,
                linestyle=ls,
                linewidth=1.35,
                capsize=2.2,
                elinewidth=1.0,
                label=label,
            )

        axis.set(
            xlim=(0.014, 0.056),
            ylim=(-0.025, 0.029),
            xticks=budgets,
            xticklabels=["0.020", "0.035", "0.050"],
            xlabel="Target novel harm budget h",
        )
        axis.set_title(title, loc="left", fontsize=9.2)

    ax.set_ylabel("Paired MAE diff (Linear - Clip)")
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.54, 0.99),
        ncol=2,
        fontsize=8.2,
        frameon=False,
        columnspacing=1.3,
        handlelength=2.0,
        labelspacing=0.18,
    )

    out_pdf = study_dir / "figures/sensitivity.pdf"
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_pdf, metadata={"CreationDate": None, "ModDate": None})
    paper_dir = v9_dir / "paper"
    if paper_dir.is_dir():
        shutil.copyfile(out_pdf, paper_dir / "sensitivity.pdf")

    review_dir = v9_dir / "review"
    if review_dir.is_dir():
        preview = review_dir / "sensitivity-preview.png"
        fig.savefig(preview, dpi=150)
    print(f"Wrote {out_pdf}")


if __name__ == "__main__":
    main()
