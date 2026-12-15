"""Render empirical tables and vector figures from verified result artifacts without model inference."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
OUTPUT = HERE

BLUE = "#265672"
RUST = "#943d26"
GREEN = "#2e6f40"


def read(relative):
    return json.loads((RESULTS / relative).read_text(encoding="utf-8"))


def write(stem, text):
    (OUTPUT / f"{stem}.tex").write_text(text.strip() + "\n", encoding="utf-8")


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def fmt_signed(value, digits=3):
    rounded = round(value, digits)
    if rounded == 0:
        rounded = 0.0
    return f"{rounded:+.{digits}f}"


def table(headers, rows, caption, label=None, colsep=None, size=r"\small"):
    cols = "l" + "r" * (len(headers) - 1)
    open_block = r"\begin{table}[tbp]\centering" + size
    if colsep is not None:
        open_block += rf"\setlength{{\tabcolsep}}{{{colsep}pt}}"
    lines = [open_block, r"\begin{tabular}{" + cols + "}",
             r"\toprule", " & ".join(headers) + r" \\", r"\midrule"]
    for row in rows:
        if isinstance(row, str):
            lines.append(row)
            continue
        if len(row) != len(headers):
            raise ValueError(row)
        lines.append(" & ".join(row) + r" \\")
    cap = r"\caption{" + caption + (rf"\label{{{label}}}" if label else "") + "}"
    lines.extend([r"\bottomrule\end{tabular}", cap, r"\end{table}"])
    return "\n".join(lines)


def interval(result, digits=4):
    low, high = result["ci95"]
    return f"{fmt_signed(result['delta'], digits)} [{fmt_signed(low, digits)}, {fmt_signed(high, digits)}]"


def plot_selection():
    with (RESULTS / "kd-scale-v1/selection.csv").open(encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    scales = [float(r["scale"]) for r in rows]
    fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.45), constrained_layout=True)
    for ax, prefix, color, title in zip(axes, ("return", "novel"), (BLUE, RUST),
                                        ("Returning regime (ABA)", "Novel regime (ABC)"), strict=True):
        ax.set_title(title, loc="left", fontsize=10.5)
        ax.plot(scales, [float(r[prefix + "_delta"]) for r in rows], color=color, lw=1.7)
        ax.fill_between(scales, [float(r[prefix + "_lower"]) for r in rows],
                        [float(r[prefix + "_upper"]) for r in rows], color=color, alpha=0.18)
        limit = -0.20 if prefix == "return" else 0.05
        ax.axhline(limit, color="#666", ls=":", lw=1.0)
        ax.axvline(0.475, color="#333", ls="--", lw=0.95)
        ax.set_xlabel("Signed correction multiplier", fontsize=9)
        ax.set_ylabel("MAE change vs. native KD", fontsize=9)
        ax.tick_params(labelsize=8.5)
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(OUTPUT / "scale-selection.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def assumptions():
    summary = read("assumptions-dev/summary.json")
    if summary["predictions_sha256"] != sha256(RESULTS / "assumptions-dev/predictions.npz"):
        raise ValueError("Assumption-sensitivity prediction digest mismatch")
    cases = [
        ("control", "Unmodified control"),
        ("phase", "3-step historical phase rotation"),
        ("duration", "36/60 slot-length reallocation"),
        ("flipped_key", "Incorrect announced return key"),
        ("missing_key", "Missing announced return key"),
    ]
    rows = []
    for key, label in cases:
        aba = summary["scores"][key]["first_ABA"]
        rows.append([
            label,
            interval(aba["kd_minus_lookup"], 4),
            fmt_signed(aba["kd"]["vs_same_method_control"]["delta"], 3),
            fmt_signed(aba["lookup"]["vs_same_method_control"]["delta"], 3),
            fmt_signed(aba["kd"]["vs_native"]["delta"], 3),
            fmt_signed(aba["lookup"]["vs_native"]["delta"], 3),
        ])
    write("assumptions", table(
        ["Perturbation", "Signed KD $-$ Lookup [95\\% CI]", "KD $\\Delta$ctrl",
         "Lkp. $\\Delta$ctrl", "KD vs. nat.", "Lkp. vs. nat."],
        rows,
        "Controlled single-assumption perturbations on 1,024 development pairs (first-return ABA MAE). "
        "Negative Signed KD $-$ Lookup values favor signed KD; $\\Delta$ctrl compares each method against its unmodified run.",
        label="tab:assumptions",
        colsep=3.5,
        size=r"\footnotesize",
    ))


def decoupled_shift():
    receipt = read("decoupled-shift-v1/receipt.json")
    for name in ("lock.json", "ablation_gate.json", "result.json"):
        if receipt["files"][name] != sha256(RESULTS / "decoupled-shift-v1" / name):
            raise ValueError(f"Digest mismatch for decoupled-shift-v1/{name}")
    ablation = read("decoupled-shift-v1/ablation_gate.json")
    result = read("decoupled-shift-v1/result.json")
    if (ablation["diagnosis_reference_sha256"] != sha256(RESULTS / "gate-followup-v1/diagnosis.json")
            or ablation["protected_path_attempts"] or receipt["protected_path_attempts"]):
        raise ValueError("Invalid ablation reference hash or protected path access")

    variants = [
        ("kd_frozen", "Ordinary KD (frozen)"),
        ("utility_frozen", "Utility BCE (frozen)"),
        ("shuffled_frozen", "Shuffled utility (frozen)"),
        ("utility_detached_pred", "Detached gate in pred."),
        ("utility_gate_decoupled_mem", "Decoupled mem. + util. gate"),
        ("decoupled_shift", "Decoupled mem. + cue gate"),
    ]
    ab_rows = []
    means = ablation["mean_by_method"]
    for key, label in variants:
        m = means[key]
        go = m["mean_gate_by_origin"]
        ab_rows.append([
            label,
            f"{m['mean_gate']:.3f}",
            f"{go['after_A3']:.3f} / {go['after_C3']:.3f}",
            f"{m['native_gap']:.3f}",
            f"{m['open_gap']:.3f}",
            f"{m['native_mae']:.3f} ({m['open_mae']:.3f})",
            f"{m['first_ABC_native_mae']:.3f}",
            f"{m['after_C3_native_mae']:.3f}",
            f"{m['memory_signed_amplitude_corr']:.3f}",
        ])
    ab_table = table(
        ["Objective variant", "Ret. $\\bar{\\sigma}$", "A3 / C3 $\\bar{\\sigma}$", "Nat. gap",
         "Open gap", "ABA (open)", "ABC", "After-C3", "Corr."],
        ab_rows,
        "Optimization root-cause ablation on the frozen pilot train/dev split (48 dev pairs, 3-seed mean; true return gap 8.131). "
        "Detaching gate gradients leaves memory collapsed, whereas decoupling memory supervision exposes a $9\\times$ post-transition "
        "After-C3 MAE penalty under utility gating that resolves under observable boundary gating.",
        label="tab:ablation",
        colsep=3.6,
    )

    methods = [
        ("ordinary_kd", "Ordinary KD ($N{=}320$)", None),
        ("posthoc_signed_kd", "Post-hoc signed KD", "posthoc_signed_kd"),
        ("decoupled_shift_local_only", "Decoupled local-only", None),
        ("decoupled_shift_gru", "Decoupled-Shift-GRU", "decoupled_shift_gru"),
        ("two_slot_lookup_fixed", "Two-slot lookup (fixed)", "two_slot_lookup_fixed"),
        ("two_slot_lookup_cal", "Two-slot lookup (cal.)", "two_slot_lookup_cal"),
        ("two_slot_lookup_full", "Two-slot lookup (full)", None),
    ]
    ds_rows = []
    for r_idx, (regime, heading) in enumerate([
        ("aligned", r"\multicolumn{7}{l}{\emph{Aligned historical slots ($\phi_k = 0$, 1,024 evaluation pairs)}} \\"),
        ("phase_jitter", r"\multicolumn{7}{l}{\emph{Phase-jittered historical slots ($\phi_k \sim \mathrm{Uniform}\{0,\dots,11\}$, 1,024 evaluation pairs)}} \\"),
    ]):
        if r_idx > 0:
            ds_rows.append(r"\midrule")
        ds_rows.append(heading)
        reg = result["regimes"][regime]
        scales = reg["locked_scales"]
        scores = reg["scores_vs_ordinary_kd"]
        gaps = reg["first_ABA_pair_gaps"]
        for key, label, skey in methods:
            if key == "ordinary_kd":
                scale_str = "--"
            elif key == "decoupled_shift_local_only":
                scale_str = "0.000"
            elif key == "two_slot_lookup_full":
                scale_str = "1.000"
            else:
                scale_str = f"{scales[skey]:.3f}"
            aba = scores[key]["first_ABA"]
            abc = scores[key]["first_ABC"]
            g = gaps[key]
            aba_diff = "--" if key == "ordinary_kd" else interval(aba, 3)
            abc_diff = "--" if key == "ordinary_kd" else interval(abc, 3)
            gap_val = 0.0 if abs(g["mean_gap"]) < 1e-6 else g["mean_gap"]
            ds_rows.append([
                label,
                scale_str,
                f"{aba['mae']:.3f}",
                aba_diff,
                f"{abc['mae']:.3f}",
                abc_diff,
                f"{gap_val:.2f} ({100.0 * g['correct_order_rate']:.0f}\\%)",
            ])
    ds_table = table(
        ["Method", "Scale", "ABA MAE", "ABA vs. KD [95\\% CI]", "ABC MAE", "ABC vs. KD [95\\% CI]", "Gap (ord.)"],
        ds_rows,
        "Single-shot evaluation on the pre-registered disjoint seed block (train 310000--310319, calibration 320000--320095, "
        "evaluation 410000--411023; 10,000 paired bootstrap draws). Negative differences indicate lower MAE than 320-pair Ordinary KD.",
        label="tab:decoupled",
        colsep=3.8,
        size=r"\footnotesize",
    )
    write("decoupled-shift", ab_table + "\n\n" + ds_table)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 2.75), constrained_layout=True)

    plot_vars = [
        ("kd_frozen", "Ordinary KD"),
        ("utility_frozen", "Utility BCE"),
        ("utility_detached_pred", "Detached gate"),
        ("utility_gate_decoupled_mem", "Decoupled + util."),
        ("decoupled_shift", "Decoupled + cue"),
    ]
    y_pos = np.arange(len(plot_vars))[::-1]
    h = 0.34
    open_gaps = [means[k]["open_gap"] for k, _ in plot_vars]
    nat_gaps = [means[k]["native_gap"] for k, _ in plot_vars]
    c3_maes = [means[k]["after_C3_native_mae"] for k, _ in plot_vars]

    ax1.barh(y_pos + h / 2, open_gaps, height=h, color=BLUE, alpha=0.28, edgecolor=BLUE, lw=0.9,
             label="Open-gate gap")
    ax1.barh(y_pos + h / 2, nat_gaps, height=h, color=BLUE, alpha=0.92,
             label="Learned-gate gap")
    ax1.barh(y_pos - h / 2, c3_maes, height=h, color=RUST, alpha=0.88,
             label="Post-transition MAE")
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([lbl for _, lbl in plot_vars], fontsize=8.5)
    ax1.set_xlabel("Simulator units (48 pilot dev pairs)", fontsize=9)
    ax1.set_title("A. Gate-collapse ablation", loc="left", fontsize=10.0)
    ax1.set_xlim(0, 1.38)
    ax1.tick_params(labelsize=8.5)
    ax1.legend(loc="center right", bbox_to_anchor=(1.0, 0.58), frameon=False,
               fontsize=8.0, handlelength=1.2, labelspacing=0.25)
    ax1.spines[["top", "right"]].set_visible(False)

    aligned_s = result["regimes"]["aligned"]["scores_vs_ordinary_kd"]
    jitter_s = result["regimes"]["phase_jitter"]["scores_vs_ordinary_kd"]
    trajectories = [
        ("ordinary_kd", "Ordinary KD", BLUE, "o", (2.89, 3.204, "left", "center")),
        ("posthoc_signed_kd", "Signed KD", BLUE, "s", (2.74, 3.253, "left", "center")),
        ("decoupled_shift_gru", "Decoupled-Shift", BLUE, "D", (3.54, 3.018, "left", "bottom")),
        ("two_slot_lookup_fixed", "Lookup (0.10)", RUST, "^", (3.55, 2.942, "right", "center")),
        ("two_slot_lookup_cal", "Lookup (cal.)", RUST, "v", (2.51, 3.092, "left", "top")),
    ]
    for key, label, color, marker, (tx, ty, ha, va) in trajectories:
        x0 = aligned_s[key]["first_ABA"]["mae"]
        y0 = aligned_s[key]["first_ABC"]["mae"]
        x1 = jitter_s[key]["first_ABA"]["mae"]
        y1 = jitter_s[key]["first_ABC"]["mae"]
        ax2.annotate("", xy=(x1, y1), xytext=(x0, y0),
                     arrowprops=dict(arrowstyle="->", color=color, lw=1.2, shrinkA=4, shrinkB=4))
        ax2.plot(x0, y0, marker=marker, color=color, ms=5.8, linestyle="None")
        ax2.plot(x1, y1, marker=marker, mfc="white", mec=color, mew=1.3, ms=5.8, linestyle="None")
        ax2.text(tx, ty, label, fontsize=8.2, color=color, ha=ha, va=va)

    loc_x = aligned_s["decoupled_shift_local_only"]["first_ABA"]["mae"]
    loc_y = aligned_s["decoupled_shift_local_only"]["first_ABC"]["mae"]
    ax2.plot(loc_x, loc_y, marker="X", color="#444", ms=6.0, linestyle="None")
    ax2.text(loc_x, 2.898, "Local-only", fontsize=8.2, color="#444", ha="center", va="center")

    ax2.plot([], [], marker="o", color="#555", ms=5.2, ls="None", label="Aligned")
    ax2.plot([], [], marker="o", mfc="white", mec="#555", mew=1.3, ms=5.2, ls="None", label="Phase jitter")
    ax2.set_xlim(2.47, 4.18)
    ax2.set_ylim(2.875, 3.29)
    ax2.set_xlabel("First-return ABA MAE", fontsize=9)
    ax2.set_ylabel("Novel-regime ABC MAE", fontsize=9)
    ax2.set_title("B. Phase-drift trade-off", loc="left", fontsize=10.0)
    ax2.tick_params(labelsize=8.5)
    ax2.legend(loc="upper right", frameon=False, fontsize=8.0, handletextpad=0.3)
    ax2.spines[["top", "right"]].set_visible(False)

    fig.savefig(OUTPUT / "mechanism-and-phase.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def colab_ultra():
    for folder in ("lora-h100-v1", "colab-ultra-v1"):
        rec = read(f"{folder}/receipt.json")
        if rec["protected_path_attempts"]:
            raise ValueError(f"Protected path access in {folder}")
        for name, digest_hex in rec["files"].items():
            if digest_hex != sha256(RESULTS / folder / name):
                raise ValueError(f"Digest mismatch for {folder}/{name}")
    cross = read("colab-ultra-v1/windows_vs_colab_tirex2.json")
    if (cross["colab_linux_bs512"]["scores"]["prediction_sha256"] != sha256(RESULTS / "benchmark-gift/TiRex-2-Zeroshot.npz")
            or cross["colab_linux_bs512"]["scores"]["public_reference_sha256"] != sha256(HERE.parent / "references/gift/TiRex-2-Zeroshot.csv")):
        raise ValueError("Cross-platform TiRex-2 receipt mismatch")

    teacher = read("colab-ultra-v1/teacher_comparison.json")
    result = read("colab-ultra-v1/result.json")

    regime_labels = [
        ("aligned", "Aligned cosine ($\\phi_k = 0$)"),
        ("phase_jitter", "Phase-jittered cosine ($\\phi_k \\sim \\mathrm{U}\\{0..11\\}$)"),
        ("bursty_duty", "Bursty duty ($\\max(0,\\cos)^4$ + jitter)"),
    ]
    t_rows = []
    for key, rlabel in regime_labels:
        zs = teacher[key]["cal_zeroshot"]
        lo = teacher[key]["cal_lora"]
        t_rows.append([
            rlabel,
            f"{zs['first_ABA_long_mae']:.3f} $\\to$ {lo['first_ABA_long_mae']:.3f}",
            f"{zs['mean_pair_gap']:.2f} $\\to$ {lo['mean_pair_gap']:.2f}",
            f"{100.0 * zs['pair_order_accuracy']:.1f}\\% $\\to$ {100.0 * lo['pair_order_accuracy']:.1f}\\%",
            f"{zs['shift_signed_amplitude_corr']:.3f} $\\to$ {lo['shift_signed_amplitude_corr']:.3f}",
        ])
    t_table = table(
        ["Regime (1,024 cal. pairs)", "ABA MAE (ZS $\\to$ LoRA)", "Pair gap", "Order rate", "Shift corr. $r$"],
        t_rows,
        "Calibration-split comparison (seeds 720000--721023) of frozen zero-shot Chronos-2 versus 800-step causal "
        "LoRA Chronos-2 adapted strictly on 1,280 training pairs (seeds 710000--711279).",
        label="tab:teacher_lora",
        colsep=4.2,
        size=r"\footnotesize",
    )

    methods = [
        ("local_only", "Local-only ($\\alpha{=}0$)", None),
        ("ordinary_kd_s12", "Ordinary KD ($S{=}12$)", None),
        ("zs_decoupled_shift_s12", "ZS Decoupled ($S{=}12$)", "zs_decoupled_shift_s12"),
        ("lora_decoupled_shift_s12", "LoRA Decoupled ($S{=}12$)", "lora_decoupled_shift_s12"),
        ("lora_decoupled_shift_s4", "LoRA Decoupled ($S{=}4$)", "lora_decoupled_shift_s4"),
        ("two_slot_lookup_fixed", "Lookup ($\\beta{=}0.10$)", "two_slot_lookup_fixed"),
        ("two_slot_lookup_cal", "Lookup (cal.)", "two_slot_lookup_cal"),
        ("two_slot_lookup_full", "Lookup ($\\beta{=}1.00$)", None),
    ]
    u_rows = []
    for r_idx, (regime, rtitle) in enumerate([
        ("aligned", "Aligned cosine ($\\phi_k = 0$)"),
        ("phase_jitter", "Phase-jittered cosine ($\\phi_k \\sim \\mathrm{Uniform}\\{0,\\dots,11\\}$)"),
        ("bursty_duty", "Bursty duty ($w^{\\mathrm{burst}}_j = \\max(0,\\cos(2\\pi j/12))^4$ + phase jitter)"),
    ]):
        if r_idx > 0:
            u_rows.append(r"\midrule")
        reg = result["regimes"][regime]
        scales = reg["locked_scales"]
        scores = reg["scores_vs_local_only"]
        gaps = reg["first_ABA_pair_gaps"]
        gates = reg["gates_vs_local_only"]
        loc_abc = scores["local_only"]["first_ABC"]["mae"]
        u_rows.append(
            rf"\multicolumn{{7}}{{l}}{{\emph{{{rtitle}; 2,048 eval pairs, local-only ABC MAE {loc_abc:.3f}}}}} \\"
        )
        for key, label, skey in methods:
            if key == "local_only":
                scale_str = "0.000"
            elif key in ("ordinary_kd_s12", "two_slot_lookup_full"):
                scale_str = "1.000"
            else:
                scale_str = f"{scales[skey]:.3f}"
            aba = scores[key]["first_ABA"]
            abc = scores[key]["first_ABC"]
            g = gaps[key]
            gap_val = 0.0 if abs(g["mean_gap"]) < 1e-6 else g["mean_gap"]
            aba_diff = "--" if key == "local_only" else interval(aba, 3)
            abc_diff = "--" if key == "local_only" else interval(abc, 3)
            if key == "local_only":
                verdict = "Base"
            elif key == "two_slot_lookup_full":
                verdict = "Ref."
            else:
                verdict = "Pass" if gates[key]["joint_pass"] else "Fail"
            u_rows.append([
                label,
                scale_str,
                f"{aba['mae']:.3f} ({aba['seed_mae_sd']:.3f})",
                aba_diff,
                abc_diff,
                f"{gap_val:.2f} ({100.0 * g['order_accuracy']:.0f}\\%)",
                verdict,
            ])
    u_table = table(
        ["Method", "Scale", "ABA (SD)", "ABA $\\Delta$loc [95\\% CI]",
         "ABC $\\Delta$loc [95\\% CI]", "Gap (ord.)", "Gate"],
        u_rows,
        "Whole-system comparison with a separate fit per waveform, distinct neural and lookup anchors, and 20 seeds (101--120). Each waveform uses 2,048 evaluation pairs (seeds 810000--812047) "
        "with pointwise 99\\% upper-bound calibration ($\\le +0.045$ on 1,024 cal. pairs). Pass requires ABA $\\Delta$loc $\\le -0.20$ "
        "(negative upper CI and all seed effects negative) and ABC 95\\% upper CI $\\le +0.050$.",
        label="tab:colab_ultra",
        colsep=3.1,
        size=r"\footnotesize",
    )
    write("colab-ultra", t_table + "\n\n" + u_table)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 2.65), constrained_layout=True)

    r_keys = ["aligned", "phase_jitter", "bursty_duty"]
    r_names = ["Aligned", "Phase\njitter", "Bursty\nduty"]
    y_pos = np.arange(len(r_keys))[::-1]
    h = 0.34
    zs_mae = [teacher[k]["cal_zeroshot"]["first_ABA_long_mae"] for k in r_keys]
    lo_mae = [teacher[k]["cal_lora"]["first_ABA_long_mae"] for k in r_keys]
    zs_r = [teacher[k]["cal_zeroshot"]["shift_signed_amplitude_corr"] for k in r_keys]
    lo_r = [teacher[k]["cal_lora"]["shift_signed_amplitude_corr"] for k in r_keys]

    ax1.barh(y_pos + h / 2, zs_mae, height=h, color=RUST, alpha=0.86, label="Zero-shot teacher")
    ax1.barh(y_pos - h / 2, lo_mae, height=h, color=GREEN, alpha=0.90, label="800-step LoRA")
    for idx_y, yv in enumerate(y_pos):
        ax1.text(zs_mae[idx_y] + 0.07, yv + h / 2, f"r={zs_r[idx_y]:.2f}", fontsize=8.0,
                 va="center", ha="left", color=RUST)
        ax1.text(lo_mae[idx_y] + 0.07, yv - h / 2, f"r={lo_r[idx_y]:.3f}", fontsize=8.0,
                 va="center", ha="left", color=GREEN)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(r_names, fontsize=8.5)
    ax1.set_xlim(0, 4.95)
    ax1.set_ylim(-0.92, 2.52)
    ax1.set_xlabel("Teacher cal. first-return ABA MAE", fontsize=9)
    ax1.set_title("A. Causal LoRA teacher (1,024 pairs)", loc="left", fontsize=10.0)
    ax1.tick_params(labelsize=8.5)
    ax1.legend(loc="lower right", frameon=False, fontsize=8.0, handlelength=1.2, labelspacing=0.22)
    ax1.spines[["top", "right"]].set_visible(False)

    ax2.axhline(0.050, color=RUST, ls="--", lw=1.0)
    ax2.axvline(-0.200, color="#666", ls=":", lw=1.0)
    ax2.text(-0.675, 0.0512, "Novel safety cap (+0.05)", fontsize=8.0, color=RUST, va="bottom", ha="left")
    ax2.text(-0.192, 0.0415, "Return\ntarget", fontsize=8.0, color="#555", va="top", ha="left")

    series = [
        ("lora_decoupled_shift_s4", "LoRA S=4", GREEN, "-"),
        ("two_slot_lookup_cal", "Lookup (cal.)", RUST, "--"),
        ("zs_decoupled_shift_s12", "ZS S=12", BLUE, "-."),
    ]
    r_markers = [("aligned", "o"), ("phase_jitter", "s"), ("bursty_duty", "^")]
    for mkey, mlabel, col, ls in series:
        xs = [result["regimes"][rk]["scores_vs_local_only"][mkey]["first_ABA"]["delta"] for rk, _ in r_markers]
        ys = [result["regimes"][rk]["scores_vs_local_only"][mkey]["first_ABC"]["delta"] for rk, _ in r_markers]
        ax2.plot(xs, ys, color=col, ls=ls, lw=1.15, alpha=0.8)
        for (rk, mk), xv, yv in zip(r_markers, xs, ys, strict=True):
            ax2.plot(xv, yv, marker=mk, color=col, ms=5.6, ls="None")

    ax2.text(-0.665, 0.0415, "LoRA S=4", fontsize=8.2, color=GREEN, ha="left", va="bottom")
    ax2.text(-0.455, 0.0355, "Lookup (cal.)", fontsize=8.2, color=RUST, ha="center", va="bottom")
    ax2.text(-0.312, 0.0172, "ZS S=12", fontsize=8.2, color=BLUE, ha="right", va="top")

    for rk_lbl, mk in [("Aligned", "o"), ("Jitter", "s"), ("Bursty", "^")]:
        ax2.plot([], [], marker=mk, color="#444", ms=5.0, ls="None", label=rk_lbl)
    ax2.set_xlim(-0.69, -0.01)
    ax2.set_ylim(-0.002, 0.059)
    ax2.set_xlabel("ABA MAE change vs. local-only", fontsize=9)
    ax2.set_ylabel("ABC MAE change vs. local-only", fontsize=9)
    ax2.set_title("B. Within-shape trade-off (2,048 pairs)", loc="left", fontsize=10.0)
    ax2.tick_params(labelsize=8.5)
    ax2.legend(loc="lower left", frameon=False, fontsize=8.0, handletextpad=0.3, labelspacing=0.22)
    ax2.spines[["top", "right"]].set_visible(False)

    fig.savefig(OUTPUT / "lora-ultra-regimes.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def source_pilot():
    run = RESULTS / "first-return-transfer-v2/pilot-20261208"
    snapshot = json.loads((run / "metrics.json").read_text(encoding="utf-8"))
    if sha256(run / "cloud/predictions.csv") != snapshot["predictions_sha256"]:
        raise ValueError("Source pilot metrics belong to a different prediction artifact")
    metrics, scales = snapshot["metrics"], snapshot["scales"]
    best = snapshot["selected_cheap"]
    if best != "sign" or snapshot["expand"]:
        raise ValueError("Revisit the source-pilot interpretation for this snapshot")
    def ci(stat):
        return f"{stat['mean']:+.3f} [{stat['lower95']:+.3f}, {stat['upper95']:+.3f}]"
    names = {"anchor": "Maintenance mean", "sign": "Tag sign", "mean": "Tag mean",
             "matched": "Cosine filter", "kd": "Distilled student", "direct": "Direct student"}
    rows = []
    for key, label in names.items():
        m = metrics[key]
        rows.append([label, f"{scales.get(key, 0):.3f}", f"{m['aba']:.3f}", f"{m['abc']:.3f}",
                     ci(m["abc_vs_anchor"]) if key != "anchor" else "---"])
    main = table(["Method", "Scale", "ABA", "ABC", r"$\Delta$ABC vs.\ mean [95\% CI]"], rows,
                 "First forecast on 256 independent source-development pairs. All corrections use the same "
                 "maintenance mean. Scales were fixed on a separate set of 256 pairs.",
                 label="tab:sourcepilot", size=r"\footnotesize")
    kd = metrics["kd"]
    delta = kd["aba_vs_sign"]
    write("pilot-abstract", f"With a common maintenance anchor and a shorter training budget on two cosine sources, "
          f"a sign-only rule achieved lower return MAE than the distilled student by {delta['mean']:.3f} "
          f"(95\\% interval {delta['lower95']:.3f} to {delta['upper95']:.3f}) on 256 separate development pairs.")
    diagnostic = json.loads((run / "mechanism/metrics.json").read_text(encoding="utf-8"))
    orders = diagnostic["same_sign"]
    write("ordering-diagnostic",
          "In a separate source diagnostic, we reflected one member's deviations in 256 pairs "
          "so the cued historical loads had the same sign and different magnitudes. With half "
          f"credit for ties, sign ordered {100*orders['sign']['order_half_credit_ties']:.1f}\\% "
          f"correctly, tag mean {100*orders['mean']['order_half_credit_ties']:.1f}\\% and the "
          f"distilled student {100*orders['kd']['order_half_credit_ties']:.1f}\\%. Ordering "
          "measures discrimination between magnitudes. The risk-calibrated MAE comparison "
          "also depends on how far each forecast moves.")
    noise = diagnostic["after_three_mae"]
    write("source-pilot", "\n\n".join([
        "A sign-only rule can exploit opposite-sign pairing. We tested this explanation on aligned and "
        "phase-jittered cosine streams using one shared 200-step LoRA teacher, 320 training pairs per source, "
        "and three stride-4 students trained for 12 epochs each. The direct-control students used the same "
        "architecture and optimizer budget, with observed ABA training labels for the shift and a recent-mean "
        "auxiliary target for the local head. All methods added a correction to the mean of the final 12 "
        "maintenance observations. The sign rule adds a constant with the sign of the cued tag's historical "
        "mean deviation from 8. Selection used 128 pairs per source to minimize ABA error among 81 scales "
        "whose pointwise bootstrap 99\\% upper bound on ABC harm was at most 0.045. We locked the scales "
        "and the simple comparator with lowest eligible ABA error before the independent readout "
        "(128 further pairs per source). Bootstrap intervals use 10,000 paired draws stratified by source "
        "and condition on the three fitted students.", main,
        f"The sign rule was selected at scale {scales['sign']:.3f}. Distilled student minus sign rule was "
        f"{ci(delta)} on ABA and {ci(kd['abc_vs_sign'])} on ABC. The prespecified expansion rule required "
        "at least 0.05 lower ABA MAE for the student at comparable novel-load risk. The observed difference "
        "favored the rule for all three seeds, so we ended the scaling experiment before testing a held-out "
        "waveform. This comparison estimates the performance of the shorter training recipe on the two "
        "source shapes. Figure~\\ref{fig:sourcepilot} shows how the operating points were selected.",
        r"\begin{figure}[tbp]\centering\includegraphics[width=0.93\linewidth]{source-pilot-tradeoff.pdf}"
        r"\caption{Scale-selection curves and independent readout points on the two cosine sources. "
        r"Positive horizontal values indicate lower ABA error than the maintenance mean. "
        r"The dotted horizontal line marks 0.05 ABC harm.}\label{fig:sourcepilot}\end{figure}",
        "On "
        "the original opposite-sign pairs, keeping the first observation fixed while drawing independent "
        "noise at subsequent times increased the student's MAE after three observations from "
        f"{noise['kd_after_A3_shared']:.3f} to {noise['kd_after_A3_independent']:.3f} on ABA and "
        f"from {noise['kd_after_C3_shared']:.3f} to {noise['kd_after_C3_independent']:.3f} on ABC."
    ]))
    with (run / "selection_curve.csv").open(encoding="utf-8") as f:
        curves = list(csv.DictReader(f))
    fig, ax = plt.subplots(figsize=(6.0, 2.7), layout="constrained")
    for key, color, marker in [("sign", BLUE, "o"), ("kd", RUST, "s"), ("direct", GREEN, "^")]:
        curve = [r for r in curves if r["method"] == key]
        aba = np.array([float(r["aba"]) for r in curve])
        abc = np.array([float(r["abc"]) for r in curve])
        ax.plot(aba[0] - aba, abc - abc[0], color=color, lw=1.5, label=names[key])
        ax.scatter(-metrics[key]["aba_vs_anchor"]["mean"], metrics[key]["abc_vs_anchor"]["mean"],
                   color=color, edgecolor="white", linewidth=.65, marker=marker, s=45, zorder=5)
    ax.set(xlim=(0, 1.0), ylim=(-.005,.125), xlabel="Reduction in return MAE (ABA)",
           ylabel="Increase in novel MAE (ABC)")
    ax.axhline(.05, ls=":", color="#555555", lw=1)
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(OUTPUT / "source-pilot-tradeoff.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def risk_frontier(metrics, lock):
    path = RESULTS / "matched-budget-v1/run/tuning_curves.csv"
    if sha256(path) != lock["files_sha256"]["tuning_curves.csv"]:
        raise ValueError("Historical calibration curve has changed")
    with path.open(encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    fig, (empirical, ideal) = plt.subplots(1, 2, figsize=(6.65, 2.55), layout="constrained")
    methods = (("sign", "Sign", BLUE, "o"), ("mean", "Tag mean", GREEN, "s"),
               ("short", "Short student", "#79568a", "v"), ("long", "Long student", RUST, "^"))
    fixed_harm = {}
    for key, label, color, marker in methods:
        curve = [row for row in rows if row["method"] == key]
        grid = [float(row["scale"]) for row in curve]
        if not np.array_equal(grid, np.arange(81) / 40):
            raise ValueError(f"Unexpected historical scale grid for {key}")
        aba, abc = np.array([[float(row["aba"]), float(row["abc"])] for row in curve]).T
        harm, gain = abc - abc[0], aba[0] - aba
        if np.any(np.diff(harm) <= 0):
            raise ValueError(f"Ambiguous interpolation for {key}")
        fixed_harm[key] = np.interp(.02, harm, gain)
        empirical.plot(harm, gain, color=color, lw=1.25, label=label)
        test = metrics["contrasts"][key + "_minus_anchor"]
        empirical.scatter(test["abc"]["mean"], -test["aba"]["mean"], c=color, s=36,
                          marker=marker, edgecolor="white", linewidth=.6, zorder=5)
    if len(rows) != 324 or not np.allclose([fixed_harm["sign"], fixed_harm["long"]],
                                          [.4314, .4251], atol=.00005, rtol=0):
        raise ValueError("Fixed-harm interpolation disagrees with the historical audit")
    empirical.axvline(.05, color="#555", linestyle=":", linewidth=1)
    empirical.set(xlim=(-.002, .066), ylim=(-.03, .91), xlabel="Increase in ABC MAE",
                  ylabel="Reduction in ABA MAE")
    empirical.set_title("A. Noisy cosine streams", loc="left", fontsize=10)
    empirical.legend(frameon=False, fontsize=7.2, loc="upper left")
    h = np.linspace(0, .065, 240)
    ideal.plot(h, np.sqrt(12*h), color="#333", lw=1.5)
    ideal.plot(.05, np.sqrt(.6), "o", color="#333", markersize=4)
    ideal.set(xlim=(-.002, .066), ylim=(-.03, .91), xlabel="Expected ABC harm",
              ylabel="Optimal ABA gain")
    ideal.set_title("B. Known baseline and sign", loc="left", fontsize=10)
    for ax in (empirical, ideal):
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=8)
        ax.xaxis.label.set_size(9)
        ax.yaxis.label.set_size(9)
    fig.savefig(OUTPUT / "risk-frontier.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
    write("risk-frontier",
          r"\begin{figure}[tbp]\centering\includegraphics[width=\linewidth]{risk-frontier.pdf}"
          r"\caption{Common-anchor risk and gain in MAE units. A: lines join the 81 calibration "
          r"scales per method (324 points in total), zoomed near the 0.05 harm cap (dotted). "
          r"Symbols show the independent evaluation at the locked scales. B: the attainable "
          r"population frontier for noiseless $|A|\ge2$, known sign and baseline, and an independent "
          r"uniform novel amplitude. The dot marks $h=0.05$.}\label{fig:risk-frontier}\end{figure}"
          "\n\nAt mean ABC harm 0.02, linear interpolation of the tuning points gives ABA gains "
          f"of {fixed_harm['sign']:.4f} for sign and {fixed_harm['long']:.4f} for the long student "
          r"(Figure~\ref{fig:risk-frontier}A). This is an exploratory interpolation on calibration "
          r"data. The separately committed evaluation forecasts incurred different realized harms.")


def matched_budget():
    run = RESULTS / "matched-budget-v1/run"
    metrics = read("matched-budget-v1/run/metrics.json")
    lock = read("matched-budget-v1/run/freeze.json")
    receipt = read("matched-budget-v1/run/prediction_receipt.json")
    if (metrics["prediction_receipt_sha256"] != sha256(run / "prediction_receipt.json")
            or receipt["freeze_sha256"] != sha256(run / "freeze.json")
            or metrics["policies"] != lock["policies"]):
        raise ValueError("Mismatched risk calibration or prediction receipt in the budget comparison")

    policies, contrasts = metrics["policies"], metrics["contrasts"]
    risk_frontier(metrics, lock)
    pairs = metrics["source_pairs"]
    names = {"anchor": "Maintenance mean", "sign": "Tag sign", "mean": "Tag mean",
             "short": "Short student (200/12)", "long": "Long student (800/80)"}
    rows = []
    for key, label in names.items():
        means = metrics["means"][key]
        if key == "anchor":
            selected, verified, scale, upper = "---", "---", "---", "---"
        else:
            policy = policies[key]
            selected = f"{policy['selected_scale']:.3f}"
            verified = fmt_signed(policy["verify_abc_upper99"])
            scale = f"{policy['scale']:.3f}"
            upper = fmt_signed(contrasts[key + "_minus_anchor"]["abc"]["upper95"])
        rows.append([label, selected, verified, scale, f"{means['aba']:.3f}", f"{means['abc']:.3f}", upper])

    results_table = table(
        ["Method", "Tuned scale", r"Verif.\ $U_{99}$", "Final scale", "ABA", "ABC", r"Eval.\ $U_{95}$"], rows,
        f"Locked operating points with a common maintenance anchor. ABA and ABC are MAEs on {pairs:,} fresh "
        r"evaluation pairs. Verif.\ $U_{99}$ is the one-sided 99\% upper bound on excess ABC MAE for the "
        r"tuned scale on the independent verification split. Eval.\ $U_{95}$ is the upper endpoint of "
        r"the two-sided 95\% interval for excess ABC MAE of the deployed scale, relative to the anchor.",
        label="tab:matched-budget", size=r"\footnotesize", colsep=3.3)

    def estimate(x):
        return f"{fmt_signed(x['mean'])} [{fmt_signed(x['lower95'])}, {fmt_signed(x['upper95'])}]"

    primary = contrasts["long_minus_sign"]
    write("budget-abstract",
          f"On {pairs:,} noisy cosine pairs with large historical loads and a common anchor, "
          f"long student minus sign was {fmt_signed(primary['aba']['mean'], 4)} ABA and "
          f"{fmt_signed(primary['abc']['mean'], 4)} ABC MAE. "
          f"Their realized ABC harms were {contrasts['long_minus_anchor']['abc']['mean']:.4f} "
          f"and {contrasts['sign_minus_anchor']['abc']['mean']:.4f}, respectively.")
    failed = [names[k].lower() for k in policies if policies[k]["fallback"]]
    if failed:
        verification = ("Independent verification reverted " + ", ".join(failed) + " to the maintenance mean. "
                        "Contrasts involving a reverted method describe its deployed fallback.")
    else:
        verification = "All four candidate scales passed the independent risk check."
    verdict = ("The longer student met all four criteria." if metrics["joint_pass"] else
               "The longer student did not meet the joint superiority criterion.")
    body = [
        "The development pilot used a shorter training schedule than the earlier within-shape studies. "
        "We therefore specified a follow-up on the same two cosine source families before fitting. Both recipes ran on the same local RTX 4050 Laptop GPU. Each recipe used "
        "identical 320-pair training samples from each source, one mixed-source Chronos-2 teacher "
        "and five stride-4 students with paired initialization seeds (401--405). The short and long "
        "recipes used 200 and 800 LoRA steps and 12 and 80 student epochs, respectively. Both teachers "
        "started from the same base revision and adapter initialization. The optimizer's learning-rate "
        "schedule was indexed to the total steps in each recipe. The comparison estimates the combined "
        "effect of the training budget and subsequent calibration. Both tag rules center the observed "
        "history at the simulator baseline of 8, also used in the student's input normalization. "
        "Every method adds its correction to the mean of the last 12 maintenance observations.",
        "For each training recipe (pooling its five seeds) and each deterministic rule we tuned one scale over the same 81 candidates "
        "on 1,024 pairs, minimizing ABA MAE subject to a pointwise 99\\% upper bound of 0.035 on ABC harm "
        "relative to the shared maintenance mean. We checked the single candidate on 1,024 separate "
        "verification pairs and prescribed scale zero if the one-sided 99\\% upper bound exceeded 0.045. "
        "After fixing the scales, we committed the forecasts on a fresh balanced sample before scoring "
        f"the two outcomes. {verification}",
        results_table,
        "We defined a practically useful win as an upper 95\\% interval endpoint at most $-0.05$ on "
        "long-student minus sign-rule ABA MAE and at most $+0.01$ on their ABC difference, with upper "
        "bounds on excess ABC MAE relative to the common anchor at most $+0.05$ for both methods. "
        f"The primary contrasts were {estimate(primary['aba'])} for ABA and {estimate(primary['abc'])} "
        f"for ABC. {verdict} "
        "In the preplanned descriptive contrasts, long minus short was "
        f"{estimate(contrasts['long_minus_short']['aba'])} on ABA and "
        f"{estimate(contrasts['long_minus_short']['abc'])} on ABC. Long minus tag mean was "
        f"{estimate(contrasts['long_minus_mean']['aba'])} and {estimate(contrasts['long_minus_mean']['abc'])}, "
        "respectively. Intervals resample base pairs within source (10,000 draws) after averaging "
        "losses within pair and across the five student seeds; they condition on the fitted checkpoints.",
    ]
    write("matched-budget", "\n\n".join(body))


def amplitude_study():
    run = RESULTS / "amplitude-v1"
    audit = json.loads((HERE.parent / "analysis-receipt.json").read_text(encoding="utf-8"))
    if (audit["verdict"] != "pass" or
            audit["artifact_sha256s"]["results/amplitude-v1/metrics.json"] != sha256(run / "metrics.json")):
        raise ValueError("Verified analysis receipt does not cover the reported amplitude score")
    metrics = read("amplitude-v1/metrics.json")
    calibration = read("amplitude-v1/calibration.json")
    receipt = read("amplitude-v1/prediction-receipt.json")
    if (metrics["policies"] != calibration["policies"]
            or metrics["pairs"] != calibration["precision"]["pairs"]
            or metrics["prediction_receipt_sha256"] != sha256(run / "prediction-receipt.json")
            or metrics["outcomes_sha256"] != sha256(run / "outcomes.csv")
            or receipt["predictions_sha256"] != sha256(run / "predictions.csv")
            or receipt["freeze_sha256"] != sha256(HERE.parent / "amplitude-freeze.json")):
        raise ValueError("Amplitude score, policies, or prediction commitment disagree")
    near, control = (metrics["conditions"][key] for key in ("near", "control"))
    contrasts = near["contrasts"]
    primary = contrasts["mean_minus_sign"]
    policy = metrics["policies"]
    def signed_ci(item):
        return (f"{fmt_signed(item['mean'], 4)} "
                f"[{fmt_signed(item['lower95'], 4)}, {fmt_signed(item['upper95'], 4)}]")

    if metrics["joint_pass"]:
        decision = "The magnitude policy met the registered joint criterion."
    elif primary["aba"]["lower95"] > -.05:
        evaluated = "the anchor fallback" if policy["mean"]["fallback"] else "the deployed tag-mean correction"
        decision = f"The interval ruled out the prespecified 0.05 ABA improvement for {evaluated}."
    else:
        decision = "The joint criterion failed, and the ABA interval still includes the prespecified improvement."
    names = {"anchor": "Maintenance mean", "sign": "Tag sign", "mean": "Tag mean",
             "lookup": "Cosine filter", "long": "Long student"}
    rows = []
    for key, label in names.items():
        cells = ["---"] * 3 if key == "anchor" else [
            f"{policy[key]['selected']:.3f}", f"{policy[key]['verify_upper99']:.4f}",
            f"{policy[key]['final']:.3f}"]
        for condition in (near, control):
            cells.extend(f"{condition['mae'][key][end]['mean']:.4f}" for end in ("aba", "abc"))
        rows.append([label, *cells])
    empirical = table(
        ["Policy", "Tuned", r"Verif.\ $U_{99}$", "Final", "ABA (N)", "ABC (N)", "ABA (C)", "ABC (C)"],
        rows, r"Locked policies on near-zero (N, magnitudes 0.1 and 2) and control (C, 3 and 2) "
        r"streams. The four rightmost columns are absolute MAEs in simulator units. Tuned and final "
        r"scales are in units of mean absolute correction on tune prefixes. Verification reports the "
        r"upper 99\% bound on ABC harm against the common anchor. A zero final scale deploys the anchor. "
        r"The student row averages losses across five frozen checkpoints.",
        label="tab:amplitude", size=r"\footnotesize", colsep=3.0)
    pairs = metrics["pairs"]
    zero = [names[key].lower() for key, p in policy.items() if p["fallback"]]
    if zero:
        fallbacks = ", ".join(zero[:-1]) + " and " + zero[-1] if len(zero) > 1 else zero[0]
        applied = f"The verification bound exceeded 0.045 for the {fallbacks}. Each used its prescribed zero correction."
    else:
        applied = "All candidates passed verification."
    verdict_scope = ("The tag-mean forecast equaled the anchor for every held-out prefix. The primary contrast "
                     "therefore compares this fallback with the verified sign forecast. Held-out performance "
                     "of the rejected nonzero tag-mean scale remains unmeasured.") if policy["mean"]["fallback"] else (
                     "The primary contrast concerns the deployed scales and their measured novel-load costs.")
    if policy["mean"]["fallback"]:
        headline = (
            "the tag-mean policy reverted to the maintenance anchor after independent risk verification. "
            "The primary comparison therefore measured anchor minus sign."
        )
    else:
        headline = "the primary comparison measured tag mean minus sign."
    decision_short = (
        "The primary comparison met the registered joint criterion." if metrics["joint_pass"] else
        "The primary comparison failed the registered joint criterion."
    )
    matched_risk_scope = (
        " The benefit of observable magnitude at matched risk remains open."
        if policy["mean"]["fallback"] else ""
    )
    write("amplitude-abstract",
          f"In the near-zero condition (old magnitudes 0.1 or 2) on {pairs:,} independent "
          f"source pairs, {headline} The mean absolute error (MAE) differences were "
          f"{fmt_signed(primary['aba']['mean'], 4)} on ABA and "
          f"{fmt_signed(primary['abc']['mean'], 4)} on ABC. {decision_short}{matched_risk_scope}")
    write("amplitude-results", "\n\n".join([
        r"The primary condition draws each tag's magnitude as either $0.1$ or $2$, with equal "
        r"probability, independently for each member and tag. On the same IDs a control replaces "
        r"$0.1$ by $3$ and keeps $2$. Both conditions share sign, tag, phase, maintenance history, "
        r"noise and novel workload. We balanced aligned and phase-jittered cosine sources. The "
        r"common anchor is the mean of the last 12 maintenance observations. For the announced "
        r"tag, let $z$ be the mean of its 48 past observations minus the known center 8. The "
        r"two primary policies add a scaled $\mathrm{sign}(z)$ or a scaled $z$ to the anchor. "
        r"The cosine filter and the five frozen long students are descriptive comparisons.",
        r"Using only the near-zero condition, we divided each raw shift by its mean absolute value "
        r"on 1,024 tune pairs. We chose the lowest ABA MAE among scales from 0 to 2 in steps of "
        r"0.005 whose pointwise 99\% upper bound on ABC harm was at most 0.035, preferring the "
        r"smaller scale on an exact tie. A single candidate per method faced a separate 1,024-pair "
        r"risk check; an upper 99\% bound above 0.045 triggered a zero correction. Both conditions "
        r"used the resulting policies. " + applied,
        f"The registered precision calculation on 256 development pairs set the evaluation sample "
        f"to {pairs:,} independent base pairs, with {pairs // 2:,} distinct IDs per cosine regime. "
        f"Each pair contributes two members in each condition, giving {metrics['forecast_rows']:,} forecasts. "
        "Each forecast is scored on both branches. We committed forecasts before joining outcomes. "
        f"The bootstrap resampled whole base pairs within each regime {metrics['bootstrap_draws']:,} times, "
        "keeping members, branches and conditions together. Student losses were averaged over five fixed "
        r"checkpoints before resampling. Intervals condition on the selected policies.",
        empirical,
        "The primary contrast (near-zero tag mean minus sign) was "
        f"{signed_ci(primary['aba'])} on ABA and {signed_ci(primary['abc'])} on ABC. "
        r"A win required upper 95\% bounds at most $-0.05$ on ABA and $+0.01$ on ABC, with each "
        r"policy's upper 95\% ABC harm bound at most $+0.05$ relative to the common anchor. "
        f"The ABC harms relative to the anchor were {signed_ci(contrasts['mean_minus_anchor']['abc'])} "
        f"for mean and {signed_ci(contrasts['sign_minus_anchor']['abc'])} for sign. {decision} {verdict_scope}",
        "For the paired control the mean-minus-sign contrast was "
        f"{signed_ci(control['contrasts']['mean_minus_sign']['aba'])} on ABA and "
        f"{signed_ci(control['contrasts']['mean_minus_sign']['abc'])} on ABC. "
        "The descriptive difference in that contrast (near-zero minus control) was "
        f"{signed_ci(metrics['near_minus_control']['aba'])} on ABA and "
        f"{signed_ci(metrics['near_minus_control']['abc'])} on ABC. The accompanying score file "
        "gives the source-specific estimates and individual checkpoint losses."
    ]))


def confirmation():
    run = RESULTS / "confirmation-v1/run"
    design = read("confirmation-v1/run/design.json")
    if design["datasets"] != ["two", "one", "robot"]:
        raise ValueError("This manuscript describes the registered three-scope design")
    if not (run / "score_receipt.json").exists():
        if (run / "result.json").exists():
            raise ValueError("A result with no scoring receipt cannot populate the manuscript")
        write("abstract-result", "The earlier three-dataset comparison of signed readout and lookup closed unscored.")
        write("confirmation",
              "The registered prospective evaluation covers 1,024 new two-memory pairs (seeds 200000--201023), "
              "96 one-memory transfer pairs and 91 RobotShop Application telemetry episodes from one deployment "
              r"\citep{automixer,biz}. The scoring protocol requires a single cryptographic forecast commitment "
              "covering all three datasets before scoring. The historical run generated forecasts for the two-memory "
              "set and closed before joint scoring. This release includes its design record. "
              "The later within-shape studies used separate source seed ranges.")
        write("conclusion",
              "The scalar utility gate lost its matched calibration comparison. With separate training and "
              "scale selection for each load shape, a signed-shift student with 196 bytes of recurrent state improved return MAE over "
              "the calibrated two-slot lookup and met the empirical ABC threshold on these simulations.")
        return
    receipt = read("confirmation-v1/run/score_receipt.json")
    commit = read("confirmation-v1/run/commit.json")
    if (receipt["commit"] != sha256(run / "commit.json")
            or receipt["result"] != sha256(run / "result.json")
            or commit["design"] != sha256(run / "design.json")
            or commit["lock"] != design["lock"]
            or design["lock"] != sha256(HERE.parent / "confirmation/freeze.json")
            or commit["predictions"] != {key: sha256(run / f"{key}.csv") for key in design["datasets"]}):
        raise ValueError("Invalid scoring receipt or forecast commitment")
    runs = read("confirmation-v1/run/result.json")
    two, one, robot = (runs[k] for k in ("two", "one", "robot"))
    ends = ("first_ABA", "first_ABC")
    methods = {"native": "Ordinary KD", "signed": "Signed KD, 0.475", "lookup": "Two-slot rule, 0.10",
               "full": "Full recall", "last": "Last observation", "lag24": "Lag 24"}
    contrasts = two["contrasts"]
    direct = contrasts["first_ABA"]["signed_minus_lookup"]
    upper = [contrasts["first_ABC"][m + "_minus_native"]["ci95"][1] for m in ("signed", "lookup")]
    passed = two["full_hypothesis_pass"]
    verdict = "passed" if passed else "failed"
    write("abstract-result", f"On {two['groups']:,} previously unseen source pairs, signed KD minus a waveform-informed lookup had a first-return MAE difference of {interval(direct)}. The prespecified joint hypothesis {verdict}.")
    head = r"""We froze all three KD checkpoints, both correction coefficients, the generator, sample size, scorer and decision rule before generating the new streams. A separate AI reviewer checked the manifest and controls before inference. Three frozen checkpoints were run on each prefix. A broker supplied each predictor only the permitted history and cue. The scoring stage opened the labels after committing the forecast hashes for all three datasets.

The primary hypothesis required both candidates to improve first-return MAE by at least 0.20 on average versus native KD, with a negative upper interval bound and improvement at all three checkpoints. Both upper bounds for novel-regime degradation had to be at most 0.05. The lower bound for signed KD minus lookup on first return also had to exceed zero. The 0.20 practical threshold applies to each candidate versus native KD. The direct comparison tests the sign of the smaller difference. We averaged members and checkpoints within a pair before resampling the 1,024 pairs 10,000 times with replacement (seed 43121). All intervals are two-sided percentile intervals conditional on these checkpoints. The previous development contrast had pair standard deviation 0.183, implying a projected 95\% half-width of 0.011. The sample size was fixed before seeing outcomes."""
    abs_table = table(["Method", "First return", "Novel regime"], [
        [name] + [f"{two['mae'][e][m]:.4f}" for e in ends] for m, name in methods.items()],
        f"Prospective two-memory holdout, MAE in simulator units. All {two['unique_forecasts']:,} forecasts were scored against both futures. Full recall uses the complete waveform estimate.")
    effects = table(["MAE difference", "First return [95\\% CI]", "Novel regime [95\\% CI]"],
                    [[name] + [interval(contrasts[e][key]) for e in ends] for key, name in
                     (("signed_minus_native", "Signed minus native KD"), ("lookup_minus_native", "Lookup minus native KD"),
                      ("signed_minus_lookup", "Signed KD minus lookup"))],
                    "Paired differences on the two-memory holdout. Positive values favor the second method.")
    seeds = ", ".join(f"{x:+.4f}" for x in direct["by_seed"])
    secondary = table(["Method", "Old returns", "New arrives", "During B", "After 3 old", "After 3 new"],
                      [[("One-slot rule, 0.10" if m == "lookup" else name)] +
                       [f"{one['mae'][e][m]:.3f}" for e in (*ends, "during_B", "after_A3", "after_C3")]
                       for m, name in methods.items()],
                      "Descriptive transfer to the original one-memory family (96 pairs). The lookup uses one slot and the original zero baseline. The trained recurrent models retain their original input scaling.")
    calls = robot["mae"]["next_observed_calls"]
    robot_text = (f"On RobotShop Application, we forecast the next observed calls from 96 observations per episode "
                  f"across {robot['unique_forecasts']} nonoverlapping episodes from one deployment \\citep{{automixer,biz}}. "
                  f"The trace has no labeled recall cue. The lookup therefore falls back to the last value (MAE {calls['last']:.2f} calls), "
                  f"and the signed term vanishes. Both neural variants had MAE {calls['native']:.2f} after causal prefix scaling. "
                  f"Repeating the observation 24 indices back gave {calls['lag24']:.2f}. The time between records can vary. "
                  "This is a descriptive comparison within the deployment.")
    write("confirmation", "\n\n".join([head, abs_table, effects,
          f"The joint decision {verdict}. The novel-regime upper bounds were {upper[0]:+.4f} for signed KD and {upper[1]:+.4f} for lookup. The three signed-minus-lookup return effects were {seeds} in checkpoint order.",
          r"\subsection{Transfer across waveform scale and to untagged telemetry}", secondary, robot_text]))
    write("conclusion", f"On the prospective two-memory experiment the predeclared joint hypothesis {verdict}. The original gate had already lost its matched calibration comparison. The fixed readouts and their trade-off at the first return describe an identified generator with observable cues; the public workload results quantify the change in task when those cues are unavailable.")


def benchmarks():
    ett = read("benchmark-ett/summary.json")
    rows = []
    for name, label in [("persistence", "Persistence"), ("timemixer", "TimeMixer"), ("cep", "TimeMixer+CEP")]:
        pair = sorted((r for r in ett["rows"] if r["method"] == name), key=lambda r: r["horizon"])
        values = [label]
        for r in pair:
            values.extend([f"{r['mse']:.4f}", "--" if r["reported_mse"] is None else f"{r['reported_mse']:.3f}"])
        rows.append(values)
    etable = table(["ETTh1", "H30 local", "H30 paper", "H60 local", "H60 paper"], rows,
                   "Mean squared error in training-standardized LULL units. The paper values are from CEP Table X.",
                   label="tab:etth1")
    gift = read("preparation/gift_replay.json")
    rows = [[k.replace("_", " "), f"{v['local_mase']:.6f}", f"{v['published_mase']:.6f}"]
            for k, v in gift["results"].items()]
    for model in ("Chronos-2", "TiRex-2-Zeroshot"):
        prefix = f"benchmark-gift/{model}"
        if model == "TiRex-2-Zeroshot" and not (RESULTS / f"{prefix}.scores.json").is_file():
            continue
        result = read(f"{prefix}.scores.json")
        run = read(f"{prefix}.run.json")
        if (result["model"] != model or run["config"] != gift["config"]
                or result["prediction_sha256"] != run["prediction_sha256"]
                or result["prediction_sha256"] != sha256(RESULTS / f"{prefix}.npz")
                or result["public_reference_sha256"] != sha256(HERE.parent / f"references/gift/{model}.csv")):
            raise ValueError(f"{model} benchmark receipts do not match")
        rows.append([model, f"{result['official_gluonts_mase']:.6f}", f"{result['published_mase']:.6f}"])
    gtable = table(["Bitbrains H/short", "Local MASE", "Leaderboard MASE"], rows,
                   "Median-forecast MASE on the two 48-hour GIFT windows. The denominator for each target channel uses its own history.",
                   label="tab:gift")
    write("benchmarks", "\n\n".join([
        r"""The published CEP experiment uses ETTh1 LULL, 60 observed lags and delayed online feedback \citep{cep}. We reran the released baseline and CEP configurations at seed 3407. The scaler uses rows 0--2879. Validation uses the next 720 rows. The released loader scores 359 nonoverlapping windows at horizon 30 and 179 at horizon 60, omitting the last possible block in each case. We independently rescored all 10,770 and 10,740 targets (Table~\ref{tab:etth1}). The released procedures differ in test-time train/eval mode and in their online updates. The local ranking describes those complete procedures. Both beat the persistence fallback available without recall tags.""", etable,
        r"""GIFT-Eval \citep{gift} provides an hourly Bitbrains fastStorage task with 1,250 VMs and two target channels per VM. The two forecast origins have 625 and 673 past values. The protocol offers 240,000 target points and 228,002 have finite truth and a positive usable historical scale (Table~\ref{tab:gift}). Chronos-2 groups 100 target channels per batch at each origin with cross-series context, reproducing its published leaderboard MASE of 0.930959. TiRex-2-Zeroshot \citep{tirex}, executed on a Google Colab Linux Tesla T4 GPU at batch size 512 with CUDA graphs disabled, achieved an official GluonTS MASE of 1.062414 versus the published reference of 1.067248 (difference $-0.004834$), agreeing within $6.1 \times 10^{-5}$ of an archived Windows RTX 4050 run at batch size 8 (1.062353). The Naive row describes the no-cue fallback for lookup under the benchmark's missing-value convention. Because the dataset was public during model development, these scores cannot establish pretraining independence.""", gtable]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    OUTPUT = parser.parse_args().output
    OUTPUT.mkdir(parents=True, exist_ok=True)
    plot_selection()
    assumptions()
    decoupled_shift()
    colab_ultra()
    source_pilot()
    matched_budget()
    amplitude_study()
    confirmation()
    benchmarks()
