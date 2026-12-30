import Spec.Claims
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring

namespace Proof
theorem c026 : Paper.TwoPoint := by
  intro d
  constructor
  · linarith [neg_le_abs (1/10-d), le_abs_self (2-d)]
  · intro h k
    rw [abs_of_nonpos (sub_nonpos.mpr h), abs_of_nonneg (sub_nonneg.mpr k)]
    ring

theorem c027 : Paper.Regret := by
  intro a b q ha hb _ _
  have h := add_pos ha hb
  refine ⟨div_pos (mul_pos ha hb) h, (div_le_iff₀ h).mpr ?_⟩
  have x := mul_le_mul_of_nonneg_right (le_max_left ((1-q)*a) (q*b)) hb.le
  have y := mul_le_mul_of_nonneg_right (le_max_right ((1-q)*a) (q*b)) ha.le
  linarith

theorem c028 : Paper.StabilityPoint := by
  intro m c d _ _ hc _ _ _
  have pos : 0 < 2*c := by linarith
  rcases le_total m c with h|h
  · rw [min_eq_left h, sub_self, abs_zero]
    field_simp
    apply div_le_div_of_nonneg_right _ pos.le
    nlinarith [mul_le_mul_of_nonneg_left (le_abs_self (m-d)) hc.le,
      mul_le_mul_of_nonneg_right (sub_nonneg.mpr h) (abs_nonneg (m-d)),
      mul_le_mul_of_nonneg_left (le_abs_self (m-d)) (show 0 ≤ m by assumption)]
  · rw [min_eq_right h, abs_of_nonneg (sub_nonneg.mpr h)]
    field_simp
    apply div_le_div_of_nonneg_right _ pos.le
    nlinarith [mul_le_mul_of_nonneg_left (le_abs_self (m-d)) hc.le]

theorem c029 : Paper.HalfCap := by
  intro m c d hc _ hm h hd _
  have k : m^2-d^2 ≤ c*|m-d| := by
    rcases le_total d m with e|e
    · rw [abs_of_nonneg (sub_nonneg.mpr e)]
      nlinarith [mul_nonneg (sub_nonneg.mpr e) (show 0 ≤ c-m-d by linarith)]
    · nlinarith [mul_nonneg hc.le (abs_nonneg (m-d))]
  field_simp
  apply (le_div_iff₀ (show 0 < 2*c by linarith)).mpr
  linarith

theorem c030 : Paper.Anchor := by
  intro b y a
  ring

theorem c031 : Paper.UniformAlgebra := by
  intro d _
  ring

theorem c032 : Paper.Weight := by
  intro p r h base _ hp
  have k := sub_pos.mpr hp
  refine ⟨?_, k⟩
  field_simp
  ring
end Proof

