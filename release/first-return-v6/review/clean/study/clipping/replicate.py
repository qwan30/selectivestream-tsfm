"""Independent fixed-size replication using the archived scoring and prediction code."""

import argparse
from pathlib import Path

import run_study as study

original = study.RUN
study.RUN_ID = "clipping-replication"
study.RUN = study.ROOT / "results" / study.RUN_ID
study.FREEZE = study.ROOT / "replication-freeze.json"
study.REVIEW = study.RUN / "method-review.json"
study.SPLITS["sealed_heldout"] = (71_000_000, 72_000_000, 32768)


def prepare():
    run = study.RUN
    run.mkdir(exist_ok=True)
    protocol = study.HERE / "REPLICATION.md"
    prior = study.ROOT / "clipping-freeze.json"
    frozen = study.read_json(prior)["frozen_files"]
    for name, checksum in frozen.items():
        if study.digest(study.ROOT / name) != checksum:
            raise ValueError(name)
    registration = study.read_json(original / "registration.json")
    if registration["runtime"] != study.runtime():
        raise ValueError("Runtime mismatch")
    registration.update(splits=study.SPLITS, protocol_sha256=study.digest(protocol))
    study.write_once(run / "registration.json", study.json_bytes(registration))
    study.write_once(run / "controls.json", study.json_bytes(study.controls()))
    study.write_once(run / "calibration.json", (original / "calibration.json").read_bytes())
    ledger = (original / "lineage.tsv").read_bytes().replace(b"sealed_heldout", b"train_dev")
    rows = (f"sealed_heldout\tclipping-{p}\tclipping-{p}\tunit\n"
            for p in study.split_keys("sealed_heldout")[::2, 1])
    study.write_once(run / "lineage.tsv", ledger + "".join(rows).encode())
    receipts = (original / "pilot-receipts.jsonl").read_text().replace("clipping-v1", study.RUN_ID)
    receipts = receipts.replace("PROTOCOL.md", "REPLICATION.md")
    study.write_once(run / "pilot-receipts.jsonl", receipts.encode())
    files = [prior, protocol, Path(__file__).resolve(), original / "metrics.json",
             *(run / n for n in ("registration.json", "controls.json", "calibration.json",
                                  "lineage.tsv", "pilot-receipts.jsonl"))]
    frozen.update({p.relative_to(study.ROOT).as_posix(): study.digest(p) for p in files})
    name = protocol.relative_to(study.ROOT).as_posix()
    manifest = dict(run_id=study.RUN_ID, executor_session=study.EXECUTOR, protocol=name,
                    analysis=name, rubric=name, lineage="results/clipping-replication/lineage.tsv",
                    pilot_receipts="results/clipping-replication/pilot-receipts.jsonl",
                    expected_attempt_ids=["quadrature", "invariance"], require_pilot_controls=True,
                    frozen_files=frozen)
    study.write_once(study.FREEZE, study.json_bytes(manifest))
    print(study.digest(study.FREEZE))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "commit", "score", "replay"))
    action = parser.parse_args().action
    if action == "prepare":
        prepare()
    elif action == "score" and (study.RUN / "outcomes.csv").exists():
        parser.error("Already opened. Use replay.")
    else:
        study.run(action)
