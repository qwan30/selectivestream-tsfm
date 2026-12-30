import Mathlib.Data.Real.Basic

namespace Paper

def TwoPoint : Prop := ∀ d : ℝ,
  (1/10 - |1/10-d| + 2 - |2-d|)/2 ≤ 1/10 ∧
  (1/10 ≤ d → d ≤ 2 → (1/10 - |1/10-d| + 2 - |2-d|)/2 = 1/10)

def Regret : Prop := ∀ a b q : ℝ, 0 < a → 0 < b → 0 ≤ q → q ≤ 1 →
  0 < a*b/(a+b) ∧ a*b/(a+b) ≤ max ((1-q)*a) (q*b)

def StabilityPoint : Prop := ∀ m c d : ℝ, 0 ≤ m → m ≤ 6 → 0 < c → c ≤ 6 →
  0 ≤ d → d ≤ 6 →
  |m-min m c| + (min m c)^2/(2*c) + (d-min m c)^2/(2*c) ≤ |m-d| + d^2/(2*c)

def HalfCap : Prop := ∀ m c d : ℝ, 0 < c → c ≤ 6 → 0 ≤ m → m ≤ c/2 →
  0 ≤ d → d ≤ 6 → |m-d|/2 ≤ |m-d| + (d^2-m^2)/(2*c)

def Anchor : Prop := ∀ b y a : ℝ, b + a*(2*(y-b)) = (1-2*a)*b + 2*a*y

def UniformAlgebra : Prop := ∀ d : ℝ, |d| ≤ 6 →
  ((6+d)^2 + (6-d)^2)/24 = 3 + d^2/12

def Weight : Prop := ∀ p r h base : ℝ, 0 ≤ p → p < 1 →
  (1-p)*r+p*(h+base) = (1-p)*(r+p/(1-p)*h)+p*base ∧ 0 < 1-p

end Paper
