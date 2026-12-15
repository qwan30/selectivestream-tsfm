# Independent AI checks, 8 December 2026

A Python reviewer replayed the six student checkpoints on CPU, reproduced the same-sign CSV and both diagnostic metric summaries, and checked the noise transformation. A separately initialized code reviewer received the PDF and the 88-member ZIP in a clean directory. That reviewer verified the 17 exported files, the 3,072-row prediction–target join, the six rows in the source-pilot PDF table, both diagnostics and exact CPU replay of the metrics and selection curve. Rebuilding with Tectonic gave the same PDF. Both reviews were conducted by AI.

The two-file review covered PDF SHA-256 `5d5ee540d85b6238879f6d229330c69bed97bac1ae01782d05e909dfa61d4596` and preliminary ZIP `cb44f9e39d3b8aefba193f93a323d42bd5300d3c0af34b380416ab08f63968ce`. The Python reviewer requested greater precision about CPU timing. The final ZIP changes two files, the timing function's docstring and the Vietnamese report. The list of members and every other member's bytes, including the PDF and all predictions, matched the reviewed archive.

The final ZIP SHA-256 is `88898c3e04000a72e7143f660f94b6318bec26a3d0a0f25e0f6869e4b5c35b5f`. A fresh unpack and rebuild of this exact ZIP reproduced the PDF and metrics byte for byte in the documented CPU environment. [Replay instructions](../../../study/first-return-transfer-v2/REPLAY.md) · [Final receipt](release-check.json)

The separate Gemini review did not return a numerical verdict. Its first pass reported inventorying 88 entries. A retry on the final ZIP timed out after 120 seconds. The two reviews and CPU verification described above are the completed checks. Author approval and venue submission remain separate steps.
