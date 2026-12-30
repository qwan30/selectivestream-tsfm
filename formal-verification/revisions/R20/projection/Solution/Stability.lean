import Solution
import Spec.Stability
open MeasureTheory
namespace Proof

private theorem boundedSquare {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω}
    [IsProbabilityMeasure μ] {f : Ω → ℝ} (hf : AEMeasurable f μ)
    (h : ∀ᵐ ω ∂μ, -6 ≤ f ω ∧ f ω ≤ 6) :
    Integrable f μ ∧ Integrable (fun ω => (f ω)^2) μ := by
  have bound : ∀ᵐ ω ∂μ, ‖f ω‖ ≤ (6:ℝ) := by
    filter_upwards [h] with ω hw
    rw [Real.norm_eq_abs, abs_le]
    exact hw
  have hi : Integrable f μ := (integrable_const (6:ℝ)).mono' hf.aestronglyMeasurable bound
  exact ⟨hi, by simpa only [pow_two] using hi.bdd_mul' hf.aestronglyMeasurable bound⟩

theorem c039 : Extension.Stability := by
  intro Ω inst μ prob M d c hM hd hm ha hc hc6 budget
  let C := fun ω => min (M ω) c
  have measurableC : AEMeasurable C μ := hM.min aemeasurable_const
  have bc : ∀ᵐ ω ∂μ, 0 ≤ C ω ∧ C ω ≤ 6 := by
    filter_upwards [hm] with ω h
    exact ⟨le_min h.1 hc.le, (min_le_right _ _).trans hc6⟩
  have iM := (boundedSquare hM (by
    filter_upwards [hm] with ω h
    exact ⟨by linarith [h.1], h.2⟩)).1
  obtain ⟨id', id2⟩ := boundedSquare hd (by
    filter_upwards [ha] with ω h
    exact ⟨by linarith [h.1], h.2⟩)
  obtain ⟨iC, iC2⟩ := boundedSquare measurableC (by
    filter_upwards [bc] with ω h
    exact ⟨by linarith [h.1], h.2⟩)
  have ig := (boundedSquare (hd.sub measurableC) (by
    filter_upwards [ha, bc] with ω h k
    constructor <;> linarith [h.1,h.2,k.1,k.2])).2
  have il : Integrable (fun ω => |M ω - C ω|) μ := (iM.sub iC).abs
  have ir : Integrable (fun ω => |M ω - d ω|) μ := (iM.sub id').abs
  have point : ∀ᵐ ω ∂μ, |M ω - C ω| + (C ω)^2/(2*c) + (d ω-C ω)^2/(2*c) ≤
      |M ω - d ω| + (d ω)^2/(2*c) := by
    filter_upwards [hm,ha] with ω m a
    exact c028 _ _ _ m.1 m.2 hc hc6 a.1 a.2
  have result := integral_mono_ae
    ((il.add (iC2.div_const (2*c))).add (ig.div_const (2*c)))
    (ir.add (id2.div_const (2*c))) point
  have ip : Integrable (fun ω => |M ω - C ω| + (C ω)^2/(2*c)) μ := il.add (iC2.div_const (2*c))
  simp only [Pi.add_apply, Pi.sub_apply] at result
  rw [integral_add ip (ig.div_const (2*c)),
      integral_add il (iC2.div_const (2*c)), integral_add ir (id2.div_const (2*c)),
      integral_div, integral_div, integral_div] at result
  change _ ≤ ∫ ω, |M ω - d ω| - |M ω - C ω| ∂μ
  rw [integral_sub ir il]
  have hb := div_le_div_of_nonneg_right budget (show 0 ≤ 2*c by linarith)
  unfold C at *
  linarith
end Proof

