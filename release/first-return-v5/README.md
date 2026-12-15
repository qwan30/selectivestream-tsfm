# First-return recall study

This TMLR double-blind package contains the paper, supplemental evidence and exact replay instructions. Start with the [paper](paper/manuscript.pdf), [clipping protocol](study/clipping/PROTOCOL.md), [held-out score](results/clipping-v1/metrics.json) or [replay guide](REPLAY.md).

The [independent replication](study/clipping/REPLICATION.md) uses 65,536 fresh pairs with unchanged policies. Its [score](results/clipping-replication/metrics.json) is reported separately from the original 16,384 pairs.

The CPU experiment compares clipping and sign with a common anchor, sign estimate and target ABC harm. The supplement includes the frozen policy constants, split ledger, forecast commitment, simulated outcomes and analysis. The [historical summary](KET_QUA.md) describes the previous revision. The earlier experiments and metadata audit are retained as evidence of the corresponding historical claims in the paper.

The template is distributed with [its TMLR license](paper/tmlr-LICENSE). The field audit attributes the underlying public data source under CDLA-Sharing-1.0. The archive stores its metadata audit, while the raw telemetry is hosted with the source.
