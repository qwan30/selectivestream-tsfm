"""Import the immutable local run snapshots into a local MLflow SQLite store."""

import argparse
import json
from pathlib import Path

import mlflow


def read(path):
    return json.loads(path.read_text())


def track(out):
    out = out.resolve()
    tracking = out / "tracking"
    tracking.mkdir(exist_ok=False)
    mlflow.set_tracking_uri("sqlite:///" + (tracking / "mlflow.db").as_posix())
    exp = mlflow.create_experiment(
        "SelectiveStream two-memory pilot",
        artifact_location=(tracking / "artifacts").as_uri(),
    )
    runs = []
    with mlflow.start_run(experiment_id=exp, run_name="two-memory pilot") as parent:
        for key in (
            "pilot_lock.json",
            "calibration_receipt.json",
            "decision.json",
            "replay_receipt.json",
        ):
            mlflow.log_artifact(str(out / key))
        mlflow.log_artifact(str(out / "dev/teacher_report.json"), "teacher_dev")
        for stage in ("runs", "final"):
            for file in sorted((out / stage).glob("*/*/training.json")):
                record = read(file)
                name = f"{stage}-{record['method']}-{record['seed']}"
                with mlflow.start_run(
                    experiment_id=exp, run_name=name, nested=True
                ) as child:
                    mlflow.log_params(
                        {
                            k: record[k]
                            for k in (
                                "seed",
                                "method",
                                "epochs",
                                "batch",
                                "learning_rate",
                                "kd_weight",
                                "utility_weight",
                                "state_bytes",
                                "parameters",
                                "checkpoint_sha256",
                            )
                        }
                    )
                    mlflow.log_metrics(
                        {
                            k: record[k]
                            for k in ("seconds", "torch_peak_allocated_bytes")
                        }
                    )
                    for split in ("dev", "calibration"):
                        scores = file.parent / f"{split}_scores.json"
                        if scores.exists():
                            mlflow.log_metrics(
                                {
                                    f"{split}_{k}_mae": v["mae"]
                                    for k, v in read(scores).items()
                                }
                            )
                    mlflow.log_artifacts(str(file.parent), "run")
                    runs.append({"name": name, "run_id": child.info.run_id})
        with (tracking / "run_index.json").open("x") as f:
            json.dump(
                {
                    "mlflow": mlflow.__version__,
                    "parent": parent.info.run_id,
                    "children": runs,
                },
                f,
                indent=2,
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    track(p.parse_args().out)
