import Solution.Next
import Spec.Pair
open MeasureTheory Decisions Candidate PairLaw
noncomputable section
namespace Proof

lemma pairBounds :
    1/10 ≤ Real.sqrt (6/10) ∧ Real.sqrt (6/10) ≤ 2 ∧
    1/10 < Real.sqrt (119/100) ∧ Real.sqrt (119/100) < 2 := by
  have a := Real.sq_sqrt (show (0:ℝ) ≤ 6/10 by norm_num)
  have b := Real.sq_sqrt (show (0:ℝ) ≤ 119/100 by norm_num)
  have ap := Real.sqrt_nonneg (6/10)
  have bp := Real.sqrt_nonneg (119/100)
  constructor
  · nlinarith
  refine ⟨?_,?_,?_⟩ <;> nlinarith

lemma commonStep {T : Type} [MeasurableSpace T] (ν : Measure T) [IsProbabilityMeasure ν]
    (d : T → ℝ) (md : AEMeasurable d ν) (bd : ∀ᵐ x ∂ν, |d x| ≤ 6) :
    Integrable (fun x => pairGain (d x) (d x)) ν ∧
    (∫ x, pairGain (d x) (d x) ∂ν) ≤ 1/10 := by
  have i : Integrable d ν :=
    (integrable_const (6:ℝ)).mono' md.aestronglyMeasurable (by simpa only [Real.norm_eq_abs] using bd)
  have ig : Integrable (fun x => pairGain (d x) (d x)) ν :=
    ((((integrable_const (1/10:ℝ)).sub ((integrable_const _).sub i).abs).add
      (integrable_const _)).sub ((integrable_const _).sub i).abs).div_const _
  have e := integral_mono ig (integrable_const (1/10:ℝ)) (fun x => (c026 (d x)).1)
  exact ⟨ig,by simpa using e⟩

theorem pairExample : PairLaw.C002 := by
  refine ⟨?_,fun ν _ d md hd => commonStep ν d md hd,pairBounds⟩
  refine ⟨fun ρ _ hd => (commonStep ρ id measurable_id.aemeasurable hd).2,?_,?_⟩
  · let a := Real.sqrt (6/10)
    have ha : |a| ≤ 6 := by
      rw [abs_of_nonneg (Real.sqrt_nonneg _)]
      exact pairBounds.2.1.trans (by norm_num)
    refine ⟨(c026 a).2 pairBounds.1 pairBounds.2.1,?_⟩
    change uniformPrice 6 a = 1/20
    rw [uniformCost ha,Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 6/10)]
    norm_num
  · let b := Real.sqrt (119/100)
    have hb : b < 2 := pairBounds.2.2.2
    have bl : 1/10 < b := pairBounds.2.2.1
    have e : pairGain (1/10) b = (1/10+b)/2 := by
      rw [pairGain,sub_self,abs_zero,abs_of_nonneg (sub_nonneg.mpr hb.le)]
      ring
    refine ⟨e,?_,?_⟩
    · change 1/10 < pairGain (1/10) b
      rw [e]
      linarith
    · have bd : |b| ≤ 6 := by rw [abs_of_nonneg (Real.sqrt_nonneg _)]; linarith
      change (uniformPrice 6 (1/10) + uniformPrice 6 b)/2 = 1/20
      rw [uniformCost (by rw [abs_of_pos (by norm_num : (0:ℝ)<1/10)]; norm_num : |(1/10:ℝ)| ≤ 6),uniformCost bd,
        Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 119/100)]
      norm_num

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]

omit [IsProbabilityMeasure μ] in
lemma priceSix {d : Ω → ℝ} (hd : ∀ᵐ x ∂μ, |d x| ≤ 6) :
    price μ d 6 = energy μ d / 12 := by
  unfold price energy
  rw [← integral_div]
  apply integral_congr_ae
  filter_upwards [hd] with x h
  rw [uniformCost h]
  norm_num

lemma twoMean {M : Ω → ℝ} (m : AEMeasurable M μ)
    (hm : ∀ᵐ x ∂μ, M x = 1/10 ∨ M x = 2) (hp : μ.real {x | M x = 1/10} = 1/2)
    (f : ℝ → ℝ) : (∫ x, f (M x) ∂μ) = (f (1/10)+f 2)/2 := by
  let E := toMeasurable μ {x | M x = 1/10}
  have en : MeasurableSet E := measurableSet_toMeasurable _ _
  have eneq : E =ᵐ[μ] {x | M x = 1/10} := (m.nullMeasurable (measurableSet_singleton _)).toMeasurable_ae_eq
  let g := fun _ : Ω => f (1/10)-f 2
  have eg : Integrable (E.indicator g) μ := (integrable_const (f (1/10)-f 2)).indicator en
  have eq : (fun x => f (M x)) =ᵐ[μ] (fun x => E.indicator g x + f 2) := by
    filter_upwards [hm,eneq] with x h ex
    have ee : x ∈ E ↔ M x = 1/10 := iff_of_eq ex
    rcases h with h|h
    · rw [Set.indicator_of_mem (show x ∈ E from ee.mpr h),h]
      exact (sub_add_cancel _ _).symm
    · rw [Set.indicator_of_not_mem (show x ∉ E by rw [ee,h]; norm_num),h,zero_add]
  rw [integral_congr_ae eq,integral_add eg (integrable_const _),integral_indicator en]
  unfold g
  rw [setIntegral_const,smul_eq_mul,show μ.real E = 1/2 by simpa [E,Measure.real] using hp]
  simp [Measure.real]
  ring

theorem pairOptimal : PairLaw.C061 := by
  intro Ω inst μ prob M m hm
  have cb (c : ℝ) (hc : 0 ≤ c) (h : ∀ᵐ x ∂μ, clip M c x ≤ 6) :
      ∀ᵐ x ∂μ, |clip M c x| ≤ 6 := by
    filter_upwards [hm,h] with x hx h'
    rwa [abs_of_nonneg (show 0 ≤ clip M c x from le_min hx hc)]
  refine ⟨fun c _ h => h.mono fun x hx => min_eq_right hx,
    fun c hc h => priceSix (cb c hc h),?_⟩
  intro hs hp
  let c := Real.sqrt (119/100)
  let C := clip M c
  have cl : 1/10 < c := pairBounds.2.2.1
  have cu : c < 2 := pairBounds.2.2.2
  have cp : 0 < c := by linarith
  have cs : c^2 = 119/100 := Real.sq_sqrt (by norm_num)
  have hc : ∀ᵐ x ∂μ, |C x| ≤ 6 :=
    cb c cp.le (Filter.Eventually.of_forall fun x => (min_le_right (M x) c).trans (by linarith))
  have ec : energy μ C = 6/10 := by
    have e := twoMean m hs hp (fun u => (min u c)^2)
    rw [min_eq_left cl.le,min_eq_right cu.le,cs] at e
    exact e.trans (by norm_num)
  have gc : gain μ M C = (1/10+c)/2 := by
    have e := twoMean m hs hp (fun u => |u|-|u-min u c|)
    rw [min_eq_left cl.le,min_eq_right cu.le,abs_of_nonneg (sub_nonneg.mpr cu.le)] at e
    exact e.trans (by rw [abs_of_pos (by norm_num : (0:ℝ)<1/10)]; norm_num)
  refine ⟨hc,(priceSix hc).trans (by rw [ec]; norm_num),gc,?_⟩
  intro d md hd cost
  have mb : ∀ᵐ x ∂μ, 0 ≤ M x ∧ M x ≤ 6 := by
    filter_upwards [hs] with x hx
    rcases hx with h|h <;> rw [h] <;> norm_num
  have eb : energy μ (fun x => |d x|) ≤ energy μ C := by
    rw [priceSix hd] at cost
    rw [ec]
    have e : energy μ (fun x => |d x|) = energy μ d := by simp [energy]
    rw [e]
    linarith
  have stab := c039 μ M (fun x => |d x|) c m md.abs mb
    (hd.mono fun x hx => ⟨abs_nonneg _,hx⟩) cp (by linarith) eb
  have im : Integrable M μ := by
    apply (integrable_const (6:ℝ)).mono' m.aestronglyMeasurable
    filter_upwards [mb] with x h
    rw [Real.norm_eq_abs,abs_of_nonneg h.1]; exact h.2
  have ic : Integrable C μ := (integrable_const (6:ℝ)).mono'
    (m.min aemeasurable_const).aestronglyMeasurable (by simpa only [Real.norm_eq_abs] using hc)
  have id' : Integrable d μ := (integrable_const (6:ℝ)).mono' md.aestronglyMeasurable
    (by simpa only [Real.norm_eq_abs] using hd)
  have iabs : Integrable (fun x => |M x - (|d x|)|) μ := (im.sub id'.abs).abs
  have il : Integrable (fun x => |M x - d x|) μ := (im.sub id').abs
  have ir : Integrable (fun x => |M x - C x|) μ := (im.sub ic).abs
  have cmp : (∫ x, |M x-C x| ∂μ) ≤ ∫ x, |M x - (|d x|)| ∂μ := by
    apply sub_nonneg.mp
    rw [← integral_sub iabs ir]
    exact le_trans (div_nonneg (integral_nonneg fun x => sq_nonneg _) (by positivity)) stab
  have le : (∫ x, |M x - (|d x|)| ∂μ) ≤ ∫ x, |M x-d x| ∂μ := by
    apply integral_mono_ae (im.sub id'.abs).abs (im.sub id').abs
    filter_upwards [hm] with x hx
    simpa only [abs_of_nonneg hx] using abs_abs_sub_abs_le_abs_sub (M x) (d x)
  change gain μ M d ≤ gain μ M C
  unfold gain
  rw [integral_sub im.abs il,integral_sub im.abs ir]
  exact sub_le_sub_left (cmp.trans le) _

end Proof



