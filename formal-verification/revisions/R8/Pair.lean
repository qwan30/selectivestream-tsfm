import Spec.Decisions
import Spec.Crossing
open MeasureTheory Decisions Candidate
noncomputable section
namespace PairLaw
def C002 : Prop :=
  Decisions.C002 ∧
  (∀ {T : Type} [MeasurableSpace T] (ν : Measure T) [IsProbabilityMeasure ν]
     (d : T → ℝ), AEMeasurable d ν → (∀ᵐ x ∂ν, |d x| ≤ 6) →
     Integrable (fun x => pairGain (d x) (d x)) ν ∧
     (∫ x, pairGain (d x) (d x) ∂ν) ≤ 1/10) ∧
  (1/10 ≤ Real.sqrt (6/10) ∧ Real.sqrt (6/10) ≤ 2 ∧
   1/10 < Real.sqrt (119/100) ∧ Real.sqrt (119/100) < 2)

def C061 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (M : Ω → ℝ), AEMeasurable M μ → (∀ᵐ x ∂μ, 0 ≤ M x) →
    (∀ c : ℝ, 0 ≤ c → (∀ᵐ x ∂μ, c ≤ M x) → ∀ᵐ x ∂μ, clip M c x = c) ∧
    (∀ c : ℝ, 0 ≤ c → (∀ᵐ x ∂μ, clip M c x ≤ 6) →
      price μ (clip M c) 6 = energy μ (clip M c)/12) ∧
    ((∀ᵐ x ∂μ, M x = 1/10 ∨ M x = 2) → μ.real {x | M x = 1/10} = 1/2 →
      let c := Real.sqrt (119/100)
      let C := clip M c
      (∀ᵐ x ∂μ, |C x| ≤ 6) ∧ price μ C 6 = 1/20 ∧
      gain μ M C = (1/10+c)/2 ∧
      ∀ d : Ω → ℝ, AEMeasurable d μ → (∀ᵐ x ∂μ, |d x| ≤ 6) →
       price μ d 6 ≤ 1/20 → gain μ M d ≤ gain μ M C)
end PairLaw
