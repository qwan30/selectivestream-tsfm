# R16 B final independent review

ACCEPT the corrected provenance and empirical rerun report. PATH_CORRECTION.md resolves the prior path ambiguity. Rerun log copies are under formal-verification/evidence/R16 and source scripts and original logs remain under formal-verification/revisions/v9r27. No manuscript, raw data, holdout, protocol or prior proof lock changed.

I independently reran the table command from formal-verification using `py -3.12 -B scripts/tables.py`, exit 0. It matched all six tables, 72 component p-values and 12 adjusted values, rejected the false zero, and reported that rounded displayed maxima are not strict upper bounds. The stored evidence logs agree for provenance, extraction, references, passages, lineage, R5 regression and quadrature. The eight-command summary is consistent with the copied logs.

Measured evidence remains limited. Provenance reports 39 snapshot entries, 295 archive members, 293 receipt-checked hashes, 234 archive-source matches and direct manifest equality. Extraction still omits analysis/figure.py from both prompts while the archive contains it. OpenReview returned browser verification and some references have no abstract. C035 divergence and positive-tail rejection remain reproduced. Quadrature errors for the idealized example are MAE 8.88e-16, stationarity 1.92e-12 and harm 2.65e-15.

No claim is promoted solely by this rerun. C022 remains PARTIALLY_REPRODUCED. Open provenance, prompt-coverage and full-text-verification findings remain open.

Hashes

EMPIRICAL_PROVENANCE_RERUN.md A655C36FD68513F35731EC4B954C52443F6CEFC67F963AA402A6F10305ED3496
PATH_CORRECTION.md 4D81747C848239AA3CCBD89C7A2D3B36EFC26C992EB44961B4C0A5A2F987F9BB
README.md A3919FF151FF504812E5D641F95E3ECDB2BCD807C4551B4760CDFEC1ABB010B4
scripts/tables.py 118ACBB5B4E84B866D745EA9D53FA19097EF60A9DA788448C209B69A04A4CD66
