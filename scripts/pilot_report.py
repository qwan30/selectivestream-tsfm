"""Render the internal pilot handoff from the verified forecast snapshots."""

import argparse
import csv
import json
from pathlib import Path
from statistics import fmean
from zipfile import ZipFile

from evaluation.score import digest


def read(path):
    return json.loads(path.read_text())


def report(out, destination=None):
    replay = read(out / "replay_receipt.json")
    if digest(out / "pilot-replay.zip") != replay["archive_sha256"]:
        raise ValueError("Replay archive digest changed")
    with ZipFile(out / "pilot-replay.zip") as archive:
        manifest = json.loads(archive.read("manifest.json"))
    for name in ("decision.json", "pilot_lock.json", "calibration_receipt.json"):
        if digest(out / name) != manifest[name]:
            raise ValueError(f"Snapshot differs from the verified archive: {name}")
    decision, lock = read(out / "decision.json"), read(out / "pilot_lock.json")
    receipt = read(out / "calibration_receipt.json")
    if digest(out / "pilot_lock.json") != receipt["pilot_lock_sha256"]:
        raise ValueError("Calibration lock digest changed")
    for name, sha in lock["artifact_sha256"].items():
        if digest(out / name) != sha:
            raise ValueError(f"Development evidence differs from the lock: {name}")
    for name, sha in receipt["raw_sha256"].items():
        if digest(out / name) != sha:
            raise ValueError(f"Calibration evidence differs: {name}")
    audit = out / "analysis_receipt.json"
    if audit.exists():
        audited = read(audit)
        if audited["manifest_sha256"] != digest(out / "analysis_audit.json"):
            raise ValueError("Analysis receipt mismatch")
        for name, sha in audited["artifact_sha256s"].items():
            if digest(out / name) != sha:
                raise ValueError(f"Audited artifact differs: {name}")
    p = decision["contrasts"]["kd_first_ABA"]
    teacher = read(out / "dev/teacher_report.json")
    rules = lock["rules"]
    seeds = [str(s) for s in lock["seeds"]]
    methods = lock["methods"]
    titles = {
        "stop_current_gate": "Stop expansion of the current gate",
        "revisit_on_fresh_development": "Revisit the method on fresh development pairs",
        "advance_to_author_review": "Advance the pilot to author review",
    }
    raw = decision["per_seed"]
    controls = decision["controls"]
    lines = [
        "# SelectiveStream pilot report",
        "",
        f"**{titles[decision['decision']]}.** "
        f"The gate-minus-KD first-return MAE difference was {p['mean']:+.4f} "
        f"(pair-bootstrap 95% interval {p['ci95'][0]:+.4f} to {p['ci95'][1]:+.4f}). "
        f"Lower is better. The locked minimum worthwhile gain was {rules['minimum_gain']:.2f} simulator units.",
        "",
        "## Calibration",
        "",
        f"The registered {p['pairs']} source pairs contributed {2 * p['pairs']} returning streams. "
        "Each stream produced one forecast shared by the old and novel first targets. Training used 160 separate pairs "
        "and development used 48. Every interval averages training seeds within each pair and then resamples pairs "
        "10,000 times. Inference is conditional on these three training seeds.",
        "",
        "| First-return method | Seed 101 | Seed 202 | Seed 303 | Mean MAE |",
        "|---|---:|---:|---:|---:|",
    ]
    for m in methods:
        row = [raw[s][m]["first_ABA"] for s in seeds]
        lines.append(
            f"| {m} | " + " | ".join(f"{v:.4f}" for v in [*row, fmean(row)]) + " |"
        )
    for m in controls:
        lines.append(f"| {m} | — | — | — | {controls[m]['first_ABA']['mae']:.4f} |")
    lines += [
        "",
        "| Gate error minus comparator error | Mean | Pair 95% interval |",
        "|---|---:|---:|",
    ]
    for name, r in decision["contrasts"].items():
        lines.append(
            f"| {name.replace('_', ' ')} | {r['mean']:+.4f} | [{r['ci95'][0]:+.6f}, {r['ci95'][1]:+.6f}] |"
        )
    lines += [
        "",
        "The B and C limits each allow 0.05 units of additional MAE. These are working margins for this simulator. "
        "Secondary comparisons and probes are exploratory. The raw snapshot includes all pair contrasts and seed scores.",
        "",
        "| Locked decision test | Result |",
        "|---|---|",
    ]
    for name, ok in decision["criteria"].items():
        lines.append(f"| {name.replace('_', ' ')} | {'Pass' if ok else 'Fail'} |")
    truth, long, short = teacher["target_long_recent_mean_gap"]
    old = read(out / "one_memory_ls_score.json")["first_ABA"]["mae"]
    lines += [
        "",
        "## What the teacher and student retained",
        "",
        f"The one-memory least-squares baseline achieved {old:.4f} first-return MAE on the original dev family. "
        f"In the two-memory dev family the long teacher ordered {teacher['long_correct_order']}/{teacher['pairs']} pairs correctly. "
        f"The mean high-minus-low forecast gap was {long:.3f} for full context and {short:.3f} for recent context, "
        f"against {truth:.3f} in the targets. The two-slot lookup knows the waveform, offset and slot tags. "
        "Its score quantifies the information available under these simulator assumptions.",
        "",
        "| Utility seed | Signed return gap | Correct pair orders | Donor distance reduction at return | "
        "Donor distance reduction with cue removed | Mid-B absolute movement | Slow-state probe MAE | Dev-mean probe MAE |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in seeds:
        a = decision["interventions"][s]["utility"]
        gaps = decision["paired_separation"][s]["utility"]
        with (out / "final" / s / "utility" / "calibration_probe.csv").open() as f:
            decoded = list(csv.DictReader(f))

        def mae(col):
            return fmean(abs(float(r["truth"]) - float(r[col])) for r in decoded)

        lines.append(
            f"| {s} | {gaps['signed_mean_gap']:.4f} | {gaps['correct_order']}/{p['pairs']} | "
            f"{a['return_cue']['donor_target_distance_reduction']:.4f} | "
            f"{a['return_no_cue']['donor_target_distance_reduction']:.4f} | "
            f"{a['mid_B']['absolute_movement']:.4f} | {mae('decoded'):.3f} | {mae('dev_mean'):.3f} |"
        )
    lines += [
        "",
        "All three interventions keep the recipient fast state and exchange only slow state. "
        "The mid-maintenance and return probes land at the same slow-update phase. The no-cue row uses identical states at return. "
        "The ridge probe fits cue-specific coefficients on dev once and reads the slow state offline. "
        "A decodable amplitude can coexist with a small forecast-head response.",
        "",
        "## Runtime and real-series interface",
        "",
        "| Student | Mean training seconds | Max training allocation (MiB) | ETTh1 dev MAE | Mean batch-one p95 (ms) |",
        "|---|---:|---:|---:|---:|",
    ]
    for m in methods:
        train = [read(out / "final" / s / m / "training.json") for s in seeds]
        ett = [read(out / "final" / s / m / "ett_dev.json") for s in seeds]
        lines.append(
            f"| {m} | {fmean(v['seconds'] for v in train):.2f} | "
            f"{max(v['torch_peak_allocated_bytes'] for v in train) / 2**20:.1f} | "
            f"{fmean(v['mae'] for v in ett):.4f} | {fmean(v['step_read_p95_ms'] for v in ett):.3f} |"
        )
    hardware = train[0]
    training_seconds = sum(
        read(f)["seconds"] for f in (out / "final").glob("*/*/training.json")
    )
    lines += [
        "",
        f"All final students used {hardware['parameters']:,} trainable parameters, {hardware['state_bytes']} serialized "
        f"state bytes per stream and 80 epochs on {hardware['gpu']}. The twelve measured training loops took "
        f"{training_seconds:.1f} seconds in total. Teacher cache construction took "
        f"{teacher['seconds'] + read(out / 'train/teacher_report.json')['seconds']:.1f} seconds for dev plus train, excluding model load. "
        "These figures exclude orchestration, review and packaging. Incremental student inference uses the two hidden states, "
        "a phase counter, fixed weights and the next cue. The checkpoint needs the same input encoding and scaling used in training.",
        "",
        f"ETTh1 uses LULL on 720 chronological one-step validation origins. Last-value MAE was {ett[0]['naive_mae']:.4f}. "
        "Each p95 covers a single stream update and forecast read with device synchronization. "
        "The published CEP benchmark has a different horizon and feedback protocol.",
        "",
        "## Reproduction and scope",
        "",
        f"The scoring archive contains {replay['verified_files']} hashed files. Isolated Python replay regenerated the complete "
        "decision and rejected an edited forecast CSV. The replay needs only Python 3.12 and its standard library. "
        "[Scoring archive](pilot-replay.zip) · [Replay receipt](replay_receipt.json) · [Decision and pair deltas](decision.json)",
        "",
        "The 16-epoch seed-101 smoke results are in `runs/101`. All final checkpoints and forecast CSVs are in `final/`. "
        "The outcome covers one synthetic generator, one teacher, four matched objectives and one training recipe. The lookup exploits known "
        "regime identities. ETTh1 provides an interface test. A negative result here cannot settle broader claims about selective memory.",
        "",
        "Main-study benchmark replication, two-memory confirmatory sampling, golden evaluation and publication are conditional "
        "on a successful pilot and the author's decisions. The pilot runner has no gold-evaluation stage. Distribution rights for new code "
        "and a manuscript venue remain with the author. [Operating-point lock](pilot_lock.json) · [Calibration receipt](calibration_receipt.json)",
    ]
    if audit.exists():
        lines += [
            "",
            f"The workflow verifier checked {len(read(audit)['checked_sections'])} applicable analysis sections. "
            "Classifier operating-point selection and Pareto claims are outside this pilot. [Analysis receipt](analysis_receipt.json)",
        ]
    if (out / "retraining_receipt.json").is_file():
        repeat = read(out / "retraining_receipt.json")
        count = repeat["calibration_files_compared"]
        different = len(repeat["calibration_files_with_different_bytes"])
        lines += [
            "",
            f"A second end-to-end training run reproduced {count - different}/{count} calibration artifacts "
            f"byte-for-byte and returned the decision `{repeat['second_run_decision']}`. "
            "[Retraining receipt](retraining_receipt.json)",
        ]
    if (out / "local_review.json").is_file():
        lines += [
            "",
            "A separate local AI reviewer independently rescored the primary contrast from CSV. "
            "[Review record and limitations](local_review.json)",
        ]
    with (destination or out / "PILOT_REPORT.md").open("x", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    report(p.parse_args().out)
