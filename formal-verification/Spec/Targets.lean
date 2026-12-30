import Spec.Crossing
open MeasureTheory
namespace Candidate

def C005Branches : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (M : Ω → ℝ) (c : ℝ), magnitude μ M →
    (binding μ M c →
      let a := slope μ M c
      0 < a ∧ a < 1 ∧ energy μ (line M a) = energy μ (clip M c) ∧
      risk μ M (clip M c) 0 < risk μ M (line M a) 0 ∧
      energy μ (fun ω => M ω - line M a ω) <
        energy μ (fun ω => M ω - clip M c ω)) ∧
    ((∀ᵐ ω ∂μ, M ω ≤ c) → slope μ M c = 1 ∧
      (∀ᵐ ω ∂μ, clip M c ω = line M (slope μ M c) ω) ∧
      ∀ s : ℝ, 0 ≤ s → risk μ M (clip M c) s = risk μ M (line M (slope μ M c)) s)

end Candidate
