import Mathlib.MeasureTheory.Integral.Bochner.Basic
open MeasureTheory
namespace Extension

def Stability : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (M d : Ω → ℝ) (c : ℝ),
    AEMeasurable M μ → AEMeasurable d μ →
    (∀ᵐ ω ∂μ, 0 ≤ M ω ∧ M ω ≤ 6) →
    (∀ᵐ ω ∂μ, 0 ≤ d ω ∧ d ω ≤ 6) →
    0 < c → c ≤ 6 →
    (∫ ω, (d ω)^2 ∂μ) ≤ (∫ ω, (min (M ω) c)^2 ∂μ) →
    (∫ ω, (d ω - min (M ω) c)^2 ∂μ) / (2*c) ≤
      ∫ ω, |M ω - d ω| - |M ω - min (M ω) c| ∂μ

end Extension
