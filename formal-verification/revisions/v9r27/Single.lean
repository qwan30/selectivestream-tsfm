import Spec.Crossing
open MeasureTheory Candidate
namespace Revision
def C040 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (M : Ω → ℝ) (m c : ℝ), AEMeasurable M μ → 0 < m → m ≤ 6 → 0 ≤ c →
    (∀ᵐ ω ∂μ, M ω = 0 ∨ M ω = m) → 0 < μ {ω | M ω = m} →
    Candidate.slope μ M c = min m c / m ∧
    (∀ᵐ ω ∂μ, clip M c ω = line M (Candidate.slope μ M c) ω) ∧
    ∀ s : ℝ, 0 ≤ s → risk μ M (clip M c) s = risk μ M (line M (Candidate.slope μ M c)) s
end Revision
