import Spec.Load
import Solution.Full
import Solution.Risk
open MeasureTheory Candidate Decisions Set Filter Posterior Steps
open scoped Topology ENNReal
noncomputable section
namespace Proof
namespace LoadCalc
open Price
variable {ν : Measure ℝ} [IsProbabilityMeasure ν] {f : ℝ → ℝ}
structure Law (ν : Measure ℝ) (f : ℝ → ℝ) : Prop where
  sym : symmetric ν
  int : Integrable id ν
  meas : Measurable f
  nn : ∀ x, 0 ≤ f x
  loc : ν.restrict (Ioo 0 6) = (volume.withDensity (fun x => ENNReal.ofReal (f x))).restrict (Ioo 0 6)
  pos : ∀ x ∈ Ioo (0:ℝ) 6, 0 < f x
  anti : AntitoneOn f (Ioo 0 6)

def S (ν : Measure ℝ) (d : ℝ) := 2*F ν d-1

lemma mass (h : Law ν f) {A : Set ℝ} (ha : MeasurableSet A) (hs : A ⊆ Ioo 0 6) :
    ν A = ∫⁻ x in A, ENNReal.ofReal (f x) := by
  have e := congrArg (fun ρ : Measure ℝ => ρ A) h.loc
  simpa only [Measure.restrict_apply ha, inter_eq_self_of_subset_left hs,
    withDensity_apply _ ha] using e

lemma massBounds (h : Law ν f) {a b : ℝ} (ha : 0 ≤ a) (hab : a < b) (hb : b < 6) :
    f b*(b-a) ≤ F ν b-F ν a ∧
    (0 < a → F ν b-F ν a ≤ f a*(b-a)) := by
  have hs : Ioc a b ⊆ Ioo 0 6 := fun x hx => ⟨ha.trans_lt hx.1,hx.2.trans_lt hb⟩
  have diff : F ν b-F ν a = (ν (Ioc a b)).toReal := by
    change ν.real (Iic b)-ν.real (Iic a) = ν.real (Ioc a b)
    rw [← measureReal_diff (Iic_subset_Iic.mpr hab.le) measurableSet_Iic,Iic_diff_Iic]
  have eq (z : ℝ) : (∫⁻ _ in Ioc a b, ENNReal.ofReal (f z)) =
      ENNReal.ofReal (f z*(b-a)) := by
    rw [setLIntegral_const,Real.volume_Ioc,ENNReal.ofReal_mul (h.nn _)]
  rw [diff]
  constructor
  · have le : ENNReal.ofReal (f b*(b-a)) ≤ ν (Ioc a b) := by
      rw [← eq,mass h measurableSet_Ioc hs]
      apply lintegral_mono_ae
      filter_upwards [ae_restrict_mem measurableSet_Ioc] with x hx
      exact ENNReal.ofReal_le_ofReal (h.anti (hs hx) ⟨ha.trans_lt hab,hb⟩ hx.2)
    simpa only [ENNReal.toReal_ofReal (mul_nonneg (h.nn b) (sub_nonneg.mpr hab.le))]
      using ENNReal.toReal_mono (measure_ne_top ν _) le
  · intro ap
    have le : ν (Ioc a b) ≤ ENNReal.ofReal (f a*(b-a)) := by
      rw [← eq,mass h measurableSet_Ioc hs]
      apply lintegral_mono_ae
      filter_upwards [ae_restrict_mem measurableSet_Ioc] with x hx
      exact ENNReal.ofReal_le_ofReal (h.anti ⟨ap,hab.trans hb⟩ (hs hx) hx.1.le)
    simpa only [ENNReal.toReal_ofReal (mul_nonneg (h.nn a) (sub_nonneg.mpr hab.le))]
      using ENNReal.toReal_mono ENNReal.ofReal_ne_top le

lemma origin (h : Law ν f) : 0 ≤ S ν 0 := by
  have e : ν (Iic 0) = ν (Ici 0) := by
    calc
      _ = (Measure.map (fun x : ℝ => -x) ν) (Iic 0) := by rw [h.sym]
      _ = _ := by
        rw [Measure.map_apply (by fun_prop) measurableSet_Iic]
        congr 1
        ext x
        simp
  have c := measureReal_compl (μ := ν) (measurableSet_Iic (a := (0:ℝ)))
  rw [compl_Iic,measureReal_univ_eq_one] at c
  have l : ν.real (Ioi 0) ≤ ν.real (Ici 0) := measureReal_mono Ioi_subset_Ici_self
  change 0 ≤ 2*ν.real (Iic 0)-1
  rw [show ν.real (Iic 0) = ν.real (Ici 0) from congrArg ENNReal.toReal e] at c ⊢
  linarith

lemma increasing (h : Law ν f) {a b : ℝ} (ha : 0 ≤ a) (hab : a < b) (hb : b < 6) :
    S ν a < S ν b := by
  unfold S
  linarith [(massBounds h ha hab hb).1,mul_pos (h.pos b ⟨ha.trans_lt hab,hb⟩) (sub_pos.mpr hab)]

lemma ratio (h : Law ν f) {a b : ℝ} (ha : 0 < a) (hab : a < b) (hb : b < 6) :
    S ν b*a ≤ S ν a*b := by
  have l := (massBounds h le_rfl ha (hab.trans hb)).1
  have u := (massBounds h ha.le hab hb).2 ha
  have z := origin h
  unfold S at *
  have z' : 2*f a*a ≤ 2*F ν a-1 := by linarith
  nlinarith [mul_le_mul_of_nonneg_right z' (sub_nonneg.mpr hab.le),
    mul_le_mul_of_nonneg_right u ha.le]

lemma derivCost (h : Law ν f) {x : ℝ} (hx : x ∈ Ioo (0:ℝ) 6) :
    HasDerivAt (cost ν) (S ν x) x := by
  have ez : ν {x} = 0 := by
    rw [mass h (measurableSet_singleton x) (singleton_subset_iff.mpr hx)]
    simp
  have j : leftF ν x = F ν x := by
    have e := measureReal_diff (μ := ν) (Iio_subset_Iic_self (a := x)) measurableSet_Iio
    rw [Iic_diff_Iio_same,Measure.real,ez,ENNReal.toReal_zero] at e
    exact (sub_eq_zero.mp e.symm).symm
  have hd : HasDerivAt (loss ν) (S ν x) x := by
    rw [hasDerivAt_iff_tendsto_slope,← nhdsLT_sup_nhdsGT]
    have l := leftSlope h.int x
    rw [j] at l
    exact l.sup (rightSlope h.int x)
  rw [show cost ν = fun d => loss ν d-loss ν 0 from funext (priceEq h.int)]
  exact hd.sub_const _

lemma contCost (h : Law ν f) : Continuous (cost ν) := by
  rw [show cost ν = fun d => loss ν d-loss ν 0 from funext (priceEq h.int)]
  apply Continuous.sub _ continuous_const
  apply continuous_iff_continuousAt.mpr
  intro x
  rw [Metric.continuousAt_iff]
  intro ε he
  refine ⟨ε,he,?_⟩
  intro y hy
  rw [Real.dist_eq] at hy ⊢
  unfold Price.loss
  rw [← integral_sub (intLoss h.int y) (intLoss h.int x)]
  apply lt_of_le_of_lt _ hy
  rw [← Real.norm_eq_abs]
  apply le_trans (norm_integral_le_integral_norm _)
  have hi := ((intLoss h.int y).sub (intLoss h.int x)).norm
  refine le_trans (integral_mono hi (integrable_const |y-x|) ?_) (by simp)
  intro u
  simp only [Pi.sub_apply,Real.norm_eq_abs]
  simpa only [show u-y-(u-x) = -(y-x) by ring,abs_neg] using abs_abs_sub_abs_le_abs_sub (u-y) (u-x)

lemma secant (h : Law ν f) {a b : ℝ} (ha : 0 ≤ a) (hab : a < b) (hb : b ≤ 6) :
    ∃ z ∈ Ioo a b, S ν z * (b-a) = cost ν b-cost ν a := by
  obtain ⟨z,hz,e⟩ := exists_hasDerivAt_eq_slope (cost ν) (S ν) hab
    (contCost h).continuousOn (fun _ u => derivCost h ⟨ha.trans_lt u.1,u.2.trans_le hb⟩)
  exact ⟨z,hz,(eq_div_iff (sub_pos.mpr hab).ne').mp e⟩

lemma strictCost (h : Law ν f) {a b : ℝ} (ha : 0 ≤ a) (hab : a < b) (hb : b ≤ 6) :
    cost ν a < cost ν b := by
  obtain ⟨z,hz,e⟩ := secant h ha hab hb
  exact sub_pos.mp (e ▸ mul_pos ((origin h).trans_lt
    (increasing h le_rfl (ha.trans_lt hz.1) (hz.2.trans_le hb))) (sub_pos.mpr hab))

lemma penalty (h : Law ν f) {c x m : ℝ} (hc : c ∈ Ioo (0:ℝ) 6)
    (hx : 0 ≤ x) (hxm : x ≤ m) (hm : m ≤ 6) (ne : x ≠ min m c) :
    S ν c*(x-min m c) < cost ν x-cost ν (min m c) := by
  rcases lt_or_gt_of_ne ne with lt|lt
  · obtain ⟨z,hz,e⟩ := secant h hx lt ((min_le_right m c).trans hc.2.le)
    have l := increasing h (hx.trans hz.1.le) (hz.2.trans_le (min_le_right _ _)) hc.2
    linarith [mul_lt_mul_of_pos_right l (sub_pos.mpr lt)]
  · have ec : min m c = c := min_eq_right (le_of_not_gt fun l => by
      rw [min_eq_left l.le] at lt
      exact (not_lt_of_ge hxm) lt)
    rw [ec] at lt ⊢
    obtain ⟨z,hz,e⟩ := secant h hc.1.le lt (hxm.trans hm)
    rw [← e]
    exact mul_lt_mul_of_pos_right (increasing h hc.1.le hz.1
      (hz.2.trans_le (hxm.trans hm))) (sub_pos.mpr lt)

lemma squareChord (h : Law ν f) {a b : ℝ} (ha : 0 ≤ a) (hab : a < b) (hb : b ≤ 6) :
    ∃ z ∈ Ioo a b, (b^2-a^2)*S ν z = (cost ν b-cost ν a)*(2*z) := by
  apply exists_ratio_hasDerivAt_eq_ratio_slope (cost ν) (S ν) hab
    (contCost h).continuousOn (fun _ u => derivCost h ⟨ha.trans_lt u.1,u.2.trans_le hb⟩)
    (fun x => x^2) (fun x => 2*x) (by fun_prop)
  intro x _
  simpa using (hasDerivAt_id' x).pow 2

lemma squareBound (h : Law ν f) {c x m : ℝ} (hc : c ∈ Ioo (0:ℝ) 6)
    (hx : 0 ≤ x) (hxm : x ≤ m) (hm : m ≤ 6) :
    2*c*(cost ν x-cost ν (min m c)) ≤ S ν c*(x^2-(min m c)^2) := by
  rcases lt_trichotomy x (min m c) with lt|eq|lt
  · obtain ⟨z,hz,e⟩ := squareChord h hx lt ((min_le_right m c).trans hc.2.le)
    have hz0 := hx.trans_lt hz.1
    have l := ratio h hz0 (hz.2.trans_le (min_le_right _ _)) hc.2
    have g := mul_le_mul_of_nonneg_left l (sub_nonneg.mpr (pow_le_pow_left₀ hx lt.le 2))
    apply le_of_mul_le_mul_left _ hz0
    linarith only [g,congrArg (fun r => r*c) e]
  · simp [eq]
  · have ec : min m c = c := min_eq_right (le_of_not_gt fun l => by
      rw [min_eq_left l.le] at lt
      exact (not_lt_of_ge hxm) lt)
    rw [ec] at lt ⊢
    obtain ⟨z,hz,e⟩ := squareChord h hc.1.le lt (hxm.trans hm)
    have l := ratio h hc.1 hz.1 (hz.2.trans_le (hxm.trans hm))
    have g := mul_le_mul_of_nonneg_left l (sub_nonneg.mpr (pow_le_pow_left₀ hc.1.le lt.le 2))
    apply le_of_mul_le_mul_left _ (hc.1.trans hz.1)
    linarith only [g,congrArg (fun r => r*c) e]

open Cross
variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {M d : Ω → ℝ} {c : ℝ}

lemma bounded (hd : good μ d) :
    Integrable d μ ∧ Integrable (fun ω => (d ω)^2) μ := by
  have b : ∀ᵐ ω ∂μ, ‖d ω‖ ≤ (6:ℝ) := by
    filter_upwards [hd.2] with ω hw
    rw [Real.norm_eq_abs, abs_of_nonneg hw.1]; exact hw.2
  have hi : Integrable d μ := (integrable_const (6:ℝ)).mono' hd.1.aestronglyMeasurable b
  exact ⟨hi, by simpa only [pow_two] using hi.bdd_mul' hd.1.aestronglyMeasurable b⟩

lemma priceBound (h : Law ν f) {x : ℝ} (hx : x ∈ Icc (0:ℝ) 6) :
    ‖cost ν x‖ ≤ 6 := by
  unfold cost
  rw [← show (∫ _ : ℝ, (6:ℝ) ∂ν) = 6 by simp]
  refine le_trans (norm_integral_le_integral_norm _) ?_
  have i : Integrable (fun u : ℝ => |u-x|-|u|) ν := (intLoss h.int x).sub h.int.abs
  apply integral_mono i.norm (integrable_const _)
  intro u
  change ‖|u-x|-|u|‖ ≤ (6:ℝ)
  rw [Real.norm_eq_abs]
  refine (abs_abs_sub_abs_le_abs_sub (u-x) u).trans ?_
  rw [show u-x-u = -x by ring,abs_neg,abs_of_nonneg hx.1]; exact hx.2

lemma priceInt (h : Law ν f) (hd : good μ d) : Integrable (fun ω => cost ν (d ω)) μ :=
  (integrable_const (6:ℝ)).mono' ((contCost h).measurable.comp_aemeasurable hd.1).aestronglyMeasurable
    (hd.2.mono fun _ e => priceBound h e)

lemma lineGood (hm : magnitude μ M) {a : ℝ} (ha : a ∈ Icc (0:ℝ) 1) :
    good μ (line M a) := by
  refine ⟨aemeasurable_const.mul hm.1,?_⟩
  filter_upwards [hm.2.1] with ω r
  exact ⟨mul_nonneg ha.1 r.1,(mul_le_of_le_one_left r.1 ha.2).trans r.2⟩

lemma capGood (hm : magnitude μ M) (hb : binding μ M c) : good μ (clip M c) := by
  refine ⟨hm.1.min aemeasurable_const,?_⟩
  filter_upwards [hm.2.1] with ω r
  exact ⟨le_min r.1 hb.1.le,(min_le_left _ _).trans r.2⟩

lemma capLt (hm : magnitude μ M) (hb : binding μ M c) : c < 6 := by
  apply lt_of_not_ge
  intro e
  apply hb.2.ne'
  refine measure_mono_null ?_ (ae_iff.mp hm.2.1)
  intro ω hw a
  exact (not_lt_of_ge (a.2.trans e)) hw

lemma strictMean {X Y : Ω → ℝ} (ix : Integrable X μ) (iy : Integrable Y μ)
    (le : ∀ᵐ ω ∂μ, X ω ≤ Y ω) (ne : ¬ ∀ᵐ ω ∂μ, X ω = Y ω) :
    (∫ ω, X ω ∂μ) < ∫ ω, Y ω ∂μ := by
  refine lt_of_le_of_ne (integral_mono_ae ix iy le) ?_
  intro e
  have nn : 0 ≤ᵐ[μ] Y-X := le.mono fun _ h => sub_nonneg.mpr h
  have eq := (integral_eq_zero_iff_of_nonneg_ae nn (iy.sub ix)).mp
    (by simp only [Pi.sub_apply,integral_sub iy ix,e,sub_self])
  apply ne
  filter_upwards [eq] with ω a
  exact (sub_eq_zero.mp a).symm

lemma slopeStrict (h : Law ν f) (hm : magnitude μ M) (hb : binding μ M c) :
    StrictMonoOn (fun b => harm μ ν (line M b)) (Icc (0:ℝ) 1) := by
  intro a ha b hb' ab
  have l (ω : Ω) (r : M ω ∈ Icc (0:ℝ) 6) (p : 0 < M ω) :
      cost ν (a*M ω) < cost ν (b*M ω) :=
    strictCost h (mul_nonneg ha.1 r.1) (mul_lt_mul_of_pos_right ab p)
      ((mul_le_of_le_one_left r.1 hb'.2).trans r.2)
  apply strictMean (priceInt h (lineGood hm ha)) (priceInt h (lineGood hm hb'))
  · filter_upwards [hm.2.1] with ω r
    rcases r.1.eq_or_lt with eq|p
    · simp [line,← eq]
    · exact (l ω r p).le
  · intro eq
    apply hb.2.ne'
    refine measure_mono_null ?_ (ae_iff.mp (eq.and hm.2.1))
    intro ω p e
    exact (l ω e.2 (hb.1.trans p)).ne e.1

lemma matchCost (h : Law ν f) (hm : magnitude μ M) (hb : binding μ M c) :
    ∃ b : ℝ, Candidate.slope μ M c ≤ b ∧ b < 1 ∧
      harm μ ν (line M b) = harm μ ν (clip M c) ∧
      (∀ a ∈ Icc (0:ℝ) 1, harm μ ν (line M a) = harm μ ν (clip M c) → a = b) := by
  let a := Candidate.slope μ M c
  obtain ⟨ha,ha1,he,_,_⟩ := (branches μ M c hm).1 hb
  have hl := lineGood hm (a := a) ⟨ha.le,ha1.le⟩
  have hc := capGood hm hb
  have low : harm μ ν (line M a) ≤ harm μ ν (clip M c) := by
    have i := (priceInt h hl).sub (priceInt h hc)
    have j := (bounded hl).2.sub (bounded hc).2
    have step := integral_mono_ae (i.const_mul (2*c)) (j.const_mul (S ν c)) (by
      filter_upwards [hm.2.1] with ω r
      exact squareBound h ⟨hb.1,capLt hm hb⟩ (mul_nonneg ha.le r.1)
        (mul_le_of_le_one_left r.1 ha1.le) r.2)
    simp only [Pi.sub_apply,integral_const_mul,integral_sub (priceInt h hl) (priceInt h hc),
      integral_sub (bounded hl).2 (bounded hc).2] at step
    change 2*c*(harm μ ν (line M a)-harm μ ν (clip M c)) ≤
      S ν c*(energy μ (line M a)-energy μ (clip M c)) at step
    rw [show energy μ (line M a) = energy μ (clip M c) from he, sub_self,mul_zero] at step
    exact sub_nonpos.mp (nonpos_of_mul_nonpos_right step (by linarith [hb.1]))
  have high : harm μ ν (clip M c) < harm μ ν (line M 1) := by
    simp only [show line M 1 = M by funext ω; simp [line]]
    apply strictMean (priceInt h hc) (priceInt h ⟨hm.1,hm.2.1⟩)
    · filter_upwards [hm.2.1] with ω r
      unfold clip
      rcases le_or_gt (M ω) c with l|l
      · rw [min_eq_left l]
      · rw [min_eq_right l.le]
        exact (strictCost h hb.1.le l r.2).le
    · intro eq
      apply hb.2.ne'
      refine measure_mono_null ?_ (ae_iff.mp (eq.and hm.2.1))
      intro ω p e
      have k := e.1
      change c < M ω at p
      simp only [clip,min_eq_right p.le] at k
      exact (strictCost h hb.1.le p e.2.2).ne k
  let g := fun b : ℝ => min (max b 0) 1
  have bg (b : ℝ) : g b ∈ Icc (0:ℝ) 1 :=
    ⟨le_min (le_max_right _ _) zero_le_one,min_le_right _ _⟩
  have ct : Continuous (fun b => harm μ ν (line M (g b))) := by
    have cc := contCost h
    exact continuous_of_dominated
      (fun b => (priceInt h (lineGood hm (bg b))).aestronglyMeasurable)
      (fun b => (lineGood hm (bg b)).2.mono fun _ r => priceBound h r)
      (integrable_const (6:ℝ)) (Eventually.of_forall fun ω => by unfold line g; fun_prop)
  have ga : g a = a := min_eq_left (by rw [max_eq_left ha.le]; exact ha1.le) |>.trans
    (max_eq_left ha.le)
  have go : g 1 = 1 := by simp [g]
  obtain ⟨b,r,eb⟩ := intermediate_value_Icc (show a ≤ 1 from ha1.le) ct.continuousOn
    (show harm μ ν (clip M c) ∈ Icc (harm μ ν (line M (g a))) (harm μ ν (line M (g 1))) by
      rw [ga,go]; exact ⟨low,high.le⟩)
  have br : b ∈ Icc (0:ℝ) 1 := ⟨ha.le.trans r.1,r.2⟩
  have gb : g b = b := by simp [g,max_eq_left br.1,min_eq_left br.2]
  change harm μ ν (line M (g b)) = _ at eb
  rw [gb] at eb
  refine ⟨b,r.1,lt_of_le_of_ne r.2 ?_,eb,?_⟩
  · intro e
    rw [e] at eb
    exact high.ne eb.symm
  · intro y yr ye
    exact (slopeStrict h hm hb).injOn yr br (ye.trans eb.symm)

private theorem supportEq {a x : ℝ} (ha : a < 1) (hx : 0 < x)
    (hs : supportAt μ M x)
    (eq : ∀ᵐ ω ∂μ, clip M c ω = line M a ω) : a*x = c := by
  by_contra ne
  have hopen : IsOpen {z : ℝ | 0 < z ∧ a*z ≠ c} :=
    (isOpen_lt continuous_const continuous_id).inter
      (isOpen_ne_fun (continuous_const.mul continuous_id) continuous_const)
  obtain ⟨ε,hε,he⟩ := Metric.isOpen_iff.mp hopen x ⟨hx,ne⟩
  apply (hs ε hε).ne'
  refine measure_mono_null ?_ (ae_iff.mp eq)
  intro ω hw e
  have h : 0 < M ω ∧ a*M ω ≠ c := he (show M ω ∈ Metric.ball x ε by
    rwa [Metric.mem_ball, Real.dist_eq])
  change min (M ω) c = a*M ω at e
  rcases le_total (M ω) c with l|l
  · rw [min_eq_left l] at e
    nlinarith [mul_pos (sub_pos.mpr ha) h.1]
  · rw [min_eq_right l] at e
    exact h.2 e.symm

private theorem riskZero (μ : Measure Ω) (M d : Ω → ℝ) :
    risk μ M d 0 = ∫ ω, |M ω - d ω| ∂μ := by
  simp [risk]


lemma residualGood (hm : magnitude μ M) {b : ℝ} (hb : b ∈ Icc (0:ℝ) 1) :
    good μ (fun ω => M ω-line M b ω) := by
  refine ⟨hm.1.sub (aemeasurable_const.mul hm.1),?_⟩
  filter_upwards [hm.2.1] with ω h
  exact ⟨sub_nonneg.mpr (mul_le_of_le_one_left h.1 hb.2),
    (sub_le_self _ (mul_nonneg hb.1 h.1)).trans h.2⟩

lemma zeroBetter (h : Law ν f) (hm : magnitude μ M) (hb : binding μ M c)
    {a : ℝ} (ha : 0 < a) (ha1 : a < 1)
    (eq : harm μ ν (line M a) = harm μ ν (clip M c)) :
    risk μ M (clip M c) 0 < risk μ M (line M a) 0 := by
  let C := clip M c
  let L := line M a
  have gc := capGood hm hb
  have gl := lineGood hm (a := a) ⟨ha.le,ha1.le⟩
  have ic : Integrable C μ := (bounded gc).1
  have il : Integrable L μ := (bounded gl).1
  have hc : c ∈ Ioo (0:ℝ) 6 := ⟨hb.1,capLt hm hb⟩
  have ps := (origin h).trans_lt (increasing h le_rfl hb.1 hc.2)
  have ip : Integrable (fun ω => cost ν (L ω)) μ := priceInt h gl
  have iq : Integrable (fun ω => cost ν (C ω)) μ := priceInt h gc
  have step (ω : Ω) (r : M ω ∈ Icc (0:ℝ) 6) (ne : L ω ≠ C ω) :
      S ν c*(L ω-C ω) < cost ν (L ω)-cost ν (C ω) :=
    penalty h hc (mul_nonneg ha.le r.1) (mul_le_of_le_one_left r.1 ha1.le) r.2 ne
  have lt : (∫ ω, S ν c*(L ω-C ω) ∂μ) < ∫ ω, cost ν (L ω)-cost ν (C ω) ∂μ := by
    apply strictMean ((il.sub ic).const_mul _) (ip.sub iq)
    · filter_upwards [hm.2.1] with ω r
      change S ν c*(L ω-C ω) ≤ cost ν (L ω)-cost ν (C ω)
      by_cases e : L ω = C ω
      · simp [e]
      exact (step ω r e).le
    · intro e
      have ae : ∀ᵐ ω ∂μ, clip M c ω = line M a ω := by
        filter_upwards [e,hm.2.1] with ω k r
        exact (Classical.byContradiction fun ne => (step ω r ne).ne k : L ω = C ω).symm
      obtain ⟨x,y,hx,hxy,sx,sy⟩ := hm.2.2
      exact (mul_lt_mul_of_pos_left hxy ha).ne
        ((supportEq ha1 hx sx ae).trans (supportEq ha1 (hx.trans hxy) sy ae).symm)
  rw [integral_const_mul,integral_sub il ic,integral_sub ip iq] at lt
  change (∫ ω, cost ν (L ω) ∂μ) = ∫ ω, cost ν (C ω) ∂μ at eq
  rw [eq,sub_self] at lt
  have better := sub_neg.mp (neg_of_mul_neg_right lt ps.le)
  have im := (bounded (show good μ M from ⟨hm.1,hm.2.1⟩)).1
  rw [riskZero,riskZero]
  have ea : (∫ ω, |M ω-C ω| ∂μ) = ∫ ω, M ω-C ω ∂μ :=
    integral_congr_ae (Eventually.of_forall fun _ => abs_of_nonneg (sub_nonneg.mpr (min_le_left _ _)))
  have eb : (∫ ω, |M ω-L ω| ∂μ) = ∫ ω, M ω-L ω ∂μ :=
    integral_congr_ae ((residualGood hm (b := a) ⟨ha.le,ha1.le⟩).2.mono fun _ r =>
      abs_of_nonneg r.1)
  rw [ea,eb,integral_sub im ic,integral_sub im il]
  exact sub_lt_sub_left better _

lemma crossing (hm : magnitude μ M) (hb : binding μ M c)
    {a : ℝ} (ha : 0 < a) (ha1 : a < 1)
    (h0 : risk μ M (clip M c) 0 < risk μ M (line M a) 0)
    (hen : energy μ (fun ω => M ω-line M a ω) < energy μ (fun ω => M ω-clip M c ω)) :
    reverses (risk μ M (clip M c)) (risk μ M (line M a)) := by
  let L := line M a
  let C := clip M c
  let X := fun ω => M ω - L ω
  let Y := fun ω => M ω - C ω
  have hx : good μ X := by
    refine ⟨hm.1.sub (aemeasurable_const.mul hm.1),?_⟩
    filter_upwards [hm.2.1] with ω h
    exact ⟨sub_nonneg.mpr (mul_le_of_le_one_left h.1 ha1.le),
      (sub_le_self _ (mul_nonneg ha.le h.1)).trans h.2⟩
  have hy : good μ Y := by
    refine ⟨hm.1.sub (hm.1.min aemeasurable_const),?_⟩
    filter_upwards [hm.2.1] with ω h
    exact ⟨sub_nonneg.mpr (min_le_left _ _),
      (sub_le_self _ (le_min h.1 hb.1.le)).trans h.2⟩
  let J := fun u => H μ X u - H μ Y u
  have hc : Continuous J := (hCont hx).sub (hCont hy)
  have gap (s : ℝ) : risk μ M L s - risk μ M C s = ∫ z, J (s*z) ∂N := by
    rw [riskH hx,riskH hy,add_sub_add_left_eq_sub]
    exact (integral_sub (prodInt hx N s).integral_prod_right
      (prodInt hy N s).integral_prod_right).symm
  have j0 : 0 < J 0 := by
    have e := gap 0
    simp [Measure.real] at e
    rw [← e]
    exact sub_pos.mpr h0
  have areaNeg : (∫ u, J u ∂box) < 0 := by
    unfold J
    rw [integral_sub (hCont hx).integrableOn_Icc (hCont hy).integrableOn_Icc,area hx,area hy]
    exact sub_neg.mpr hen
  have repr (s : ℝ) (hs : 0 < s) :
      risk μ M L s - risk μ M C s = coeff s * Cross.total J s := by
    rw [gap]
    apply transform hc _ hs
    intro u hu
    simp only [J,hZero hx hu,hZero hy hu,sub_self]
  have hi (u : ℝ) : Integrable (fun ω => hinge (M ω) a c u) μ := by
    have mx : AEMeasurable (fun ω => max (X ω-u) 0) μ :=
      (hx.1.sub aemeasurable_const).max aemeasurable_const
    have my : AEMeasurable (fun ω => max (Y ω-u) 0) μ :=
      (hy.1.sub aemeasurable_const).max aemeasurable_const
    have aux (Z : Ω → ℝ) (hz : good μ Z)
        (m : AEMeasurable (fun ω => max (Z ω-u) 0) μ) :
        Integrable (fun ω => max (Z ω-u) 0) μ := by
      refine (integrable_const (6+|u|)).mono' m.aestronglyMeasurable ?_
      filter_upwards [hz.2] with ω h
      rw [Real.norm_eq_abs,abs_of_nonneg (le_max_right _ _)]
      exact max_le (by linarith [h.2,neg_le_abs u]) (by positivity)
    exact (aux X hx mx).sub (aux Y hy my)
  have he (u : ℝ) : J u = ∫ ω, hinge (M ω) a c |u| ∂μ :=
    (integral_sub (tentInt hx u) (tentInt hy u)).symm
  obtain ⟨d,hd,hl,hr⟩ := Cross.sign hc j0 hm ha ha1 hb.1 hi he
  apply root (risk μ M C) (risk μ M L) _ h0
  · obtain ⟨b,hb',hn⟩ := totalNeg hc areaNeg
    refine ⟨b,hb',sub_neg.mp ?_⟩
    rw [repr b hb']
    exact mul_neg_of_pos_of_neg (coeffPos hb') hn
  · intro s b hs hsb hle
    have hn := sub_nonpos.mpr hle
    rw [repr s hs] at hn
    apply sub_neg.mp
    rw [repr b (hs.trans hsb)]
    exact mul_neg_of_pos_of_neg (coeffPos (hs.trans hsb))
      (propagate hc j0 hd hl hr hs hsb (nonpos_of_mul_nonpos_right hn (coeffPos hs)))
  · have eq : (fun s => risk μ M L s - risk μ M C s) =
        fun s => (∫ z, H μ X (s*z) ∂N) - ∫ z, H μ Y (s*z) ∂N := by
      funext s
      rw [riskH hx,riskH hy,add_sub_add_left_eq_sub]
    rw [eq]
    exact (avgCont hx).sub (avgCont hy)

end LoadCalc
open LoadCalc

theorem unimodal : LocalLoad.localLoad := by
  intro Ω inst μ prob M c ν n hm hb sym i den
  obtain ⟨f,m,nn,loc,pos,anti⟩ := den
  have h : Law ν f := ⟨sym,i,m,nn,loc,pos,anti⟩
  obtain ⟨b,ab,b1,eq,uniq⟩ := matchCost h hm hb
  obtain ⟨ha,ha1,_,_,hen⟩ := (branches μ M c hm).1 hb
  have bp := ha.trans_le ab
  refine ⟨b,ab,b1,eq,uniq,crossing hm hb bp b1 (zeroBetter h hm hb bp b1 eq) ?_⟩
  apply lt_of_le_of_lt _ hen
  apply integral_mono_ae (bounded (residualGood hm (b := b) ⟨bp.le,b1.le⟩)).2
    (bounded (residualGood hm (b := Candidate.slope μ M c) ⟨ha.le,ha1.le⟩)).2
  filter_upwards [hm.2.1] with ω r
  exact pow_le_pow_left₀ (sub_nonneg.mpr (mul_le_of_le_one_left r.1 b1.le))
    (sub_le_sub_left (mul_le_mul_of_nonneg_right ab r.1) _) 2

theorem globalLoad : Candidate.C006 := by
  intro Ω inst μ prob M c ν n hm hb sym i den
  obtain ⟨f,m,nn,loc,pos,anti⟩ := den
  exact unimodal μ M c ν hm hb sym i ⟨f,m,nn,by rw [loc],pos,anti⟩
end Proof
