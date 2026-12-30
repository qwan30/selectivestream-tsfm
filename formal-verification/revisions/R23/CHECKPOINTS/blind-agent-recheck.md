# Independent blind-review recheck

## Scope

This checkpoint independently inspected the current R23 release artifacts and all stored final-blind review attempts. It does not create or infer a reviewer verdict.

## Measured artifact hashes

- `release/first-return-v9/paper/manuscript.pdf` SHA-256: `89f3440cb1f979907df13c1dfbe9d5ebc0c2617bf75a3f82267b707c6207d67a`
- `release/selectivestream-first-return-v9-tmlr.zip` SHA-256: `20d14302cdfa9cf37ac79f8ce6bd60789bbfc82ca6dd063325eecd106dcee313`
- `release/first-return-v9/analysis-receipt.json` SHA-256: `ea72dc2d9462c853889637a40c16bd810564ecd2a52bfa0cb50dd2bf7dad44b2`

`FINAL_REVIEW_RECEIPT.json` binds these three current artifact hashes and reports `status: BLOCKED`.

## Reviewer backend evidence

- The stored fresh Gemini attempt reports authentication timeout before a reviewer response.
- The stored fresh OpenAI attempt reports HTTP 401 `token_revoked` before review generation.
- Stored OpenRouter attempts for `openai/gpt-4.1` and `deepseek/deepseek-r1-0528` both report HTTP 401 `User not found` with empty content and no request-level verdict.
- The direct Google API probe reports HTTP 400 invalid API key before reviewer generation.
- `method-study.response.json` is a successful Codex method-review response with `VERDICT: PASS`, but it is a protocol/method review, not a fresh blind final review of the current PDF/ZIP bundle.
- No stored final-blind response contains an authenticated reviewer verdict for the current R23 artifact hashes.

## Staging/hash observation

The final-blind `input.json` files under `review/final-blind-gemini-*`, `review/final-blind-openai-*` contain older artifact hashes (`25154f...`, `904045...`, `ec5805...`) and therefore do not identify the current R23 PDF/ZIP/analysis receipt. The `final-review.json` and R23 receipt do contain the current hashes above. This staging mismatch is additional evidence that those old input bundles cannot serve as a current final-blind receipt.

The `final-blind-openai-r23-openai/input.json` bundle contains a different older set (`9cadd57...`, `1980f2...`, `a22d93...`) and also has no response artifact.

## Release binding observation

`R23_RELEASE_MANIFEST.json` currently declares the final-review-receipt hash as `3b8d717e...`, while the measured current SHA-256 of `formal-verification/revisions/R23/FINAL_REVIEW_RECEIPT.json` is `9058c5da62f0cc0c9edbbaa677325bb967946dbdf40f494c3bff3dc1fe686a21`. This is a metadata/hash drift that should be reconciled before a release decision is reconsidered. The manifest remains `ready_for_submission: false`.

## Verdict

`ENV-FINAL-BLIND-AUTH` remains open. A fresh authenticated blind reviewer verdict for the current PDF/ZIP is absent. The current evidence supports `BLOCKED`, not `ready_for_submission`.

## Follow-up correction

After this checkpoint was written, the stale `R23_RELEASE_MANIFEST.json` final-review receipt hash was reconciled to the measured current receipt hash `9058c5da62f0cc0c9edbbaa677325bb967946dbdf40f494c3bff3dc1fe686a21`. The release remains `blocked` because the receipt itself is a blocked receipt and no authenticated final-blind verdict exists.
