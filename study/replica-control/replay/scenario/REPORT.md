# B2 historical-scenario planning on Azure 2019 development apps

The historical planner used 1,333 completed 15-minute train trajectories from 16 owners. Eight other owners supplied the two calibration dates. Three neighbors gave summed RUM 2,015.04 versus 2,626.91 with one neighbor. Both dev variants use the locked three-neighbor setting. [Protocol](protocol.md) · [Calibration and source hashes](planner-001/calibration.json)

On 12 development owners over days 11–12, both planners had higher total RUM than the causal FeMux port in every timing environment. In the primary environment, removing the prior-day feature reduced the planner's RUM by 1,041.37. The history variant had 5,633 cold starts and 166,637.35 wasted GB-seconds across 18,981 completed requests. The recent-only variant had 4,425 cold starts and 160,126.77 wasted GB-seconds. These figures describe this retrieval key, fixed action grid, occupancy approximation and constant continuation. The comparator was added after the first development run. [Paired app-day records](planner-001/paired-scores.tsv)

| Within-minute arrivals | Startup (ms) | FeMux port RUM | History RUM | Recent-only RUM | History gain vs. port, % [95% CI] |
|---|---:|---:|---:|---:|---:|
| Evenly spaced | 808 | 1,627.98 | 6,223.02 | 5,181.65 | −282.25 [−583.86, −69.09] |
| Evenly spaced | 5,000 | 1,765.99 | 6,333.37 | 5,293.73 | −258.63 [−573.33, −56.35] |
| Simultaneous | 808 | 8,692.21 | 13,701.36 | 12,577.60 | −57.63 [−106.43, −16.04] |
| Simultaneous | 5,000 | 8,692.21 | 13,701.36 | 12,577.60 | −57.63 [−106.43, −16.04] |

Gain is 100 × (1 − planner RUM / FeMux RUM). Percentile intervals resample paired owners within the registered day-one workload strata 10,000 times, conditional on the two dates. Each row describes the same 18,981 invocations in one environment. The two startup settings produced equal aggregate RUM in the simultaneous case. The full table separates both dates and preserves queue, cold and waste components in the per-episode data. [Day-specific and pooled summary](planner-001/summary.tsv)

The policy simulates the next 15 counts from each retrieved train scenario using observed state counts at the tick. It estimates residual service and startup times from previous-day duration and the registered startup setting. Every candidate first target uses the same pre-action quantile continuation. This controls access to future service marks but introduces a residual-time approximation. Exact caching reuses identical simulated situations. Calibration took 1.78 s with peak working set 181.03 MiB. Dev took 18.27 s with peak working set 183.40 MiB. These are total local process measurements including batched prefix-key preparation, simulation and output; they do not measure online controller latency on Knative. [Calibration timing](planner-001/calibrate-0-receipt.json) · [Dev timing](planner-001/dev-0-receipt.json)

Replaying all 192 dev action tapes reproduced the recorded costs, completions and every latency. Eight independent empty-state first-action examples agreed with reference episodes. Regenerate in an unused output directory with the FeMux Python environment.

```powershell
$python = (Resolve-Path 'study/replica-control/femux/.venv/Scripts/python.exe').Path
$scenario = 'study/replica-control/replay/scenario'
$out = Join-Path $scenario ('replay-' + [guid]::NewGuid())
& $python -B "$scenario/run.py" $out calibrate
if ($LASTEXITCODE) { exit $LASTEXITCODE }
& $python -B "$scenario/run.py" $out dev
if ($LASTEXITCODE) { exit $LASTEXITCODE }
& $python -B "$scenario/summarize.py" $out
```

The summary reads the matching FeMux port reference in `replay/runs/b2-cpu-001`. [Verification and output hashes](planner-001/verification.json)
