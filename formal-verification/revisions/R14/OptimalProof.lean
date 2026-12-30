import Solution.Local
import Solution.Risk
open MeasureTheory ProbabilityTheory Candidate Set Filter GaussianCost
open scoped Topology
noncomputable section
namespace Proof.Opt
open Cross
abbrev pdf := gaussianPDFReal 0 1

lemma cdfInt (x : ℝ) : Phi x = ∫ z in Iic x, pdf z := by
  rw [Phi,gaussianReal_apply_eq_integral _ one_ne_zero,
    ENNReal.toReal_ofReal (integral_nonneg (gaussianPDFReal_nonneg _ _))]

lemma pdfCont : Continuous pdf := by
  unfold pdf gaussianPDFReal
  exact continuous_const.mul (Real.continuous_exp.comp (by fun_prop))

lemma cdfDeriv (x : ℝ) : HasDerivAt Phi (pdf x) x := by
  have h : Phi = fun y => (∫ z in x..y, pdf z) + Phi x := by
    funext y
    rw [cdfInt,cdfInt,← intervalIntegral.integral_Iic_sub_Iic
      (integrable_gaussianPDFReal _ _).integrableOn
      (integrable_gaussianPDFReal _ _).integrableOn,sub_add_cancel]
  have g := (intervalIntegral.integral_hasDerivAt_right
    (pdfCont.intervalIntegrable x x) pdfCont.stronglyMeasurable.stronglyMeasurableAtFilter
    pdfCont.continuousAt).add_const (Phi x)
  exact (show (fun y => (∫ z in x..y, pdf z) + Phi x) = Phi from h.symm) ▸ g

lemma cdfCont : Continuous Phi := continuous_iff_continuousAt.mpr fun x =>
  (cdfDeriv x).continuousAt

lemma cdfInc : StrictMono Phi := by
  intro x y h
  obtain ⟨z,_,e⟩ := exists_hasDerivAt_eq_slope Phi pdf h cdfCont.continuousOn
    (fun z _ => cdfDeriv z)
  exact sub_pos.mp ((eq_div_iff (sub_pos.mpr h).ne').mp e ▸
    mul_pos (gaussianPDFReal_pos 0 1 z one_ne_zero) (sub_pos.mpr h))

lemma cdfConc : StrictConcaveOn ℝ (Ici 0) Phi := by
  apply strictConcaveOn_of_slope_strict_anti_adjacent (convex_Ici _)
  intro x y z hx _ xy yz
  obtain ⟨u,hu,e⟩ := exists_hasDerivAt_eq_slope Phi pdf xy cdfCont.continuousOn
    (fun u _ => cdfDeriv u)
  obtain ⟨v,hv,g⟩ := exists_hasDerivAt_eq_slope Phi pdf yz cdfCont.continuousOn
    (fun v _ => cdfDeriv v)
  rw [← e,← g]
  have hp : 0 < u := lt_of_le_of_lt hx hu.1
  have l := hu.2.trans hv.1
  unfold pdf gaussianPDFReal
  apply mul_lt_mul_of_pos_left _ (by positivity)
  apply Real.exp_lt_exp.mpr
  norm_num
  nlinarith

lemma symN : Measure.map (fun z : ℝ => -z) N = N := by
  have law : Measure.map (fun z : ℝ => (-1:ℝ)*z) N = N := by
    rw [gaussianReal_map_const_mul]
    simp [N]
  simpa using law

lemma cdfHalf : Phi 0 = 1/2 := by
  have e : N (Iic 0) = N (Ici 0) := by
    calc
      _ = (Measure.map (fun z : ℝ => -z) N) (Iic 0) := by rw [symN]
      _ = _ := by
        rw [Measure.map_apply (by fun_prop) measurableSet_Iic]
        congr 1
        ext x
        simp
  have j := Price.noJump (ρ := N) cdfCont 0
  have t := measureReal_compl (μ := N) (measurableSet_Iio (a := (0:ℝ)))
  rw [compl_Iio,measureReal_univ_eq_one] at t
  change N.real (Iio 0) = N.real (Iic 0) at j
  rw [j,show N.real (Iic 0) = N.real (Ici 0) from congrArg ENNReal.toReal e] at t
  change N.real (Iic 0) = _
  rw [show N.real (Iic 0) = N.real (Ici 0) from congrArg ENNReal.toReal e]
  linarith

def H (s r : ℝ) := 2*Phi (r/s)-1
lemma zero (s : ℝ) : H s 0 = 0 := by simp [H,cdfHalf]
lemma inc {s : ℝ} (hs : 0 < s) : StrictMono (H s) := by
  intro x y xy
  exact sub_lt_sub_right (mul_lt_mul_of_pos_left
    (cdfInc (div_lt_div_of_pos_right xy hs)) (by norm_num : (0:ℝ) < 2)) _
lemma cont (s : ℝ) : Continuous (H s) :=
  (continuous_const.mul (cdfCont.comp (continuous_id.div_const s))).sub continuous_const

def curve (s a r : ℝ) := r+a*H s r
variable {s a m : ℝ}

lemma curveInc (hs : 0 < s) (ha : 0 ≤ a) : StrictMono (curve s a) :=
  fun _ _ h => add_lt_add_of_lt_of_le h (mul_le_mul_of_nonneg_left ((inc hs h).le) ha)

lemma existsRoot (hs : 0 < s) (ha : 0 ≤ a) (hm : 0 ≤ m) :
    ∃ r ∈ Icc 0 m, curve s a r = m := by
  have hc : Continuous (curve s a) := continuous_id.add (continuous_const.mul (cont s))
  apply intermediate_value_Icc hm hc.continuousOn
  constructor
  · simpa [curve,zero] using hm
  · exact le_add_of_nonneg_right (mul_nonneg ha (by simpa [zero] using (inc hs).monotone hm))

def residual (s a m : ℝ) : ℝ :=
  if h : 0 < s ∧ 0 ≤ a ∧ 0 ≤ m then (existsRoot h.1 h.2.1 h.2.2).choose else 0
def action (s a m : ℝ) := m-residual s a m

lemma rootData (hs : 0 < s) (ha : 0 ≤ a) (hm : 0 ≤ m) :
    residual s a m ∈ Icc 0 m ∧ curve s a (residual s a m) = m := by
  rw [residual,dif_pos ⟨hs,ha,hm⟩]
  exact (existsRoot hs ha hm).choose_spec

lemma equation (hs : 0 < s) (ha : 0 ≤ a) (hm : 0 ≤ m) :
    action s a m = a*H s (residual s a m) := by
  exact sub_eq_iff_eq_add.mpr (by rw [add_comm]; exact (rootData hs ha hm).2.symm)

lemma bounds (hs : 0 < s) (ha : 0 ≤ a) (hm : 0 ≤ m) :
    action s a m ∈ Icc 0 m :=
  ⟨sub_nonneg.mpr (rootData hs ha hm).1.2,sub_le_self _ (rootData hs ha hm).1.1⟩

lemma positive (hs : 0 < s) (ha : 0 < a) (hm : 0 < m) :
    0 < action s a m ∧ action s a m < m := by
  have p : 0 < residual s a m := by
    apply (curveInc hs ha.le).lt_iff_lt.mp
    rw [(rootData hs ha.le hm.le).2]
    simpa [curve,zero] using hm
  exact ⟨by rw [equation hs ha.le hm.le]; exact mul_pos ha (by simpa [zero] using inc hs p),
    sub_lt_self _ p⟩

lemma actionInc (hs : 0 < s) (ha : 0 < a) : StrictMonoOn (action s a) (Ici 0) := by
  intro x hx y hy l
  have r : residual s a x < residual s a y := by
    apply (curveInc hs ha.le).lt_iff_lt.mp
    rwa [(rootData hs ha.le hx).2,(rootData hs ha.le hy).2]
  rw [equation hs ha.le hx,equation hs ha.le hy]
  exact mul_lt_mul_of_pos_left (inc hs r) ha

lemma concave (hs : 0 < s) (ha : 0 < a) {x y t : ℝ} (hx : 0 ≤ x) (l : x < y)
    (ht : t ∈ Ioo (0:ℝ) 1) :
    t*action s a x+(1-t)*action s a y < action s a (t*x+(1-t)*y) := by
  let u := residual s a x
  let v := residual s a y
  have hy := hx.trans l.le
  have h1 := sub_pos.mpr ht.2
  have hm := add_nonneg (mul_nonneg ht.1.le hx) (mul_nonneg h1.le hy)
  obtain ⟨pu,eu⟩ := rootData hs ha.le hx
  obtain ⟨pv,ev⟩ := rootData hs ha.le hy
  have uv : u < v := (curveInc hs ha.le).lt_iff_lt.mp (by unfold u v; rwa [eu,ev])
  have hc := cdfConc.2 (show u/s ∈ Ici 0 from div_nonneg pu.1 hs.le)
    (show v/s ∈ Ici 0 from div_nonneg pv.1 hs.le) (div_lt_div_of_pos_right uv hs).ne
    ht.1 h1 (by ring)
  simp only [smul_eq_mul] at hc
  rw [show t*(u/s)+(1-t)*(v/s) = (t*u+(1-t)*v)/s by ring] at hc
  have hr : residual s a (t*x+(1-t)*y) < t*u+(1-t)*v := by
    apply (curveInc hs ha.le).lt_iff_lt.mp
    rw [(rootData hs ha.le hm).2]
    change curve s a u = x at eu
    change curve s a v = y at ev
    unfold curve H at eu ev ⊢
    linarith only [mul_lt_mul_of_pos_left hc ha,congrArg (fun r => t*r) eu,
      congrArg (fun r => (1-t)*r) ev]
  unfold action
  unfold u v at hr
  linarith

lemma paramBound (hs : 0 < s) {b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) (hm : 0 ≤ m) :
    |action s a m-action s b m| ≤ |a-b| * |H s (residual s b m)| := by
  let x := residual s a m
  let y := residual s b m
  have ex : curve s a x = m := (rootData hs ha hm).2
  have ey : curve s b y = m := (rootData hs hb hm).2
  change |m-x-(m-y)| ≤ _
  rw [← abs_mul,show m-x-(m-y) = y-x by ring]
  have e : (a-b)*H s y = y-x+a*(H s y-H s x) := by
    unfold curve at ex ey
    linarith
  rw [e]
  rcases le_total x y with l|l
  · rw [abs_of_nonneg (sub_nonneg.mpr l)]
    exact (le_add_of_nonneg_right (mul_nonneg ha
      (sub_nonneg.mpr ((inc hs).monotone l)))).trans (le_abs_self _)
  · rw [abs_of_nonpos (sub_nonpos.mpr l)]
    exact (neg_le_neg (add_le_of_nonpos_right (mul_nonpos_of_nonneg_of_nonpos ha
      (sub_nonpos.mpr ((inc hs).monotone l))))).trans (neg_le_abs _)

lemma paramCont (hs : 0 < s) (hm : 0 ≤ m) :
    ContinuousOn (fun a => action s a m) (Ici 0) := by
  intro b hb
  rw [ContinuousWithinAt]
  apply tendsto_iff_dist_tendsto_zero.mpr
  have lim : Tendsto (fun a : ℝ => |a-b| * |H s (residual s b m)|) (𝓝[Ici 0] b) (𝓝 0) := by
    have l : Tendsto (fun a : ℝ => a) (𝓝[Ici 0] b) (𝓝 b) := nhdsWithin_le_nhds
    simpa using ((l.sub_const b).abs.mul_const |H s (residual s b m)|)
  refine squeeze_zero' (Eventually.of_forall fun _ => dist_nonneg) ?_ lim
  filter_upwards [self_mem_nhdsWithin] with a ha
  rw [Real.dist_eq]
  exact paramBound hs ha hb hm

lemma pointLimit (hs : 0 < s) (hm : 0 ≤ m) :
    Tendsto (fun a => action s a m) atTop (𝓝 m) := by
  rw [Metric.tendsto_nhds]
  intro ε he
  have p : 0 < H s ε := by simpa [zero] using inc hs he
  filter_upwards [eventually_gt_atTop (m/H s ε),eventually_ge_atTop (0:ℝ)] with a l ha
  rw [Real.dist_eq,abs_of_nonpos (sub_nonpos.mpr (bounds hs ha hm).2)]
  have r : residual s a m < ε := by
    apply (curveInc hs ha).lt_iff_lt.mp
    rw [(rootData hs ha hm).2]
    exact ((div_lt_iff₀ p).mp l).trans (lt_add_of_pos_left _ he)
  unfold action
  linarith

lemma measurableAction (hs : 0 < s) (ha : 0 < a) : Measurable (action s a) := by
  have e : action s a = fun m => if m < 0 then m else action s a (max m 0) := by
    funext m
    by_cases h : m < 0
    · simp [action,residual,h,not_le.mpr h]
    · rw [if_neg h,max_eq_left (le_of_not_gt h)]
  have mon : Monotone (fun m => action s a (max m 0)) := by
    intro x y l
    exact (actionInc hs ha).monotoneOn (le_max_right x 0) (le_max_right y 0) (max_le_max l le_rfl)
  rw [e]
  exact Measurable.ite measurableSet_Iio measurable_id mon.measurable

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {M : Ω → ℝ} {c : ℝ}

lemma goodInt {X : Ω → ℝ} (h : good μ X) :
    Integrable X μ ∧ Integrable (fun ω => (X ω)^2) μ := by
  have b : ∀ᵐ ω ∂μ, ‖X ω‖ ≤ (6:ℝ) := by
    filter_upwards [h.2] with ω r
    rw [Real.norm_eq_abs,abs_of_nonneg r.1]
    exact r.2
  have i := (integrable_const (6:ℝ)).mono' h.1.aestronglyMeasurable b
  exact ⟨i, by simpa only [pow_two] using i.bdd_mul' h.1.aestronglyMeasurable b⟩

lemma goodAction (hs : 0 < s) (ha : 0 ≤ a) (hm : magnitude μ M) :
    good μ (fun ω => action s a (M ω)) := by
  constructor
  · rcases ha.eq_or_lt with e|p
    · apply (show AEMeasurable (fun _ : Ω => (0:ℝ)) μ from aemeasurable_const).congr
      filter_upwards [hm.2.1] with ω r
      rw [equation hs ha r.1,← e,zero_mul]
    · exact (measurableAction hs p).comp_aemeasurable hm.1
  · filter_upwards [hm.2.1] with ω r
    exact ⟨(bounds hs ha r.1).1,(bounds hs ha r.1).2.trans r.2⟩

lemma energyRange (hm : magnitude μ M) (hb : binding μ M c) :
    0 < energy μ (clip M c) ∧ energy μ (clip M c) < energy μ M := by
  obtain ⟨ha,ha1,e,_,_⟩ := (branches μ M c hm).1 hb
  let a := Candidate.slope μ M c
  have ep : 0 < energy μ M := by
    have i := (goodInt (show good μ M from ⟨hm.1,hm.2.1⟩)).2
    have n : 0 ≤ (fun ω => (M ω)^2) := fun _ => sq_nonneg _
    refine lt_of_le_of_ne (integral_nonneg n) ?_
    intro he
    have z := (integral_eq_zero_iff_of_nonneg n i).mp he.symm
    apply hb.2.ne'
    refine measure_mono_null ?_ (ae_iff.mp z)
    intro ω r k
    exact (hb.1.trans r).ne' (sq_eq_zero_iff.mp k)
  have ee : energy μ (clip M c) = a^2 * energy μ M := by
    rw [← e]
    unfold energy line
    simp_rw [mul_pow]
    rw [integral_const_mul]
  rw [ee]
  exact ⟨mul_pos (pow_pos ha 2) ep,mul_lt_of_lt_one_left ep (by
    change (Candidate.slope μ M c)^2 < 1; nlinarith)⟩

lemma choosePrice (hs : 0 < s) (hm : magnitude μ M) (hb : binding μ M c) :
    ∃ a > 0, energy μ (fun ω => action s a (M ω)) = energy μ (clip M c) := by
  let G := fun a => energy μ (fun ω => action s a (M ω))
  have meas (a : ℝ) (ha : 0 ≤ a) :=
    (goodInt (goodAction hs ha hm)).2.aestronglyMeasurable
  have bd (a : ℝ) (ha : 0 ≤ a) : ∀ᵐ ω ∂μ, ‖action s a (M ω)^2‖ ≤ (36:ℝ) := by
    filter_upwards [(goodAction hs ha hm).2] with ω h
    rw [Real.norm_eq_abs,abs_of_nonneg (sq_nonneg _)]
    nlinarith [h.1,h.2]
  have ct : ContinuousOn G (Ici 0) := by
    intro a ha
    apply tendsto_integral_filter_of_dominated_convergence (fun _ => (36:ℝ))
    · filter_upwards [self_mem_nhdsWithin] with b r
      exact meas b r
    · filter_upwards [self_mem_nhdsWithin] with b r
      exact bd b r
    · exact integrable_const _
    · filter_upwards [hm.2.1] with ω r
      exact (paramCont hs r.1 a ha).tendsto.pow 2
  have lim : Tendsto G atTop (𝓝 (energy μ M)) := by
    apply tendsto_integral_filter_of_dominated_convergence (fun _ => (36:ℝ))
    · filter_upwards [eventually_ge_atTop (0:ℝ)] with b r
      exact meas b r
    · filter_upwards [eventually_ge_atTop (0:ℝ)] with b r
      exact bd b r
    · exact integrable_const _
    · filter_upwards [hm.2.1] with ω r
      exact (pointLimit hs r.1).pow 2
  have z : G 0 = 0 := by
    apply integral_eq_zero_of_ae
    filter_upwards [hm.2.1] with ω r
    simp [equation hs (le_refl (0:ℝ)) r.1]
  obtain ⟨ep,el⟩ := energyRange hm hb
  obtain ⟨b,bp,be⟩ := ((eventually_gt_atTop (0:ℝ)).and (lim.eventually (lt_mem_nhds el))).exists
  obtain ⟨a,ha,e⟩ := intermediate_value_Icc bp.le (ct.mono Icc_subset_Ici_self)
    (show energy μ (clip M c) ∈ Icc (G 0) (G b) from ⟨z.le.trans ep.le,be.le⟩)
  exact ⟨a,lt_of_le_of_ne ha.1 (fun h => ep.ne (z.symm.trans (h.symm ▸ e))),e⟩

lemma scaleLoss (hs : 0 < s) (r : ℝ) :
    loss s r = s * Price.loss N (r/s) := by
  rw [← evenLoss,loss,Price.loss,← integral_const_mul]
  apply integral_congr_ae
  filter_upwards with z
  rw [show -r+s*z = s*(z-r/s) by field_simp; ring,abs_mul,abs_of_pos hs]

lemma supporting (hs : 0 < s) (r u : ℝ) :
    H s r*(u-r) ≤ loss s u-loss s r := by
  have h := Price.chord normalInt (measurableSet_Iic (a := r/s))
    Iio_subset_Iic_self (Subset.refl _) (u/s)
  change H s r * (u/s-r/s) ≤ _ at h
  rw [scaleLoss hs,scaleLoss hs,← mul_sub]
  refine le_trans (le_of_eq ?_) (mul_le_mul_of_nonneg_left h hs.le)
  field_simp

lemma penalty (hs : 0 < s) (ha : 0 < a) (hm : 0 ≤ m) (e : ℝ) :
    (action s a m-e)^2 ≤ 2*a*(loss s (m-e)-loss s (m-action s a m)) +
      (e^2-(action s a m)^2) := by
  have h := supporting hs (residual s a m) (m-e)
  rw [show m-action s a m = residual s a m by unfold action; ring]
  have eq := equation hs ha.le hm
  have t : m-e-residual s a m = action s a m-e := by unfold action; ring
  rw [t] at h
  have k := mul_le_mul_of_nonneg_left h ha.le
  rw [← mul_assoc,← eq] at k
  linarith

lemma intNoise (s r : ℝ) : Integrable (fun z => |r+s*z|) N :=
  ((integrable_const r).add (normalInt.const_mul s)).abs

lemma distLoss (s r u : ℝ) : dist (loss s r) (loss s u) ≤ dist r u := by
  rw [Real.dist_eq,Real.dist_eq,loss,loss,← integral_sub (intNoise s r) (intNoise s u),
    ← Real.norm_eq_abs]
  refine (norm_integral_le_integral_norm _).trans ?_
  refine le_trans (integral_mono ((intNoise s r).sub (intNoise s u)).norm
    (integrable_const |r-u|) ?_) (by simp)
  intro z
  simp only [Pi.sub_apply,Real.norm_eq_abs]
  simpa only [add_sub_add_right_eq_sub] using abs_abs_sub_abs_le_abs_sub (r+s*z) (u+s*z)

lemma lossCont (s : ℝ) : Continuous (loss s) :=
  (LipschitzWith.of_dist_le_mul (K := 1) (by simpa using distLoss s)).continuous

def small (μ : Measure Ω) (d : Ω → ℝ) :=
  AEMeasurable d μ ∧ ∀ᵐ ω ∂μ, |d ω| ≤ 6

lemma goodSmall {d : Ω → ℝ} (h : good μ d) : small μ d :=
  ⟨h.1,h.2.mono fun _ r => (abs_of_nonneg r.1).le.trans r.2⟩

lemma smallInt {d : Ω → ℝ} (h : small μ d) :
    Integrable d μ ∧ Integrable (fun ω => (d ω)^2) μ := by
  have b : ∀ᵐ ω ∂μ, ‖d ω‖ ≤ (6:ℝ) := by simpa only [Real.norm_eq_abs] using h.2
  have i := (integrable_const (6:ℝ)).mono' h.1.aestronglyMeasurable b
  exact ⟨i, by simpa only [pow_two] using i.bdd_mul' h.1.aestronglyMeasurable b⟩

lemma lossInt (s : ℝ) (hm : magnitude μ M) {d : Ω → ℝ} (h : small μ d) :
    Integrable (fun ω => loss s (M ω-d ω)) μ := by
  refine (integrable_const (12+‖loss s 0‖)).mono'
    ((lossCont s).measurable.comp_aemeasurable (hm.1.sub h.1)).aestronglyMeasurable ?_
  filter_upwards [hm.2.1,h.2] with ω r b
  rw [add_comm (12:ℝ)]
  apply norm_le_norm_add_const_of_dist_le
  apply le_trans (distLoss s _ _)
  rw [dist_zero_right,Real.norm_eq_abs,abs_le]
  constructor <;> linarith [r.1,r.2,(abs_le.mp b).1,(abs_le.mp b).2]

lemma best (hs : 0 < s) (ha : 0 < a) (hm : magnitude μ M)
    {e : Ω → ℝ} (he : admissible μ e (energy μ (fun ω => action s a (M ω)))) :
    let d := fun ω => action s a (M ω)
    risk μ M d s ≤ risk μ M e s ∧
      (risk μ M d s = risk μ M e s → ∀ᵐ ω ∂μ, d ω = e ω) := by
  let d := fun ω => action s a (M ω)
  have g := goodAction hs ha.le hm
  have ed : small μ e := ⟨he.1,he.2.1⟩
  have id := goodInt g
  have ie := smallInt ed
  have ld := lossInt s hm (goodSmall g)
  have le := lossInt s hm ed
  have ix : Integrable (fun ω => (d ω-e ω)^2) μ := by
    have b : ∀ᵐ ω ∂μ, ‖d ω-e ω‖ ≤ (12:ℝ) := by
      filter_upwards [(goodSmall g).2,ed.2] with ω x y
      exact (norm_sub_le _ _).trans (by simp only [Real.norm_eq_abs]; change |d ω| ≤ 6 at x; linarith)
    have i : Integrable (fun ω => d ω-e ω) μ := id.1.sub ie.1
    simpa only [pow_two] using i.bdd_mul' i.aestronglyMeasurable b
  have l := integral_mono_ae ix (((le.sub ld).const_mul (2*a)).add (ie.2.sub id.2)) (by
    filter_upwards [hm.2.1] with ω h
    exact penalty hs ha h.1 (e ω))
  have diff : Integrable (fun ω => loss s (M ω-e ω)-loss s (M ω-d ω)) μ := le.sub ld
  have diff2 : Integrable (fun ω => e ω^2-d ω^2) μ := ie.2.sub id.2
  simp only [Pi.add_apply,Pi.sub_apply] at l
  rw [integral_add (diff.const_mul _) diff2,integral_const_mul,
    integral_sub le ld,integral_sub ie.2 id.2] at l
  change energy μ (fun ω => d ω-e ω) ≤ 2*a*(risk μ M e s-risk μ M d s)+
    (energy μ e-energy μ d) at l
  have n : 0 ≤ (fun ω => (d ω-e ω)^2) := fun _ => sq_nonneg _
  have z : 0 ≤ energy μ (fun ω => d ω-e ω) := integral_nonneg n
  have be : energy μ e ≤ energy μ d := he.2.2
  have r : 0 ≤ 2*a*(risk μ M e s-risk μ M d s) := by linarith
  refine ⟨sub_nonneg.mp (nonneg_of_mul_nonneg_right r (by positivity)),?_⟩
  intro eq
  change risk μ M d s = risk μ M e s at eq
  have ez : energy μ (fun ω => d ω-e ω) = 0 := by rw [eq] at l; linarith
  have v := (integral_eq_zero_iff_of_nonneg n ix).mp ez
  filter_upwards [v] with ω h
  exact sub_eq_zero.mp (sq_eq_zero_iff.mp h)

lemma mapCont (hs : 0 < s) (ha : 0 < a) : Continuous (action s a) := by
  have incAll : Monotone (action s a) := by
    intro x y l
    by_cases h : 0 ≤ x
    · exact (actionInc hs ha).monotoneOn h (h.trans l) l
    have e : action s a x = x := by simp [action,residual,h]
    rw [e]
    by_cases k : 0 ≤ y
    · exact (le_of_not_ge h).trans (bounds hs ha.le k).1
    simpa [action,residual,k] using l
  have res : Monotone (residual s a) := by
    intro x y l
    by_cases h : 0 ≤ x
    · apply (curveInc hs ha.le).le_iff_le.mp
      rwa [(rootData hs ha.le h).2,(rootData hs ha.le (h.trans l)).2]
    rw [show residual s a x = 0 by simp [residual,h]]
    by_cases k : 0 ≤ y
    · exact (rootData hs ha.le k).1.1
    simp [residual,k]
  apply LipschitzWith.continuous (K := 1)
  apply LipschitzWith.of_dist_le_mul
  intro x y
  simp only [NNReal.coe_one,one_mul,Real.dist_eq]
  rcases le_total x y with h|h
  · rw [abs_of_nonpos (sub_nonpos.mpr (incAll h)),abs_of_nonpos (sub_nonpos.mpr h)]
    unfold action
    linarith [res h]
  · rw [abs_of_nonneg (sub_nonneg.mpr (incAll h)),abs_of_nonneg (sub_nonneg.mpr h)]
    unfold action
    linarith [res h]

lemma liftSupport {X Y : ℝ → ℝ} (cx : Continuous X) (cy : Continuous Y)
    (eq : ∀ᵐ ω ∂μ, X (M ω) = Y (M ω)) {x : ℝ} (hx : supportAt μ M x) : X x = Y x := by
  by_contra ne
  obtain ⟨ε,hε,h⟩ := Metric.isOpen_iff.mp (isOpen_ne_fun cx cy) x ne
  apply (hx ε hε).ne'
  refine measure_mono_null ?_ (ae_iff.mp eq)
  intro ω hw
  exact h (show M ω ∈ Metric.ball x ε by rwa [Metric.mem_ball, Real.dist_eq])

lemma separate (hs : 0 < s) (ha : 0 < a) (hm : magnitude μ M) (c b : ℝ) :
    (¬ ∀ᵐ ω ∂μ, action s a (M ω) = clip M c ω) ∧
    (¬ ∀ᵐ ω ∂μ, action s a (M ω) = line M b ω) := by
  obtain ⟨_,_,x,y,hx,xy,sx,sy⟩ := hm
  have hy := hx.trans xy
  have ct := mapCont hs ha
  constructor
  · intro e
    have l (z : ℝ) (p : 0 < z) (h : supportAt μ M z) : action s a z = c := by
      have k := liftSupport ct (show Continuous (fun u : ℝ => min u c) by fun_prop) e h
      change action s a z = min z c at k
      rcases le_total z c with r|r
      · rw [min_eq_left r] at k
        exact ((positive hs ha p).2.ne k).elim
      · exact k.trans (min_eq_right r)
    exact (actionInc hs ha hx.le hy.le xy).ne ((l x hx sx).trans (l y hy sy).symm)
  · intro e
    have l (z : ℝ) (h : supportAt μ M z) : action s a z = b*z :=
      liftSupport ct (show Continuous (fun u : ℝ => b*u) by fun_prop) e h
    have h0 : action s a 0 = 0 :=
      le_antisymm (bounds hs ha.le le_rfl).2 (bounds hs ha.le le_rfl).1
    have r := concave hs ha le_rfl hy (t := 1-x/y)
      ⟨sub_pos.mpr ((div_lt_one hy).mpr xy),sub_lt_self _ (div_pos hx hy)⟩
    rw [h0,show (1-x/y)*0+(1-(1-x/y))*y = x by field_simp,l x sx,l y sy] at r
    have k : (1-x/y)*0+(1-(1-x/y))*(b*y) = b*x := by field_simp; ring
    exact r.ne k

lemma capData (hm : magnitude μ M) (hb : binding μ M c) :
    good μ (clip M c) ∧ c ≤ 6 := by
  constructor
  · refine ⟨hm.1.min aemeasurable_const,?_⟩
    filter_upwards [hm.2.1] with ω r
    exact ⟨le_min r.1 hb.1.le,(min_le_left _ _).trans r.2⟩
  · apply le_of_not_gt
    intro e
    apply hb.2.ne'
    refine measure_mono_null ?_ (ae_iff.mp hm.2.1)
    intro ω hw r
    exact (not_lt_of_ge (r.2.trans e.le)) hw

lemma lineData (hm : magnitude μ M) (hb : binding μ M c) :
    good μ (line M (Candidate.slope μ M c)) ∧
    energy μ (line M (Candidate.slope μ M c)) = energy μ (clip M c) := by
  obtain ⟨ha,ha1,e,_,_⟩ := (branches μ M c hm).1 hb
  refine ⟨⟨aemeasurable_const.mul hm.1,?_⟩,e⟩
  filter_upwards [hm.2.1] with ω r
  exact ⟨mul_nonneg ha.le r.1,(mul_le_of_le_one_left r.1 ha1.le).trans r.2⟩

def err (s : ℝ) := s*(∫ z, |z| ∂N)
lemma noiseGap (hs : 0 < s) (r : ℝ) : |loss s r - abs r| ≤ err s := by
  have b : (∫ _ : ℝ, |r| ∂N) = |r| := by simp
  unfold loss
  rw [← b,← integral_sub (intNoise s r) (integrable_const _),← Real.norm_eq_abs]
  apply le_trans (norm_integral_le_integral_norm _)
  unfold err
  rw [← integral_const_mul]
  apply integral_mono ((intNoise s r).sub (integrable_const _)).norm (normalInt.abs.const_mul _)
  intro z
  simp only [Pi.sub_apply,Real.norm_eq_abs,id_eq]
  simpa only [add_sub_cancel_left,abs_mul,abs_of_pos hs] using
    abs_abs_sub_abs_le_abs_sub (r+s*z) r

lemma smallBound (hs : 0 < s) (hm : magnitude μ M) (hb : binding μ M c)
    {d : Ω → ℝ} (gd : good μ d) (e : energy μ d = energy μ (clip M c))
    (k : risk μ M d s ≤ risk μ M (clip M c) s) :
    energy μ (fun ω => d ω-clip M c ω) ≤ 2*err s*(2*c) := by
  obtain ⟨gc,c6⟩ := capData hm hb
  have bound := c039 μ M d c hm.1 gd.1 hm.2.1 gd.2 hb.1 c6 e.le
  have im := (goodInt (show good μ M from ⟨hm.1,hm.2.1⟩)).1
  let C := clip M c
  have id := (im.sub (goodInt gd).1).abs
  have ic := (im.sub (goodInt gc).1).abs
  have ld := lossInt s hm (goodSmall gd)
  have lc := lossInt s hm (goodSmall gc)
  have l := integral_mono (id.sub ic) ((ld.sub lc).add (integrable_const (2*err s))) (by
    intro ω
    change |M ω-d ω|-|M ω-C ω| ≤ loss s (M ω-d ω)-loss s (M ω-C ω)+2*err s
    linarith [(abs_le.mp (noiseGap hs (M ω-d ω))).1,(abs_le.mp (noiseGap hs (M ω-C ω))).2])
  have diff : Integrable (fun ω => loss s (M ω-d ω)-loss s (M ω-C ω)) μ := ld.sub lc
  simp only [Pi.add_apply,Pi.sub_apply] at l
  rw [integral_add diff (integrable_const _),integral_sub ld lc,integral_const] at l
  simp only [measureReal_univ_eq_one,one_smul] at l
  change _ ≤ risk μ M d s-risk μ M (clip M c) s+2*err s at l
  apply (div_le_iff₀ (show 0 < 2*c by linarith [hb.1])).mp
  exact bound.trans (l.trans (add_le_of_nonpos_left (sub_nonpos.mpr k)))

lemma farPoint (hs : 0 < s) (r : ℝ) (hr : |r| ≤ 6) :
    coeff s*(r^2-648/s^2) ≤ loss s r-loss s 0 := by
  apply le_trans _ (sandwich hs r hr).1
  rw [mul_assoc]
  apply mul_le_mul_of_nonneg_left _ (coeffPos hs).le
  have l : r^2 ≤ 36 := by nlinarith [sq_abs r,abs_nonneg r]
  refine le_trans ?_ (mul_le_mul_of_nonneg_left (Real.add_one_le_exp (-(r^2)/(2*s^2)))
    (sq_nonneg r))
  field_simp
  rw [div_le_div_iff₀ (by positivity) (by positivity)]
  have aux : r^2*2*s^2-1296 ≤ r^2*(-r^2+2*s^2) := by
    nlinarith [mul_nonneg (sub_nonneg.mpr l) (show 0 ≤ 36+r^2 by positivity)]
  linarith only [mul_le_mul_of_nonneg_right aux (sq_nonneg s)]


lemma minusInt (hm : magnitude μ M) {d : Ω → ℝ} (gd : good μ d) :
    Integrable (fun ω => (M ω-d ω)^2) μ := by
  have m := hm.1.sub gd.1
  have b : ∀ᵐ ω ∂μ, ‖M ω-d ω‖ ≤ (6:ℝ) := by
    filter_upwards [hm.2.1,gd.2] with ω x y
    rw [Real.norm_eq_abs,abs_le]
    constructor <;> linarith [x.1,x.2,y.1,y.2]
  have i := (integrable_const (6:ℝ)).mono' m.aestronglyMeasurable b
  simpa only [pow_two] using i.bdd_mul' m.aestronglyMeasurable b

lemma farRisk (hs : 0 < s) (hm : magnitude μ M) {d : Ω → ℝ} (gd : good μ d) :
    coeff s*(energy μ (fun ω => M ω-d ω)-648/s^2) ≤ risk μ M d s-loss s 0 ∧
    risk μ M d s-loss s 0 ≤ coeff s*energy μ (fun ω => M ω-d ω) := by
  have i := minusInt hm gd
  have j := lossInt s hm (goodSmall gd)
  have p (ω : Ω) (x : M ω ∈ Icc (0:ℝ) 6) (y : d ω ∈ Icc (0:ℝ) 6) :
      |M ω-d ω| ≤ 6 := by
    rw [abs_le]
    constructor <;> linarith [x.1,x.2,y.1,y.2]
  have l := integral_mono_ae ((i.sub (integrable_const (648/s^2))).const_mul (coeff s))
    (j.sub (integrable_const (loss s 0))) (by
      filter_upwards [hm.2.1,gd.2] with ω x y
      exact farPoint hs _ (p ω x y))
  have u := integral_mono_ae (j.sub (integrable_const (loss s 0))) (i.const_mul (coeff s)) (by
    filter_upwards [hm.2.1,gd.2] with ω x y
    exact (sandwich hs _ (p ω x y)).2)
  simp only [Pi.sub_apply,integral_const_mul,integral_sub i (integrable_const _),
    integral_sub j (integrable_const _),integral_const,measureReal_univ_eq_one,one_smul] at l u
  exact ⟨l,u⟩

lemma matched (hm : magnitude μ M) (hb : binding μ M c)
    {d : Ω → ℝ} (gd : good μ d) (e : energy μ d = energy μ (clip M c)) :
    let b := Candidate.slope μ M c
    let L := line M b
    energy μ (fun ω => d ω-L ω) =
      b*(energy μ (fun ω => M ω-d ω)-energy μ (fun ω => M ω-L ω)) := by
  let b := Candidate.slope μ M c
  let L := line M b
  obtain ⟨gl,el⟩ := lineData hm hb
  have il := (goodInt gl).2
  have id := (goodInt gd).2
  have gap := minusInt (M := M) hm gd
  have ii : Integrable (fun ω => (d ω-L ω)^2) μ := by
    have m := gd.1.sub gl.1
    have r : ∀ᵐ ω ∂μ, ‖d ω-L ω‖ ≤ (6:ℝ) := by
      filter_upwards [gd.2,gl.2] with ω x y
      change L ω ∈ Icc (0:ℝ) 6 at y
      rw [Real.norm_eq_abs,abs_le]
      constructor <;> linarith [x.1,x.2,y.1,y.2]
    have i := (integrable_const (6:ℝ)).mono' m.aestronglyMeasurable r
    simpa only [pow_two] using i.bdd_mul' m.aestronglyMeasurable r
  have algebra : (∫ ω, b*((M ω-d ω)^2-(M ω-L ω)^2) ∂μ) =
      ∫ ω, (d ω-L ω)^2 + (b-1)*((d ω)^2-(L ω)^2) ∂μ := by
    apply integral_congr_ae
    filter_upwards with ω
    dsimp [L,line]
    ring
  have diff : Integrable (fun ω => (d ω)^2-(L ω)^2) μ := id.sub il
  rw [integral_const_mul,integral_sub gap (minusInt hm gl),integral_add ii
    (diff.const_mul _),integral_const_mul,integral_sub id il] at algebra
  change _ = _ + (b-1)*(energy μ d-energy μ L) at algebra
  rw [e,show energy μ L = _ from el,sub_self,mul_zero,add_zero] at algebra
  exact algebra.symm

end Proof.Opt
open Proof.Opt Proof.Cross

theorem Proof.optimum : Candidate.C007 := by
  intro Ω inst μ prob M c hm hb
  let C := clip M c
  let b := Candidate.slope μ M c
  let L := line M b
  let Q := energy μ C
  have exist : ∀ s : ℝ, ∃ a : ℝ, 0 < s → 0 < a ∧
      energy μ (fun ω => action s a (M ω)) = Q := by
    intro s
    by_cases p : 0 < s
    · obtain ⟨a,e⟩ := choosePrice p hm hb
      exact ⟨a,fun _ => e⟩
    · exact ⟨0,fun k => (p k).elim⟩
  choose a ha using exist
  let D := fun s => action s (a s)
  let d := fun s ω => D s (M ω)
  obtain ⟨gc,_⟩ := capData hm hb
  obtain ⟨gl,el⟩ := lineData hm hb
  have gd (s : ℝ) (p : 0 < s) : good μ (d s) := goodAction p (ha s p).1.le hm
  have opt (s : ℝ) (p : 0 < s) (e : Ω → ℝ) (fe : admissible μ e Q) :
      risk μ M (d s) s ≤ risk μ M e s ∧
        (risk μ M (d s) s = risk μ M e s → ∀ᵐ ω ∂μ, d s ω = e ω) := by
    apply best p (ha s p).1 hm
    rwa [(ha s p).2]
  have ac : admissible μ C Q := ⟨gc.1,(goodSmall gc).2,le_rfl⟩
  have al : admissible μ L Q := ⟨gl.1,(goodSmall gl).2,el.le⟩
  refine ⟨D,?_,?_,?_⟩
  · intro s p
    obtain ⟨pos,eq⟩ := ha s p
    obtain ⟨nc,nl⟩ := separate p pos hm c b
    have x := opt s p C ac
    have y := opt s p L al
    refine ⟨⟨(gd s p).1,(goodSmall (gd s p)).2,eq.le⟩,eq,⟨a s,pos,?_⟩,
      fun m r => positive p pos r.1,fun x y hx l _ t ht => concave p pos hx l ht,
      lt_of_le_of_ne x.1 (fun e => nc (x.2 e)),lt_of_le_of_ne y.1 (fun e => nl (y.2 e)),opt s p⟩
    intro m r
    change action s (a s) m = a s*Proof.Opt.H s (m-action s (a s) m)
    rw [show m-action s (a s) m = residual s (a s) m by unfold action; ring]
    exact equation p pos.le r.1
  · have lim : Tendsto (fun s => 2*err s*(2*c)) (𝓝[>] (0:ℝ)) (𝓝 0) := by
      have l : Tendsto (fun s : ℝ => s) (𝓝[>] (0:ℝ)) (𝓝 0) := nhdsWithin_le_nhds
      simpa [err] using ((l.mul_const (∫ z, |z| ∂N)).const_mul 2).mul_const (2*c)
    refine squeeze_zero' (Eventually.of_forall fun s => integral_nonneg (fun _ => sq_nonneg _)) ?_ lim
    filter_upwards [self_mem_nhdsWithin] with s p
    exact smallBound p hm hb (gd s p) (ha s p).2 (opt s p C ac).1
  · have lim : Tendsto (fun s : ℝ => 648/s^2) atTop (𝓝 0) :=
      tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by decide : 2 ≠ 0))
    refine squeeze_zero' (Eventually.of_forall fun s => integral_nonneg (fun _ => sq_nonneg _)) ?_ lim
    filter_upwards [eventually_gt_atTop (0:ℝ)] with s p
    have l := (farRisk p hm (gd s p)).1.trans
      ((sub_le_sub (opt s p L al).1 (le_refl (loss s 0))).trans (farRisk p hm gl).2)
    have t := le_of_mul_le_mul_left l (coeffPos p)
    have r : energy μ (fun ω => M ω-d s ω)-energy μ (fun ω => M ω-L ω) ≤ 648/s^2 := by
      linarith
    obtain ⟨bp,b1,_,_,_⟩ := (branches μ M c hm).1 hb
    exact (matched hm hb (gd s p) (ha s p).2).le.trans
      ((mul_le_mul_of_nonneg_left r bp.le).trans (mul_le_of_le_one_left (by positivity) b1.le))
