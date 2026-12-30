import Spec.Risk
import Mathlib.Probability.Distributions.Gaussian
import Mathlib.Analysis.SpecialFunctions.Integrals
noncomputable section
open MeasureTheory Decisions Posterior Set Filter
open scoped Topology
namespace Proof
namespace Price
variable {ρ ν : Measure ℝ} [IsProbabilityMeasure ρ] [IsProbabilityMeasure ν]
def loss (ρ : Measure ℝ) (x : ℝ) := ∫ u, |u-x| ∂ρ
def sig (E : Set ℝ) (u : ℝ) := E.indicator (fun _ => (2:ℝ)) u - 1

lemma intLoss (h : Integrable id ρ) (x : ℝ) : Integrable (fun u => |u-x|) ρ :=
  (h.sub (integrable_const x)).abs

lemma sigInt {E : Set ℝ} (h : MeasurableSet E) : Integrable (sig E) ρ :=
  ((integrable_const (2:ℝ)).indicator h).sub (integrable_const _)

lemma sigMean {E : Set ℝ} (h : MeasurableSet E) :
    (∫ u, sig E u ∂ρ) = 2*ρ.real E-1 := by
  unfold sig
  rw [integral_sub ((integrable_const (2:ℝ)).indicator h) (integrable_const _),
    integral_indicator h,setIntegral_const,smul_eq_mul,mul_comm]
  simp [Measure.real]

lemma chord (h : Integrable id ρ) {E : Set ℝ} (he : MeasurableSet E)
    {d : ℝ} (hl : Iio d ⊆ E) (hr : E ⊆ Iic d) (x : ℝ) :
    (2*ρ.real E-1)*(x-d) ≤ loss ρ x-loss ρ d := by
  unfold loss
  rw [← sigMean he,← integral_mul_const,← integral_sub (intLoss h x) (intLoss h d)]
  apply integral_mono ((sigInt he).mul_const _) ((intLoss h x).sub (intLoss h d))
  intro u
  change sig E u*(x-d) ≤ |u-x|-|u-d|
  unfold sig
  by_cases hu : u ∈ E
  · rw [indicator_of_mem hu,abs_of_nonpos (sub_nonpos.mpr (show u ≤ d from hr hu))]
    linarith [neg_le_abs (u-x)]
  · have hdu : d ≤ u := le_of_not_gt fun t => hu (hl t)
    rw [indicator_of_not_mem hu,abs_of_nonneg (sub_nonneg.mpr hdu)]
    linarith [le_abs_self (u-x)]

lemma side (h : Integrable id ρ) {E : Set ℝ} (he : MeasurableSet E)
    (d : ℝ) (l : Filter ℝ) [l.IsCountablyGenerated] (hne : ∀ᶠ x in l, x ≠ d)
    (hp : ∀ u ∈ E, u ≤ d ∧ ∀ᶠ x in l, u ≤ x)
    (hn : ∀ u ∉ E, d ≤ u ∧ ∀ᶠ x in l, x ≤ u) :
    Tendsto (slope (loss ρ) d) l (𝓝 (2*ρ.real E-1)) := by
  let f := fun x u : ℝ => (|u-x|-|u-d|)/(x-d)
  have i (x : ℝ) : Integrable (f x) ρ := ((intLoss h x).sub (intLoss h d)).div_const _
  have e : slope (loss ρ) d = fun x => ∫ u, f x u ∂ρ := by
    funext x
    unfold loss f
    rw [slope_def_field,integral_div,integral_sub (intLoss h x) (intLoss h d)]
  rw [e,← sigMean he]
  apply tendsto_integral_filter_of_dominated_convergence (fun _ => (1:ℝ))
  · exact Eventually.of_forall fun x => (i x).aestronglyMeasurable
  · filter_upwards [hne] with x hx
    filter_upwards with u
    unfold f
    rw [Real.norm_eq_abs,abs_div,div_le_iff₀ (abs_pos.mpr (sub_ne_zero.mpr hx)),one_mul]
    have a := abs_abs_sub_abs_le_abs_sub (u-x) (u-d)
    rwa [show u-x-(u-d) = -(x-d) by ring,abs_neg] at a
  · exact integrable_const _
  · filter_upwards with u
    apply tendsto_const_nhds.congr'
    by_cases hu : u ∈ E
    · obtain ⟨a,b⟩ := hp u hu
      filter_upwards [hne,b] with x hx hux
      unfold f sig
      rw [indicator_of_mem hu,abs_of_nonpos (sub_nonpos.mpr hux),
        abs_of_nonpos (sub_nonpos.mpr a),eq_div_iff (sub_ne_zero.mpr hx)]
      ring
    · obtain ⟨a,b⟩ := hn u hu
      filter_upwards [hne,b] with x hx hxu
      unfold f sig
      rw [indicator_of_not_mem hu,abs_of_nonneg (sub_nonneg.mpr hxu),
        abs_of_nonneg (sub_nonneg.mpr a),eq_div_iff (sub_ne_zero.mpr hx)]
      ring

lemma rightSlope (h : Integrable id ρ) (d : ℝ) :
    Tendsto (slope (loss ρ) d) (𝓝[>] d) (𝓝 (2*F ρ d-1)) := by
  apply side h (measurableSet_Iic (a := d))
  · exact (show ∀ᶠ x in 𝓝[>] d, d < x from self_mem_nhdsWithin).mono fun _ hx => ne_of_gt hx
  · intro u hu
    exact ⟨hu,(show ∀ᶠ x in 𝓝[>] d, d < x from self_mem_nhdsWithin).mono fun _ hx => le_trans hu (le_of_lt hx)⟩
  · intro u hu
    have e : d < u := lt_of_not_ge hu
    exact ⟨e.le,mem_nhdsWithin_of_mem_nhds (ge_mem_nhds e)⟩

lemma leftSlope (h : Integrable id ρ) (d : ℝ) :
    Tendsto (slope (loss ρ) d) (𝓝[<] d) (𝓝 (2*leftF ρ d-1)) := by
  apply side h (measurableSet_Iio (a := d))
  · exact (show ∀ᶠ x in 𝓝[<] d, x < d from self_mem_nhdsWithin).mono fun _ hx => ne_of_lt hx
  · intro u hu
    have e : u < d := hu
    exact ⟨e.le,mem_nhdsWithin_of_mem_nhds (le_mem_nhds e)⟩
  · intro u hu
    have e : d ≤ u := le_of_not_gt hu
    exact ⟨e,(show ∀ᶠ x in 𝓝[<] d, x < d from self_mem_nhdsWithin).mono fun _ hx => le_trans (le_of_lt hx) e⟩

lemma noJump (h : Continuous (F ρ)) (d : ℝ) : leftF ρ d = F ρ d := by
  apply le_antisymm (measureReal_mono Iio_subset_Iic_self)
  apply le_of_tendsto (h.continuousAt.continuousWithinAt (s := Iio d)).tendsto
  filter_upwards [self_mem_nhdsWithin] with x hx
  exact measureReal_mono (Iic_subset_Iio.mpr hx)

lemma derivLoss (h : Integrable id ρ) (hc : Continuous (F ρ)) (d : ℝ) :
    HasDerivAt (loss ρ) (2*F ρ d-1) d := by
  rw [hasDerivAt_iff_tendsto_slope,← nhdsLT_sup_nhdsGT]
  exact (show Tendsto (slope (loss ρ) d) (𝓝[<] d) (𝓝 (2*F ρ d-1)) by
    rw [← noJump hc d]; exact leftSlope h d).sup (rightSlope h d)

lemma priceEq (h : Integrable id ν) (d : ℝ) :
    phi ν d = loss ν d-loss ν 0 := by
  unfold phi loss
  simp only [sub_zero]
  exact integral_sub (intLoss h d) (show Integrable (fun x : ℝ => |x|) ν from h.abs)

lemma derivPrice (h : novel ν) (d : ℝ) :
    HasDerivAt (phi ν) (2*F ν d-1) d := by
  rw [show phi ν = fun x => loss ν x-loss ν 0 from funext (priceEq h.2.1)]
  exact (derivLoss h.2.1 h.2.2 d).sub_const _
end Price
end Proof


namespace Proof
open Price
variable {ρ ν : Measure ℝ} [IsProbabilityMeasure ρ] [IsProbabilityMeasure ν]

lemma objSides (h : Integrable id ρ) (n : novel ν) (w d : ℝ) :
    Tendsto (slope (obj ρ ν w) d) (𝓝[<] d) (𝓝 (left ρ ν w d)) ∧
    Tendsto (slope (obj ρ ν w) d) (𝓝[>] d) (𝓝 (right ρ ν w d)) := by
  have eq : slope (obj ρ ν w) d =
      fun x => slope (Price.loss ρ) d x + w*slope (phi ν) d x := by
    funext x
    simp only [slope_def_field,obj,Price.loss]
    ring
  rw [eq]
  have e := hasDerivAt_iff_tendsto_slope.mp (derivPrice n d)
  rw [← nhdsLT_sup_nhdsGT,tendsto_sup] at e
  exact ⟨(leftSlope h d).add (e.1.const_mul w),(rightSlope h d).add (e.2.const_mul w)⟩

lemma objSupport (h : Integrable id ρ) (n : novel ν) {w : ℝ} (hw : 0 ≤ w)
    (d x : ℝ) : left ρ ν w d*(x-d) ≤ obj ρ ν w x - obj ρ ν w d ∧
      right ρ ν w d*(x-d) ≤ obj ρ ν w x - obj ρ ν w d := by
  have e := mul_le_mul_of_nonneg_left
    (chord n.2.1 measurableSet_Iic (d := d) Iio_subset_Iic_self (Subset.refl _) x) hw
  have a := chord h measurableSet_Iio (d := d) (Subset.refl _) Iio_subset_Iic_self x
  have b := chord h measurableSet_Iic (d := d) Iio_subset_Iic_self (Subset.refl _) x
  change left ρ ν w d*(x-d) ≤ Price.loss ρ x + w*phi ν x - (Price.loss ρ d+w*phi ν d) ∧
    right ρ ν w d*(x-d) ≤ Price.loss ρ x + w*phi ν x - (Price.loss ρ d+w*phi ν d)
  rw [priceEq n.2.1 x,priceEq n.2.1 d]
  unfold left right leftF F
  unfold Measure.real at a b e ⊢
  constructor <;> linarith

theorem posterior : Posterior.C004 := by
  constructor
  · intro ρ ν p q w d n h _ _ hd loc
    obtain ⟨ε,he,pos⟩ := loc
    have mn : IsLocalMin (obj ρ ν w) d := by
      filter_upwards [Metric.ball_mem_nhds d he] with x hx
      exact pos x (by simpa only [Metric.mem_ball,Real.dist_eq] using hx)
    have z : HasDerivAt (obj ρ ν w) 0 d := by
      rw [← mn.deriv_eq_zero]
      exact hd.hasDerivAt
    exact tendsto_nhds_unique (objSides h n w d).2
      ((hasDerivWithinAt_iff_tendsto_slope' not_mem_Ioi_self).mp z.hasDerivWithinAt)
  intro ρ ν p q w d l b n h hw hd
  constructor
  · intro opt
    constructor
    · intro hl
      apply le_of_tendsto (objSides h n w d).1
      filter_upwards [self_mem_nhdsWithin,mem_nhdsWithin_of_mem_nhds (le_mem_nhds hl)] with x hx hxl
      have t : x < d := hx
      rw [slope_def_field]
      exact div_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr (opt x ⟨hxl,t.le.trans hd.2⟩))
        (sub_nonpos.mpr t.le)
    · intro hb
      apply ge_of_tendsto (objSides h n w d).2
      filter_upwards [self_mem_nhdsWithin,mem_nhdsWithin_of_mem_nhds (ge_mem_nhds hb)] with x hx hxb
      have t : d < x := hx
      rw [slope_def_field]
      exact div_nonneg (sub_nonneg.mpr (opt x ⟨hd.1.trans t.le,hxb⟩)) (sub_nonneg.mpr t.le)
  · rintro ⟨hl,hr⟩ x hx
    apply sub_nonneg.mp
    rcases lt_trichotomy x d with t|t|t
    · exact (mul_nonneg_of_nonpos_of_nonpos (hl (hx.1.trans_lt t))
        (sub_nonpos.mpr t.le)).trans (objSupport h n hw d x).1
    · rw [t,sub_self]
    · exact (mul_nonneg (hr (t.trans_le hx.2)) (sub_nonneg.mpr t.le)).trans
        (objSupport h n hw d x).2

theorem constrained : Posterior.C063 := by
  intro I m μ p ρ pr ν pn w h d n hw md bd laws foc R ir cost
  have opt : ∀ᵐ i ∂μ, ∀ x ∈ Icc (0:ℝ) 2, obj (ρ i) ν w (d i) ≤ obj (ρ i) ν w x := by
    filter_upwards [laws,bd,foc] with i law di eq
    apply (posterior.2 (ρ i) ν w _ 0 2 n law.1 hw di).mpr
    rw [show left (ρ i) ν w (d i) = right (ρ i) ν w (d i) by
      unfold left right
      rw [noJump law.2]]
    exact eq
  refine ⟨opt,?_⟩
  intro e me be ie ce
  have ic (a : I → ℝ) (ma : AEMeasurable a μ) (ba : ∀ᵐ i ∂μ, a i ∈ Icc (0:ℝ) 2) :
      Integrable (fun i => phi ν (a i)) μ := by
    have cont : Continuous (phi ν) := continuous_iff_continuousAt.mpr
      fun x => (derivPrice n x).continuousAt
    obtain ⟨C,hC⟩ := isCompact_Icc.exists_bound_of_continuousOn
      (show ContinuousOn (phi ν) (Icc (0:ℝ) 2) from cont.continuousOn)
    exact (integrable_const C).mono' (cont.measurable.comp_aemeasurable ma).aestronglyMeasurable
      (ba.mono fun i hi => hC _ hi)
  have ca := (ic d md bd).const_mul w
  have cb := (ic e me be).const_mul w
  have bound := integral_mono_ae (ir.add ca) (ie.add cb)
    ((opt.and be).mono fun i hi => hi.1 _ hi.2)
  simp only [Pi.add_apply] at bound
  rw [integral_add ir ca,integral_add ie cb,integral_const_mul,integral_const_mul] at bound
  unfold total at ce cost
  linarith [mul_le_mul_of_nonneg_left (ce.trans cost.ge) hw]
end Proof

namespace Proof.Price
variable {ν : Measure ℝ} [IsProbabilityMeasure ν]
variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
variable {M d : Ω → ℝ}
lemma cont (n : novel ν) : Continuous (phi ν) :=
  continuous_iff_continuousAt.mpr fun x => (derivPrice n x).continuousAt

lemma zero (ν : Measure ℝ) : phi ν 0 = 0 := by simp [phi]

lemma supporting (n : novel ν) (x y : ℝ) :
    (2*F ν x-1)*(y-x) ≤ phi ν y-phi ν x := by
  rw [priceEq n.2.1 y,priceEq n.2.1 x,sub_sub_sub_cancel_right]
  exact chord n.2.1 measurableSet_Iic Iio_subset_Iic_self (Subset.refl _) y

lemma even (n : novel ν) (x : ℝ) : phi ν (-x) = phi ν x := by
  rw [priceEq n.2.1,priceEq n.2.1]
  have mc : Continuous (fun u : ℝ => |u-x|) := by fun_prop
  have e := integral_map (μ := ν) (show Measurable (fun t : ℝ => -t) by fun_prop).aemeasurable
    mc.aestronglyMeasurable
  rw [n.1] at e
  unfold loss
  rw [e]
  congr 1
  apply integral_congr_ae
  filter_upwards with u
  rw [show -u-x = -(u- -x) by ring,abs_neg]

lemma nonneg (n : novel ν) (x : ℝ) : 0 ≤ phi ν x := by
  have a := supporting n 0 x
  have b := supporting n 0 (-x)
  rw [even n] at b
  rw [zero] at a b
  linarith

lemma slopePos (n : novel ν) {x : ℝ} (hx : 0 ≤ x) : 0 ≤ 2*F ν x-1 := by
  have e : 2*F ν 0-1 = 0 :=
    (show IsLocalMin (phi ν) 0 from Eventually.of_forall fun y => by
      change phi ν 0 ≤ phi ν y
      rw [zero]; exact nonneg n y).hasDerivAt_eq_zero (derivPrice n 0)
  have le : F ν 0 ≤ F ν x := measureReal_mono (Iic_subset_Iic.mpr hx)
  linarith

lemma mono (n : novel ν) {x y : ℝ} (hx : 0 ≤ x) (h : x ≤ y) : phi ν x ≤ phi ν y :=
  sub_nonneg.mp ((mul_nonneg (slopePos n hx) (sub_nonneg.mpr h)).trans (supporting n x y))

lemma upper (n : novel ν) (x : ℝ) : ‖phi ν x‖ ≤ |x| := by
  rw [Real.norm_eq_abs,abs_of_nonneg (nonneg n x)]
  have h : Integrable (fun u => |u-x|-|u|) ν := (intLoss n.2.1 x).sub n.2.1.abs
  have e : ∀ u : ℝ, |u-x|-|u| ≤ |x| := fun u => by linarith [abs_sub u x]
  simpa [phi,Measure.real] using integral_mono h (integrable_const |x|) e

lemma lower (n : novel ν) (x : ℝ) : |x| ≤ phi ν x+2*loss ν 0 := by
  have pt (u : ℝ) : |x| ≤ |u-x|+|u-0| := by
    simpa [abs_sub_comm u x] using abs_sub_le x u 0
  have e := integral_mono (integrable_const |x|) ((intLoss n.2.1 x).add (intLoss n.2.1 0)) pt
  simp only [Pi.add_apply] at e
  rw [integral_add (intLoss n.2.1 x) (intLoss n.2.1 0)] at e
  rw [priceEq n.2.1]
  unfold loss
  rw [integral_const,show ν.real univ = 1 by simp [Measure.real],one_smul] at e
  linarith

lemma edge (n : novel ν) :
    ∃ z : ℝ, 0 ≤ z ∧ phi ν z = 0 ∧ ∀ t > z, 0 < phi ν t := by
  let E := {x : ℝ | 0 ≤ x ∧ phi ν x = 0}
  have ne : E.Nonempty := ⟨0,le_rfl,zero _⟩
  have cl : IsClosed E := isClosed_le continuous_const continuous_id |>.inter
    (isClosed_eq (cont n) continuous_const)
  have bb : BddAbove E := by
    refine ⟨2*loss ν 0,?_⟩
    intro x hx
    have a := lower n x
    rw [hx.2,zero_add] at a
    exact (le_abs_self _).trans a
  obtain ⟨hp,hz⟩ := cl.csSup_mem ne bb
  refine ⟨sSup E,hp,hz,?_⟩
  intro t ht
  exact lt_of_le_of_ne (nonneg n t) fun e =>
    not_le_of_gt ht (le_csSup bb (show t ∈ E from ⟨hp.trans ht.le,e.symm⟩))

omit [IsProbabilityMeasure μ] in
lemma intPrice (n : novel ν) (i : Integrable d μ) :
    Integrable (fun x => phi ν (d x)) μ :=
  i.abs.mono' ((cont n).measurable.comp_aemeasurable i.aemeasurable).aestronglyMeasurable
    (Eventually.of_forall fun x => upper n _)

lemma capInt (i : Integrable M μ) (c : ℝ) :
    Integrable (fun x => min (M x) c) μ := i.inf (integrable_const c)

omit [IsProbabilityMeasure μ] in
lemma capEdge (n : novel ν) (hm : ∀ᵐ x ∂μ, 0 ≤ M x) {z : ℝ} (hz : 0 ≤ z)
    (e : phi ν z = 0) : total μ ν (fun x => min (M x) z) = 0 := by
  apply integral_eq_zero_of_ae
  filter_upwards [hm] with x h
  exact le_antisymm ((mono n (le_min h hz) (min_le_right _ _)).trans e.le) (nonneg n _)

lemma capExists (n : novel ν) (i : Integrable M μ) (hm : ∀ᵐ x ∂μ, 0 ≤ M x)
    {h : ℝ} (hp : 0 < h) (hf : h < total μ ν M) :
    ∃ c : ℝ, 0 < c ∧ 0 < 2*F ν c-1 ∧ total μ ν (fun x => min (M x) c) = h := by
  let g := fun c x => phi ν (min (M x) (max c 0))
  let G := fun c => ∫ x, g c x ∂μ
  have bound (c : ℝ) : ∀ᵐ x ∂μ, ‖g c x‖ ≤ |M x| := by
    filter_upwards [hm] with x hx
    refine (upper n _).trans ?_
    rw [abs_of_nonneg (le_min hx (le_max_right c 0)),abs_of_nonneg hx]
    exact min_le_left _ _
  have meas (c : ℝ) : AEStronglyMeasurable (g c) μ :=
    (intPrice n (capInt i _)).aestronglyMeasurable
  have ct : Continuous G := by
    have cp := cont n
    exact continuous_of_dominated meas bound i.abs
      (Eventually.of_forall fun x => by unfold g; fun_prop)
  have lim : Tendsto G atTop (𝓝 (total μ ν M)) := by
    apply tendsto_integral_filter_of_dominated_convergence (fun x => |M x|)
    · exact Eventually.of_forall meas
    · exact Eventually.of_forall bound
    · exact i.abs
    · filter_upwards with x
      apply tendsto_const_nhds.congr'
      filter_upwards [eventually_ge_atTop (M x)] with c hc
      exact congrArg (phi ν) (min_eq_left (hc.trans (le_max_left c 0))).symm
  obtain ⟨b,hb,hg⟩ := ((eventually_gt_atTop (0:ℝ)).and (lim.eventually (lt_mem_nhds hf))).exists
  have z : G 0 = 0 := by
    simp only [G,g,max_self]
    exact capEdge n hm le_rfl (zero ν)
  obtain ⟨c,⟨hc,_⟩,he⟩ := intermediate_value_Icc hb.le ct.continuousOn
    (show h ∈ Icc (G 0) (G b) from ⟨z.le.trans hp.le,hg.le⟩)
  have cp : 0 < c := lt_of_le_of_ne hc (fun e => hp.ne (z.symm.trans (e.symm ▸ he)))
  have cost : total μ ν (fun x => min (M x) c) = h := by
    simpa only [G,g,total,max_eq_left hc] using he
  refine ⟨c,cp,?_,cost⟩
  by_contra! neg
  have e := supporting n c 0
  rw [zero] at e
  have ez : phi ν c = 0 := by nlinarith [nonneg n c]
  exact hp.ne ((capEdge n hm hc ez).symm.trans cost)
end Proof.Price

namespace Proof
open Price
variable {ν : Measure ℝ} [IsProbabilityMeasure ν]
variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
variable {M d : Ω → ℝ}

omit [IsProbabilityMeasure μ] in
lemma gainInt (i : Integrable M μ) (j : Integrable d μ) :
    Integrable (fun x => |M x|-|M x-d x|) μ := i.abs.sub (i.sub j).abs

omit [IsProbabilityMeasure μ] in
lemma gainEq (_i : Integrable M μ) (_j : Integrable d μ)
    (hd : ∀ᵐ x ∂μ, d x ∈ Icc 0 (M x)) : gain μ M d = ∫ x, d x ∂μ := by
  apply integral_congr_ae
  filter_upwards [hd] with x h
  rw [abs_of_nonneg (h.1.trans h.2),abs_of_nonneg (sub_nonneg.mpr h.2)]
  ring

lemma gainLe (i : Integrable M μ) (j : Integrable d μ)
    (hm : ∀ᵐ x ∂μ, 0 ≤ M x) : gain μ M d ≤ ∫ x, min (M x) (d x) ∂μ := by
  apply integral_mono_ae (gainInt i j) (i.inf j)
  filter_upwards [hm] with x h
  change |M x|-|M x-d x| ≤ min (M x) (d x)
  rw [abs_of_nonneg h]
  exact le_min (sub_le_self _ (abs_nonneg _)) (by linarith [le_abs_self (M x-d x)])

lemma fullBest (i : Integrable M μ) (j : Integrable d μ) (hm : ∀ᵐ x ∂μ, 0 ≤ M x) :
    gain μ M d ≤ gain μ M M := by
  rw [gainEq i i (hm.mono fun x hx => ⟨hx,le_rfl⟩)]
  exact (gainLe i j hm).trans (integral_mono (i.inf j) i fun x => min_le_left _ _)

theorem endpoints : Posterior.C042 := by
  intro Ω inst μ p ν pn M h n i hm hh
  obtain ⟨z,hz,ez,strict⟩ := edge n
  exact ⟨⟨z,hz,ez,strict,capEdge n hm hz ez⟩,capExists n i hm,fun _ _ j => fullBest i j hm⟩

lemma optimalCap (n : novel ν) (i : Integrable M μ) (hm : ∀ᵐ x ∂μ, 0 ≤ M x)
    (j : Integrable d μ) {c : ℝ} (hc : 0 ≤ c) (hp : 0 < 2*F ν c-1)
    (cost : total μ ν d ≤ total μ ν (fun x => min (M x) c)) :
    gain μ M d ≤ gain μ M (fun x => min (M x) c) := by
  let D := fun x => min (M x) c
  let g := fun x => min (M x) (d x)
  let k := 2*F ν c-1
  have di : Integrable D μ := capInt i c
  have gi : Integrable g μ := i.inf j
  have db : ∀ᵐ x ∂μ, D x ∈ Icc 0 (M x) :=
    hm.mono fun x hx => ⟨le_min hx hc,min_le_left _ _⟩
  have point : ∀ᵐ x ∂μ, k*(g x-D x) ≤ phi ν (d x)-phi ν (D x) := by
    filter_upwards [hm] with x hx
    unfold D g k
    rcases le_total c (M x) with h|h
    · rw [min_eq_right h]
      exact (mul_le_mul_of_nonneg_left (sub_le_sub (min_le_right _ _) le_rfl) hp.le).trans
        (supporting n c (d x))
    · rw [min_eq_left h]
      have le : 2*F ν (M x)-1 ≤ 2*F ν c-1 := by
        have a : F ν (M x) ≤ F ν c := measureReal_mono (Iic_subset_Iic.mpr h)
        linarith
      exact (mul_le_mul_of_nonpos_right le (sub_nonpos.mpr (min_le_left _ _))).trans
        ((mul_le_mul_of_nonneg_left (sub_le_sub (min_le_right _ _) le_rfl)
          (slopePos n hx)).trans (supporting n (M x) (d x)))
  have ig : Integrable (fun x => g x-D x) μ := gi.sub di
  have h := integral_mono_ae (ig.const_mul k) ((intPrice n j).sub (intPrice n di)) point
  simp only [Pi.sub_apply] at h
  rw [integral_const_mul,integral_sub gi di,integral_sub (intPrice n j) (intPrice n di)] at h
  rw [gainEq i di db]
  exact (gainLe i j hm).trans (sub_nonpos.mp
    (nonpos_of_mul_nonpos_right (h.trans (sub_nonpos.mpr cost)) hp))

theorem clipped : Decisions.C003 := by
  intro Ω inst μ p ν pn M h n i hm hh
  constructor
  · intro d hd
    have hc := n.2.2
    have e := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := 0) (b := d)
      (f := phi ν) (f' := fun x => 2*F ν x-1) (fun x _ => derivPrice n x)
      ((show Continuous (fun x => 2*F ν x-1) by fun_prop).intervalIntegrable _ _)
    rwa [zero,sub_zero,eq_comm] at e
  rcases le_or_gt (total μ ν M) h with hf|hf
  · exact ⟨M,i.aemeasurable,hf,fun _ => rfl,fun e => False.elim (not_le_of_gt e hf),
      fun _ j _ => fullBest i j hm⟩
  rcases hh.eq_or_lt with e|hp
  · subst h
    obtain ⟨z,hz,ez,strict⟩ := edge n
    have ze := capEdge n hm hz ez
    refine ⟨fun x => min (M x) z,(capInt i z).aemeasurable,ze.le,
      fun h => False.elim (not_le_of_gt hf h),fun _ => ⟨z,hz,rfl,ze,fun _ => ⟨ez,strict⟩⟩,?_⟩
    intro d j cost
    have nn : 0 ≤ᵐ[μ] fun x => phi ν (d x) := Eventually.of_forall fun x => nonneg n _
    have eq := (integral_eq_zero_iff_of_nonneg_ae nn (intPrice n j)).mp
      (le_antisymm cost (integral_nonneg_of_ae nn))
    rw [gainEq i (capInt i z) (hm.mono fun x hx => ⟨le_min hx hz,min_le_left _ _⟩)]
    refine (gainLe i j hm).trans (integral_mono_ae (i.inf j) (capInt i z) ?_)
    filter_upwards [eq] with x he
    have dz : d x ≤ z := le_of_not_gt fun h => (strict _ h).ne' he
    exact min_le_min le_rfl dz
  · obtain ⟨c,hc,pos,cost⟩ := capExists n i hm hp hf
    exact ⟨fun x => min (M x) c,(capInt i c).aemeasurable,cost.le,
      fun h => False.elim (not_le_of_gt hf h),fun _ => ⟨c,hc.le,rfl,cost,fun e => False.elim (hp.ne' e)⟩,
      fun _ j h => optimalCap n i hm j hc.le pos (h.trans cost.ge)⟩

theorem capped : Posterior.capped := by
  intro Ω inst μ p ν pn M h B n i hm hh hb m
  have im : Integrable m μ := capInt i B
  have bm : ∀ᵐ x ∂μ, 0 ≤ m x := hm.mono fun x hx => le_min hx hb
  obtain ⟨D,md,cost,full,part,best⟩ := (clipped μ ν m h n im bm hh).2
  have bd : ∀ᵐ x ∂μ, D x ∈ Icc 0 (m x) := by
    rcases le_or_gt (total μ ν m) h with hf|hf
    · rw [full hf]
      exact bm.mono fun x hx => ⟨hx,le_rfl⟩
    · obtain ⟨c,hc,e,_⟩ := part hf
      rw [e]
      exact bm.mono fun x hx => ⟨le_min hx hc,min_le_left _ _⟩
  have di : Integrable D μ := im.mono' md.aestronglyMeasurable (by
    filter_upwards [bd] with x hx
    rw [Real.norm_eq_abs,abs_of_nonneg hx.1]
    exact hx.2)
  refine ⟨D,md,bd,cost,full,?_,?_⟩
  · intro hf
    obtain ⟨c,hc,e,a,_⟩ := part hf
    exact ⟨c,hc,e,a⟩
  · intro d j db dc
    have eq : gain μ M d = gain μ m d := by
      apply integral_congr_ae
      filter_upwards [hm,db] with x hx hd
      unfold m
      rcases le_total (M x) B with a|a
      · rw [min_eq_left a]
      · have hle := (le_abs_self (d x)).trans hd
        rw [min_eq_right a,abs_of_nonneg hx,abs_of_nonneg hb,
          abs_of_nonneg (sub_nonneg.mpr (hle.trans a)),abs_of_nonneg (sub_nonneg.mpr hle)]
        ring
    rw [eq,gainEq i di (bd.mono fun x hx => ⟨hx.1,hx.2.trans (min_le_left _ _)⟩),
      ← gainEq im di bd]
    exact best d j dc
end Proof


