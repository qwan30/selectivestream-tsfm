# R23 citation and provenance audit

The current first-return-v9 manuscript retains nine citations after removing three historical/context-only dependencies (`biz`, `automixer`, and `lloyd`). The measured v6 gate contains 13 entries, with four entries now explicitly out of scope for current v9 (`chronos`, `biz`, `automixer`, and `lloyd`). The pasted count of 94 is not corroborated by the repository gate.

`CITATION_CLAIM_MAP.json` maps the nine retained entries to manuscript lines. `CITATION_SENTENCE_SUPPORT.json` checks each exact sentence against a bound full-text PDF or recorded abstract and records `SUPPORTED_WITHIN_SCOPE` for all retained entries.

The current citation gate is complete within the narrowed v9 scope. Historical venue provenance remains a separate blocker because local archives cannot authenticate the original review record.
