import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.MeasureTheory.Integral.IntervalIntegral.Basic
open MeasureTheory Set
noncomputable section
namespace Decisions
variable {Ω : Type} [MeasurableSpace Ω]

def gain (μ : Measure Ω) (A d : Ω → ℝ) :=
  ∫ ω, |A ω| - |A ω - d ω| ∂μ
def uniformPrice (W d : ℝ) :=
  (∫ u in (-W)..W, |u-d| - |u|) / (2*W)
def price (μ : Measure Ω) (d : Ω → ℝ) (W : ℝ) :=
  ∫ ω, uniformPrice W (d ω) ∂μ
def directed (A : Ω → ℝ) (a : ℝ) (ω : Ω) :=
  if 0 ≤ A ω then a else -a

def C001 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (A : Ω → ℝ) (h : ℝ), AEMeasurable A μ → 0 ≤ h →
    (∀ (W : ℝ) (d : Ω → ℝ), 0 < W → AEMeasurable d μ →
       (∀ᵐ ω ∂μ, |d ω| ≤ W) → price μ d W ≤ h →
       gain μ A d ≤ Real.sqrt (2*W*h)) ∧
    ((∀ᵐ ω ∂μ, 2 ≤ |A ω|) → h ≤ 1/3 →
      let d := directed A (Real.sqrt (12*h))
      (∀ᵐ ω ∂μ, |d ω| ≤ 6) ∧ price μ d 6 = h ∧ gain μ A d = Real.sqrt (12*h))

def pairGain (a b : ℝ) :=
  (1/10 - |1/10-a| + 2 - |2-b|)/2

def C002 : Prop :=
  (∀ (ρ : Measure ℝ) [IsProbabilityMeasure ρ], (∀ᵐ d ∂ρ, |d| ≤ 6) →
    (∫ d, pairGain d d ∂ρ) ≤ 1/10) ∧
  (let a := Real.sqrt (6/10)
   pairGain a a = 1/10 ∧ uniformPrice 6 a = 1/20) ∧
  (let b := Real.sqrt (119/100)
   pairGain (1/10) b = (1/10+b)/2 ∧ 1/10 < pairGain (1/10) b ∧
   (uniformPrice 6 (1/10) + uniformPrice 6 b)/2 = 1/20)

def F (ν : Measure ℝ) (x : ℝ) := (ν (Iic x)).toReal
def phi (ν : Measure ℝ) (d : ℝ) := ∫ u, |u-d| - |u| ∂ν
def novel (ν : Measure ℝ) :=
  Measure.map (fun x : ℝ => -x) ν = ν ∧ Integrable id ν ∧ Continuous (F ν)
def total (μ : Measure Ω) (ν : Measure ℝ) (d : Ω → ℝ) := ∫ ω, phi ν (d ω) ∂μ

def C003 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (ν : Measure ℝ) [IsProbabilityMeasure ν] (M : Ω → ℝ) (h : ℝ),
    novel ν → Integrable M μ → (∀ᵐ ω ∂μ, 0 ≤ M ω) → 0 ≤ h →
    (∀ d : ℝ, 0 ≤ d → phi ν d = ∫ t in (0:ℝ)..d, 2*F ν t-1) ∧
    ∃ D : Ω → ℝ, AEMeasurable D μ ∧ total μ ν D ≤ h ∧
      (total μ ν M ≤ h → D = M) ∧
      (h < total μ ν M → ∃ c : ℝ, 0 ≤ c ∧ D = (fun ω => min (M ω) c) ∧
        total μ ν D = h ∧ (h = 0 → phi ν c = 0 ∧ ∀ t > c, 0 < phi ν t)) ∧
      ∀ d : Ω → ℝ, Integrable d μ → total μ ν d ≤ h → gain μ M d ≤ gain μ M D

def obj (ρ ν : Measure ℝ) (w d : ℝ) :=
  (∫ m, |m-d| ∂ρ) + w*phi ν d

def C004 : Prop :=
  ∀ (ρ ν : Measure ℝ) [IsProbabilityMeasure ρ] [IsProbabilityMeasure ν]
    (w d : ℝ), novel ν → Integrable id ρ → 0 ≤ w → 0 < d →
    DifferentiableAt ℝ (obj ρ ν w) d →
    (∃ ε : ℝ, 0 < ε ∧ ∀ x : ℝ, |x-d| < ε → obj ρ ν w d ≤ obj ρ ν w x) →
    2*F ρ d-1 + w*(2*F ν d-1) = 0

def C014 : Prop :=
  ∀ {X : Type} [MeasurableSpace X] (P Q : Measure X) [IsProbabilityMeasure P]
    [IsProbabilityMeasure Q] (choose : X → ℝ) (a b : ℝ),
    P = Q → AEMeasurable choose P → (∀ᵐ x ∂P, choose x ∈ Icc (0:ℝ) 1) →
    0 < a → 0 < b →
    (∫ x, choose x ∂P) = (∫ x, choose x ∂Q) ∧
    0 < a*b/(a+b) ∧ a*b/(a+b) ≤
      max (∫ x, (1-choose x)*a ∂P) (∫ x, choose x*b ∂Q)

def steps (μ : Measure Ω) (d : Ω → ℝ) (K : ℕ) :=
  AEMeasurable d μ ∧ (∀ᵐ ω ∂μ, d ω ∈ Icc (0:ℝ) 6) ∧
    ∃ v : Fin K → ℝ, ∀ᵐ ω ∂μ, ∃ i, d ω = v i

def C015 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (M : Ω → ℝ) (c L : ℝ) (K : ℕ),
    0 < c → c < L → L ≤ 6 → 1 ≤ K → AEMeasurable M μ →
    Measure.map M μ = (ENNReal.ofReal L)⁻¹ • volume.restrict (Icc 0 L) →
    let C := fun ω => min (M ω) c
    (∀ d : Ω → ℝ, steps μ d K → price μ d 6 ≤ price μ C 6 →
      let gap := gain μ M C - gain μ M d
      let bound := (∫ ω, (d ω-C ω)^2 ∂μ)/(2*c)
      bound ≤ gap ∧ c^2/(24*L*(K:ℝ)^2) ≤ bound ∧ c^2/(32*L*(K:ℝ)) ≤ gap) ∧
    (2 ≤ K → ∃ d : Ω → ℝ, steps μ d K ∧ price μ d 6 ≤ price μ C 6 ∧
      gain μ M C - gain μ M d ≤ c/((K:ℝ)-1))
end Decisions

