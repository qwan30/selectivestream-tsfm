import Spec.Crossing
open MeasureTheory ProbabilityTheory Filter
open scoped Topology
noncomputable section
namespace GaussianCost
def loss (s r : ℝ) := ∫ z, |r+s*z| ∂gaussianReal 0 1
def C056 : Prop :=
  ∀ s : ℝ, 0 < s →
    (∀ r : ℝ, loss s (-r) = loss s r) ∧
    (∀ r : ℝ, |r| ≤ 6 →
      let k := (Real.sqrt (2*Real.pi*s^2))⁻¹
      k*r^2*Real.exp (-(r^2)/(2*s^2)) ≤ loss s r-loss s 0 ∧
      loss s r-loss s 0 ≤ k*r^2) ∧
    Tendsto (fun r => (loss s r-loss s 0)/r^2) (𝓝[≠] (0:ℝ))
      (𝓝 ((Real.sqrt (2*Real.pi*s^2))⁻¹)) ∧
    Tendsto (fun r => loss s r-|r|) (comap (fun r : ℝ => |r|) atTop) (𝓝 0)
end GaussianCost
