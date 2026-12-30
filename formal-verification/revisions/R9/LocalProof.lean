import Solution.Full
import Spec.Local
open MeasureTheory ProbabilityTheory GaussianCost Filter Set Steps
open scoped Topology
noncomputable section
namespace Proof
open Cross

lemma evenLoss (s r : ℝ) : loss s (-r) = loss s r := by
  have law : Measure.map (fun z : ℝ => (-1:ℝ)*z) N = N := by
    rw [gaussianReal_map_const_mul]
    simp [N]
  have mc : Continuous (fun z : ℝ => |r+s*z|) := by fun_prop
  have e := integral_map (μ := N) (measurable_id.const_mul (-1:ℝ)).aemeasurable
    mc.aestronglyMeasurable
  simp only [id_eq] at e
  rw [law] at e
  refine Eq.trans ?_ e.symm
  apply integral_congr_ae
  filter_upwards with z
  rw [← abs_neg (-r+s*z)]
  congr 1
  ring

lemma absLoss (s r : ℝ) : loss s r = loss s |r| := by
  rcases le_total 0 r with h|h
  · rw [abs_of_nonneg h]
  · rw [abs_of_nonpos h,evenLoss]

lemma sandwich {s : ℝ} (hs : 0 < s) (r : ℝ) (hr : |r| ≤ 6) :
    coeff s*r^2*weight s r ≤ loss s r-loss s 0 ∧
    loss s r-loss s 0 ≤ coeff s*r^2 := by
  have h := tentCont |r|
  have i : Integrable (tent |r|) box := h.integrableOn_Icc
  have w : Continuous (fun u => tent |r| u * weight s |u|) := by unfold weight; fun_prop
  have iw : Integrable (fun u => tent |r| u * weight s |u|) box := w.integrableOn_Icc
  have ar : (∫ u, tent |r| u ∂box) = r^2 :=
    (triangle ⟨abs_nonneg r,hr⟩).trans (sq_abs _)
  have eq : loss s r-loss s 0 = coeff s * total (tent |r|) s := by
    rw [absLoss s r,loss,loss]
    simp only [zero_add]
    rw [pair (abs_nonneg r) s,add_sub_cancel_left]
    exact transform h (fun u hu => max_eq_right (sub_nonpos.mpr (hr.trans hu))) hs
  rw [eq,mul_assoc]
  constructor
  · apply mul_le_mul_of_nonneg_left _ (coeffPos hs).le
    rw [← ar,← integral_mul_const]
    apply integral_mono (i.mul_const _) iw
    intro u
    change tent |r| u * weight s r ≤ tent |r| u * weight s |u|
    rcases le_total |u| |r| with hu|hu
    · apply mul_le_mul_of_nonneg_left _ (le_max_right _ _)
      apply Real.exp_le_exp.mpr
      apply div_le_div_of_nonneg_right _ (by positivity)
      nlinarith [sq_abs r,abs_nonneg u]
    · rw [show tent |r| u = 0 from max_eq_right (sub_nonpos.mpr hu),zero_mul,zero_mul]
  · apply mul_le_mul_of_nonneg_left _ (coeffPos hs).le
    rw [← ar]
    apply integral_mono iw i
    intro u
    exact mul_le_of_le_one_right (le_max_right _ _)
      (Real.exp_le_one_iff.mpr (div_nonpos_of_nonpos_of_nonneg
        (neg_nonpos.mpr (sq_nonneg _)) (by positivity)))

lemma atTail (s : ℝ) :
    Tendsto (fun r => loss s r-|r|) (comap (fun r : ℝ => |r|) atTop) (𝓝 0) := by
  let f := fun r z : ℝ => max (|s*z|-r) 0
  have i : Integrable (fun z : ℝ => |s*z|) N := (normalInt.const_mul s).abs
  have lim : Tendsto (fun r => ∫ z, f r z ∂N) atTop (𝓝 (∫ _ : ℝ, (0:ℝ) ∂N)) := by
    apply tendsto_integral_filter_of_dominated_convergence (fun z => |s*z|)
    · exact Eventually.of_forall fun r =>
        (show Continuous (f r) by unfold f; fun_prop).aestronglyMeasurable
    · filter_upwards [eventually_ge_atTop (0:ℝ)] with r hr
      filter_upwards with z
      unfold f
      rw [Real.norm_eq_abs,abs_of_nonneg (le_max_right _ _)]
      exact max_le (sub_le_self _ hr) (abs_nonneg _)
    · exact i
    · filter_upwards with z
      apply tendsto_const_nhds.congr'
      filter_upwards [eventually_ge_atTop |s*z|] with r hr
      exact (max_eq_right (sub_nonpos.mpr hr)).symm
  simp only [integral_zero] at lim
  have ha : Tendsto (fun r : ℝ => |r|) (comap (fun r : ℝ => |r|) atTop) atTop :=
    tendsto_comap
  apply (lim.comp ha).congr'
  filter_upwards with r
  rw [Function.comp_apply,absLoss s r,loss,pair (abs_nonneg r)]
  have it : Integrable (fun z => tent |r| (s*z)) N := by
    refine (integrable_const |r|).mono'
      (show Continuous (fun z => tent |r| (s*z)) by unfold tent; fun_prop).aestronglyMeasurable ?_
    filter_upwards with z
    rw [Real.norm_eq_abs,abs_of_nonneg (show 0 ≤ tent |r| (s*z) from le_max_right _ _)]
    exact max_le (sub_le_self _ (abs_nonneg _)) (abs_nonneg _)
  have cr : (∫ _ : ℝ, |r| ∂N) = |r| := by simp [Measure.real]
  have isum : Integrable (fun z => |s*z| + tent |r| (s*z)) N := i.add it
  have sub := integral_sub isum (integrable_const |r|)
  rw [cr] at sub
  rw [← integral_add i it,← sub]
  apply integral_congr_ae
  filter_upwards with z
  unfold f tent
  rcases le_total |r| |s*z| with h|h
  · rw [max_eq_left (sub_nonneg.mpr h),max_eq_right (sub_nonpos.mpr h)]
    ring
  · rw [max_eq_right (sub_nonpos.mpr h),max_eq_left (sub_nonneg.mpr h)]
    ring

theorem gaussianCost : GaussianCost.C056 := by
  intro s hs
  refine ⟨evenLoss s,sandwich hs,?_,atTail s⟩
  have h : Continuous (fun r => coeff s * weight s r) := by unfold weight; fun_prop
  have hl : Tendsto (fun r => coeff s * weight s r) (𝓝[≠] (0:ℝ)) (𝓝 (coeff s)) := by
    simpa [weight] using ((h.continuousAt (x := 0)).continuousWithinAt
      (s := ({0} : Set ℝ)ᶜ)).tendsto
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' hl tendsto_const_nhds ?_ ?_
  · filter_upwards [self_mem_nhdsWithin,mem_nhdsWithin_of_mem_nhds
      (show Ioo (-6:ℝ) 6 ∈ 𝓝 0 from Ioo_mem_nhds (by norm_num) (by norm_num))] with r hr h6
    have ne : r ≠ 0 := hr
    apply (le_div_iff₀ (sq_pos_of_ne_zero ne)).mpr
    rw [mul_right_comm]
    exact (sandwich hs r (abs_le.mpr ⟨h6.1.le,h6.2.le⟩)).1
  · filter_upwards [self_mem_nhdsWithin,mem_nhdsWithin_of_mem_nhds
      (show Ioo (-6:ℝ) 6 ∈ 𝓝 0 from Ioo_mem_nhds (by norm_num) (by norm_num))] with r hr h6
    have ne : r ≠ 0 := hr
    exact (div_le_iff₀ (sq_pos_of_ne_zero ne)).mpr
      (sandwich hs r (abs_le.mpr ⟨h6.1.le,h6.2.le⟩)).2
end Proof

