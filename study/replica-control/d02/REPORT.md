# Azure 2021 within-minute timing on development invocations

Reconstructing arrivals from minute counts reversed the RUM ordering of target zero and the previous-busy policy in six of 24 prespecified comparisons. All six involve these same two policies. Other contrasts, including those with fixed target one, retained their sign. The high-resolution reference is an inferred timestamp in an anonymized trace. Replica occupancy, cold starts and RUM are simulation outputs. [Paired contrasts](d02-sensitivity-001/contrasts.tsv) · [Microsoft dataset schema and attribution](https://github.com/Azure/AzurePublicDataset/blob/77ed9f007086c68a9780a2091a1259523fef508d/AzureFunctionsInvocationTrace2021.md)

115 function keys appeared in the first day, below the 256-key sampling cap, so all entered both 6-hour windows. The next two windows contained 35,956 and 9,410 requests respectively. Each environment includes 41,400 function-minutes per window. All counted requests completed in each run. A published duration rounded below 1 ms for 30 selected records on day two and 32 on day three; the replay assigned each one ms. [Registered design](protocol.md) · [Cohort](d02-sensitivity-001/cohort.tsv)

| Window | Startup (ms) | RUM difference, zero minus previous-busy at inferred start | At uniform arrivals | At simultaneous arrivals |
|---|---:|---:|---:|---:|
| Day 2 | 808 | +718.53 | −53.13 | −448.33 |
| Day 3 | 808 | +152.77 | −313.70 | −320.53 |

With 5,000 ms startup, simultaneous arrivals also changed the sign on both days. As one example of the mechanism at 808 ms startup, the previous-busy policy on day two incurred 2,462 cold starts at inferred starts, 2,235 at evenly spaced starts, and 13,137 at simultaneous starts. Its ready-idle pod-seconds changed from 278,783.55 to 245,538.34 and 561,099.81 respectively. Total busy pod-seconds remained 117,986.36 because the same service marks completed. The zero-target policy and the previous-busy policy use no FeMux forecasts. D02 measures this contrast on this cohort and cannot estimate a D01 or IBM effect. [All components, windows and timing cells](d02-sensitivity-001/totals.tsv) · [Per-function rows](d02-sensitivity-001/by-function.tsv)

The pinned RAR is 18,444,269 bytes and its single CSV member is 305,388,316 bytes with 1,980,951 records. Two sequential streams returned the same CSV digest. The Python process took 55.40 s wall time and peaked at 37.82 MiB working set. The sampled UnRAR child peak was 534.63 MiB. TSVs occupy 904,013 bytes. The decoder created no decompressed on-disk copy. [Run receipt, hashes and environment](d02-sensitivity-001/receipt.json)

```powershell
$d02 = 'study/replica-control/d02'
$file = 'AzureFunctionsInvocationTraceForTwoWeeksJan2021.rar'
$rev = '77ed9f007086c68a9780a2091a1259523fef508d'
if (!(Test-Path "$d02/$file")) { curl.exe -fLsS "https://raw.githubusercontent.com/Azure/AzurePublicDataset/$rev/data/$file" -o "$d02/$file" }
& .venv-pilot/Scripts/python.exe -B "$d02/sensitivity.py" "$d02/replay-$([guid]::NewGuid())"
```

The runner checks the compressed SHA-256 before streaming. It accepts `--unrar` for an explicit UnRAR executable. [Runner](sensitivity.py) · [Run log](d02-sensitivity-001.log)
