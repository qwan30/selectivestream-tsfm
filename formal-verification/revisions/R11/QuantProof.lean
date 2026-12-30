import Solution.Pair
import Mathlib.Analysis.SpecialFunctions.Integrals
open MeasureTheory Decisions Candidate Set
noncomputable section
namespace Proof.Quant
def deficit (p : ℕ) (r v x : ℝ) := max (r^p-|x-v|^p) 0

lemma deficitCont (p : ℕ) (r v : ℝ) : Continuous (deficit p r v) := by
  unfold deficit
  fun_prop

lemma deficitInt (p : ℕ) {r : ℝ} (hr : 0 ≤ r) (v : ℝ) :
    (∫ x, deficit p r v x) = 2*(r*r^p-r^(p+1)/((p:ℝ)+1)) := by
  have shift : (∫ x, deficit p r v x) = ∫ x, deficit p r 0 x := by
    simpa [deficit,sub_eq_add_neg] using
      (integral_add_right_eq_self (fun x : ℝ => max (r^p-|x|^p) 0) (-v))
  have trim : (∫ x in Icc (-r) r, deficit p r 0 x) = ∫ x, deficit p r 0 x := by
    apply setIntegral_eq_integral_of_forall_compl_eq_zero
    intro x hx
    have h : r ≤ |x| := le_of_not_ge fun a => hx (abs_le.mp a)
    unfold deficit
    rw [sub_zero]
    exact max_eq_right (sub_nonpos.mpr (pow_le_pow_left₀ hr h p))
  have pos : (∫ x in (0:ℝ)..r, deficit p r 0 x) = r*r^p-r^(p+1)/((p:ℝ)+1) := by
    have e : (∫ x in (0:ℝ)..r, deficit p r 0 x) = ∫ x in (0:ℝ)..r, r^p-x^p := by
      apply intervalIntegral.integral_congr
      rw [uIcc_of_le hr]
      intro x hx
      unfold deficit
      rw [sub_zero,abs_of_nonneg hx.1,max_eq_left (sub_nonneg.mpr
        (pow_le_pow_left₀ hx.1 hx.2 p))]
    rw [e,intervalIntegral.integral_sub (continuous_const.intervalIntegrable _ _)
      ((show Continuous (fun x : ℝ => x^p) by fun_prop).intervalIntegrable _ _),
      intervalIntegral.integral_const,integral_pow,smul_eq_mul]
    simp
  have neg : (∫ x in (-r)..0, deficit p r 0 x) = r*r^p-r^(p+1)/((p:ℝ)+1) := by
    have e := intervalIntegral.integral_comp_neg (a := 0) (b := r) (deficit p r 0)
    simp only [neg_zero,deficit,sub_zero,abs_neg] at e
    simpa only [deficit,sub_zero] using e.symm.trans (by simpa only [deficit,sub_zero] using pos :
      (∫ x in (0:ℝ)..r, max (r^p-|x|^p) 0) = r*r^p-r^(p+1)/((p:ℝ)+1))
  have h := deficitCont p r 0
  rw [shift,← trim,integral_Icc_eq_integral_Ioc,← intervalIntegral.integral_of_le
    (show -r ≤ r by linarith),← intervalIntegral.integral_add_adjacent_intervals
    (h.intervalIntegrable (-r) 0) (h.intervalIntegrable 0 r),neg,pos,two_mul]

lemma deficitBound (p : ℕ) {r : ℝ} (hr : 0 ≤ r) (v a : ℝ) :
    (∫ x in Icc (0:ℝ) a, deficit p r v x) ≤ 2*(r*r^p-r^(p+1)/((p:ℝ)+1)) := by
  have trim : Integrable (deficit p r v) := by
    have e : (Icc (v-r) (v+r)).indicator (deficit p r v) = deficit p r v := by
      funext x
      by_cases hx : x ∈ Icc (v-r) (v+r)
      · exact indicator_of_mem hx _
      rw [indicator_of_not_mem hx]
      have h : r ≤ |x-v| := by
        by_contra! lt
        obtain ⟨l,u⟩ := abs_lt.mp lt
        exact hx ⟨by linarith,by linarith⟩
      exact (max_eq_right (sub_nonpos.mpr (pow_le_pow_left₀ hr h p))).symm
    rw [← e]
    exact (integrable_indicator_iff measurableSet_Icc).mpr (deficitCont p r v).integrableOn_Icc
  rw [← deficitInt p hr v]
  exact setIntegral_le_integral trim (Filter.Eventually.of_forall fun x => le_max_right _ _)

def envelope {K : ℕ} (p : ℕ) (r : ℝ) (v : Fin K → ℝ) (x : ℝ) :=
  r^p - ∑ i, deficit p r (v i) x

lemma below {K : ℕ} (p : ℕ) (r : ℝ) (v : Fin K → ℝ) (x : ℝ) (j : Fin K) :
    envelope p r v x ≤ |x-v j|^p := by
  have e : deficit p r (v j) x ≤ ∑ i, deficit p r (v i) x :=
    Finset.single_le_sum (f := fun i => deficit p r (v i) x)
      (fun _ _ => le_max_right _ _) (Finset.mem_univ j)
  unfold envelope
  linarith [(show r^p-|x-v j|^p ≤ deficit p r (v j) x from le_max_left _ _)]

lemma areaBound {K : ℕ} (p : ℕ) {r a : ℝ} (hr : 0 ≤ r) (ha : 0 ≤ a) (v : Fin K → ℝ) :
    a*r^p-(K:ℝ)*(2*(r*r^p-r^(p+1)/((p:ℝ)+1))) ≤
      ∫ x in Icc (0:ℝ) a, envelope p r v x := by
  have i (j : Fin K) (_ : j ∈ Finset.univ) :
      IntegrableOn (deficit p r (v j)) (Icc (0:ℝ) a) := (deficitCont _ _ _).integrableOn_Icc
  have sum := Finset.sum_le_sum (s := Finset.univ) fun j _ => deficitBound p hr (v j) a
  simp only [Finset.sum_const,Finset.card_univ,Fintype.card_fin,nsmul_eq_mul] at sum
  unfold envelope
  rw [integral_sub (integrable_const _) (integrable_finset_sum _ i),
    integral_finset_sum _ i,setIntegral_const,smul_eq_mul,Real.volume_real_Icc_of_le ha,sub_zero]
  exact sub_le_sub le_rfl sum
end Proof.Quant

namespace Proof.Quant
variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
variable {M d : Ω → ℝ} {L c : ℝ} {K : ℕ}

lemma lawBound (m : AEMeasurable M μ)
    (law : Measure.map M μ = (ENNReal.ofReal L)⁻¹ • volume.restrict (Icc 0 L)) :
    ∀ᵐ x ∂μ, M x ∈ Icc 0 L := by
  apply ae_of_ae_map m
  rw [law]
  exact Measure.ae_smul_measure (ae_restrict_mem measurableSet_Icc) _

omit [IsProbabilityMeasure μ] in
lemma lower (m : AEMeasurable M μ)
    (law : Measure.map M μ = (ENNReal.ofReal L)⁻¹ • volume.restrict (Icc 0 L))
    (hL : 0 < L) {p : ℕ} {r a : ℝ} (hr : 0 ≤ r) (ha : 0 ≤ a) (hal : a ≤ L)
    (v : Fin K → ℝ) (hv : ∀ᵐ x ∂μ, ∃ i, d x = v i)
    {f : Ω → ℝ} (hf : Integrable f μ) (hn : ∀ᵐ x ∂μ, 0 ≤ f x)
    (hb : ∀ᵐ x ∂μ, M x ≤ a → |M x-d x|^p ≤ f x) :
    (a*r^p-(K:ℝ)*(2*(r*r^p-r^(p+1)/((p:ℝ)+1))))/L ≤ ∫ x, f x ∂μ := by
  let g := envelope p r v
  let t := Icc 0 a
  have ct : Continuous g := by
    unfold g envelope deficit
    fun_prop
  have mt : MeasurableSet t := measurableSet_Icc
  have mg : Measurable (t.indicator g) := ct.measurable.indicator mt
  have inc : t ⊆ Icc 0 L := Icc_subset_Icc le_rfl hal
  have ints : Integrable (t.indicator g) (Measure.map M μ) := by
    rw [law]
    apply Integrable.smul_measure _ (ENNReal.inv_ne_top.mpr (ENNReal.ofReal_ne_zero_iff.mpr hL))
    rw [integrable_indicator_iff mt]
    exact ct.integrableOn_Icc.mono_set (Subset.refl _) |>.mono_measure
      (Measure.restrict_le_self)
  have ig := (integrable_map_measure mg.aestronglyMeasurable m).mp ints
  have eq : (∫ x, (t.indicator g ∘ M) x ∂μ) = (∫ x in Icc (0:ℝ) a, g x)/L := by
    change (∫ x, t.indicator g (M x) ∂μ) = _
    rw [← integral_map m mg.aestronglyMeasurable,law,integral_smul_measure,
      ENNReal.toReal_inv,ENNReal.toReal_ofReal hL.le,smul_eq_mul,integral_indicator mt,
      Measure.restrict_restrict mt,inter_eq_left.mpr inc,div_eq_inv_mul]
  refine (div_le_div_of_nonneg_right (areaBound p hr ha v) hL.le).trans ?_
  rw [← eq]
  apply integral_mono_ae ig hf
  filter_upwards [hv,hn,hb] with x h1 h2 h3
  rw [Function.comp_apply]
  by_cases hx : M x ∈ t
  · obtain ⟨j,hj⟩ := h1
    rw [indicator_of_mem hx]
    have h := h3 hx.2
    rw [hj] at h
    exact (below p r v (M x) j).trans h
  · rwa [indicator_of_not_mem hx]

lemma bounded (m : AEMeasurable M μ) (h : ∀ᵐ x ∂μ, M x ∈ Icc (0:ℝ) 6) :
    Integrable M μ ∧ Integrable (fun x => M x^2) μ := by
  have b : ∀ᵐ x ∂μ, ‖M x‖ ≤ (6:ℝ) := by
    filter_upwards [h] with x hx
    rw [Real.norm_eq_abs,abs_of_nonneg hx.1]
    exact hx.2
  have i := (integrable_const (6:ℝ)).mono' m.aestronglyMeasurable b
  exact ⟨i,by simpa only [pow_two] using i.bdd_mul' m.aestronglyMeasurable b⟩

omit [IsProbabilityMeasure μ] in
lemma price (h : ∀ᵐ x ∂μ, d x ∈ Icc (0:ℝ) 6) :
    Decisions.price μ d 6 = energy μ d / 12 := by
  apply priceSix
  filter_upwards [h] with x hx
  rw [abs_of_nonneg hx.1]; exact hx.2

lemma grid (m : AEMeasurable M μ) (hm : ∀ᵐ x ∂μ, M x ∈ Icc (0:ℝ) 6)
    (hc : 0 < c) (hk : 2 ≤ K) :
    let C := fun x => min (M x) c
    ∃ d, steps μ d K ∧ Decisions.price μ d 6 ≤ Decisions.price μ C 6 ∧
      gain μ M C-gain μ M d ≤ c/((K:ℝ)-1) := by
  intro C
  let r := c/((K:ℝ)-1)
  have kt : (2:ℝ) ≤ K := by exact_mod_cast hk
  have kp : 0 < (K:ℝ)-1 := by linarith
  have hr : 0 < r := div_pos hc kp
  have eq : r*((K:ℝ)-1) = c := div_mul_cancel₀ _ kp.ne'
  let j := fun x => ⌊C x/r⌋₊
  let D := fun x => (j x:ℝ)*r
  have mc : AEMeasurable C μ := m.min aemeasurable_const
  have md : AEMeasurable D μ := by
    have mon : Monotone (fun t : ℝ => (⌊t/r⌋₊:ℝ)*r) := by
      intro a b hab
      exact mul_le_mul_of_nonneg_right
        (Nat.cast_le.mpr (Nat.floor_mono (div_le_div_of_nonneg_right hab hr.le))) hr.le
    have me := mon.measurable
    exact me.comp_aemeasurable mc
  have bc : ∀ᵐ x ∂μ, C x ∈ Icc (0:ℝ) 6 :=
    hm.mono fun x h => ⟨le_min h.1 hc.le,(min_le_left _ _).trans h.2⟩
  have point : ∀ᵐ x ∂μ, j x < K ∧ D x ∈ Icc 0 (C x) ∧ C x-D x ≤ r := by
    filter_upwards [bc] with x hx
    have a : (j x:ℝ)*r ≤ C x := (le_div_iff₀ hr).mp (Nat.floor_le (div_nonneg hx.1 hr.le))
    have b : C x < ((j x:ℝ)+1)*r := (div_lt_iff₀ hr).mp (Nat.lt_floor_add_one (C x/r))
    have e : C x ≤ c := min_le_right _ _
    have k : (j x:ℝ) < K := by
      apply lt_of_not_ge
      intro hh
      nlinarith [mul_le_mul_of_nonneg_right hh hr.le]
    exact ⟨by exact_mod_cast k,⟨by unfold D; positivity,a⟩,by unfold D; linarith⟩
  have bd : ∀ᵐ x ∂μ, D x ∈ Icc (0:ℝ) 6 :=
    (point.and bc).mono fun x h => ⟨h.1.2.1.1,h.1.2.1.2.trans h.2.2⟩
  obtain ⟨im,_⟩ := bounded m hm
  obtain ⟨ic,ic2⟩ := bounded mc bc
  obtain ⟨id',id2⟩ := bounded md bd
  refine ⟨D,⟨md,bd,⟨fun i => (i.val:ℝ)*r,point.mono fun x h => ⟨⟨j x,h.1⟩,rfl⟩⟩⟩,?_,?_⟩
  · rw [price bd,price bc]
    apply div_le_div_of_nonneg_right _ (by norm_num)
    exact integral_mono_ae id2 ic2 (point.mono fun x h => pow_le_pow_left₀ h.2.1.1 h.2.1.2 _)
  · have ig : Integrable (fun x => |M x|-|M x-C x|) μ := im.abs.sub (im.sub ic).abs
    have ih : Integrable (fun x => |M x|-|M x-D x|) μ := im.abs.sub (im.sub id').abs
    unfold gain
    rw [← integral_sub ig ih]
    have cmp := integral_mono_ae (ig.sub ih) (integrable_const r) (by
      filter_upwards [point] with x h
      change |M x|-|M x-C x|-(|M x|-|M x-D x|) ≤ r
      have a : C x ≤ M x := min_le_left _ _
      rw [abs_of_nonneg (sub_nonneg.mpr a),abs_of_nonneg (sub_nonneg.mpr (h.2.1.2.trans a))]
      linarith [h.2.2])
    simpa [Measure.real] using cmp
end Proof.Quant


namespace Proof
open Quant
theorem quant : Decisions.C015 := by
  intro Ω inst μ prob M c L K hc hL h6 hk m law C
  have lp := hc.trans hL
  have c6 := hL.le.trans h6
  have kp : (0:ℝ) < K := by exact_mod_cast (show 0 < K from hk)
  have hm : ∀ᵐ x ∂μ, M x ∈ Icc (0:ℝ) 6 :=
    (lawBound m law).mono fun x hx => ⟨hx.1,hx.2.trans h6⟩
  have mc : AEMeasurable C μ := m.min aemeasurable_const
  have bc : ∀ᵐ x ∂μ, C x ∈ Icc (0:ℝ) 6 :=
    hm.mono fun x h => ⟨le_min h.1 hc.le,(min_le_left _ _).trans h.2⟩
  refine ⟨?_,grid m hm hc⟩
  rintro d ⟨md,bd,v,hv⟩ cost
  rw [Quant.price bd,Quant.price bc] at cost
  have eb : energy μ d ≤ energy μ C := by linarith
  obtain ⟨im,_⟩ := bounded m hm
  obtain ⟨ic,ic2⟩ := bounded mc bc
  obtain ⟨id',id2⟩ := bounded md bd
  let f := fun x => (d x-C x)^2
  let g := fun x => |M x-d x|-|M x-C x|
  have il : Integrable (fun x => |M x-d x|) μ := (im.sub id').abs
  have ir : Integrable (fun x => |M x-C x|) μ := (im.sub ic).abs
  have ig : Integrable g μ := il.sub ir
  have gap : gain μ M C - gain μ M d = ∫ x, g x ∂μ := by
    unfold gain g
    rw [integral_sub im.abs ir,integral_sub im.abs il,integral_sub il ir]
    ring
  have fi : Integrable f μ := by
    have h : Integrable (fun x => d x-C x) μ := id'.sub ic
    have b : ∀ᵐ x ∂μ, ‖d x-C x‖ ≤ (6:ℝ) := by
      filter_upwards [bd,bc] with x a b
      rw [Real.norm_eq_abs,abs_le]
      constructor <;> linarith [a.1,a.2,b.1,b.2]
    simpa only [f,pow_two] using h.bdd_mul' h.aestronglyMeasurable b
  refine ⟨?_,?_,?_⟩
  · rw [gap]
    exact c039 μ M d c m md hm bd hc c6 eb
  · have lo := lower m law lp (p := 2) (r := c/(2*K)) (by positivity)
      hc.le hL.le v hv fi (Filter.Eventually.of_forall fun x => sq_nonneg _) (by
        filter_upwards with x
        intro hx
        unfold f C
        rw [min_eq_left hx,sq_abs,sub_sq_comm])
    have a : c^2/(24*L*(K:ℝ)^2) =
        ((c*(c/(2*K))^2-(K:ℝ)*(2*((c/(2*K))*(c/(2*K))^2-
        (c/(2*K))^(2+1)/((2:ℕ)+1:ℝ))))/L)/(2*c) := by
      norm_num
      field_simp
      ring
    rw [a]
    exact div_le_div_of_nonneg_right lo (by positivity)
  · let D := fun x => (d x)^2
    let E := fun x => (C x)^2
    let z := fun x => g x + (D x-E x)/(2*c)
    have diff : Integrable (fun x => D x-E x) μ := id2.sub ic2
    have iz : Integrable z μ := ig.add (diff.div_const _)
    have nn : ∀ᵐ x ∂μ, 0 ≤ z x := by
      filter_upwards [hm,bd] with x a b
      have e := c028 (M x) c (d x) a.1 a.2 hc c6 b.1 b.2
      unfold z g E D C
      rw [sub_div]
      linarith [div_nonneg (sq_nonneg (d x-min (M x) c)) (show 0 ≤ 2*c by positivity)]
    have lo := lower m law lp (p := 1) (r := c/(4*K)) (by positivity)
      (show 0 ≤ c/2 by positivity) (by linarith) v hv (iz.const_mul 2)
      (nn.mono fun x h => mul_nonneg (by norm_num) h) (by
        filter_upwards [hm,bd] with x a b
        intro hx
        have e := c029 (M x) c (d x) hc c6 a.1 hx b.1 b.2
        unfold z g D E C
        rw [min_eq_left (by linarith : M x ≤ c),sub_self,abs_zero,pow_one]
        linarith)
    rw [integral_const_mul] at lo
    have zle : (∫ x, z x ∂μ) ≤ ∫ x, g x ∂μ := by
      unfold z
      rw [integral_add ig (diff.div_const _),integral_div,integral_sub id2 ic2]
      exact add_le_of_nonpos_right (div_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr eb)
        (by positivity))
    have a : (c/2*(c/(4*K))^1-(K:ℝ)*(2*((c/(4*K))*(c/(4*K))^1-
        (c/(4*K))^(1+1)/((1:ℕ)+1:ℝ))))/L = 2*(c^2/(32*L*(K:ℝ))) := by
      norm_num
      field_simp
      ring
    rw [a] at lo
    rw [gap]
    linarith
end Proof
