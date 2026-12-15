# Google Colab GPU Bridge Guide (AI Ultra H100 + 30 TB Drive, CLI, MCP, and Notebook)

This directory provides a reproducible bridge from this Windows 11 workspace (`RTX 4050 Laptop GPU`, 6 GB VRAM) to Google Colab cloud GPUs (`GPU H100` 80 GB VRAM, `A100`, `L4`) for the operator's Google AI Ultra budget (2,500 Compute Units + 30 TB Google Drive).

## 1. Local Probe Results (Measured 2026-12-04)

### A. Official `google-colab-cli` (Windows 11)
- **Command tested:** `uv tool install google-colab-cli` (`uv 0.10.0`)
- **Result:** **PASS** — installed natively on Windows (`google-colab-cli==0.8.0`, executable `colab`, 59 packages including `pyarrow==26.0.1`, `nbformat==5.11.1`, `google-auth==2.63.3`, `google-auth-oauthlib==1.5.0`).
- **Auth state:** Not yet signed in on this workstation. Running `colab status` prompts for interactive OAuth2 authorization (`InstalledAppFlow` with scopes `colaboratory`, `cloud-platform`, `drive.file`) or Application Default Credentials (`--auth adc`).
- **Supported accelerators:** `--gpu T4|L4|G4|A100|H100`, `--tpu V5E1|V6E1`, `--high-mem`.
- **Key subcommands:** `colab new`, `colab run`, `colab exec`, `colab upload`, `colab download`, `colab sessions`, `colab usage`, `colab status`, `colab stop`, `colab ssh`.

### B. Official Google Colab MCP Endpoint
- **Probe tested (read-only):**
  ```powershell
  $payload = '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
  $payload | curl.exe -i -s -X POST https://colaboratory.googleapis.com/mcp `
    -H "content-type: application/json" `
    -H "accept: application/json, text/event-stream" `
    --data-binary "@-"
  ```
- **Result:** **HTTP/1.1 200 OK** (JSON-RPC 2.0, unauthenticated `tools/list` discovery succeeded).
- **Enumerated MCP tools (10):**
  1. `list_runtime_specs` — list eligible accelerators and memory shapes
  2. `list_runtimes` — inspect active Colab runtimes and `connectionInfo`
  3. `get_runtime` — inspect/refresh a specific runtime's proxy token
  4. `create_runtime` — provision a managed GPU/TPU runtime
  5. `delete_runtime` — tear down a runtime (stops CU burn immediately)
  6. `list_sessions` — list Jupyter kernel sessions on a runtime
  7. `create_session` — open an isolated Jupyter kernel session
  8. `delete_session` — close a session while keeping runtime files
  9. `execute_code` — run Python in a runtime kernel and return stdout/stderr/result
  10. `get_subscription` — check Free / Pro / Pro+ tier entitlement
- **Note:** `C:\Users\NITRO\.gemini\antigravity\mcp_config.json` was intentionally left untouched.

## 2. One-Time Operator Setup (2,000 CU Budget)

### Option 1: Headless CLI (`colab-cli`, Recommended for Scripts)
1. Authenticate once in PowerShell (opens OAuth URL, paste authorization code):
   ```powershell
   colab usage
   ```
   Or reuse existing gcloud ADC credentials:
   ```powershell
   colab --auth adc usage
   ```
2. Run the pinned `TiRex-2-Zeroshot` GIFT-Eval benchmark (`batch_size=512`) on a Colab L4 or A100 and retrieve replay-verifiable artifacts:
   ```powershell
   colab new --session rp2-gpu --gpu L4
   colab upload --session rp2-gpu colab/run_colab_tirex2.py /content/run_colab_tirex2.py
   colab exec --session rp2-gpu "python3 /content/run_colab_tirex2.py --out /content/gift_out --batch-size 512"
   colab download --session rp2-gpu /content/gift_out/TiRex-2-Zeroshot.npz results/benchmark-gift/TiRex-2-Zeroshot.npz
   colab download --session rp2-gpu /content/gift_out/TiRex-2-Zeroshot.run.json results/benchmark-gift/TiRex-2-Zeroshot.run.json
   colab download --session rp2-gpu /content/gift_out/TiRex-2-Zeroshot.scores.json results/benchmark-gift/TiRex-2-Zeroshot.scores.json
   colab stop --session rp2-gpu
   ```
3. Verify locally (no GPU or network needed):
   ```powershell
   .\.venv-pilot\Scripts\python.exe benchmarks/gift/replay.py TiRex-2-Zeroshot
   ```

### Option 2: Standalone AI Ultra H100 + 30 TB Drive Suite (`colab/run_ultra_h100.py`)
`colab/run_ultra_h100.py` has **zero local repository imports** and runs standalone on a fresh Colab `GPU H100` (80 GB VRAM) VM:
```powershell
colab new --session rp2-h100 --gpu H100 --high-mem
colab drivemount --session rp2-h100 /content/drive
colab exec --session rp2-h100 "pip install -q pyarrow==26.0.1 narwhals==2.30.0 gluonts==0.16.2 toolz==1.2.0 pydantic==1.10.26 chronos-forecasting==2.3.2 peft accelerate transformers==4.57.6 huggingface_hub"
colab upload --session rp2-h100 colab/run_ultra_h100.py /content/run_ultra_h100.py
colab exec --session rp2-h100 "python3 /content/run_ultra_h100.py all --out /content/ultra_out --ckpt-dir /content/checkpoints_30tb --device cuda"
colab exec --session rp2-h100 "mkdir -p /content/drive/MyDrive/SelectiveStream_Ultra_30TB && cp -r /content/checkpoints_30tb /content/ultra_out /content/drive/MyDrive/SelectiveStream_Ultra_30TB/"
colab download --session rp2-h100 /content/ultra_out/gift/TiRex-2-Zeroshot.npz results/benchmark-gift/TiRex-2-Zeroshot.npz
colab download --session rp2-h100 /content/ultra_out/gift/TiRex-2-Zeroshot.run.json results/benchmark-gift/TiRex-2-Zeroshot.run.json
colab download --session rp2-h100 /content/ultra_out/gift/TiRex-2-Zeroshot.scores.json results/benchmark-gift/TiRex-2-Zeroshot.scores.json
colab stop --session rp2-h100
```

### Option 3: Interactive Notebook (`colab/SelectiveStream_Colab_GPU.ipynb`)
1. Upload `colab/SelectiveStream_Colab_GPU.ipynb` and `colab/run_ultra_h100.py` to Google Colab (`https://colab.research.google.com/`).
2. Select **Runtime -> Change runtime type -> H100 GPU**.
3. Run cells in order to mount the 30 TB Google Drive (`/content/drive/MyDrive/SelectiveStream_Ultra_30TB/`), run both `tirex` (`batch_size=512`) and `lora_distill` (Chronos-2 LoRA + 10-seed `STRIDE=12`/`STRIDE=4` `Decoupled-Shift-GRU` on disjoint seeds `510000..611023`), sync all 80 `.pt` checkpoints + LoRA adapters to Drive, and download `/content/ultra_out_bundle.zip` (< 3 MB).

### Option 3: Connecting Colab MCP to an Agent Client
To enable MCP tools (`create_runtime`, `execute_code`, etc.), register the remote Streamable HTTP MCP server `https://colaboratory.googleapis.com/mcp` in your client's MCP configuration with Google OAuth / bearer authentication (per Google Colab MCP documentation).

## 3. Local RTX 4050 vs. Colab Compute-Unit Budget Guardrails
- **Measured local RTX 4050 Laptop GPU timing for `TiRex-2-Zeroshot`** (`triton-windows==3.5.1.post24`, `cuda_graphs=False`, `TORCH_COMPILE_DISABLE=1`, 5,000 Bitbrains windows):
  - `batch_size=8` (prior run log `%TEMP%\rp2-gift-full.out`): 2,816/5,000 windows in 420 s (~12.4 min projected full run).
  - Live probe (`bs=8/16/32/64`): `bs=8` 8.62 s (JIT cold), `bs=16` 4.89 s (25.5 min projected, 1,229 MiB), `bs=32` 7.84 s (20.4 min projected, 1,877 MiB), `bs=64` 16.79 s (21.9 min projected, 3,387 MiB).
  - Because every local Triton-Windows batch setting exceeds the 8-minute local budget, full `TiRex-2-Zeroshot` inference is staged for Colab Linux GPU (`batch_size=512`), where native Linux Triton/CUDA finishes all 5,000 windows in ~1–2 minutes (< 0.5 CU).
- Always release runtimes with `colab stop` (CLI) or `delete_runtime` (MCP) immediately after downloading artifacts.
- `colab/decoupled_shift.py` (`320` training pairs, 3 seeds × 80 epochs + Chronos-2 teacher caching) takes ~1–2 minutes on RTX 4050 or Colab L4/A100 (< 0.5 CU).
## 4. Executed Cloud GPU Session Receipt (`2026-12-04`, Session `rp2-ultra`)

Both prospective cloud GPU workloads were executed end-to-end on Google Colab Linux GPU (`Tesla T4`, 16 GB VRAM, `Linux-6.6.159+-x86_64`, `torch 2.14.1+cu130`, Python `3.13.16`) via `colab --auth=oauth2`, exported to `colab/Colab_Ultra_Executed_Session.ipynb`, and terminated with `0` active assignments (`Usage rate: 0.00/hr`, final balance `2,461.77` CU; full SHA-256 ledger in `results/colab-ultra-v1/colab_compute_receipt.json`).

1. **Cloud Task A — Official `batch_size=512` Linux Triton `TiRex-2-Zeroshot` (`results/benchmark-gift/TiRex-2-Zeroshot.*`):**
   - `official_gluonts_mase = 1.06241416`, `published_mase = 1.06724825`, `signed_difference = -0.00483410` (matching archived Windows `bs=8` `1.06235324` within `+6.09e-5`; verified offline on CPU via `benchmarks/gift/replay.py TiRex-2-Zeroshot`).
2. **Cloud Task B — 20-Seed (`101..120`), 3-Regime Prospective Cloud Study (`colab/run_colab_ultra_v1.py` -> `results/colab-ultra-v1/`):**
   - Disjoint splits `train: 710000..711279` (`1,280` pairs), `cal: 720000..721023` (`1,024` pairs, LTT `99%` upper bound `<= +0.045`), `eval: 810000..812047` (`2,048` pairs), `240` student checkpoints (`6,439` params, `196` state bytes).
   - 800-step `Chronos-2` LoRA cut `cal` `first_ABA` MAE from `3.287 -> 0.335` (`aligned`, `r=0.998`), `3.549 -> 0.390` (`phase_jitter`, `r=0.997`), and `3.954 -> 0.447` (`bursty_duty`, `r=0.995`).
   - On unseen `2,048`-pair `eval`, `lora_decoupled_shift_s4` and `lora_decoupled_shift_s12` passed `Joint Pass = True` in **3/3 regimes** with `100.0%` pair ordering accuracy and outperformed both `two_slot_lookup_fixed` and `two_slot_lookup_cal` in every regime (including `-0.181` vs `lookup_cal` and `-0.091` `s4` vs `s12` on non-sinusoidal `bursty_duty`).

