import Spec.Decisions
open MeasureTheory Set Decisions
noncomputable section
namespace Posterior
def leftF (ρ : Measure ℝ) (d : ℝ) := ρ.real (Iio d)
def right (ρ ν : Measure ℝ) (w d : ℝ) := 2*F ρ d-1 + w*(2*F ν d-1)
def left (ρ ν : Measure ℝ) (w d : ℝ) := 2*leftF ρ d-1 + w*(2*F ν d-1)
def C004 : Prop :=
  Decisions.C004 ∧
  ∀ (ρ ν : Measure ℝ) [IsProbabilityMeasure ρ] [IsProbabilityMeasure ν]
    (w d l b : ℝ), novel ν → Integrable id ρ → 0 ≤ w → d ∈ Icc l b →
    ((∀ x ∈ Icc l b, obj ρ ν w d ≤ obj ρ ν w x) ↔
      (l < d → left ρ ν w d ≤ 0) ∧ (d < b → 0 ≤ right ρ ν w d))

def C063 : Prop :=
  ∀ {I : Type} [MeasurableSpace I] (μ : Measure I) [IsProbabilityMeasure μ]
    (ρ : I → Measure ℝ) [∀ i, IsProbabilityMeasure (ρ i)] (ν : Measure ℝ)
    [IsProbabilityMeasure ν] (w h : ℝ) (d : I → ℝ),
    novel ν → 0 ≤ w → AEMeasurable d μ → (∀ᵐ i ∂μ, d i ∈ Icc (0:ℝ) 2) →
    (∀ᵐ i ∂μ, Integrable id (ρ i) ∧ Continuous (F (ρ i))) →
    (∀ᵐ i ∂μ, (0 < d i → right (ρ i) ν w (d i) ≤ 0) ∧
      (d i < 2 → 0 ≤ right (ρ i) ν w (d i))) →
    let R := fun (e : I → ℝ) i => ∫ y, |y-e i| ∂ρ i
    Integrable (R d) μ → total μ ν d = h →
    (∀ᵐ i ∂μ, ∀ x ∈ Icc (0:ℝ) 2, obj (ρ i) ν w (d i) ≤ obj (ρ i) ν w x) ∧
    ∀ e : I → ℝ, AEMeasurable e μ → (∀ᵐ i ∂μ, e i ∈ Icc (0:ℝ) 2) →
      Integrable (R e) μ → total μ ν e ≤ h → (∫ i, R d i ∂μ) ≤ ∫ i, R e i ∂μ

def C042 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (ν : Measure ℝ) [IsProbabilityMeasure ν] (M : Ω → ℝ) (h : ℝ),
    novel ν → Integrable M μ → (∀ᵐ x ∂μ, 0 ≤ M x) → 0 ≤ h →
    (∃ z : ℝ, 0 ≤ z ∧ phi ν z = 0 ∧ (∀ t > z, 0 < phi ν t) ∧
      total μ ν (fun x => min (M x) z) = 0) ∧
    (0 < h → h < total μ ν M →
      ∃ c : ℝ, 0 < c ∧ 0 < 2*F ν c-1 ∧ total μ ν (fun x => min (M x) c) = h) ∧
    (total μ ν M ≤ h → ∀ d : Ω → ℝ, Integrable d μ → gain μ M d ≤ gain μ M M)

def capped : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (ν : Measure ℝ) [IsProbabilityMeasure ν] (M : Ω → ℝ) (h B : ℝ),
    novel ν → Integrable M μ → (∀ᵐ x ∂μ, 0 ≤ M x) → 0 ≤ h → 0 ≤ B →
    let m := fun x => min (M x) B
    ∃ D : Ω → ℝ, AEMeasurable D μ ∧ (∀ᵐ x ∂μ, D x ∈ Icc 0 (m x)) ∧
      total μ ν D ≤ h ∧ (total μ ν m ≤ h → D = m) ∧
      (h < total μ ν m → ∃ c : ℝ, 0 ≤ c ∧ D = (fun x => min (m x) c) ∧ total μ ν D = h) ∧
      ∀ d : Ω → ℝ, Integrable d μ → (∀ᵐ x ∂μ, |d x| ≤ B) →
        total μ ν d ≤ h → gain μ M d ≤ gain μ M D
end Posterior
