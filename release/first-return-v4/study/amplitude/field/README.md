# RobotShop field feasibility audit

**Decision.** The pinned BizITObs export yields zero identifiable first-return events and zero eligible independent deployments. This audit checked input availability and timing only. The first-return performance study uses the simulated cosine sources.

The registry separates the business-process event logs from the RobotShop time series. RobotShop is a monitored application with Application and Service tables on the same timeline. Application has 8,834 rows and Service has 8,835 rows. They share 8,834 timestamps. The Service table contains 21 named KPI entities, including `robot-shop`. The Application table contains the `Robot-Shop` KPI entity. These are names in KPI headers. The alert channels do not carry event IDs or service and deployment IDs. [Pinned source registry](https://github.com/BizITObs/BizITObservabilityData/blob/fec39821ee492aa4874e562d03695ce2e64a39a1/Complete/README.md)

| Export | Rows | KPI columns | Binary alert channels | Buckets with an alert | Nonzero alert cells | Eligible events |
|---|---:|---:|---:|---:|---:|---:|
| RobotShop Application | 8,834 | 4 | 35 | 8,800 | 50,243 | 0 |
| RobotShop Service | 8,835 | 72 | 35 | 8,801 | 50,249 | 0 |

Each alert-positive bucket lacks an event identifier, the originating service and deployment, a measured return-cue receipt time, and an independent old-versus-new workload label. A single event may occupy multiple buckets or appear in both views. Counts refer to alert-positive buckets and cells. Both inspected calls KPIs have a value in every exported bucket. The order of the two exported timestamps alone cannot establish that a cue was available at forecast time, since the tables lack alert occurrence and receipt clocks and KPI collection latency.

These examples use the first three nonzero `Abnormal termination` buckets in each source file. Row indices are one-based and include the header. Clock times follow the CSV's timestamp strings on 2023-03-13. They locate consecutive records in the export.

| CSV | Alert bucket row and time | Next KPI row and time | KPI entity | Event/service/deployment IDs | Return-cue receipt time | Workload label and source |
|---|---|---|---|---|---|---|
| Application | 9 · 10:03:00 | 10 · 10:03:10 | Robot-Shop | Unavailable | Unavailable | Unavailable |
| Application | 10 · 10:03:10 | 11 · 10:03:20 | Robot-Shop | Unavailable | Unavailable | Unavailable |
| Application | 11 · 10:03:20 | 12 · 10:03:30 | Robot-Shop | Unavailable | Unavailable | Unavailable |
| Service | 9 · 10:03:00 | 10 · 10:03:10 | robot-shop | Unavailable | Unavailable | Unavailable |
| Service | 10 · 10:03:10 | 11 · 10:03:20 | robot-shop | Unavailable | Unavailable | Unavailable |
| Service | 11 · 10:03:20 | 12 · 10:03:30 | robot-shop | Unavailable | Unavailable | Unavailable |

The two event logs supply business case identifiers, activity names, and business event times. The augmented BPI2012(A+O) log contains 92,093 rows and 13,087 case IDs. The synthetic L2C log contains 20,086 rows and 3,884 case IDs. Neither contains a field that joins individual business events to a RobotShop service or deployment. Their event date ranges also end before the RobotShop KPI trace starts. [Pinned BPI2012 log](https://github.com/BizITObs/BizITObservabilityData/blob/fec39821ee492aa4874e562d03695ce2e64a39a1/Complete/Event%20Logs/BPI2012%28A%2BO%29.csv) · [Pinned L2C log](https://github.com/BizITObs/BizITObservabilityData/blob/fec39821ee492aa4874e562d03695ce2e64a39a1/Complete/Event%20Logs/L2C.csv)

The previous application-level holdout used 91 time windows from one deployment timeline as an external next-observation check with no supplied return tag. The event audit does not reuse that holdout as an event cohort. A later operational study would require a joinable control-plane or workload log giving event, service and deployment IDs, independently assigned workload identity, and the availability time of the cue before the KPI target. This export supplies no eligible units for a deployment-disjoint split or an evaluation sample-size calculation.

## Replay

Run `python study/amplitude/field/audit_metadata.py` from the extracted release. The script uses the Python 3.12 standard library and fetches six pinned upstream files. It verifies every SHA-256 and prints the result JSON. Compare it with [metadata.json](metadata.json). The source headers and counts were checked against the CSVs. The package contains summaries and row references. Raw telemetry is available from its source under [CDLA-Sharing-1.0](https://github.com/BizITObs/BizITObservabilityData/blob/fec39821ee492aa4874e562d03695ce2e64a39a1/LICENSE).

