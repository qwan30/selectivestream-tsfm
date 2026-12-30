import Solution.Branches
import Solution.Steps
import Mathlib.Analysis.SpecialFunctions.Integrals

noncomputable section
open MeasureTheory ProbabilityTheory Candidate Steps Set Filter
open scoped Topology
namespace Proof
namespace Cross
variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {X Y : Ω → ℝ}

abbrev N := gaussianReal 0 1
abbrev box := volume.restrict (Icc (-6:ℝ) 6)
def good (μ : Measure Ω) (X : Ω → ℝ) :=
  AEMeasurable X μ ∧ ∀ᵐ ω ∂μ, X ω ∈ Icc (0:ℝ) 6
def tent (r u : ℝ) := max (r - |u|) 0
def H (μ : Measure Ω) (X : Ω → ℝ) (u : ℝ) := ∫ ω, tent (X ω) u ∂μ

lemma normalInt : Integrable id N := by
  have e : integrableExpSet (id : ℝ → ℝ) N = univ := by
    apply eq_univ_of_forall
    intro t
    change Integrable (fun z : ℝ => Real.exp (t * id z)) N
    apply mgf_pos_iff.mp
    rw [mgf_gaussianReal (show Measure.map (id : ℝ → ℝ) N = gaussianReal 0 1 from Measure.map_id)]
    exact Real.exp_pos _
  have h : (0:ℝ) ∈ interior (integrableExpSet (id : ℝ → ℝ) N) := by simp [e]
  simpa only [pow_one] using integrable_pow_of_mem_interior_integrableExpSet h 1

lemma tentBound {r : ℝ} (hr : r ∈ Icc (0:ℝ) 6) (u : ℝ) : ‖tent r u‖ ≤ 6 := by
  rw [Real.norm_eq_abs,abs_of_nonneg (show 0 ≤ tent r u from le_max_right _ _)]
  exact max_le ((sub_le_self _ (abs_nonneg u)).trans hr.2) (by norm_num)

lemma tentCont (r : ℝ) : Continuous (tent r) := by
  unfold tent
  fun_prop

lemma tentInt (hx : good μ X) (u : ℝ) : Integrable (fun ω => tent (X ω) u) μ := by
  have m : AEMeasurable (fun ω => tent (X ω) u) μ :=
    (hx.1.sub aemeasurable_const).max aemeasurable_const
  exact (integrable_const (6:ℝ)).mono' m.aestronglyMeasurable
    (hx.2.mono fun _ h => tentBound h u)

lemma hCont (hx : good μ X) : Continuous (H μ X) := by
  unfold H
  exact continuous_of_dominated (fun u => (tentInt hx u).aestronglyMeasurable)
    (fun u => hx.2.mono fun _ h => tentBound h u) (integrable_const (6:ℝ))
    (Eventually.of_forall fun ω => tentCont (X ω))

lemma hBound (hx : good μ X) (u : ℝ) : ‖H μ X u‖ ≤ 6 := by
  unfold H
  refine (norm_integral_le_integral_norm _).trans ?_
  have le : (fun ω => ‖tent (X ω) u‖) ≤ᵐ[μ] (fun _ => (6:ℝ)) :=
    hx.2.mono fun _ h => tentBound h u
  simpa using integral_mono_ae (tentInt hx u).norm (integrable_const (6:ℝ)) le

omit [IsProbabilityMeasure μ] in
lemma hZero (hx : good μ X) {u : ℝ} (hu : 6 ≤ |u|) : H μ X u = 0 := by
  unfold H
  apply integral_eq_zero_of_ae
  filter_upwards [hx.2] with ω h
  exact max_eq_right (sub_nonpos.mpr (h.2.trans hu))

lemma prodInt (hx : good μ X) (ν : Measure ℝ) [IsFiniteMeasure ν] (s : ℝ) :
    Integrable (Function.uncurry (fun ω u => tent (X ω) (s*u))) (μ.prod ν) := by
  have m : AEMeasurable (fun p : Ω × ℝ => tent (X p.1) (s*p.2)) (μ.prod ν) :=
    (hx.1.fst.sub (aemeasurable_const.mul measurable_snd.aemeasurable).abs).max aemeasurable_const
  refine (integrable_const (6:ℝ)).mono' m.aestronglyMeasurable ?_
  have b : ∀ᵐ p ∂μ.prod ν, X p.1 ∈ Icc (0:ℝ) 6 :=
    Measure.quasiMeasurePreserving_fst.ae hx.2
  exact b.mono fun p h => tentBound h (s*p.2)

lemma triangle {r : ℝ} (hr : r ∈ Icc (0:ℝ) 6) :
    (∫ u, tent r u ∂box) = r^2 := by
  have h := tentCont r
  have trim : (∫ u in Icc (-6:ℝ) 6, tent r u) = ∫ u, tent r u := by
    apply setIntegral_eq_integral_of_forall_compl_eq_zero
    intro x hx
    apply max_eq_right
    exact sub_nonpos.mpr (hr.2.trans (le_of_not_ge (fun a => hx (abs_le.mp a))))
  have small : (∫ u in Icc (-r) r, tent r u) = ∫ u, tent r u := by
    apply setIntegral_eq_integral_of_forall_compl_eq_zero
    intro x hx
    exact max_eq_right (sub_nonpos.mpr (le_of_not_ge (fun a => hx (abs_le.mp a))))
  have pos : (∫ u in (0:ℝ)..r, tent r u) = r^2/2 := by
    have e : (∫ u in (0:ℝ)..r, tent r u) = ∫ u in (0:ℝ)..r, r-u := by
      apply intervalIntegral.integral_congr
      rw [uIcc_of_le hr.1]
      intro x hx
      exact (show tent r x = r-x by rw [tent,abs_of_nonneg hx.1,max_eq_left (sub_nonneg.mpr hx.2)])
    rw [e,intervalIntegral.integral_sub (continuous_const.intervalIntegrable _ _)
      ((show Continuous (fun x : ℝ => x) from continuous_id).intervalIntegrable _ _),intervalIntegral.integral_const,integral_id,smul_eq_mul]
    ring
  have neg : (∫ u in (-r)..0, tent r u) = r^2/2 := by
    have e := intervalIntegral.integral_comp_neg (a := 0) (b := r) (tent r)
    simp only [neg_zero,tent,abs_neg] at e
    exact e.symm.trans pos
  unfold box
  rw [trim,← small,integral_Icc_eq_integral_Ioc,← intervalIntegral.integral_of_le
    (show -r ≤ r by linarith [hr.1]),← intervalIntegral.integral_add_adjacent_intervals
    (h.intervalIntegrable (-r) 0) (h.intervalIntegrable 0 r),neg,pos]
  ring

lemma area (hx : good μ X) : (∫ u, H μ X u ∂box) = energy μ X := by
  have e := integral_integral_swap (prodInt hx box 1)
  simp only [one_mul] at e
  unfold H energy
  rw [← e]
  apply integral_congr_ae
  filter_upwards [hx.2] with ω h
  exact triangle h

lemma pair {r : ℝ} (hr : 0 ≤ r) (s : ℝ) :
    (∫ z, |r+s*z| ∂N) = (∫ z, |s*z| ∂N) + ∫ z, tent r (s*z) ∂N := by
  have i : Integrable (fun z : ℝ => s*z) N := normalInt.const_mul s
  have ip : Integrable (fun z : ℝ => |r+s*z|) N := ((integrable_const r).add i).abs
  have im : Integrable (fun z : ℝ => |r-s*z|) N := ((integrable_const r).sub i).abs
  have sym : (∫ z, |r-s*z| ∂N) = ∫ z, |r+s*z| ∂N := by
    have law : Measure.map (fun z : ℝ => (-1:ℝ)*z) N = N := by
      rw [gaussianReal_map_const_mul]
      simp [N]
    have mc : Continuous (fun z : ℝ => |r+s*z|) := by fun_prop
    have e := integral_map (μ := N) (measurable_id.const_mul (-1:ℝ)).aemeasurable
      mc.aestronglyMeasurable
    simp only [id_eq] at e
    rw [law] at e
    simpa only [neg_one_mul,mul_neg,← sub_eq_add_neg] using e.symm
  have e : (∫ z, (|r+s*z|+|r-s*z|)/2 - |s*z| ∂N) = ∫ z, tent r (s*z) ∂N := by
    exact integral_congr_ae (Eventually.of_forall fun z => symmRisk r (s*z) hr)
  have isum : Integrable (fun z : ℝ => |r+s*z|+|r-s*z|) N := ip.add im
  have iz : Integrable (fun z : ℝ => |s*z|) N := i.abs
  rw [integral_sub (isum.div_const 2) iz, integral_div, integral_add ip im,sym] at e
  linarith

lemma riskH {M D : Ω → ℝ} (hx : good μ (fun ω => M ω-D ω)) (s : ℝ) :
    risk μ M D s = (∫ z, |s*z| ∂N) + ∫ z, H μ (fun ω => M ω-D ω) (s*z) ∂N := by
  have hi := prodInt hx N s
  unfold risk H
  rw [← integral_integral_swap hi]
  have ic := integrable_const (μ := μ) (∫ z, |s*z| ∂N)
  have e := integral_add ic hi.integral_prod_left
  simp [Measure.real] at e
  rw [← e]
  apply integral_congr_ae
  filter_upwards [hx.2] with ω h
  exact pair h.1 s


def total (J : ℝ → ℝ) (s : ℝ) := ∫ u, J u * weight s |u| ∂box
def coeff (s : ℝ) := (Real.sqrt (2 * Real.pi * s^2))⁻¹
lemma coeffPos {s : ℝ} (hs : 0 < s) : 0 < coeff s := by
  unfold coeff
  positivity

lemma transform {J : ℝ → ℝ} (h : Continuous J) (zero : ∀ u, 6 ≤ |u| → J u = 0)
    {s : ℝ} (hs : 0 < s) :
    (∫ z, J (s*z) ∂N) = coeff s * total J s := by
  let v : NNReal := ⟨s^2,sq_nonneg _⟩
  have hv : v ≠ 0 := by
    intro e
    have he : s^2 = 0 := congrArg (fun x : NNReal => (x:ℝ)) e
    exact hs.ne' (sq_eq_zero_iff.mp he)
  have law : Measure.map (fun z : ℝ => s*z) N = gaussianReal 0 v := by
    rw [gaussianReal_map_const_mul, mul_zero, mul_one]
  have e := integral_map (μ := N) (measurable_id.const_mul s).aemeasurable
    h.aestronglyMeasurable
  simp only [id_eq] at e
  rw [law,integral_gaussianReal_eq_integral_smul hv] at e
  unfold total box
  rw [← e, setIntegral_eq_integral_of_forall_compl_eq_zero, ← integral_const_mul]
  · apply integral_congr_ae
    filter_upwards with x
    simp only [smul_eq_mul,gaussianPDFReal,sub_zero,v,NNReal.coe_mk,weight,sq_abs,coeff]
    ring
  · intro u hu
    rw [zero u (le_of_not_ge (fun a => hu (abs_le.mp a))),zero_mul]

lemma totalNeg {J : ℝ → ℝ} (hc : Continuous J) (ha : (∫ u, J u ∂box) < 0) :
    ∃ b : ℝ, 0 < b ∧ total J b < 0 := by
  have lim : Tendsto (fun n : ℕ => total J n) atTop (𝓝 (∫ u, J u ∂box)) := by
    unfold total
    apply tendsto_integral_of_dominated_convergence (fun u => ‖J u‖)
    · intro n
      exact (show Continuous (fun u => J u * weight n |u|) by unfold weight; fun_prop).aestronglyMeasurable
    · exact hc.norm.integrableOn_Icc
    · intro n
      filter_upwards with u
      have w : weight n |u| ≤ 1 := Real.exp_le_one_iff.mpr
        (div_nonpos_of_nonpos_of_nonneg (neg_nonpos.mpr (sq_nonneg _)) (by positivity))
      rw [norm_mul,Real.norm_eq_abs (weight n |u|),abs_of_pos (show 0 < weight n |u| from Real.exp_pos _)]
      exact mul_le_of_le_one_right (norm_nonneg _) w
    · filter_upwards with u
      have hd : Tendsto (fun n : ℕ => (2:ℝ)*(n:ℝ)^2) atTop atTop :=
        (tendsto_pow_atTop (by decide : 2 ≠ 0) |>.comp tendsto_natCast_atTop_atTop).const_mul_atTop
          (by norm_num : (0:ℝ)<2)
      have ht : Tendsto (fun n : ℕ => -(|u|^2)/(2*(n:ℝ)^2)) atTop (𝓝 0) :=
        tendsto_const_nhds.div_atTop hd
      simpa only [Function.comp_def,Real.exp_zero,mul_one,weight] using (Real.continuous_exp.continuousAt.tendsto.comp ht).const_mul (J u)
  obtain ⟨n,hn,h⟩ := ((eventually_gt_atTop (0:ℕ)).and (lim.eventually (gt_mem_nhds ha))).exists
  exact ⟨n,by exact_mod_cast hn,h⟩


lemma propagate {J : ℝ → ℝ} (hc : Continuous J) (h0 : 0 < J 0)
    {d : ℝ} (hd : 0 < d) (hleft : ∀ u, |u| ≤ d → 0 ≤ J u)
    (hright : ∀ u, d ≤ |u| → J u ≤ 0)
    {s b : ℝ} (hs : 0 < s) (hb : s < b) (hn : total J s ≤ 0) : total J b < 0 := by
  let k := weight b d / weight s d
  have wp (s u : ℝ) : 0 < weight s u := Real.exp_pos _
  have kp : 0 < k := div_pos (wp _ _) (wp _ _)
  have left (u : ℝ) (hu : |u| < d) : weight b |u| < k * weight s |u| :=
    (div_lt_iff₀ (wp _ _)).mp (ratio s b |u| d hs hb (abs_nonneg _) hu)
  have le (u : ℝ) : J u * weight b |u| ≤ k * (J u * weight s |u|) := by
    rw [mul_left_comm k]
    rcases lt_trichotomy |u| d with h|h|h
    · exact mul_le_mul_of_nonneg_left (left u h).le (hleft u h.le)
    · rw [h,show k * weight s d = weight b d from div_mul_cancel₀ _ (wp _ _).ne']
    · exact mul_le_mul_of_nonpos_left ((lt_div_iff₀ (wp s |u|)).mp
        (ratio s b d |u| hs hb hd.le h)).le (hright u h.le)
  refine lt_of_lt_of_le ?_ (mul_nonpos_of_nonneg_of_nonpos kp.le hn)
  unfold total box
  have hl : (-6:ℝ) < 6 := by norm_num
  rw [← integral_const_mul,integral_Icc_eq_integral_Ioc,integral_Icc_eq_integral_Ioc,
    ← intervalIntegral.integral_of_le hl.le,← intervalIntegral.integral_of_le hl.le]
  apply intervalIntegral.integral_lt_integral_of_continuousOn_of_le_of_exists_lt hl
  · unfold weight
    fun_prop
  · unfold weight
    fun_prop
  · exact fun u _ => le u
  · refine ⟨0,by norm_num,?_⟩
    rw [mul_left_comm k]
    exact mul_lt_mul_of_pos_left (left 0 (by simpa using hd)) h0

omit [IsProbabilityMeasure μ] in
lemma sign {J : ℝ → ℝ} (hc : Continuous J) (h0 : 0 < J 0)
    {M : Ω → ℝ} {a c : ℝ} (hm : magnitude μ M) (ha : 0 < a) (ha1 : a < 1)
    (hp : 0 < c) (hi : ∀ u, Integrable (fun ω => hinge (M ω) a c u) μ)
    (he : ∀ u, J u = ∫ ω, hinge (M ω) a c |u| ∂μ) :
    ∃ d : ℝ, 0 < d ∧ (∀ u, |u| ≤ d → 0 ≤ J u) ∧ (∀ u, d ≤ |u| → J u ≤ 0) := by
  let t := (1-a)*c/a
  have ht : 0 < t := div_pos (mul_pos (sub_pos.mpr ha1) hp) ha
  have eq : a*t = (1-a)*c := mul_div_cancel₀ _ ha.ne'
  have dec (u v : ℝ) (hu : |u| ≤ |v|) (hv : |v| ≤ t) : J v ≤ J u := by
    rw [he,he u]
    apply integral_mono_ae (hi _) (hi _)
    filter_upwards [hm.2.1] with ω h
    exact (shape (M ω) a c t h.1 ha ha1 hp eq).1 _ _ (abs_nonneg _) hu hv
  have neg (u : ℝ) (hu : t ≤ |u|) : J u ≤ 0 := by
    rw [he]
    apply integral_nonpos_of_ae
    filter_upwards [hm.2.1] with ω h
    exact (shape (M ω) a c t h.1 ha ha1 hp eq).2 _ hu
  obtain ⟨d,mem,hd⟩ := intermediate_value_Icc' ht.le hc.continuousOn
    (show (0:ℝ) ∈ Icc (J t) (J 0) from ⟨neg t (le_abs_self _),h0.le⟩)
  have dp : 0 < d := lt_of_le_of_ne mem.1 (fun h => h0.ne' (h.symm ▸ hd))
  have ad := abs_of_pos dp
  refine ⟨d,dp,fun u h => hd ▸ dec u d (by rwa [ad]) (by rw [ad]; exact mem.2),?_⟩
  intro u h
  rcases le_total t |u| with e|e
  · exact neg u e
  · exact (dec d u (by rwa [ad]) e).trans hd.le

lemma avgCont (hx : good μ X) : Continuous (fun s : ℝ => ∫ z, H μ X (s*z) ∂N) := by
  have h := hCont hx
  exact continuous_of_dominated
    (fun s => (show Continuous (fun z : ℝ => H μ X (s*z)) by fun_prop).aestronglyMeasurable)
    (fun s => Eventually.of_forall fun z => hBound hx (s*z)) (integrable_const (6:ℝ))
    (Eventually.of_forall fun z => by fun_prop)

end Cross
open Cross

theorem full : Candidate.C005 := by
  intro Ω inst μ prob M c hm
  obtain ⟨branch,non⟩ := branches μ M c hm
  refine ⟨?_,non⟩
  intro hb
  let a := slope μ M c
  obtain ⟨ha,ha1,_,h0,hen⟩ := branch hb
  let L := line M a
  let C := clip M c
  let X := fun ω => M ω - L ω
  let Y := fun ω => M ω - C ω
  have hx : good μ X := by
    refine ⟨hm.1.sub (aemeasurable_const.mul hm.1),?_⟩
    filter_upwards [hm.2.1] with ω h
    exact ⟨sub_nonneg.mpr (mul_le_of_le_one_left h.1 ha1.le),
      (sub_le_self _ (mul_nonneg ha.le h.1)).trans h.2⟩
  have hy : good μ Y := by
    refine ⟨hm.1.sub (hm.1.min aemeasurable_const),?_⟩
    filter_upwards [hm.2.1] with ω h
    exact ⟨sub_nonneg.mpr (min_le_left _ _),
      (sub_le_self _ (le_min h.1 hb.1.le)).trans h.2⟩
  let J := fun u => H μ X u - H μ Y u
  have hc : Continuous J := (hCont hx).sub (hCont hy)
  have gap (s : ℝ) : risk μ M L s - risk μ M C s = ∫ z, J (s*z) ∂N := by
    rw [riskH hx,riskH hy,add_sub_add_left_eq_sub]
    exact (integral_sub (prodInt hx N s).integral_prod_right
      (prodInt hy N s).integral_prod_right).symm
  have j0 : 0 < J 0 := by
    have e := gap 0
    simp [Measure.real] at e
    rw [← e]
    exact sub_pos.mpr h0
  have areaNeg : (∫ u, J u ∂box) < 0 := by
    unfold J
    rw [integral_sub (hCont hx).integrableOn_Icc (hCont hy).integrableOn_Icc,area hx,area hy]
    exact sub_neg.mpr hen
  have repr (s : ℝ) (hs : 0 < s) :
      risk μ M L s - risk μ M C s = coeff s * total J s := by
    rw [gap]
    apply transform hc _ hs
    intro u hu
    simp only [J,hZero hx hu,hZero hy hu,sub_self]
  have hi (u : ℝ) : Integrable (fun ω => hinge (M ω) a c u) μ := by
    have mx : AEMeasurable (fun ω => max (X ω-u) 0) μ :=
      (hx.1.sub aemeasurable_const).max aemeasurable_const
    have my : AEMeasurable (fun ω => max (Y ω-u) 0) μ :=
      (hy.1.sub aemeasurable_const).max aemeasurable_const
    have aux (Z : Ω → ℝ) (hz : good μ Z)
        (m : AEMeasurable (fun ω => max (Z ω-u) 0) μ) :
        Integrable (fun ω => max (Z ω-u) 0) μ := by
      refine (integrable_const (6+|u|)).mono' m.aestronglyMeasurable ?_
      filter_upwards [hz.2] with ω h
      rw [Real.norm_eq_abs,abs_of_nonneg (le_max_right _ _)]
      exact max_le (by linarith [h.2,neg_le_abs u]) (by positivity)
    exact (aux X hx mx).sub (aux Y hy my)
  have he (u : ℝ) : J u = ∫ ω, hinge (M ω) a c |u| ∂μ :=
    (integral_sub (tentInt hx u) (tentInt hy u)).symm
  obtain ⟨d,hd,hl,hr⟩ := Cross.sign hc j0 hm ha ha1 hb.1 hi he
  apply root (risk μ M C) (risk μ M L) _ h0
  · obtain ⟨b,hb',hn⟩ := totalNeg hc areaNeg
    refine ⟨b,hb',sub_neg.mp ?_⟩
    rw [repr b hb']
    exact mul_neg_of_pos_of_neg (coeffPos hb') hn
  · intro s b hs hsb hle
    have hn := sub_nonpos.mpr hle
    rw [repr s hs] at hn
    apply sub_neg.mp
    rw [repr b (hs.trans hsb)]
    exact mul_neg_of_pos_of_neg (coeffPos (hs.trans hsb))
      (propagate hc j0 hd hl hr hs hsb (nonpos_of_mul_nonpos_right hn (coeffPos hs)))
  · have eq : (fun s => risk μ M L s - risk μ M C s) =
        fun s => (∫ z, H μ X (s*z) ∂N) - ∫ z, H μ Y (s*z) ∂N := by
      funext s
      rw [riskH hx,riskH hy,add_sub_add_left_eq_sub]
    rw [eq]
    exact (avgCont hx).sub (avgCont hy)
end Proof
