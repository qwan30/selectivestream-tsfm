# FeMux CPU reproduction, 2 December 2026

The released Figure 11 left archive reproduces all eight stored reference points within the tolerances in `archive-receipt.json`. The default FeMux row contains 85,541 cold starts, 14,992,820.9518 wasted GB-seconds and RUM 219,511.5603. All three FeMux variants have the same 2,511 application IDs. Keep-alive has six additional IDs and the paper's eligibility count is 2,523. The cause of the remaining ID differences is unresolved. The repository excludes the left-panel FeMux–FaaSCache comparison from its raw-trace reconstruction instructions. [Pinned artifact README](https://github.com/ubc-cirrus-lab/femux/blob/5c5909b7d1ec92a98c792fef1be4d1b4ed15cea6/README.md)

## Figure 11 right

The CPU run regenerated function-level invocation/duration records from D01, transformed them into application concurrency, ran the five enabled forecasting engines and the four block features, fitted a small cluster router, and invoked the released block aggregator and cost functions. The two dev applications and three training applications were selected by metadata from the authors' small-app split and the independently hashed owner split. The selection rule requires a stable owner and memory metadata on each of the first twelve days and takes lexicographically first apps with distinct owners. These five apps support a pipeline check. Sampling probabilities for a population estimate are unavailable.

| Figure 11 right, two dev apps | Cold starts | Wasted GB-s | RUM | Allocation as % of own keep-alive |
|---|---:|---:|---:|---:|
| Packaged default FeMux subset, literal plot window | 778 | 102,734.76 | 1,659.17 | 68.50% |
| Regenerated five-arm, fixed-k offline subset, literal plot window | 686 | 62,294.67 | 1,179.17 | 50.46% |
| Packaged default FeMux subset, common window | 778 | 102,734.76 | 1,659.17 | 72.11% |
| Regenerated five-arm, fixed-k offline subset, common window | 686 | 62,294.67 | 1,179.17 | 52.89% |

The literal invocation denominator spans 13 complete blocks, numbered 21 through 33, and includes 45,278 raw requests. The FeMux scorer subtracts one horizon before emitting complete 504-minute blocks, so its last emitted block is 32. Restricting both policies and the denominator to blocks 21 through 32 yields 43,925 raw requests and 39,362 container invocations. Their denominators differ because the authors combine function concurrency by maximum for multi-function apps. On the common window, regenerated keep-alive has 161 cold starts and 158,261.36 wasted GB-s. The released keep-alive subset has 161 cold starts and 160,138.65 wasted GB-s. The source of the remaining memory difference is unresolved. The Aquatope input protocol reserves the first seven days for training and a further 48 input steps. The plotting code uses its fixed starting block 21, at minute 10,584, and an exclusive denominator endpoint of minute 17,136. Its default plotting entry point omits the Aquatope curve and the left plot. [Author scorer](https://github.com/ubc-cirrus-lab/femux/blob/5c5909b7d1ec92a98c792fef1be4d1b4ed15cea6/code/results/gen_results.py) · [Figure 11 plotting code](https://github.com/ubc-cirrus-lab/femux/blob/5c5909b7d1ec92a98c792fef1be4d1b4ed15cea6/plots/plots/plotters/sec_5_prior_work.py)

The released archive row in the comparison comes from `504_test.zip`, member `default_StandardScaler_femux_Density_Linearity_Stationarity_Harmonics_cold_starts_wasted_mem.pickle`. Its name lacks the kmeans tag used by the current plotter. The exact correspondence between its classifier version and the plotter's generated file remains unverified. The two generated dev applications retain all raw functions seen on days 1–12. The training prefix covers days 1–8. The wrapper uses a per-function outer join to stitch dates before calling the author's reformatter and checks per-day join uniqueness and durations. The reduced run uses the current five enabled arms, application-level FFT, ten clusters and seed 20261202. The full upstream grid reaches 1,000 clusters. Holt, exponential smoothing, SETAR, function-level FFT, the full split, Aquatope training and IceBreaker regeneration remain outside the completed run. The 479.99 difference in RUM between the two literal FeMux rows is a reproduction discrepancy.

**Normalization correction.** The immutable `partition-run-v2/receipt.json` expresses the two archived normalized percentages relative to *regenerated* keep-alive, producing 101.50% for the archived keep-alive point. For reported panel comparisons, `panel_report.py` reads the archived numerator and its own archived denominator directly and computes both timing windows. Each keep-alive point is 100% in the canonical table. Future runs of `partition_run.py` use the corrected archive denominator. [Canonical panel table](../baseline-reproduction.tsv)

## Author compatibility and causal action traces

`kmeans.test_kmeans` assigns a forecaster to each cluster using costs on the evaluation rows. The source preprocessing also drops a block when all realized forecaster metrics equal zero. The offline run retains those choices on this dev partition. They require future block outcomes. The small causal routing port selects each block's arm using the preceding 504 observed minutes, a frozen train-only map and all decision ticks. For forecasts below 3,000 its growth-cap guard certifies the target-minute observation cannot change the cap. The port rejects inputs reaching the threshold. Its day-statistic-derived concurrency is retrospective environment telemetry in the author pipeline. Application at a serving endpoint requires past telemetry available to the controller. [Released cluster assignment](https://github.com/ubc-cirrus-lab/femux/blob/5c5909b7d1ec92a98c792fef1be4d1b4ed15cea6/code/clustering/kmeans.py#L52) · [Released block data preparation](https://github.com/ubc-cirrus-lab/femux/blob/5c5909b7d1ec92a98c792fef1be4d1b4ed15cea6/code/clustering/pre_processing.py)

The artifact's default FFT generator uses a 120-minute observation window. Its individual scorer configures a 60-minute offset. Its FeMux stitcher also moves the start of an FFT block by 60 ticks and retains the original end. These differences are preserved on the offline compatibility route. The B1 port emits per-minute integer targets with the real 120-tick forecast timing. The day 2–8 B2 model also prices the FFT arm at its actual tick for the training cost labels. It uses 57 active training blocks with targets wholly inside minutes 1,512 to 11,088 (end exclusive), three owners and seed 20261202. Recomputing FFT labels changed zero of ten cluster-arm choices in this sample. The earlier day 2–8 model and the B1 model remain available for audit. [B2 model with aligned timing](b2-router-aligned.json)

## Runtime and storage

The desktop has an AMD Ryzen 5 7535HS, six physical cores, twelve logical processors and 15.2 GiB of OS-visible RAM. One worker with one BLAS and OpenMP thread ran these kernels. Input streaming took 23.49 seconds and peaked at 103,899,136 bytes. Left archive aggregation took 12.96 seconds inside its Python invocation and peaked at 82,853,888 bytes. The first partition run completed the training artifacts and router, then ceased during the first dev app with no exit receipt. Its log and outputs were preserved. The second run refitted from the three hashed training tables; its router hash exactly matched the first run. The resumed dev run took 176.36 seconds and peaked at 389,529,600 bytes. Its app component stages took 100.91 and 72.45 seconds, respectively. The training time is excluded from the resumed run's wall time.

The locked Python environment occupies 490,249,476 file bytes. The sparse checkout, including its Git data and inspected release archives, occupies 619,261,413 bytes. The source D01 archive occupies 142,968,140 bytes. The extracted five-app slice occupies 515,827 bytes. The two run-output directories occupy 263,334 and 637,278 bytes, exclusive of external log files. These are logical file sizes. Available space on D: at the end of the run was about 18.2 GB.

For planning only, multiplying the two observed 12-day per-app times by the 23,690 small IDs gives 477–664 single-worker hours. Dividing by six gives an ideal 79–111 hours if all six cores sustain single-worker speed. The two dev apps provide no basis to extrapolate to the 569 medium and 15 large IDs, the full eight-forecaster configuration or peak storage. Full-panel runtime on this host remains unmeasured. The authors recommend a 150 GB disk and estimate approximately 120 forecasting hours on 16 cores under their configuration. [Author resource estimates](https://github.com/ubc-cirrus-lab/femux/blob/5c5909b7d1ec92a98c792fef1be4d1b4ed15cea6/README.md)

## Replay on Windows

Use Python 3.12.10. Run from `study/replica-control/femux` with the verified Azure tarball at the path below. The data source, license and schema are in the project's D01 manifest. The FeMux checkout is MIT licensed. The left archive SHA-256 is verified before ZIP access. All imported public dataframe pickles here are restricted to the necessary NumPy and pandas constructors from the pinned Git blob. The original ID-list pickle files and the hashes of the 36 filtered CSVs are recorded in `partition-v1/receipt.json`.

```powershell
git clone --filter=blob:none --sparse https://github.com/ubc-cirrus-lab/femux upstream
git -C upstream checkout --detach 5c5909b7d1ec92a98c792fef1be4d1b4ed15cea6
git -C upstream sparse-checkout set --no-cone '/code/' '/plots/plots/plotters/' '/plots/data/faascache_data/' '/plots/data/hashapps_by_size/' '/plots/data/504_test.zip' '/README.md' '/requirements.txt' '/LICENSE'
uv venv --python 3.12 .venv
uv pip sync --python .venv/Scripts/python.exe requirements-lock.txt
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:PYTHONWARNINGS='ignore'
& .venv/Scripts/python.exe author_archive.py
& .venv/Scripts/python.exe partition_inputs.py ../../../data/public/replica-control/azurefunctions-2019.tar.xz fresh-input
& .venv/Scripts/python.exe -u partition_run.py fresh-input fresh-run
& .venv/Scripts/python.exe fit_b2_router.py fresh-run fresh-run/router.json fresh-b2-router.json --align-fft
& .venv/Scripts/python.exe panel_report.py baseline-check.tsv
```

On this workspace the actual resumed command was `partition_run.py partition-v1 partition-run-v2 --resume-train partition-run-v1`. Use a fresh destination for a new run. The final command above rebuilds the canonical table from the retained run v2 blocks and public archives. Each `*.trace.npz` contains generated concurrency, raw and container invocations, daily memory and durations. Each `*.forecasts.npz` contains regenerated per-minute arm forecasts. The two action files per dev app distinguish the offline selector from train-only switching. `scored-blocks.tsv` contains both cold counts and GB-seconds. The run receipt hashes every generated file for its completed stage.
