# Independent holdout/deployment recheck

Date: 2026-12-29 (workspace clock)
Scope: R23 holdout and deployment gate only. R22 and prior locks were not modified.

## Measured observations

- Local sealed files are present and tracked at the repository commit `181856b`.
  - `data/episodes/sealed_heldout/robotshop/inputs.jsonl`: 91 input rows, SHA-256 `54fbb3bcfb7a1af2f97e14af691c4bd29874c996690e31976dc0e7607344bdf3`.
  - `data/episodes/sealed_heldout/robotshop/targets.csv`: 91 data rows plus header, SHA-256 `7c0eada4002539d51e274542f5489782ece17dc3b2b39cff969d9ff34d9c36d6`.
  - `data/episodes/sealed_heldout/synthetic/inputs.jsonl`: 768 input rows, SHA-256 `6ca49198b3eae2576693629bb5de00c5d9591ad1165841d3f2ea29390ffd410f`.
  - `data/episodes/sealed_heldout/synthetic/targets.csv`: 960 data rows plus header, SHA-256 `201216a3693bd9dd7db7cf80adc5c9730c6663fcae4ccfd6a154330dca232ad2`.
  - `data/sealed_heldout/robotshop/Application.csv`: 8,834 data rows plus header, SHA-256 `eb7599a1b7283cb8872e72a901cec5e77b1bf3602b1e8d2d5b5c3ae236269aa4`.
- `data/episodes/lineage.tsv` labels the RobotShop group as `sealed_heldout / robotshop-deployment / unit`, but it does not include a deployment collection receipt, label provenance, or an evaluation protocol for this group.
- The release-v9 study contract declares the primary scope as a one-dimensional scalar model under synthetic probability laws and records zero qualified field events. The RobotShop files therefore cannot be treated as a registered field validation result merely because they exist.
- `release/first-return-v9/study/run.py` is a frozen 12-cell synthetic experiment runner. It generates its own PCG64 streams and does not accept the sealed episode JSONL or RobotShop CSV as inputs.
- `evaluation/predict.py` is a generic JSONL-to-CSV adapter runner. No repository module exposes a registered zero-argument factory for the sealed RobotShop schema, and no score receipt binds those inputs, a validated adapter, and the target file.
- The only matching adapter configs found locally point to `amazon/chronos-2`. The corresponding local `adapter_model.safetensors` files are untracked experiment outputs, while `models/` is empty. The public GitHub tree at commit `181856b9de645a64c0087b16d6b01f47c813e685` has 7,371 entries, contains the sealed data and adapter config JSONs, and contains zero files with extensions `.pt`, `.pth`, `.ckpt`, `.safetensors`, `.bin`, or `.onnx`.

## Inference

The files provide candidate held-out inputs and target rows, but no qualifying deployment-label provenance, compatible frozen checkpoint/factory, or pre-registered scoring receipt. Running a generic baseline or adapting an unrelated Chronos pilot would create a new exploratory analysis and would not satisfy the release gate for deployment validation. Existing pilot receipts are for different protocols and cannot substitute for a fresh holdout receipt.

## Gate decision

`EXT-HOLDOUT-LABELS` remains `OPEN`.

- `deployment_labels_verified`: false
- `fresh_holdout_score_receipt`: false
- `deployment_validation`: BLOCKED_EXTERNAL
- permitted manuscript wording: conclusions limited to the observed synthetic evaluation scope
- forbidden wording: deployment validated, production-ready, or broad external validity

No score receipt was fabricated and no holdout data were modified.

