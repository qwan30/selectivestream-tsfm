# R23 holdout scoring attempt

The repository contains sealed local files under `data/episodes/sealed_heldout` and `data/sealed_heldout`. Their schemas are episode inputs, target rows, and RobotShop telemetry. The only frozen release-v9 scorer inspected is `release/first-return-v9/study/run.py`, which accepts the generated 12-cell synthetic experiment protocol and does not accept these episode files.

No compatible, pre-registered scoring entrypoint, deployment-label mapping, or score receipt was found for the sealed files. Running an unrelated scorer against them would create an invented evaluation rather than evidence for the paper claim. The files are therefore recorded as present in `HOLDOUT_DATA_AUDIT.json`, while deployment validation remains unverified.
