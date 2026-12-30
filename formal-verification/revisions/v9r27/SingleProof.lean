import Spec.Single
open Candidate MeasureTheory
namespace Proof
theorem single : Revision.C040 := by
  intro Ω inst μ prob M m c hm hp _ hc hM mass
  let a := min m c / m
  have ha : 0 ≤ a := div_nonneg (le_min hp.le hc) hp.le
  have eq : ∀ᵐ ω ∂μ, clip M c ω = line M a ω := by
    filter_upwards [hM] with ω h
    unfold clip line
    rcases h with h | h
    · rw [h, min_eq_left hc, mul_zero]
    · rw [h]
      exact (div_mul_cancel₀ _ hp.ne').symm
  have hi : Integrable (fun ω => (M ω)^2) μ := by
    refine (integrable_const (m^2)).mono' (hm.pow_const 2).aestronglyMeasurable ?_
    filter_upwards [hM] with ω h
    rw [Real.norm_eq_abs, abs_of_nonneg (sq_nonneg _)]
    rcases h with h | h
    · rw [h,zero_pow (by decide : 2 ≠ 0)]
      exact sq_nonneg _
    · rw [h]
  have nz : energy μ M ≠ 0 := by
    intro hz
    have nn : 0 ≤ (fun ω => (M ω)^2) := fun _ => sq_nonneg _
    have zero := (integral_eq_zero_iff_of_nonneg nn hi).mp hz
    apply mass.ne'
    refine measure_mono_null ?_ (ae_iff.mp zero)
    intro ω he e
    change M ω = m at he
    exact hp.ne' (he.symm.trans (sq_eq_zero_iff.mp e))
  have ec : energy μ (clip M c) = a^2 * energy μ M := by
    unfold energy
    rw [← integral_const_mul]
    apply integral_congr_ae
    filter_upwards [eq] with ω h
    rw [h,line,mul_pow]
  have hs : Candidate.slope μ M c = a := by
    rw [Candidate.slope,ec,mul_div_cancel_right₀ _ nz,Real.sqrt_sq ha]
  refine ⟨hs,?_,?_⟩
  · rw [hs]
    exact eq
  · intro s _
    rw [hs]
    apply integral_congr_ae
    filter_upwards [eq] with ω h
    rw [h]
end Proof
