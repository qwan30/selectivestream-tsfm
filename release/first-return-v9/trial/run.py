"""CPU-only paired calibration study. No test sample is generated during preparation."""

from pathlib import Path
import datetime
import hashlib
import json
import platform
import sys
import numpy as np
import scipy
from scipy.stats import t

ROOT = Path(__file__).resolve().parent
RUN = "plateau-8260417"
R = 256
SLOPES = [0.75, 0.8, 0.85, 0.9, 0.95, 1.0]


def digest(k):
    return hashlib.sha256((ROOT / k).read_bytes()).hexdigest()


def write(k, obj):
    with (ROOT / k).open("x", encoding="utf8", newline="\n") as f:
        json.dump(obj, f, indent=2, allow_nan=False)


def draw(split, i, n):
    gen = np.random.Generator(np.random.PCG64([8260417, split, i]))
    mu = gen.uniform(5, 11, n)
    old = mu + gen.uniform(-1.5, 1.5, n)
    y = old + gen.normal(0, 0.15 / np.sqrt(12), n)
    b = mu + gen.normal(0, 0.15 / np.sqrt(12), n)
    z = gen.standard_normal(n)
    novel = mu + gen.normal(0, np.sqrt(12), n)
    targets = old + np.array([[0.01], [0.35]]) * z
    if not (
        np.any(y > b)
        and np.any(y < b)
        and np.allclose(targets[1] - old, 35 * (targets[0] - old))
    ):
        raise ValueError("bad manipulation")
    return y - b, novel - b, targets - b


def fit(data):
    x, u, returns = data

    def cost(d):
        return np.mean(abs(u - d) - abs(u)) - 0.035

    def solve(slope):
        def step(p):
            return x * p if slope is None else np.clip(x * slope, -p, p)

        lo = 0.0
        for hi in [3.0] if slope is None else np.arange(1, 31) / 10:
            if cost(step(hi)) >= 0:
                break
            lo = hi
        else:
            return None
        for _ in range(45):
            mid = (lo + hi) / 2
            if cost(step(mid)) < 0:
                lo = mid
            else:
                hi = mid
        if abs(cost(step(hi))) > 1e-11:
            raise ArithmeticError("cost root")
        return float(hi)

    alpha = solve(None)
    candidates = [(a, c) for a in SLOPES if (c := solve(a)) is not None]
    if alpha is None or not candidates or candidates[-1][0] != 1.0:
        raise ValueError("missing primary fit")
    errors = np.stack(
        [abs(returns - np.clip(a * x, -c, c)).mean(axis=1) for a, c in candidates]
    )
    return dict(
        alpha=alpha,
        cap=candidates[-1][1],
        selected=[candidates[j] for j in errors.argmin(axis=0)],
    )


def measure(data, p):
    x, u, returns = data
    c = p["cap"]
    clipped = np.clip(x, -c, c)
    linear = x * p["alpha"]
    tuned = np.stack([np.clip(x * a, -k, k) for a, k in p["selected"]])
    pred = np.stack(
        [
            np.zeros_like(tuned),
            np.broadcast_to(clipped, tuned.shape),
            np.broadcast_to(linear, tuned.shape),
            tuned,
        ]
    )
    loss = abs(pred - returns).mean(axis=-1)
    harm = (abs(pred - u) - abs(u)).mean(axis=-1)
    for j, ds in enumerate(
        [[(0, 0)] * 2, [(1, c)] * 2, [(p["alpha"], np.inf)] * 2, p["selected"]]
    ):
        for h, (a, k) in enumerate(ds):
            shift = np.sign(x) * np.minimum(abs(x) * a, k)
            calc = [
                np.linalg.norm(shift - returns[h], 1) / len(x),
                (np.linalg.norm(shift - u, 1) - np.linalg.norm(u, 1)) / len(x),
            ]
            np.testing.assert_allclose(
                calc, [loss[j, h], harm[j, h]], rtol=0, atol=1e-12
            )
    return np.stack([loss, harm])


def prepare():
    pilot = draw(0, 0, 8192)
    param = fit(pilot)
    checks = measure(pilot, param)
    x, u, y = pilot
    np.testing.assert_allclose(abs((x + 3) - (y + 3)), abs(x - y), atol=1e-12)
    assert (checks[1, 0] == 0).all() and checks[0, 1, 0] < checks[0, 0, 0]
    assert np.mean(abs(y + 3)) > np.mean(abs(y))
    write(
        "controls.json",
        dict(
            pilot=checks.tolist(),
            wrong=float(np.mean(abs(y + 3))),
            params=param,
            python=platform.python_version(),
            numpy=np.__version__,
            scipy=scipy.__version__,
        ),
    )
    with (ROOT / "lineage.tsv").open("x", encoding="utf8", newline="\n") as f:
        f.write("split\tblock_id\tsource_group_id\tusage_role\n")
        for split, name in enumerate(
            ["train_dev", "calibration_val", "sealed_heldout"]
        ):
            for i in range(1 if split == 0 else R):
                key = f"{RUN}-{split}-{i}"
                f.write(f"{name}\t{key}\t{key}\tunit\n")
    with (ROOT / "pilot.jsonl").open("x", encoding="utf8", newline="\n") as f:
        for tag in ["positive_control", "negative_control"]:
            f.write(
                json.dumps(
                    dict(
                        attempt_id=tag,
                        run_id=RUN,
                        status="completed",
                        source_kind="measurement",
                        backend="NumPy CPU",
                        backend_version=np.__version__,
                        input="protocol.md",
                        output="controls.json",
                        outcome_class=tag,
                        input_sha256=digest("protocol.md"),
                        output_sha256=digest("controls.json"),
                        seed=[8260417, 0, 0],
                        cost_usd=0,
                        utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    )
                )
                + "\n"
            )
    write("fits.json", [fit(draw(1, i, 8192)) for i in range(R)])
    files = [
        "run.py",
        "protocol.md",
        "lineage.tsv",
        "pilot.jsonl",
        "controls.json",
        "fits.json",
    ]
    write(
        "freeze.json",
        dict(
            run_id=RUN,
            executor_session="cpu-plateau",
            protocol="protocol.md",
            analysis="protocol.md",
            rubric="protocol.md",
            lineage="lineage.tsv",
            pilot_receipts="pilot.jsonl",
            expected_attempt_ids=["positive_control", "negative_control"],
            require_pilot_controls=True,
            frozen_files={k: digest(k) for k in files},
        ),
    )


def summary(rows):
    def interval(x):
        m = x.mean()
        r = t.ppf(0.95, R - 1) * x.std(ddof=1) / np.sqrt(R)
        return [m, m - r, m + r]

    low, high, cost = [
        interval(a)
        for a in (
            rows[:, 0, 2, 0] - rows[:, 0, 1, 0],
            rows[:, 0, 2, 1] - rows[:, 0, 1, 1],
            rows[:, 1, 2, 0] - rows[:, 1, 1, 0],
        )
    ]
    caps = [interval(rows[:, 1, j, 0]) for j in (1, 2)]
    passed = (
        low[1] > 0
        and high[2] < 0
        and cost[1] > -0.005
        and cost[2] < 0.005
        and max(c[2] for c in caps) < 0.05
    )
    return dict(
        methods=["b", "clip", "linear", "selected"],
        mean=rows.mean(axis=0).tolist(),
        low=low,
        high=high,
        harm_gap=cost,
        harm=caps,
        passed=bool(passed),
    )


def evaluate(mode):
    review = json.loads((ROOT / "review.json").read_bytes())
    freeze = json.loads((ROOT / "freeze.json").read_bytes())
    if (
        review["manifest_sha256"] != digest("freeze.json")
        or review["verdict"] != "pass"
        or review["run_id"] != RUN
        or review["reviewer_session"] == freeze["executor_session"]
    ):
        raise ValueError("unapproved freeze")
    for k, v in freeze["frozen_files"].items():
        if v != digest(k):
            raise ValueError(k)
    if mode == "evaluate" and (ROOT / "measurements.npy").exists():
        raise FileExistsError("evaluation already exists")
    policy = json.loads((ROOT / "fits.json").read_bytes())
    if len(policy) != R:
        raise ValueError("missing fit")
    if mode == "replay":
        for i, p in enumerate(policy):
            q = fit(draw(1, i, 8192))
            for k in p:
                np.testing.assert_allclose(p[k], q[k], rtol=0, atol=1e-11)
    rows = np.stack([measure(draw(2, i, 4096), p) for i, p in enumerate(policy)])
    results = summary(rows)
    if mode == "evaluate":
        with (ROOT / "measurements.npy").open("xb") as f:
            np.save(f, rows)
        write("results.json", results)
    else:
        np.testing.assert_allclose(
            rows, np.load(ROOT / "measurements.npy"), rtol=0, atol=1e-12
        )
        saved = json.loads((ROOT / "results.json").read_bytes())
        for k in ["mean", "low", "high", "harm_gap", "harm", "passed"]:
            np.testing.assert_allclose(results[k], saved[k], rtol=0, atol=1e-12)
    print(json.dumps(results))


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare()
    elif sys.argv[1] in ("evaluate", "replay"):
        evaluate(sys.argv[1])
    else:
        raise ValueError("choose prepare, evaluate or replay")
