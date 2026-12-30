import Mathlib.Probability.Distributions.Gaussian
open MeasureTheory ProbabilityTheory
open scoped ENNReal NNReal
noncomputable section
namespace Offset
def v : ℝ≥0 := (1/4)^2/12
def t : ℝ≥0 := (3/10)^2/48
def Q : ℝ≥0 := t+4*v
def q : ℝ := Real.sqrt Q
def W : ℝ≥0 := v*t/Q
def center (y : ℝ) := -2*(v:ℝ)*y/Q
def C044 : Prop :=
  (Q:ℝ) = 109/4800 ∧ (W:ℝ) = 3/6976 ∧ 0 < q ∧
  15065/100000 < q ∧ q < 15075/100000 ∧
  (W:ℝ) = (v:ℝ)-4*(v:ℝ)^2/q^2 ∧
  (∀ z : ℝ, center (q*z) = -2*(v:ℝ)*z/q) ∧
  (∀ f : ℝ → ℝ → ℝ≥0∞, Measurable (Function.uncurry f) →
    (∫⁻ e, ∫⁻ x, f (x-2*e) e ∂gaussianReal 0 t ∂gaussianReal 0 v) =
    ∫⁻ y, ∫⁻ e, f y e ∂gaussianReal (center y) W ∂gaussianReal 0 Q) ∧
  (∀ y : ℝ, Integrable id (gaussianReal (center y) W) ∧
    Integrable (fun e => (e-center y)^2) (gaussianReal (center y) W) ∧
    (∫ e, e ∂gaussianReal (center y) W) = center y ∧
    (∫ e, (e-center y)^2 ∂gaussianReal (center y) W) = (W:ℝ))
end Offset
