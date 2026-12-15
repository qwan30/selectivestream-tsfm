from pathlib import Path
import re
src=Path("../first-return-v5/paper/manuscript.tex").read_text().splitlines()
def part(i,j):
    return "\n".join(src[i-1:j])+"\n"
main=part(1,23).replace("Risk-constrained first-return recall in streaming forecasting","How much magnitude information does first-return forecasting need?")
main+=r"""When a historical tag reappears after maintenance, a forecaster must decide how far to move from the recent mean before learning whether the old load returns. We score one forecast against both a returning load (ABA) and a novel load (ABC). With a known baseline, noiseless return and independent symmetric novel load, clipping the known magnitude is optimal under a mean ABC error budget. We bound the cost of restricting corrections to two magnitudes in a continuous uniform model. \input{resolution-abstract}
\end{abstract}

\section{The first forecast after maintenance}
"""+part(28,28)+r"""
A constant step in the historical direction needs one sign. Adding a single bit to distinguish small and large loads can change the answer substantially. Does a finer description of magnitude help after that? The answer depends on the distribution of magnitudes below the level at which further corrections become too costly. We derive this distinction for an oracle, then test it with noisy historical measurements.

Our earlier two-point experiment and its independent replication established the motivation for this question. The first experiment missed the ABC equivalence margin. The replication met the joint criterion for clipping versus sign. Inspection of those results suggested that a coarse magnitude category might suffice. We therefore fixed a separate comparison against a fitted two-level rule before opening new outcomes. We also examine which histories bear the cost of recall and what happens when their frequency changes.

\paragraph{Related decisions.}
Online forecasters adapt to drift using fast and slow updates \citep{fsnet}, ensembles \citep{onenet}, a pool of forecasters \citep{cep} or separate experts for recurring and emerging patterns \citep{dyname}. Memory and retrieval can reuse related histories \citep{memcast,saraf}. These approaches typically evaluate one observed trajectory. A paired simulator lets us hold the history and forecast fixed and separately measure the cost of a misleading cue. The target is a one-step decision before feedback.

Our two-level rule is a scalar quantizer. Classic quantization optimizes reconstruction distortion \citep{lloyd}. Here the information retained about a load affects both return error and a budget on another outcome. Our calibration integrates a specified simulator law. The subsequent test estimates marginal performance for fixed policies. It does not provide the distribution-free selection guarantees studied in Learn-then-Test procedures \citep{altt} or conditional risk control \citep{adaptivecrc}.

\section{When sign is sufficient and when magnitude can help}
\input{sign-bound}
\input{symmetric-novel}

\paragraph{A cost of two-level recall.}
Consider the noiseless oracle with uniform novel load above. Suppose \(M\) is uniform on \([0,L]\), \(L\leq6\), and the binding cap satisfies \(0<c<L\). Let \(d\in[0,6]\) be the magnitude of a correction in the known direction. Any feasible rule restricted to two fixed step sizes loses at least
\begin{equation}
 G^*-G \ \geq\ \frac{\mathbb E[(d-\min(M,c))^2]}{2c}
 \ \geq\ \frac{c^2}{96L}.
 \label{eq:two}
\end{equation}
\emph{Proof.} For fixed \(M\), the function \(M-|M-d|-d^2/(2c)\) is \(1/c\)-strongly concave on the action interval and maximized at \(d^*=\min(M,c)\). Its loss from using \(d\) is at least \((d-d^*)^2/(2c)\). Feasibility gives \(\mathbb E d^2\leq\mathbb E (d^*)^2\), proving the first inequality. On \([0,c]\), assigning each magnitude to its nearest step minimizes squared error for a fixed pair of steps, even allowing randomization. The two resulting intervals have lengths \(u,c-u\). Choosing their midpoints minimizes the sum of integrated squared errors, giving at least \((u^3+(c-u)^3)/12\geq c^3/48\). Multiply by the density \(1/L\), discard the nonnegative error above \(c\) and divide by \(2c\). \hfill\(\square\)

For \(L=1.5\) and \(h=0.035\), the budget equation \(c^2-2c^3/(3L)=12h\) gives \(c\simeq0.8101\) and a lower bound of 0.00456 MAE units. With only two possible magnitudes, two steps can instead implement the oracle exactly. Equation~\eqref{eq:two} concerns the idealized problem. The empirical comparison uses noisy observations and a particular fitted quantizer, so it does not estimate this lower bound.

\section{A controlled comparison of magnitude resolution}
\subsection{Observable information and paired outcomes}
A maintenance period separates tagged historical observations from a single announced tag. No forecast observes whether the tag will retain its meaning. For the new study we simulate the sufficient inputs for these rules directly. We omit the unused historical tag and all but the last 12 maintenance observations. The earlier experiments in Appendix~\ref{app:history} used full histories.

Each independent base pair has two members with opposite, randomly assigned signs and independent magnitudes. Write \(A\) for a member's signed amplitude and \(\mu=8\). The 48 observations for the announced tag are
\[
 y_j=\mu+A(1+\cos(2\pi(j+\varphi)/12))/2+\epsilon_j,\qquad
 \epsilon_j\sim\mathcal N(0,0.15^2),\quad 0\leq j<48.
\]
Half the pairs have phase zero. The other half use a uniform integer phase from 0 through 11 shared within pair. The anchor \(b\) averages 12 shared independent \(\mathcal N(8,0.25^2)\) maintenance observations. We forecast \(b+\operatorname{sign}(x)d(|x|)\), where \(x=2(\bar y-\mu_0)\) and the assumed center \(\mu_0\) is normally 8. Four full periods make the signal mean invariant to phase. Before rounding, the standard deviation of \(x\) given \(A\) is \(0.30/\sqrt{48}\simeq0.0433\). The two phase strata therefore give the same estimation problem for these rules.

Both targets start at the waveform peak. Each member has \(Y_A=8+A+\eta\) and \(Y_C=8+U+\eta\) with a common member-specific \(\eta\sim\mathcal N(0,0.15^2)\). The novel amplitude \(U\sim\mathrm{Uniform}[-6,6]\) is shared within pair and independent of the prefix. Observations and targets are rounded to six decimals. ABC harm is \(\mathbb E[|f-Y_C|-|b-Y_C|]\) for forecast \(f\). We score both outcomes without positing a probability of tag reuse.

\subsection{Calibration and decision rule}
The primary source draws \(M=|A|\) uniformly on \([0,1.5]\). A separate reference draws 0.1 or 2 with equal probability. Each source has its own calibration and verification pairs. We compare a fixed sign step \(s\), two steps \(rH,H\) separated at threshold \(t\) on \(|x|\), and clipping \(d=\min(|x|,c)\). A further descriptive two-point rule uses 0.1 below threshold 0.5 and \(\sqrt{0.83}\) otherwise, from the noiseless budget equation.

On \(32\,768\) calibration pairs per source we match the three fitted rules to mean integrated ABC harm 0.035. For signed shift \(D\) we use the mean of \((D^2+2(b-8)D)/12\), then confirm the fitted cost within \(10^{-10}\) under the Gaussian-convolved uniform law, ignoring rounding. We solve for the constant or upper step by the positive quadratic root and for the clipping cap by bisection. For two levels we search \(t=0.025,0.050,\ldots,1.5\) and \(r=0,0.025,\ldots,1\), discarding empty bins and \(H>2\). We minimize the mean absolute difference between the chosen step and \(|x|\), breaking ties by smaller threshold then smaller ratio. No rule observes calibration outcomes or true magnitudes. This proxy criterion need not yield the best two-level policy for noisy return MAE.

A further \(16\,384\) independent verification pairs per source passed the frozen checks. All fitted harm upper endpoints of two-sided 99\% intervals were below 0.045. The paired 99\% intervals for integrated clipping harm minus either fitted comparator lay within \(\pm0.0025\). We then froze the parameters and committed forecasts for all seven evaluation blocks before generating any evaluation targets. The protocol, code and calibration records have local SHA-256 commitments. These are local locks, without an external registration timestamp.

\paragraph{Primary decision.}
We use realized outcomes on \(65\,536\) fresh continuous pairs. We average member losses or paired differences within base pair and use the mean of the two stratum means. The standard error is \(\sqrt{\sum_j s_j^2/n_j}/2\) for stratum sample variances \(s_j^2\) of pair means. Intervals use Satterthwaite degrees of freedom. Success requires the upper endpoint of the two-sided 95\% interval for clipping minus two-level ABA MAE below zero, the 90\% ABC interval strictly inside \(\pm0.005\) by paired TOST at 0.05 \citep{lakens}, and each upper 95\% ABC harm endpoint below 0.05. We also report whether the ABA upper endpoint is below \(-0.01\) as a size reference. The earlier sign comparison used a different ABA threshold of \(-0.05\) and remains separate.

The ABC tolerance is a design choice of one tenth of the simulated harm cap. It has no field interpretation. With the earlier effective pair standard deviation of 0.2863, this sample size would give a 90\% half-width near 0.00184. All other new comparisons are descriptive, with pointwise intervals. We planned no interim analyses.

\section{What an extra level of detail buys}
\input{resolution-reference}

\begin{figure}[htbp]\centering
\includegraphics[width=\linewidth]{resolution.pdf}
\caption{Left, correction size as a function of estimated magnitude for the continuous source. Right, mean ABC harm and pointwise 95\% intervals as the large-load probability changes, using the separate two-point calibration. Curves join independent evaluations.}
\label{fig:steps}
\end{figure}

\paragraph{Who bears the cost?}
Table~\ref{tab:groups} partitions members by whether their measured magnitude reaches the fitted clipping cap. In the continuous experiment the ABA benefit comes from below the cap. Above it, the fitted high step slightly exceeds the clipping cap and has lower return error. In the two-point experiment almost all of the cost of clipping falls on saturated corrections. This is why the marginal cap cannot guarantee low harm for every history.
\input{resolution-groups}

\subsection{Transfer with locked policies}
We changed one factor at a time on independent blocks (Table~\ref{tab:shift}). The two-point rules retain their equal-mixture calibration. The continuous rules retain their original calibration when the assumed center changes to 8.15 or the novel distribution narrows to \([-4,4]\). There is no recalibration under shift.
\input{resolution-shift}

The sign rule has nearly constant cost across mixtures (Figure~\ref{fig:steps}). The estimated harm of clipping at 75\% large loads exceeds 0.05, although its interval includes the cap. This cell does not certify compliance or establish a population violation. With a narrower novel law the lower endpoint for clipping is above 0.05. For a noiseless uniform law of half-width \(W\), shifts inside its support have excess cost \(d^2/(2W)\) at the true center. Shrinking \(W\) from 6 to 4 thus predicts a factor of 1.5 in that idealization. The center error instead subtracts 0.30 from the signed proxy. It shrinks the observed continuous ABA advantage to about 0.0063.

\section{Interpretation and limitations}
The experiment distinguishes three cases. A sign step can exhaust the useful budget when all returns are large. Two steps can handle a well-separated small and large pair of magnitudes. A continuum of actions can help when many magnitudes lie below the cap. These are statements about the tested sources and the stated oracle conditions. The empirical study compares particular rules. A different quantizer, a posterior estimate of the return or a different waveform could change their ordering.

Each comparison conditions on one calibration. New pairs measure sampling uncertainty given those constants. They do not measure variability across calibration procedures. A reliable cue, known peak timing and a specified novel-load law simplify the decision. An application would need evidence about all three and about the histories that bear the largest costs. Our archival checks found no eligible field events with both a timely cue and independent return labels (Appendix~\ref{app:field}). The simulation does not establish deployment safety.

\section*{Reproducibility and use}
The anonymous supplement includes local protocols, split ledgers, committed forecasts, realized targets and CPU replay instructions. The new study records block and row order with implicit numeric IDs. Some earlier neural experiments are documented only by aggregate results and digests. AI systems assisted implementation, experiment execution, statistical checks, literature review and drafting.
"""
refs=part(94,257)
refs=refs.replace(r"\bibitem[Palaskar",r"""\bibitem[Lloyd(1982)]{lloyd}
S.~Lloyd. \emph{Least squares quantization in PCM}.
IEEE Transactions on Information Theory, 28(2), 129--137, 1982.
\url{https://ieeexplore.ieee.org/document/1056489/}

\bibitem[Palaskar""")
keys=set("fsnet onenet cep dyname memcast saraf lloyd altt adaptivecrc lakens chronos automixer biz".split())
refs=re.sub(r"\\bibitem\[.*?\]\{(\w+)\}.*?(?=\\bibitem|\\end\{thebibliography\})",lambda m:m[0] if m[1] in keys else "",refs,flags=re.S)
main+=refs+r"""
\appendix
\section{Policy settings and pointwise results}
On the continuous source the sign step was 0.64807, the two steps were 0.26938 and 0.82885 at threshold 0.65, and the clipping cap was 0.81132. On the two-point source the corresponding values were 0.64811, 0.09098 and 0.90980 at threshold 0.30, and 0.90788. The simulator uses full precision. The gap between the two magnitudes is about 44 standard deviations of the signed estimator, making their separation unusually easy.

Table~\ref{tab:extra} reports all non-anchor policies. The supplement also reports conditional intervals, calculated after scoring using the linearized ratio of subgroup loss sums to counts. For a subgroup indicator \(I\), loss \(Z\) and conditional estimate \(\hat m\), we apply the same paired stratum procedure to \(I(Z-\hat m)/\bar I\) and center the interval at \(\hat m\). These pointwise summaries carry no subgroup decision.
\input{resolution-extra}
\clearpage
\section{Earlier experiments and the origin of the two-level hypothesis}\label{app:history}
\subsection{Original sign comparison and replication}
The experiments below predate the resolution study. Both used full simulated histories with two 48-point tags in random order, a common maintenance period of 60, 84 or 108 steps and a uniform cue choosing a historical slot. They use different IDs from every block in the new study.
\input{clipping-method}
\input{clipping-results}

In an exploratory inspection after the replication, the fixed two-point rule later included in our protocol had ABA MAE 0.61065 and ABC harm 0.03538. This motivated the fresh continuous comparison. These old observations play no part in its test.
""" +part(66,78)
Path("paper/manuscript.tex").write_text(main,encoding="utf8",newline="\n")
