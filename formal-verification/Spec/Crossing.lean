import Mathlib.Probability.Distributions.Gaussian
open MeasureTheory ProbabilityTheory Filter Set
open scoped Topology
noncomputable section
namespace Candidate
variable {Ω : Type} [MeasurableSpace Ω]

def clip (M : Ω → ℝ) (c : ℝ) (ω : Ω) := min (M ω) c
def line (M : Ω → ℝ) (a : ℝ) (ω : Ω) := a * M ω
def energy (μ : Measure Ω) (d : Ω → ℝ) := ∫ ω, (d ω)^2 ∂μ
def slope (μ : Measure Ω) (M : Ω → ℝ) (c : ℝ) :=
  Real.sqrt (energy μ (clip M c) / energy μ M)
def risk (μ : Measure Ω) (M d : Ω → ℝ) (s : ℝ) :=
  ∫ ω, (∫ z, |M ω - d ω + s*z| ∂gaussianReal 0 1) ∂μ

def supportAt (μ : Measure Ω) (M : Ω → ℝ) (x : ℝ) :=
  ∀ ε : ℝ, 0 < ε → 0 < μ {ω | |M ω - x| < ε}

def magnitude (μ : Measure Ω) (M : Ω → ℝ) :=
  AEMeasurable M μ ∧ (∀ᵐ ω ∂μ, M ω ∈ Icc (0:ℝ) 6) ∧
  ∃ x y : ℝ, 0 < x ∧ x < y ∧ supportAt μ M x ∧ supportAt μ M y

def binding (μ : Measure Ω) (M : Ω → ℝ) (c : ℝ) :=
  0 < c ∧ 0 < μ {ω | c < M ω}

def reverses (C L : ℝ → ℝ) : Prop :=
  ∃ t : ℝ, 0 < t ∧ C t = L t ∧
    (∀ s ∈ Ico (0:ℝ) t, C s < L s) ∧ (∀ s > t, L s < C s)

def C005 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (M : Ω → ℝ) (c : ℝ), magnitude μ M →
    (binding μ M c → reverses (risk μ M (clip M c)) (risk μ M (line M (slope μ M c)))) ∧
    ((∀ᵐ ω ∂μ, M ω ≤ c) → slope μ M c = 1 ∧
      (∀ᵐ ω ∂μ, clip M c ω = line M (slope μ M c) ω) ∧
      ∀ s : ℝ, 0 ≤ s → risk μ M (clip M c) s = risk μ M (line M (slope μ M c)) s)

def cost (ν : Measure ℝ) (d : ℝ) := ∫ u, |u-d| - |u| ∂ν
def harm (μ : Measure Ω) (ν : Measure ℝ) (d : Ω → ℝ) := ∫ ω, cost ν (d ω) ∂μ
def symmetric (ν : Measure ℝ) := Measure.map (fun x : ℝ => -x) ν = ν

def C006 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (M : Ω → ℝ) (c : ℝ) (ν : Measure ℝ) [IsProbabilityMeasure ν],
    magnitude μ M → binding μ M c → symmetric ν → Integrable id ν →
    (∃ f : ℝ → ℝ, Measurable f ∧ (∀ x, 0 ≤ f x) ∧
      ν = volume.withDensity (fun x => ENNReal.ofReal (f x)) ∧
      (∀ x ∈ Ioo (0:ℝ) 6, 0 < f x) ∧ AntitoneOn f (Ioo 0 6)) →
    ∃ b : ℝ, slope μ M c ≤ b ∧ b < 1 ∧
      harm μ ν (line M b) = harm μ ν (clip M c) ∧
      (∀ a ∈ Icc (0:ℝ) 1, harm μ ν (line M a) = harm μ ν (clip M c) → a = b) ∧
      reverses (risk μ M (clip M c)) (risk μ M (line M b))

def Phi (x : ℝ) := ((gaussianReal 0 1) (Iic x)).toReal
def admissible (μ : Measure Ω) (d : Ω → ℝ) (Q : ℝ) :=
  AEMeasurable d μ ∧ (∀ᵐ ω ∂μ, |d ω| ≤ 6) ∧ energy μ d ≤ Q

def C007 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (M : Ω → ℝ) (c : ℝ), magnitude μ M → binding μ M c →
    let C := clip M c
    let L := line M (slope μ M c)
    let Q := energy μ C
    ∃ D : ℝ → ℝ → ℝ,
      (∀ s : ℝ, 0 < s →
        let d := fun ω => D s (M ω)
        admissible μ d Q ∧ energy μ d = Q ∧
        (∃ a : ℝ, 0 < a ∧ ∀ m ∈ Icc (0:ℝ) 6,
          D s m = a*(2*Phi ((m-D s m)/s)-1)) ∧
        (∀ m ∈ Ioc (0:ℝ) 6, 0 < D s m ∧ D s m < m) ∧
        (∀ x y : ℝ, 0 ≤ x → x < y → y ≤ 6 → ∀ t ∈ Ioo (0:ℝ) 1,
          t*D s x+(1-t)*D s y < D s (t*x+(1-t)*y)) ∧
        risk μ M d s < risk μ M C s ∧ risk μ M d s < risk μ M L s ∧
        ∀ e : Ω → ℝ, admissible μ e Q → risk μ M d s ≤ risk μ M e s ∧
          (risk μ M d s = risk μ M e s → ∀ᵐ ω ∂μ, d ω = e ω)) ∧
      Tendsto (fun s => energy μ (fun ω => D s (M ω) - C ω)) (𝓝[>] 0) (𝓝 0) ∧
      Tendsto (fun s => energy μ (fun ω => D s (M ω) - L ω)) atTop (𝓝 0)

end Candidate
