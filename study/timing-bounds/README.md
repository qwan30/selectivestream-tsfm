# Timing uncertainty in fixed-action serverless replay

This package measures how far the simulated Representative Unified Metric (RUM) can move when minute counts, ordered service durations and replica targets stay fixed. Each minute admits all ordered integer-millisecond placements, including simultaneous requests. The reference places requests at evenly spaced midpoints. Each episode starts with an empty pool and includes the final drain. [FeMux metric, Section 4](https://cirrus.ece.ubc.ca/papers/eurosys26_femux.pdf)

## Reproduce with one CPU worker

From the extracted package directory, use Python 3.12.10 and the pinned dependencies. With [uv](https://docs.astral.sh/uv/), each command below selects the interpreter and dependencies. A fresh installation may download the Python runtime and packages. Simulations use local CPU. Supply a **new** output path for each run. The synthetic runs need neither Azure traces nor cloud credentials.

```powershell
uv run --no-project --python 3.12.10 --with-requirements requirements.txt -- python -B reproduce.py quick repeat-quick
```

```powershell
uv run --no-project --python 3.12.10 --with-requirements requirements.txt -- python -B reproduce.py full repeat-full
```

If the three pinned dependencies are already installed in a Python 3.12.10 environment, use `python -B reproduce.py quick repeat-quick` or `python -B reproduce.py full repeat-full` directly. Rerun the PDF builder against the archived results with `python -B build_report.py regenerated-report.pdf`. The development timeout is per method and case. Runtime and classifications near the cutoff can vary by machine. Use the archived per-case outcomes for the reported decision.

## Read the results

| File | Contents |
|---|---|
| `technical-report.pdf` | English technical report, matched comparison and decision on the synthetic development frame |
| `registration.md`, `registration.json`, `dev-freeze.json` | Prespecified tolerance, coverage gates, scope, time of registration and frozen code hashes |
| `proof.md`, `bounds.py` | Conditions and derivations for each structural bound and its executable implementation |
| `pilot/oracle-results.json`, `pilot/oracle-profile.json` | Exact extrema, witnesses, domains, operation counts and process resource measurements |
| `dev/decision.json`, `dev/dev.tsv`, `dev/cases.json` | Coverage decision, matched classifications with timeouts, and exact development inputs |
| `prior-art.tsv`, `novelty.md` | Primary sources, scope of prior methods and limits of the novelty assessment |
| `legacy-index.md`, `evidence/` | Curated inputs from the earlier FeMux CPU pilot, provenance and instructions for that separate study |

Define `E` as the maximum absolute difference between the cost at an admissible placement and the uniform reference. For each case the reported interval contains `E`. A feasible placement independently replayed at cost difference `L` proves `E ≥ L`. An upper certificate `U` bounds every supported placement. Compare both with `τ = 0.1 × max(reference RUM, 1 RUM)`. A case is **above** when a witness exceeds τ, **within** when the upper bound is at most τ, and **unknown** otherwise. Equality is within tolerance. Fractional RUM is stored in integer units with denominator 12,461,250.

Two single-request controls span all 60,000 offsets in a real minute. The other seven oracle controls exhaust their explicitly listed grids. The engine uses single-request concurrency on each pod, ordered FIFO service and a fixed 1,000 MB allocation per pod. Exact clock semantics and special-case assumptions are given in `proof.md`. The prior Azure pilot supplies motivation. All new cases in the development comparison are synthetic.

## Provenance

The packaged replay engine is pinned by SHA-256 in `common.py` and `registration.json`. The prior FeMux study, reference implementation and Azure data attribution are indexed in `legacy-index.md` and the referenced records. Third-party publications, datasets and dependencies retain their respective terms. This handoff records the authorship and provenance available in the project and grants no new permissions on the project author's behalf.
