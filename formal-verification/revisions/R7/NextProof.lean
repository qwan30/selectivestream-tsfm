import Solution.Full
import Solution
import Spec.Next
import Mathlib.Analysis.SpecialFunctions.Integrals

noncomputable section
open MeasureTheory Set Next Decisions Candidate
namespace Proof

theorem mix : Next.C052 := by
  intro Ω I inst μ prob p R N B hp hp1 ib ir in'
  let A := fun i => mixture μ p (R i) (N i)
  let D := fun i => objective μ p (R i) (N i) B
  have pos : 0 < 1-p := sub_pos.mpr hp1
  have eq (i : I) : A i = (1-p)*D i + p*(∫ x, B x ∂μ) := by
    unfold A D mixture objective
    rw [integral_add ((ir i).const_mul _) ((in' i).const_mul _),
      integral_const_mul,integral_const_mul,integral_sub (in' i) ib]
    have e := (c032 p (∫ x, R i x ∂μ) ((∫ x, N i x ∂μ)-(∫ x, B x ∂μ)) (∫ x, B x ∂μ) hp hp1).1
    rwa [sub_add_cancel] at e
  have cmp (i j : I) : A i ≤ A j ↔ D i ≤ D j := by
    rw [eq i,eq j,add_le_add_iff_right,mul_le_mul_iff_of_pos_left pos]
  exact ⟨cmp,fun i => forall_congr' (cmp i)⟩

theorem bins : Next.C060 := by
  intro k r hk hr
  have refineStep (d : ℝ → ℝ) (hd : step k d) : step (k*r) d := by
    refine ⟨hd.1,?_⟩
    intro x y hx hy he
    apply hd.2 x y hx hy
    intro j hj hjk
    have e := he (j*r) (Nat.mul_pos hj hr) (Nat.mul_lt_mul_of_pos_right hjk hr)
    have eq : (3/2:ℝ)*↑(j*r)/↑(k*r) = (3/2:ℝ)*j/k := by
      rw [Nat.cast_mul,Nat.cast_mul]
      have hr' : (r:ℝ) ≠ 0 := by positivity
      have hk' : (k:ℝ) ≠ 0 := by positivity
      field_simp; ring
    rwa [eq] at e
  refine ⟨refineStep,?_⟩
  intro risk harm h ne bb
  apply csInf_le_csInf bb ne
  rintro v ⟨d,hd,hh,hv⟩
  exact ⟨d,refineStep d hd,hh,hv⟩

theorem minimax : Next.C014 := by
  intro Ω inst μ prob M c hm hb
  let C := risk μ M (clip M c)
  let L := risk μ M (line M (slope μ M c))
  have rev := (full μ M c hm).1 hb
  obtain ⟨t,ht,eq,lo,hi⟩ := rev
  refine ⟨t,⟨t,ht,eq,lo,hi⟩,ht,eq,?_⟩
  intro s b hs hst htb
  have h₁ : C s < L s := lo s ⟨hs,hst⟩
  have h₂ : L b < C b := hi b htb
  have ha := sub_pos.mpr h₁
  have hg := sub_pos.mpr h₂
  refine ⟨ha,hg,?_⟩
  intro T X mt mx ν pn obs hidden select world data qz ho hsel hs'
  let q := fun x => select (obs x)
  let p := ∫ x, q x ∂ν
  have hq (x : T) : q x ∈ Icc (0:ℝ) 1 := hs' _
  have iq : Integrable q ν := by
    refine (integrable_const (1:ℝ)).mono' (hsel.comp_aemeasurable ho).aestronglyMeasurable ?_
    filter_upwards with x
    rw [Real.norm_eq_abs,abs_of_nonneg (hq x).1]
    exact (hq x).2
  have p0 : 0 ≤ p := integral_nonneg fun x => (hq x).1
  have p1 : p ≤ 1 := by
    simpa using integral_mono iq (integrable_const (1:ℝ)) (fun x => (hq x).2)
  have low : regret ν q (C s) (L s) = (1-p)*(L s-C s) := by
    have e (x : T) : q x*C s + (1-q x)*L s - min (C s) (L s) =
        (1-q x)*(L s-C s) := by rw [min_eq_left h₁.le]; ring
    unfold regret
    simp only [e]
    rw [integral_mul_const,integral_sub (integrable_const _) iq]
    simp [p,Measure.real]
  have high : regret ν q (C b) (L b) = p*(C b-L b) := by
    have e (x : T) : q x*C b + (1-q x)*L b - min (C b) (L b) =
        q x*(C b-L b) := by rw [min_eq_right h₂.le]; ring
    unfold regret
    simp only [e]
    rw [integral_mul_const]
  have bound := c027 _ _ p ha hg p0 p1
  refine ⟨rfl,rfl,low,high,bound.1,?_⟩
  change _ ≤ max (regret ν q (C s) (L s)) (regret ν q (C b) (L b))
  rw [low,high]
  exact bound.2

lemma uniformAbs {W d : ℝ} (hd : |d| ≤ W) :
    (∫ u in (-W)..W, |u-d|) = W^2+d^2 := by
  obtain ⟨hl,hr⟩ := abs_le.mp hd
  have h : Continuous (fun u : ℝ => |u-d|) := by fun_prop
  have ci : Continuous (fun u : ℝ => u) := continuous_id
  have left : (∫ u in (-W)..d, |u-d|) = ∫ u in (-W)..d, d-u := by
    apply intervalIntegral.integral_congr
    rw [uIcc_of_le hl]
    intro x hx
    exact (abs_of_nonpos (sub_nonpos.mpr hx.2)).trans (neg_sub _ _)
  have right : (∫ u in d..W, |u-d|) = ∫ u in d..W, u-d := by
    apply intervalIntegral.integral_congr
    rw [uIcc_of_le hr]
    intro x hx
    exact abs_of_nonneg (sub_nonneg.mpr hx.1)
  rw [← intervalIntegral.integral_add_adjacent_intervals (h.intervalIntegrable (-W) d)
    (h.intervalIntegrable d W),left,right,
    intervalIntegral.integral_sub (continuous_const.intervalIntegrable _ _) (ci.intervalIntegrable _ _),
    intervalIntegral.integral_sub (ci.intervalIntegrable _ _) (continuous_const.intervalIntegrable _ _),
    intervalIntegral.integral_const,intervalIntegral.integral_const,integral_id,integral_id]
  simp only [smul_eq_mul]
  ring

lemma uniformCost {W d : ℝ} (hd : |d| ≤ W) : uniformPrice W d = d^2/(2*W) := by
  have h : Continuous (fun u : ℝ => |u-d|) := by fun_prop
  have hz := uniformAbs (show |(0:ℝ)| ≤ W by rw [abs_zero]; exact (abs_nonneg _).trans hd)
  simp at hz
  unfold uniformPrice
  rw [intervalIntegral.integral_sub (h.intervalIntegrable _ _)
    ((show Continuous (fun u : ℝ => |u|) by fun_prop).intervalIntegrable _ _),uniformAbs hd,hz,add_sub_cancel_left]

theorem signBound : Decisions.C001 := by
  intro Ω inst μ prob A h hm hh
  constructor
  · intro W d hw md hd cost
    have bd : ∀ᵐ x ∂μ, ‖d x‖ ≤ W := by simpa only [Real.norm_eq_abs] using hd
    have i : Integrable d μ := (integrable_const W).mono' md.aestronglyMeasurable bd
    have i2 : Integrable (fun x => (d x)^2) μ := by
      simpa only [pow_two] using i.bdd_mul' md.aestronglyMeasurable bd
    have e : price μ d W = (∫ x, (d x)^2 ∂μ)/(2*W) := by
      unfold price
      rw [← integral_div]
      exact integral_congr_ae (hd.mono fun x hx => uniformCost hx)
    rw [e,div_le_iff₀ (by positivity : 0 < 2*W)] at cost
    let m := ∫ x, |d x| ∂μ
    have lower : 2*m*m ≤ (∫ x, (d x)^2 ∂μ)+m^2 := by
      have pt (x : Ω) : 2*m*|d x| ≤ (d x)^2 + m^2 := by
        nlinarith [sq_nonneg (|d x|-m),sq_abs (d x)]
      have cmp := integral_mono (i.abs.const_mul (2*m)) (i2.add (integrable_const (m^2))) pt
      simp only [Pi.add_apply] at cmp
      rw [integral_const_mul,integral_add i2 (integrable_const _)] at cmp
      simpa [Measure.real,m] using cmp
    have bound : m ≤ Real.sqrt (2*W*h) := by
      have e' := Real.sq_sqrt (show 0 ≤ 2*W*h by positivity)
      nlinarith [Real.sqrt_nonneg (2*W*h)]
    refine le_trans ?_ bound
    have mi : AEMeasurable (fun x => |A x| - |A x-d x|) μ := hm.abs.sub (hm.sub md).abs
    have ig : Integrable (fun x => |A x| - |A x-d x|) μ := by
      apply i.abs.mono' mi.aestronglyMeasurable
      filter_upwards with x
      rw [Real.norm_eq_abs]
      simpa only [sub_sub_cancel] using abs_abs_sub_abs_le_abs_sub (A x) (A x-d x)
    apply integral_mono ig i.abs
    intro x
    change |A x| - |A x-d x| ≤ |d x|
    linarith [abs_add_le (A x-d x) (d x),
      show |A x-d x+d x| = |A x| by rw [sub_add_cancel]]
  · intro ha hh'
    let k := Real.sqrt (12*h)
    have hk : 0 ≤ k := Real.sqrt_nonneg _
    have ks : k^2 = 12*h := Real.sq_sqrt (by positivity)
    have ku : k ≤ 2 := by nlinarith
    have ab (x : Ω) : |directed A k x| = k := by
      unfold directed
      split <;> simp [abs_of_nonneg hk]
    have bd (x : Ω) : |directed A k x| ≤ 6 := by rw [ab]; linarith
    refine ⟨Filter.Eventually.of_forall bd,?_,?_⟩
    · have e (x : Ω) : uniformPrice 6 (directed A k x) = h := by
        rw [uniformCost (bd x),← sq_abs,ab,ks]
        ring
      change price μ (directed A k) 6 = h
      simp [price,e,Measure.real]
    · have e : (fun x => |A x| - |A x-directed A k x|) =ᵐ[μ] (fun _ => k) := by
        filter_upwards [ha] with x hx
        unfold directed
        split
        next hp =>
          rw [abs_of_nonneg hp] at hx ⊢
          rw [abs_of_nonneg (by linarith : 0 ≤ A x-k)]
          ring
        next hn =>
          rw [abs_of_neg (lt_of_not_ge hn)] at hx ⊢
          rw [abs_of_nonpos (by linarith : A x- -k ≤ 0)]
          ring
      change gain μ A (directed A k) = k
      unfold gain
      rw [integral_congr_ae e]
      simp [Measure.real]

end Proof



