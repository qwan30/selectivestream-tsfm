import Spec.Crossing
open Set
noncomputable section
namespace Steps
def hinge (m a c u : ℝ) := max (m-a*m-u) 0 - max (m-min m c-u) 0
def Shape : Prop :=
  ∀ m a c t : ℝ, 0 ≤ m → 0 < a → a < 1 → 0 < c → a*t = (1-a)*c →
    (∀ u v : ℝ, 0 ≤ u → u ≤ v → v ≤ t → hinge m a c v ≤ hinge m a c u) ∧
    (∀ u : ℝ, t ≤ u → hinge m a c u ≤ 0)
def Symm : Prop :=
  ∀ r x : ℝ, 0 ≤ r → (|r+x|+|r-x|)/2 - |x| = max (r-|x|) 0
def weight (s u : ℝ) := Real.exp (-(u^2)/(2*s^2))
def Ratio : Prop :=
  ∀ s t u v : ℝ, 0 < s → s < t → 0 ≤ u → u < v →
    weight t u / weight s u < weight t v / weight s v
def Root : Prop :=
  ∀ C L : ℝ → ℝ, Continuous (fun s => L s - C s) → C 0 < L 0 →
    (∃ b : ℝ, 0 < b ∧ L b < C b) →
    (∀ s t : ℝ, 0 < s → s < t → L s ≤ C s → L t < C t) → Candidate.reverses C L
end Steps

open Steps Set
namespace Proof

theorem symmRisk : Steps.Symm := by
  intro r x hr
  rcases le_total 0 x with h | h
  · rw [abs_of_nonneg h, abs_of_nonneg (show 0 ≤ r+x by linarith)]
    rcases le_total x r with e | e
    · rw [abs_of_nonneg (sub_nonneg.mpr e), max_eq_left (sub_nonneg.mpr e)]
      ring
    · rw [abs_of_nonpos (sub_nonpos.mpr e), max_eq_right (sub_nonpos.mpr e)]
      ring
  · rw [abs_of_nonpos h, abs_of_nonneg (show 0 ≤ r-x by linarith)]
    rcases le_total 0 (r+x) with e | e
    · rw [abs_of_nonneg e, max_eq_left (show 0 ≤ r - -x by linarith)]
      ring
    · rw [abs_of_nonpos e, max_eq_right (show r - -x ≤ 0 by linarith)]
      ring

private theorem hingeMono (x y u v : ℝ) (h : y ≤ x) (k : u ≤ v) :
    max (x-v) 0 - max (y-v) 0 ≤ max (x-u) 0 - max (y-u) 0 := by
  rcases le_total v y with hv | hv
  · rw [max_eq_left (show 0 ≤ x-v by linarith),max_eq_left (sub_nonneg.mpr hv),
      max_eq_left (show 0 ≤ x-u by linarith),max_eq_left (show 0 ≤ y-u by linarith)]
    linarith
  rw [max_eq_right (sub_nonpos.mpr hv)]
  rcases le_total y u with hu | hu
  · rw [max_eq_right (sub_nonpos.mpr hu)]
    exact sub_le_sub (max_le_max (sub_le_sub_left k x) le_rfl) le_rfl
  rw [max_eq_left (sub_nonneg.mpr hu),max_eq_left (show 0 ≤ x-u by linarith)]
  rw [sub_zero]
  exact max_le (by linarith) (by linarith)

theorem shape : Steps.Shape := by
  intro m a c t hm ha hb _ ht
  have factor : a*(m-a*m-t) = (1-a)*(a*m-c) := by
    linarith
  rcases le_total (a*m) c with h | h
  · have e : a*m ≤ min m c := le_min (mul_le_of_le_one_left hm hb.le) h
    have bound : m-a*m ≤ t := by
      have k := mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr hb.le) (sub_nonpos.mpr h)
      exact sub_nonpos.mp (nonpos_of_mul_nonpos_right (factor.trans_le k) ha)
    constructor
    · intro u v _ huv _
      exact hingeMono _ _ _ _ (sub_le_sub_left e m) huv
    · intro u hu
      unfold hinge
      rw [max_eq_right (sub_nonpos.mpr (bound.trans hu))]
      exact sub_nonpos.mpr (le_max_right _ _)
  · have e : min m c ≤ a*m := (min_le_right _ _).trans h
    have bound : t ≤ m-a*m := by
      have k := mul_nonneg (sub_nonneg.mpr hb.le) (sub_nonneg.mpr h)
      exact sub_nonneg.mp (nonneg_of_mul_nonneg_right (k.trans_eq factor.symm : 0 ≤ a*(m-a*m-t)) ha)
    constructor
    · intro u v _ huv hv
      unfold hinge
      rw [max_eq_left (show 0 ≤ m-a*m-v by linarith),
        max_eq_left (show 0 ≤ m-min m c-v by linarith),
        max_eq_left (show 0 ≤ m-a*m-u by linarith),
        max_eq_left (show 0 ≤ m-min m c-u by linarith)]
      linarith
    · intro u _
      exact sub_nonpos.mpr (max_le_max (sub_le_sub_right (sub_le_sub_left e m) u) le_rfl)

theorem ratio : Steps.Ratio := by
  intro s t u v hs hst hu huv
  have ht := hs.trans hst
  have hh : s^2 < t^2 := by nlinarith
  have hv : u^2 < v^2 := by nlinarith
  unfold weight
  rw [← Real.exp_sub, ← Real.exp_sub, Real.exp_lt_exp]
  field_simp
  nlinarith [mul_pos (sub_pos.mpr hh) (sub_pos.mpr hv)]

theorem root : Steps.Root := by
  intro C L hc h0 hneg hmono
  obtain ⟨b,hb,hl⟩ := hneg
  obtain ⟨t,ht,he⟩ := intermediate_value_Icc' hb.le hc.continuousOn
    (show (0:ℝ) ∈ Icc (L b - C b) (L 0 - C 0) from
      ⟨sub_nonpos.mpr hl.le,sub_nonneg.mpr h0.le⟩)
  change L t - C t = 0 at he
  have hp : 0 < t := lt_of_le_of_ne ht.1 (by
    intro e
    subst t
    linarith)
  refine ⟨t,hp,(sub_eq_zero.mp he).symm,?_,?_⟩
  · intro s h
    rcases h.1.eq_or_lt with e | e
    · exact e ▸ h0
    by_contra! hle
    linarith [hmono s t e h.2 hle]
  · intro s h
    exact hmono t s hp h (sub_nonpos.mp he.le)
end Proof

example : Steps.Shape := Proof.shape
example : Steps.Symm := Proof.symmRisk
example : Steps.Ratio := Proof.ratio
example : Steps.Root := Proof.root
#print axioms Proof.shape
#print axioms Proof.symmRisk
#print axioms Proof.ratio
#print axioms Proof.root

