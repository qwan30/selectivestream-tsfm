import Spec.Crossing
import Spec.Decisions
open MeasureTheory Candidate Set
noncomputable section
namespace Next
variable {Ω : Type} [MeasurableSpace Ω]

def mixture (μ : Measure Ω) (p : ℝ) (r n : Ω → ℝ) :=
  ∫ x, (1-p)*r x + p*n x ∂μ
def objective (μ : Measure Ω) (p : ℝ) (r n b : Ω → ℝ) :=
  (∫ x, r x ∂μ) + p/(1-p)*(∫ x, n x-b x ∂μ)

def C052 : Prop :=
  ∀ {Ω I : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (p : ℝ) (R N : I → Ω → ℝ) (B : Ω → ℝ),
    0 ≤ p → p < 1 → Integrable B μ →
    (∀ i, Integrable (R i) μ) → (∀ i, Integrable (N i) μ) →
    let A := fun i => mixture μ p (R i) (N i)
    let D := fun i => objective μ p (R i) (N i) B
    (∀ i j, A i ≤ A j ↔ D i ≤ D j) ∧
    (∀ i, (∀ j, A i ≤ A j) ↔ ∀ j, D i ≤ D j)

def sameBin (k : ℕ) (x y : ℝ) :=
  ∀ j : ℕ, 0 < j → j < k → (x < (3/2:ℝ)*j/k ↔ y < (3/2:ℝ)*j/k)
def step (k : ℕ) (d : ℝ → ℝ) :=
  (∀ x, 0 ≤ x → d x ∈ Icc (0:ℝ) 2) ∧
  ∀ x y, 0 ≤ x → 0 ≤ y → sameBin k x y → d x = d y
def scores (k : ℕ) (risk harm : (ℝ → ℝ) → ℝ) (h : ℝ) :=
  {v : ℝ | ∃ d, step k d ∧ harm d ≤ h ∧ risk d = v}
def C060 : Prop :=
  ∀ (k r : ℕ), 0 < k → 0 < r →
    (∀ d, step k d → step (k*r) d) ∧
    ∀ (risk harm : (ℝ → ℝ) → ℝ) (h : ℝ),
      (scores k risk harm h).Nonempty → BddBelow (scores (k*r) risk harm h) →
      sInf (scores (k*r) risk harm h) ≤ sInf (scores k risk harm h)

def regret (ν : Measure Ω) (q : Ω → ℝ) (u v : ℝ) :=
  ∫ x, q x*u + (1-q x)*v - min u v ∂ν
def C014 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (M : Ω → ℝ) (c : ℝ), magnitude μ M → binding μ M c →
    let C := risk μ M (clip M c)
    let L := risk μ M (line M (slope μ M c))
    ∃ t : ℝ, reverses C L ∧ 0 < t ∧ C t = L t ∧
      ∀ s b : ℝ, 0 ≤ s → s < t → t < b →
      let a := L s-C s
      let g := C b-L b
      0 < a ∧ 0 < g ∧
      ∀ {T X : Type} [MeasurableSpace T] [MeasurableSpace X]
        (ν : Measure T) [IsProbabilityMeasure ν] (obs : T → X)
        (hidden : T → ℝ → ℝ) (select : X → ℝ),
        let world := fun z x => (obs x, hidden x z)
        let data := fun z x => (world z x).1
        let q := fun z x => select (data z x)
        AEMeasurable obs ν → Measurable select → (∀ x, select x ∈ Icc (0:ℝ) 1) →
        let p := ∫ x, q s x ∂ν
        Measure.map (data s) ν = Measure.map (data b) ν ∧
        p = (∫ x, q b x ∂ν) ∧
        regret ν (q s) (C s) (L s) = (1-p)*a ∧
        regret ν (q b) (C b) (L b) = p*g ∧
        0 < a*g/(a+g) ∧ a*g/(a+g) ≤
          max (regret ν (q s) (C s) (L s)) (regret ν (q b) (C b) (L b))
end Next
