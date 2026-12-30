import Spec.Targets
import Solution.Stability
import Solution
import Mathlib.Analysis.SpecialFunctions.Integrals
import Mathlib.Analysis.Calculus.Deriv.Basic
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
  refine div_lt_div_of_pos_right ?_ (by positivity)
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


open MeasureTheory Candidate Set
namespace Proof
variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω}
  {M : Ω → ℝ} {c : ℝ}

private theorem moments [IsProbabilityMeasure μ] {f : Ω → ℝ} (hf : AEMeasurable f μ)
    (h : ∀ᵐ ω ∂μ, -6 ≤ f ω ∧ f ω ≤ 6) :
    Integrable f μ ∧ Integrable (fun ω => (f ω)^2) μ := by
  have b : ∀ᵐ ω ∂μ, ‖f ω‖ ≤ (6:ℝ) := by
    filter_upwards [h] with ω hw
    rwa [Real.norm_eq_abs, abs_le]
  have hi : Integrable f μ := (integrable_const (6:ℝ)).mono' hf.aestronglyMeasurable b
  exact ⟨hi, by simpa only [pow_two] using hi.bdd_mul' hf.aestronglyMeasurable b⟩

private theorem posEnergy {f : Ω → ℝ} (hi : Integrable (fun ω => (f ω)^2) μ)
    (hn : ¬ (∀ᵐ ω ∂μ, f ω = 0)) : 0 < energy μ f := by
  unfold energy
  have nn : 0 ≤ (fun ω => (f ω)^2) := fun _ => sq_nonneg _
  refine lt_of_le_of_ne (integral_nonneg nn) ?_
  intro he
  have hz := (integral_eq_zero_iff_of_nonneg nn hi).mp he.symm
  apply hn
  filter_upwards [hz] with ω h
  exact sq_eq_zero_iff.mp h

private theorem notzero (hm : magnitude μ M) : ¬ (∀ᵐ ω ∂μ, M ω = 0) := by
  obtain ⟨_,_,x,y,hx,_,hs,_⟩ := hm
  intro h
  apply (hs x hx).ne'
  refine measure_mono_null ?_ (ae_iff.mp h)
  intro ω hw e
  change |M ω - x| < x at hw
  rw [e, zero_sub, abs_neg, abs_of_pos hx] at hw
  exact (lt_irrefl x hw)

private theorem fixedSupport {a x : ℝ} (ha : a < 1) (hx : 0 < x)
    (hs : supportAt μ M x)
    (eq : ∀ᵐ ω ∂μ, clip M c ω = line M a ω) : a*x = c := by
  by_contra ne
  have hopen : IsOpen {z : ℝ | 0 < z ∧ a*z ≠ c} :=
    (isOpen_lt continuous_const continuous_id).inter
      (isOpen_ne_fun (continuous_const.mul continuous_id) continuous_const)
  obtain ⟨ε,hε,he⟩ := Metric.isOpen_iff.mp hopen x ⟨hx,ne⟩
  apply (hs ε hε).ne'
  refine measure_mono_null ?_ (ae_iff.mp eq)
  intro ω hw e
  have h : 0 < M ω ∧ a*M ω ≠ c := he (show M ω ∈ Metric.ball x ε by
    rwa [Metric.mem_ball, Real.dist_eq])
  change min (M ω) c = a*M ω at e
  rcases le_total (M ω) c with l|l
  · rw [min_eq_left l] at e
    nlinarith [mul_pos (sub_pos.mpr ha) h.1]
  · rw [min_eq_right l] at e
    exact h.2 e.symm

private theorem zeroRisk (μ : Measure Ω) (M d : Ω → ℝ) :
    risk μ M d 0 = ∫ ω, |M ω - d ω| ∂μ := by
  simp [risk]

theorem branches : Candidate.C005Branches := by
  intro Ω inst μ prob M c hm
  have meas := hm.1
  have bounds := hm.2.1
  obtain ⟨iM,iM2⟩ := moments meas (by
    filter_upwards [bounds] with ω h
    exact ⟨by linarith [h.1], h.2⟩)
  have em := posEnergy iM2 (notzero hm)
  let C := clip M c
  let a := Candidate.slope μ M c
  let L := line M a
  constructor
  · intro hb
    have hc := hb.1
    have hc6 : c ≤ 6 := by
      by_contra! h
      apply hb.2.ne'
      refine measure_mono_null ?_ (ae_iff.mp bounds)
      intro ω hw hw'
      exact (not_lt_of_ge (hw'.2.trans h.le)) hw
    have mc : AEMeasurable C μ := meas.min aemeasurable_const
    have bc : ∀ᵐ ω ∂μ, 0 ≤ C ω ∧ C ω ≤ 6 := by
      filter_upwards [bounds] with ω h
      exact ⟨le_min h.1 hc.le, (min_le_left _ _).trans h.2⟩
    obtain ⟨iC,iC2⟩ := moments mc (by
      filter_upwards [bc] with ω h
      exact ⟨by linarith [h.1],h.2⟩)
    have ec : 0 < energy μ C := by
      apply posEnergy iC2
      intro h
      apply hb.2.ne'
      refine measure_mono_null ?_ (ae_iff.mp h)
      intro ω hw e
      change min (M ω) c = 0 at e
      rw [min_eq_right (le_of_lt hw)] at e
      exact hc.ne' e
    have order : (fun ω => (C ω)^2) ≤ᵐ[μ] (fun ω => (M ω)^2) := by
      filter_upwards [bc] with ω h
      have t : C ω ≤ M ω := min_le_left _ _
      exact pow_le_pow_left₀ h.1 t 2
    have strict : energy μ C < energy μ M := by
      refine lt_of_le_of_ne (integral_mono_ae iC2 iM2 order) ?_
      intro e
      have eq := (integral_eq_iff_of_ae_le iC2 iM2 order).mp e
      apply hb.2.ne'
      refine measure_mono_null ?_ (ae_iff.mp eq)
      intro ω hw r
      change c < M ω at hw
      change (min (M ω) c)^2 = (M ω)^2 at r
      rw [min_eq_right hw.le] at r
      nlinarith
    have ha : 0 < a := Real.sqrt_pos.2 (div_pos ec em)
    have sq : a^2 = energy μ C / energy μ M := Real.sq_sqrt (div_pos ec em).le
    have ha1 : a < 1 := by
      have h := (div_lt_one em).mpr strict
      nlinarith
    have same : energy μ L = energy μ C := by
      change (∫ ω, (a*M ω)^2 ∂μ) = _
      simp_rw [mul_pow]
      rw [integral_const_mul, sq]
      exact div_mul_cancel₀ _ em.ne'
    have ml : AEMeasurable L μ := aemeasurable_const.mul meas
    have bl : ∀ᵐ ω ∂μ, 0 ≤ L ω ∧ L ω ≤ 6 := by
      filter_upwards [bounds] with ω h
      exact ⟨mul_nonneg ha.le h.1, (mul_le_of_le_one_left h.1 ha1.le).trans h.2⟩
    obtain ⟨iL,iL2⟩ := moments ml (by
      filter_upwards [bl] with ω h
      exact ⟨by linarith [h.1],h.2⟩)
    have gap := (moments (ml.sub mc) (by
      filter_upwards [bl,bc] with ω h k
      constructor <;> linarith [h.1,h.2,k.1,k.2])).2
    have gp : 0 < energy μ (fun ω => L ω - C ω) := by
      apply posEnergy gap
      intro e
      have eq : ∀ᵐ ω ∂μ, clip M c ω = line M a ω := by
        filter_upwards [e] with ω r
        exact (sub_eq_zero.mp r).symm
      obtain ⟨x,y,hx,hxy,sx,sy⟩ := hm.2.2
      exact (mul_lt_mul_of_pos_left hxy ha).ne
        ((fixedSupport ha1 hx sx eq).trans (fixedSupport ha1 (hx.trans hxy) sy eq).symm)
    refine ⟨ha,ha1,same,?_,?_⟩
    · have bound := c039 μ M L c meas ml bounds bl hc hc6 same.le
      have h := lt_of_lt_of_le (div_pos gp (by linarith : 0 < 2*c)) bound
      have ir : Integrable (fun ω => |M ω-L ω|) μ := (iM.sub iL).abs
      have ic : Integrable (fun ω => |M ω-min (M ω) c|) μ := (iM.sub iC).abs
      rw [integral_sub ir ic] at h
      rw [zeroRisk,zeroRisk]
      exact sub_pos.mp h
    · have rc := (moments (meas.sub mc) (by
        filter_upwards [bounds,bc] with ω h k
        constructor <;> linarith [h.1,h.2,k.1,k.2])).2
      have rl := (moments (meas.sub ml) (by
        filter_upwards [bounds,bl] with ω h k
        constructor <;> linarith [h.1,h.2,k.1,k.2])).2
      have algebra : (∫ ω, a*((M ω-C ω)^2-(M ω-L ω)^2) ∂μ) =
          ∫ ω, (L ω-C ω)^2 + (a-1)*((C ω)^2-(L ω)^2) ∂μ := by
        apply integral_congr_ae
        filter_upwards with ω
        dsimp [L,line]
        ring
      have diff : Integrable (fun ω => (C ω)^2-(L ω)^2) μ := iC2.sub iL2
      rw [integral_const_mul, integral_sub rc rl, integral_add gap (diff.const_mul _),
        integral_const_mul, integral_sub iC2 iL2] at algebra
      change a * (energy μ (fun ω => M ω-C ω) - energy μ (fun ω => M ω-L ω)) =
        energy μ (fun ω => L ω-C ω) + (a-1)*(energy μ C-energy μ L) at algebra
      rw [same, sub_self, mul_zero, add_zero] at algebra
      exact sub_pos.mp (pos_of_mul_pos_right (algebra.symm ▸ gp) ha.le)
  · intro h
    have eq : ∀ᵐ ω ∂μ, clip M c ω = M ω := by
      filter_upwards [h] with ω t
      exact min_eq_left t
    have same : energy μ (clip M c) = energy μ M := by
      apply integral_congr_ae
      filter_upwards [eq] with ω e
      rw [e]
    have one : Candidate.slope μ M c = 1 := by
      rw [Candidate.slope,same,div_self em.ne',Real.sqrt_one]
    refine ⟨one,?_,?_⟩
    · rw [one]
      simpa [line] using eq
    · intro s _
      rw [one]
      apply integral_congr_ae
      filter_upwards [eq] with ω e
      simp only [e,line,one_mul]
end Proof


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
open MeasureTheory ProbabilityTheory GaussianCost Filter Set Steps
open scoped Topology
noncomputable section
namespace Proof
open Cross

lemma evenLoss (s r : ℝ) : loss s (-r) = loss s r := by
  have law : Measure.map (fun z : ℝ => (-1:ℝ)*z) N = N := by
    rw [gaussianReal_map_const_mul]
    simp [N]
  have mc : Continuous (fun z : ℝ => |r+s*z|) := by fun_prop
  have e := integral_map (μ := N) (measurable_id.const_mul (-1:ℝ)).aemeasurable
    mc.aestronglyMeasurable
  simp only [id_eq] at e
  rw [law] at e
  refine Eq.trans ?_ e.symm
  apply integral_congr_ae
  filter_upwards with z
  rw [← abs_neg (-r+s*z)]
  congr 1
  ring

lemma absLoss (s r : ℝ) : loss s r = loss s |r| := by
  rcases le_total 0 r with h|h
  · rw [abs_of_nonneg h]
  · rw [abs_of_nonpos h,evenLoss]

lemma sandwich {s : ℝ} (hs : 0 < s) (r : ℝ) (hr : |r| ≤ 6) :
    coeff s*r^2*weight s r ≤ loss s r-loss s 0 ∧
    loss s r-loss s 0 ≤ coeff s*r^2 := by
  have h := tentCont |r|
  have i : Integrable (tent |r|) box := h.integrableOn_Icc
  have w : Continuous (fun u => tent |r| u * weight s |u|) := by unfold weight; fun_prop
  have iw : Integrable (fun u => tent |r| u * weight s |u|) box := w.integrableOn_Icc
  have ar : (∫ u, tent |r| u ∂box) = r^2 :=
    (triangle ⟨abs_nonneg r,hr⟩).trans (sq_abs _)
  have eq : loss s r-loss s 0 = coeff s * total (tent |r|) s := by
    rw [absLoss s r,loss,loss]
    simp only [zero_add]
    rw [pair (abs_nonneg r) s,add_sub_cancel_left]
    exact transform h (fun u hu => max_eq_right (sub_nonpos.mpr (hr.trans hu))) hs
  rw [eq,mul_assoc]
  constructor
  · apply mul_le_mul_of_nonneg_left _ (coeffPos hs).le
    rw [← ar,← integral_mul_const]
    apply integral_mono (i.mul_const _) iw
    intro u
    change tent |r| u * weight s r ≤ tent |r| u * weight s |u|
    rcases le_total |u| |r| with hu|hu
    · apply mul_le_mul_of_nonneg_left _ (le_max_right _ _)
      apply Real.exp_le_exp.mpr
      apply div_le_div_of_nonneg_right _ (by positivity)
      nlinarith [sq_abs r,abs_nonneg u]
    · rw [show tent |r| u = 0 from max_eq_right (sub_nonpos.mpr hu),zero_mul,zero_mul]
  · apply mul_le_mul_of_nonneg_left _ (coeffPos hs).le
    rw [← ar]
    apply integral_mono iw i
    intro u
    exact mul_le_of_le_one_right (le_max_right _ _)
      (Real.exp_le_one_iff.mpr (div_nonpos_of_nonpos_of_nonneg
        (neg_nonpos.mpr (sq_nonneg _)) (by positivity)))

lemma atTail (s : ℝ) :
    Tendsto (fun r => loss s r-|r|) (comap (fun r : ℝ => |r|) atTop) (𝓝 0) := by
  let f := fun r z : ℝ => max (|s*z|-r) 0
  have i : Integrable (fun z : ℝ => |s*z|) N := (normalInt.const_mul s).abs
  have lim : Tendsto (fun r => ∫ z, f r z ∂N) atTop (𝓝 (∫ _ : ℝ, (0:ℝ) ∂N)) := by
    apply tendsto_integral_filter_of_dominated_convergence (fun z => |s*z|)
    · exact Eventually.of_forall fun r =>
        (show Continuous (f r) by unfold f; fun_prop).aestronglyMeasurable
    · filter_upwards [eventually_ge_atTop (0:ℝ)] with r hr
      filter_upwards with z
      unfold f
      rw [Real.norm_eq_abs,abs_of_nonneg (le_max_right _ _)]
      exact max_le (sub_le_self _ hr) (abs_nonneg _)
    · exact i
    · filter_upwards with z
      apply tendsto_const_nhds.congr'
      filter_upwards [eventually_ge_atTop |s*z|] with r hr
      exact (max_eq_right (sub_nonpos.mpr hr)).symm
  simp only [integral_zero] at lim
  have ha : Tendsto (fun r : ℝ => |r|) (comap (fun r : ℝ => |r|) atTop) atTop :=
    tendsto_comap
  apply (lim.comp ha).congr'
  filter_upwards with r
  rw [Function.comp_apply,absLoss s r,loss,pair (abs_nonneg r)]
  have it : Integrable (fun z => tent |r| (s*z)) N := by
    refine (integrable_const |r|).mono'
      (show Continuous (fun z => tent |r| (s*z)) by unfold tent; fun_prop).aestronglyMeasurable ?_
    filter_upwards with z
    rw [Real.norm_eq_abs,abs_of_nonneg (show 0 ≤ tent |r| (s*z) from le_max_right _ _)]
    exact max_le (sub_le_self _ (abs_nonneg _)) (abs_nonneg _)
  have cr : (∫ _ : ℝ, |r| ∂N) = |r| := by simp [Measure.real]
  have isum : Integrable (fun z => |s*z| + tent |r| (s*z)) N := i.add it
  have sub := integral_sub isum (integrable_const |r|)
  rw [cr] at sub
  rw [← integral_add i it,← sub]
  apply integral_congr_ae
  filter_upwards with z
  unfold f tent
  rcases le_total |r| |s*z| with h|h
  · rw [max_eq_left (sub_nonneg.mpr h),max_eq_right (sub_nonpos.mpr h)]
    ring
  · rw [max_eq_right (sub_nonpos.mpr h),max_eq_left (sub_nonneg.mpr h)]
    ring

theorem gaussianCost : GaussianCost.C056 := by
  intro s hs
  refine ⟨evenLoss s,sandwich hs,?_,atTail s⟩
  have h : Continuous (fun r => coeff s * weight s r) := by unfold weight; fun_prop
  have hl : Tendsto (fun r => coeff s * weight s r) (𝓝[≠] (0:ℝ)) (𝓝 (coeff s)) := by
    simpa [weight] using ((h.continuousAt (x := 0)).continuousWithinAt
      (s := ({0} : Set ℝ)ᶜ)).tendsto
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' hl tendsto_const_nhds ?_ ?_
  · filter_upwards [self_mem_nhdsWithin,mem_nhdsWithin_of_mem_nhds
      (show Ioo (-6:ℝ) 6 ∈ 𝓝 0 from Ioo_mem_nhds (by norm_num) (by norm_num))] with r hr h6
    have ne : r ≠ 0 := hr
    apply (le_div_iff₀ (sq_pos_of_ne_zero ne)).mpr
    rw [mul_right_comm]
    exact (sandwich hs r (abs_le.mpr ⟨h6.1.le,h6.2.le⟩)).1
  · filter_upwards [self_mem_nhdsWithin,mem_nhdsWithin_of_mem_nhds
      (show Ioo (-6:ℝ) 6 ∈ 𝓝 0 from Ioo_mem_nhds (by norm_num) (by norm_num))] with r hr h6
    have ne : r ≠ 0 := hr
    exact (div_le_iff₀ (sq_pos_of_ne_zero ne)).mpr
      (sandwich hs r (abs_le.mpr ⟨h6.1.le,h6.2.le⟩)).2
end Proof

example : GaussianCost.C056 := Proof.gaussianCost
#print axioms Proof.gaussianCost
