# v9 claim register

Rows C001–025 follow the release matrix. Local obligations and overlapping subclaims are counted separately. Quotes, domains, evidence requirements and separate verdict axes are in CLAIM_TRACEABILITY.csv. An em dash means no declaration. Numerical reproduction refers to the estimates only. All manuscript findings remain open pending author action.

|ID|Source|Claim|Lean|Proof|Empirical|
|---|---|---|---|---|---|
|C001|Section 2 sign-bound.tex L1–16|Sign-only recall gain obeys G <= sqrt(12h), attained for 0 <= h <= 1/3 when sign(A) known and \|A\| >= 2 a.s.|Decisions.C001 (Prop only)|UNPROVED|NOT_TESTABLE|
|C002|Section 2 sign-bound.tex L30–46|Two-point magnitude source M in {0.1, 2} yields gain 0.1 for sign-only vs (0.1 + sqrt(1.19))/2 ~= 0.5954 for magnitude-aware rule at h = 0.05|Decisions.C002 (Prop only)|UNPROVED|NOT_TESTABLE|
|C003|Section 2 symmetric-novel.tex L1–18|Under symmetric continuous novel load and noiseless known-sign return, clipped recall d*(M)=min(M,c) maximizes ABA gain under E[phi(d)] <= h|Decisions.C003 (Prop only)|UNPROVED|NOT_TESTABLE|
|C004|Section 2 symmetric-novel.tex L40–54|With noisy historical summary X and known sign, risk-penalized oracle satisfies 2 F_{M\|X}(d)-1 + lambda(2 F_U(d)-1) = 0 at interior optimum|Decisions.C004 (Prop only)|UNPROVED|NOT_TESTABLE|
|C005|Section 2.1 crossing.tex L5–11|Under exact M in [0,6] (>=2 positive support values), uniform [-6,6] novel load, binding cap 0 < c < ess sup M, and Gaussian return noise sN, ranking of d_C and d_L reverses at unique s_* > 0|Candidate.C005 (Prop only)|UNPROVED|NOT_TESTABLE|
|C006|Section 2.1 crossing.tex L36–37|Unique reversal s_* > 0 extends to symmetric novel loads with finite first moment and positive nonincreasing density on (0,6), including Gaussian novel loads|Candidate.C006 (Prop only)|UNPROVED|NOT_TESTABLE|
|C007|Section 2.1 crossing.tex L45–62|At finite noise s > 0, unique budget-constrained optimum d_s(m) is strictly concave in m > 0 and converges in L^2 to d_C as s->0 and d_L as s->inf|Candidate.C007 (Prop only)|UNPROVED|NOT_TESTABLE|
|C008|Section 3 empirical-results.tex L1–1|Under unknown-center noisy plateau simulator (R=256, n_cal=8192, n_test=4096), empirical harm-matched calibration reverses ranking: lin-clip MAE is +0.01887 [0.01770, 0.02004] at s=0.01 and -0.02044 [-0.02125, -0.01963] at s=0.35; harm gap -0.00016 in (-0.005, 0.005); both harms < 0.05 (IUT p=1.206e-61)|—|NOT_APPLICABLE|REPRODUCED|
|C009|Section 3.1 empirical-results.tex L35–35|Exploratory 10-noise sweep (R=128, seed 9112856) shows lin-clip crossing between SD 0.10 and 0.13; return-labeled grid selection achieves lowest observed MAE across columns (0.3772 at SD 0.35)|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C010|Section 4.1 population.tex L8–8|Replacing noisy anchor b with known center 8 strictly improves MAE and harm by Jensen; unknown-center b + alpha x_b cancels part of anchor noise vs restricted b + alpha x|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C011|Section 4.2 population.tex L35–35|Known-center noisy-history population reversal occurs across budgets (clipping wins at h=0.010; linear wins at h>=0.020); a=0.82 cannot attain h=0.050|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C012|Section 4.2 population.tex L47–47|Nested magnitude binning reduces MAE monotonically with bin count; 4 steps (0.15169, 0.45108, 0.73471, 0.96672) beat clipping but lose to linear shrinkage; 60-cut restricted grid achieves best 0.27032 at cut 0.675|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C013|Section 4.2 population.tex L63–64|Halving target amplitudes raises restricted clipping/linear MAEs to 0.24534 and 0.22404 and raises harm to 0.07000 if novel signal also halves|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C014|Section 5 manuscript.tex L65–66|Novel-only labeled data yield identical training laws on opposite sides of crossing s_*, imposing minimax expected regret >= g_- g_+ / (g_- + g_+) > 0; separate labeled novel/return groups identify conditional means under overlap and matching prefix laws|Decisions.C014 (Prop only)|UNPROVED|NOT_TESTABLE|
|C015|Appendix C manuscript.tex L159–171|Under noiseless uniform M on [0,L] and Uniform[-6,6] novel load, K-step quantization regret satisfies G*-G >= E[(d-min(M,c))^2]/(2c) >= c^2/(24 L K^2) and tight O(1/K) rate c^2/(32 L K)|Decisions.C015 (Prop only)|UNPROVED|NOT_TESTABLE|
|C016|Appendix D manuscript.tex L184–187|In v8 frozen trial secondary arm (slopes 0.75..1.00), 249/256 high-noise selections hit floor 0.75 while unconstrained linear slope had median 0.640 (<0.75 in 250/256 fits)|—|NOT_APPLICABLE|REPRODUCED|
|C017|Appendix A manuscript.tex L159–171|BizITObs RobotShop archived logs contain zero eligible events joining a pre-KPI cue to independently labeled returning or novel outcomes|—|NOT_APPLICABLE|NOT_TESTABLE|
|C018|Section 3.2 sensitivity-results.tex L6–6|v9 sensitivity study: calibrated low- vs high-noise clipping-vs-shrinkage reversal across Gaussian and Laplace novel loads under Gaussian return noise (6/6 cells pass Holm p <= 5.47e-22)|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C019|Section 3.2 sensitivity-results.tex L1–4|v9 sensitivity study: calibrated low- vs high-noise reversal persists under heavy-tailed standardized Student-t (df=3) return noise across budgets 0.020, 0.035, 0.050 (6/6 cells pass Holm p <= 3.02e-11)|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C020|Section 3.2 sensitivity-results.tex L28–28|v9 sensitivity study: secondary return-labeled adaptive grid (slopes 0.02..1.00) reduces high-noise MAE vs linear (-0.00692 and -0.00661 at h=0.020 t3) while showing +0.00002 to +0.00040 harm drift|—|NOT_APPLICABLE|REPRODUCED|
|C021|Governance claim-evidence-matrix.tsv row 21|AI assistance & cross-vendor separation: execution separated from Phase 1/3/4 auditors across 3 model families with fresh threadIds and blind prompts without prior scores|—|NOT_APPLICABLE|NOT_TESTABLE|
|C022|Governance claim-evidence-matrix.tsv row 22|Supplement representation parity: reviewers receive complete code extracts and local CPU replay rebuilds all tables/figures from frozen scripts|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C023|Governance claim-evidence-matrix.tsv row 23|Archive provenance: earlier quantization/resolution study omitted linear shrinkage; archived verbatim under archive/ and excluded from confirmatory comparison|—|NOT_APPLICABLE|NOT_TESTABLE|
|C024|Governance claim-evidence-matrix.tsv row 24|Deterministic numerical consistency vs independent mathematical/statistical validity: check.py, audit.py, and verify_* run deterministically, separate from human/cross-vendor proof review|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C025|Governance claim-evidence-matrix.tsv row 25|Blocker-based Stopping Rule & null/negative disclosure: zero primary INCONCLUSIVE claims, 100% negative/null sensitivity reporting, no 7/10 score chasing|—|NOT_APPLICABLE|NOT_TESTABLE|
|C026|sign-bound.tex L30–46|Two-point conditional gain ≤ .1, equal on [.1,2]|Proof.c026|KERNEL_VERIFIED|NOT_TESTABLE|
|C027|manuscript.tex L65–66|Positive harmonic regret floor|Proof.c027|KERNEL_VERIFIED|NOT_TESTABLE|
|C028|manuscript.tex L159–171|Penalized pointwise loss gap ≥ squared distance / (2c)|Proof.c028|KERNEL_VERIFIED|NOT_TESTABLE|
|C029|manuscript.tex L175–182|Half-cap pointwise L1 penalty bound|Proof.c029|KERNEL_VERIFIED|NOT_TESTABLE|
|C030|population.tex L10–10|Expand the unsaturated unknown-anchor forecast|Proof.c030|KERNEL_VERIFIED|NOT_TESTABLE|
|C031|sign-bound.tex L18–23|Simplify the integrated uniform polynomial|Proof.c031|KERNEL_VERIFIED|NOT_TESTABLE|
|C032|manuscript.tex L52–53|Positive rescaling plus a rule-independent constant|Proof.c032|KERNEL_VERIFIED|NOT_TESTABLE|
|C033|empirical-results.tex L23–23|Both primary fits always in adaptive grid|—|REFUTED|NOT_TESTABLE|
|C034|empirical-results.tex L1–1|λ≈6 prices empirical plateau harm|—|NOT_APPLICABLE|NOT_TESTABLE|
|C035|population.tex L8–8|Strict improvement for arbitrary measurable shift|—|REFUTED|NOT_TESTABLE|
|C036|sensitivity-results.tex L1–4|Laplace reduces every matched margin if read universally|—|NOT_APPLICABLE|NOT_REPRODUCED|
|C037|sensitivity-results.tex L6–6|Literal Holm maximum ≤ 3.02e−11|—|NOT_APPLICABLE|NOT_REPRODUCED|
|C038|empirical-results.tex L3–3|Expected harm guarantee|—|NOT_APPLICABLE|NOT_TESTABLE|
|C039|crossing.tex L33–34|E[\|M−d\|−\|M−C\|] ≥ E[(d−C)²]/(2c)|Proof.c039|KERNEL_VERIFIED|NOT_TESTABLE|
|C040|crossing.tex L31–31|Single-magnitude coincidence|—|UNPROVED|NOT_TESTABLE|
|C041|crossing.tex L31–31|Possible failure of survival order|—|NOT_APPLICABLE|NOT_TESTABLE|
|C042|symmetric-novel.tex L1–18|Interior cap existence and endpoint rules|—|UNPROVED|NOT_TESTABLE|
|C043|manuscript.tex L57–63|Identification from separate groups|—|NOT_APPLICABLE|NOT_TESTABLE|
|C044|numerics.tex L6–6|Conditional Gaussian offset and variance|—|UNPROVED|NOT_TESTABLE|
|C045|numerics.tex L14–16|Tail truncation approximation|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C046|numerics.tex L20–21|64 refit dispersion|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C047|numerics.tex L23–24|Sampled vs integrated harm dispersion|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C048|crossing.tex L63–66|Optimal-rule crossing and numerical precision|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C049|manuscript.tex L173–173|Two quantizer lower bounds at K=2|—|NOT_APPLICABLE|REPRODUCED|
|C050|empirical.tex L8–9|Translation equivariance|—|UNPROVED|NOT_TESTABLE|
|C051|empirical.tex L11–12|IUT and one-sided t assumptions|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C052|manuscript.tex L52–53|Mixture optimization equivalence|—|UNPROVED|NOT_TESTABLE|
|C053|manuscript.tex L36–36|External validity boundary|—|NOT_APPLICABLE|NOT_TESTABLE|
|C054|manuscript.tex L38–39|Prior work descriptions|—|NOT_APPLICABLE|NOT_TESTABLE|
|C055|manuscript.tex L41–41|Quantization and risk control comparisons|—|NOT_APPLICABLE|NOT_TESTABLE|
|C056|manuscript.tex L32–32|Local quadratic loss description|—|UNPROVED|NOT_TESTABLE|
|C057|empirical.tex L5–6|Pairing and shared noise law|—|NOT_APPLICABLE|NOT_TESTABLE|
|C058|population.tex L26–26|Parameter values and mixture shift|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C059|population.tex L60–61|Cut search and optimum|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C060|population.tex L47–47|Nested partitions cannot worsen optimum|—|UNPROVED|NOT_TESTABLE|
|C061|symmetric-novel.tex L34–38|Attained two-point optimum|—|UNPROVED|NOT_TESTABLE|
|C062|sign-bound.tex L25–28|Sign oracle numerical value|—|NOT_APPLICABLE|REPRODUCED|
|C063|numerics.tex L8–12|Constrained posterior optimality|—|UNPROVED|NOT_TESTABLE|
|C064|empirical.tex L11–12|Historical freeze chronology|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C065|manuscript.tex L74–82|Independent artifact validation|—|NOT_APPLICABLE|PARTIALLY_REPRODUCED|
|C066|§2.1 crossing.tex L3–19|Binding gives 0<α<1, equal action energy, strictly lower clipping MAE at zero and strictly smaller linear residual energy. Nonbinding gives α=1 and identical actions and risks.|Proof.branches|KERNEL_VERIFIED|NOT_TESTABLE|
