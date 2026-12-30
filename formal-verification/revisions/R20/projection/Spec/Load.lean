import Spec.Crossing
open MeasureTheory Candidate Set
noncomputable section
namespace LocalLoad
def localLoad : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (M : Ω → ℝ) (c : ℝ) (ν : Measure ℝ) [IsProbabilityMeasure ν],
    magnitude μ M → binding μ M c → symmetric ν → Integrable id ν →
    (∃ f : ℝ → ℝ, Measurable f ∧ (∀ x, 0 ≤ f x) ∧
      ν.restrict (Ioo 0 6) = (volume.withDensity (fun x => ENNReal.ofReal (f x))).restrict (Ioo 0 6) ∧
      (∀ x ∈ Ioo (0:ℝ) 6, 0 < f x) ∧ AntitoneOn f (Ioo 0 6)) →
    ∃ b : ℝ, slope μ M c ≤ b ∧ b < 1 ∧
      harm μ ν (line M b) = harm μ ν (clip M c) ∧
      (∀ a ∈ Icc (0:ℝ) 1, harm μ ν (line M a) = harm μ ν (clip M c) → a = b) ∧
      reverses (risk μ M (clip M c)) (risk μ M (line M b))

end LocalLoad
