import Mathlib.Probability.Distributions.Gaussian
import Mathlib.Probability.Moments.MGFAnalytic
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
open MeasureTheory ProbabilityTheory Offset Real Set
open scoped ENNReal NNReal
noncomputable section
namespace Proof.OffsetCalc

lemma vv : (v:ℝ) = 1/192 := by norm_num [v]
lemma tt : (t:ℝ) = 3/1600 := by norm_num [t]
lemma qq : (Q:ℝ) = 109/4800 := by norm_num [Q, vv, tt]
lemma ww : (W:ℝ) = 3/6976 := by norm_num [W, vv, tt, qq]

lemma factor (e y : ℝ) :
    gaussianPDF 0 v e * gaussianPDF 0 t (y+2*e) =
    gaussianPDF 0 Q y * gaussianPDF (Offset.center y) W e := by
  unfold gaussianPDF
  rw [← ENNReal.ofReal_mul (gaussianPDFReal_nonneg _ _ _),
      ← ENNReal.ofReal_mul (gaussianPDFReal_nonneg _ _ _)]
  congr 1
  unfold gaussianPDFReal Offset.center
  rw [vv, tt, qq, ww, mul_mul_mul_comm, ← Real.exp_add, ← mul_inv,
      ← Real.sqrt_mul (by positivity)]
  conv_rhs =>
    rw [mul_mul_mul_comm, ← Real.exp_add, ← mul_inv, ← Real.sqrt_mul (by positivity)]
  congr 1
  · congr 2
    ring
  · congr 1
    ring

lemma density (a : ℝ) (b : ℝ≥0) (hb : b ≠ 0) (g : ℝ → ℝ≥0∞) :
    (∫⁻ x, g x ∂gaussianReal a b) = ∫⁻ x, gaussianPDF a b x * g x := by
  rw [gaussianReal_of_var_ne_zero _ hb]
  exact lintegral_withDensity_eq_lintegral_mul_non_measurable volume
    (measurable_gaussianPDF _ _) (ae_of_all _ fun _ => ENNReal.ofReal_lt_top) g

lemma joint (f : ℝ → ℝ → ℝ≥0∞) (hf : Measurable (Function.uncurry f)) :
    (∫⁻ e, ∫⁻ x, f (x-2*e) e ∂gaussianReal 0 t ∂gaussianReal 0 v) =
    ∫⁻ y, ∫⁻ e, f y e ∂gaussianReal (Offset.center y) W ∂gaussianReal 0 Q := by
  have hv : v ≠ 0 := by norm_num [v]
  have ht : t ≠ 0 := by norm_num [t]
  have hq : Q ≠ 0 := by norm_num [Q,v,t]
  have hw : W ≠ 0 := div_ne_zero (mul_ne_zero hv ht) hq
  let G := fun e y : ℝ => gaussianPDF 0 v e * (gaussianPDF 0 t (y+2*e) * f y e)
  have hg : Measurable (Function.uncurry G) :=
    ((measurable_gaussianPDF 0 v).comp measurable_fst).mul
      (((measurable_gaussianPDF 0 t).comp
        (measurable_snd.add (measurable_const.mul measurable_fst))).mul
          (hf.comp measurable_swap))
  rw [density _ _ hv, density _ _ hq]
  trans ∫⁻ e, ∫⁻ y, G e y
  · apply lintegral_congr
    intro e
    rw [density _ _ ht, ← lintegral_add_right_eq_self
      (fun x => gaussianPDF 0 t x * f (x-2*e) e) (2*e)]
    simp only [G, add_sub_cancel_right]
    exact (lintegral_const_mul' _ _ ENNReal.ofReal_ne_top).symm
  · rw [lintegral_lintegral_swap hg.aemeasurable]
    apply lintegral_congr
    intro y
    rw [density _ _ hw, ← lintegral_const_mul' _ _ (show gaussianPDF 0 Q y ≠ ∞ from ENNReal.ofReal_ne_top)]
    apply lintegral_congr
    intro e
    dsimp [G]
    rw [← mul_assoc, factor, mul_assoc]

lemma moments (a : ℝ) :
    Integrable id (gaussianReal a W) ∧
    Integrable (fun e => (e-a)^2) (gaussianReal a W) ∧
    (∫ e, e ∂gaussianReal a W) = a ∧
    (∫ e, (e-a)^2 ∂gaussianReal a W) = (W:ℝ) := by
  let μ := gaussianReal a W
  have hm : Measure.map (id : ℝ → ℝ) μ = gaussianReal a W := Measure.map_id
  have h : (0:ℝ) ∈ interior (integrableExpSet id μ) := by
    have hu : integrableExpSet id μ = univ := by
      apply eq_univ_of_forall
      intro r
      change Integrable (fun z : ℝ => Real.exp (r * id z)) μ
      apply mgf_pos_iff.mp
      rw [mgf_gaussianReal hm]
      exact Real.exp_pos _
    simp [hu]
  have hi : Integrable id μ := by
    simpa only [pow_one] using integrable_pow_of_mem_interior_integrableExpSet h 1
  have hj := integrable_pow_of_mem_interior_integrableExpSet h 2
  have hd : deriv (cgf id μ) = (fun r => a + (W:ℝ)*r) := by
    rw [show cgf id μ = (fun r => a*r + (W:ℝ)*r^2/2) from funext (cgf_gaussianReal hm)]
    funext r
    convert (((hasDerivAt_id' r).const_mul a).add
      ((((hasDerivAt_id' r).pow 2).const_mul (W:ℝ)).div_const 2)).deriv using 1
    ring
  refine ⟨hi, ?_, ?_, ?_⟩
  · convert (hj.sub (hi.const_mul (2*a))).add (integrable_const (μ := μ) (a^2)) using 1
    ext e
    simp only [Pi.add_apply, Pi.sub_apply, id_eq]
    ring
  · have hh := deriv_cgf_zero h
    rw [hd] at hh
    simpa [μ] using hh.symm
  · have hh := iteratedDeriv_two_cgf_eq_integral h
    have h2 : iteratedDeriv 2 (cgf id μ) 0 = (W:ℝ) := by
      rw [iteratedDeriv_succ, iteratedDeriv_one, hd]
      simpa using (((hasDerivAt_id' (0:ℝ)).const_mul (W:ℝ)).const_add a).deriv
    rw [h2, hd, mgf_gaussianReal hm] at hh
    simpa [μ] using hh.symm
end Proof.OffsetCalc

open Proof.OffsetCalc
theorem Proof.gaussianOffset : Offset.C044 := by
  have hp : 0 < q := by unfold q; rw [qq]; positivity
  have hs : q^2 = 109/4800 := by unfold q; rw [qq, Real.sq_sqrt (by norm_num)]
  refine ⟨qq, ww, hp, ?_, ?_, ?_, ?_, joint, fun y => moments _⟩
  · nlinarith
  · nlinarith
  · rw [hs, ww, vv]; norm_num
  · intro z
    unfold Offset.center
    rw [qq, ← hs]
    field_simp
    ring
example : Offset.C044 := Proof.gaussianOffset
#print axioms Proof.gaussianOffset
