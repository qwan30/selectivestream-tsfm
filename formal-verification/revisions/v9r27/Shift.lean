import Spec.Crossing
namespace Revision
def predict (f : ℝ → ℝ) (y b : ℝ) := b + f (y-b)
def excess (f : ℝ → ℝ) (y b u : ℝ) := |predict f y b - u| - |b-u|
def C050 : Prop :=
  ∀ (I : Type) (y b u : I → ℝ) (t : ℝ) (fit : (I → ℝ × ℝ) → ℝ)
    (g : ℝ → ℝ → ℝ),
    let p := fit (fun i => (y i - b i, u i - b i))
    let q := fit (fun i => ((y i+t) - (b i+t), (u i+t) - (b i+t)))
    q = p ∧ ∀ Y B U : ℝ,
      predict (g q) (Y+t) (B+t) = predict (g p) Y B + t ∧
      excess (g q) (Y+t) (B+t) (U+t) = excess (g p) Y B U
end Revision
