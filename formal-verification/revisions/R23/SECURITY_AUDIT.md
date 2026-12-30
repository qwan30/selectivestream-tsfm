# R23 security scan scope

## Current release artifact

`gitleaks` scanned `release/first-return-v9` with no findings. `osv-scanner` found no package source in that directory because the v9 release ZIP contains no dependency manifest.

## Repository-wide scan

The repository scan reported 16 `generic-api-key` matches. The matches are SHA-256-looking values in historical lock and fixture files, including `formal-verification/revisions/R19/SPEC_LOCK.json` and `results/matched-budget-v1/run/freeze.json`. They are recorded as scan findings and were not modified because those revisions are immutable and the values are content hashes, not credentials.

`osv-scanner` reported 68 vulnerabilities in four packages referenced by historical requirement files. Those dependencies are outside the current v9 artifact and changing them would alter historical reproduction environments. They remain documented for a future dependency-maintenance revision and are not silently treated as resolved.

## Disposition

No current v9 secret finding or dependency manifest finding was found. The repository-wide historical findings do not close any R23 release gate and do not justify changing immutable prior revisions.
