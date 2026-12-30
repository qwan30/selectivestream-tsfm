import Spec.Targets
import Solution.Stability
import Solution
import Mathlib.Analysis.SpecialFunctions.Integrals
import Mathlib.Analysis.Calculus.Deriv.Basic
open MeasureTheory Set
noncomputable section
namespace Decisions
variable {Ω : Type} [MeasurableSpace Ω]

def gain (μ : Measure Ω) (A d : Ω → ℝ) :=
  ∫ ω, |A ω| - |A ω - d ω| ∂μ
def uniformPrice (W d : ℝ) :=
  (∫ u in (-W)..W, |u-d| - |u|) / (2*W)
def price (μ : Measure Ω) (d : Ω → ℝ) (W : ℝ) :=
  ∫ ω, uniformPrice W (d ω) ∂μ
def directed (A : Ω → ℝ) (a : ℝ) (ω : Ω) :=
  if 0 ≤ A ω then a else -a

def C001 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (A : Ω → ℝ) (h : ℝ), AEMeasurable A μ → 0 ≤ h →
    (∀ (W : ℝ) (d : Ω → ℝ), 0 < W → AEMeasurable d μ →
       (∀ᵐ ω ∂μ, |d ω| ≤ W) → price μ d W ≤ h →
       gain μ A d ≤ Real.sqrt (2*W*h)) ∧
    ((∀ᵐ ω ∂μ, 2 ≤ |A ω|) → h ≤ 1/3 →
      let d := directed A (Real.sqrt (12*h))
      (∀ᵐ ω ∂μ, |d ω| ≤ 6) ∧ price μ d 6 = h ∧ gain μ A d = Real.sqrt (12*h))

def pairGain (a b : ℝ) :=
  (1/10 - |1/10-a| + 2 - |2-b|)/2

def C002 : Prop :=
  (∀ (ρ : Measure ℝ) [IsProbabilityMeasure ρ], (∀ᵐ d ∂ρ, |d| ≤ 6) →
    (∫ d, pairGain d d ∂ρ) ≤ 1/10) ∧
  (let a := Real.sqrt (6/10)
   pairGain a a = 1/10 ∧ uniformPrice 6 a = 1/20) ∧
  (let b := Real.sqrt (119/100)
   pairGain (1/10) b = (1/10+b)/2 ∧ 1/10 < pairGain (1/10) b ∧
   (uniformPrice 6 (1/10) + uniformPrice 6 b)/2 = 1/20)

def F (ν : Measure ℝ) (x : ℝ) := (ν (Iic x)).toReal
def phi (ν : Measure ℝ) (d : ℝ) := ∫ u, |u-d| - |u| ∂ν
def novel (ν : Measure ℝ) :=
  Measure.map (fun x : ℝ => -x) ν = ν ∧ Integrable id ν ∧ Continuous (F ν)
def total (μ : Measure Ω) (ν : Measure ℝ) (d : Ω → ℝ) := ∫ ω, phi ν (d ω) ∂μ

def C003 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (ν : Measure ℝ) [IsProbabilityMeasure ν] (M : Ω → ℝ) (h : ℝ),
    novel ν → Integrable M μ → (∀ᵐ ω ∂μ, 0 ≤ M ω) → 0 ≤ h →
    (∀ d : ℝ, 0 ≤ d → phi ν d = ∫ t in (0:ℝ)..d, 2*F ν t-1) ∧
    ∃ D : Ω → ℝ, AEMeasurable D μ ∧ total μ ν D ≤ h ∧
      (total μ ν M ≤ h → D = M) ∧
      (h < total μ ν M → ∃ c : ℝ, 0 ≤ c ∧ D = (fun ω => min (M ω) c) ∧
        total μ ν D = h ∧ (h = 0 → phi ν c = 0 ∧ ∀ t > c, 0 < phi ν t)) ∧
      ∀ d : Ω → ℝ, Integrable d μ → total μ ν d ≤ h → gain μ M d ≤ gain μ M D

def obj (ρ ν : Measure ℝ) (w d : ℝ) :=
  (∫ m, |m-d| ∂ρ) + w*phi ν d

def C004 : Prop :=
  ∀ (ρ ν : Measure ℝ) [IsProbabilityMeasure ρ] [IsProbabilityMeasure ν]
    (w d : ℝ), novel ν → Integrable id ρ → 0 ≤ w → 0 < d →
    DifferentiableAt ℝ (obj ρ ν w) d →
    (∃ ε : ℝ, 0 < ε ∧ ∀ x : ℝ, |x-d| < ε → obj ρ ν w d ≤ obj ρ ν w x) →
    2*F ρ d-1 + w*(2*F ν d-1) = 0

def C014 : Prop :=
  ∀ {X : Type} [MeasurableSpace X] (P Q : Measure X) [IsProbabilityMeasure P]
    [IsProbabilityMeasure Q] (choose : X → ℝ) (a b : ℝ),
    P = Q → AEMeasurable choose P → (∀ᵐ x ∂P, choose x ∈ Icc (0:ℝ) 1) →
    0 < a → 0 < b →
    (∫ x, choose x ∂P) = (∫ x, choose x ∂Q) ∧
    0 < a*b/(a+b) ∧ a*b/(a+b) ≤
      max (∫ x, (1-choose x)*a ∂P) (∫ x, choose x*b ∂Q)

def steps (μ : Measure Ω) (d : Ω → ℝ) (K : ℕ) :=
  AEMeasurable d μ ∧ (∀ᵐ ω ∂μ, d ω ∈ Icc (0:ℝ) 6) ∧
    ∃ v : Fin K → ℝ, ∀ᵐ ω ∂μ, ∃ i, d ω = v i

def C015 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (M : Ω → ℝ) (c L : ℝ) (K : ℕ),
    0 < c → c < L → L ≤ 6 → 1 ≤ K → AEMeasurable M μ →
    Measure.map M μ = (ENNReal.ofReal L)⁻¹ • volume.restrict (Icc 0 L) →
    let C := fun ω => min (M ω) c
    (∀ d : Ω → ℝ, steps μ d K → price μ d 6 ≤ price μ C 6 →
      let gap := gain μ M C - gain μ M d
      let bound := (∫ ω, (d ω-C ω)^2 ∂μ)/(2*c)
      bound ≤ gap ∧ c^2/(24*L*(K:ℝ)^2) ≤ bound ∧ c^2/(32*L*(K:ℝ)) ≤ gap) ∧
    (2 ≤ K → ∃ d : Ω → ℝ, steps μ d K ∧ price μ d 6 ≤ price μ C 6 ∧
      gain μ M C - gain μ M d ≤ c/((K:ℝ)-1))
end Decisions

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

open MeasureTheory Set Decisions
noncomputable section
namespace Posterior
def leftF (ρ : Measure ℝ) (d : ℝ) := ρ.real (Iio d)
def right (ρ ν : Measure ℝ) (w d : ℝ) := 2*F ρ d-1 + w*(2*F ν d-1)
def left (ρ ν : Measure ℝ) (w d : ℝ) := 2*leftF ρ d-1 + w*(2*F ν d-1)
def C004 : Prop :=
  Decisions.C004 ∧
  ∀ (ρ ν : Measure ℝ) [IsProbabilityMeasure ρ] [IsProbabilityMeasure ν]
    (w d l b : ℝ), novel ν → Integrable id ρ → 0 ≤ w → d ∈ Icc l b →
    ((∀ x ∈ Icc l b, obj ρ ν w d ≤ obj ρ ν w x) ↔
      (l < d → left ρ ν w d ≤ 0) ∧ (d < b → 0 ≤ right ρ ν w d))

def C063 : Prop :=
  ∀ {I : Type} [MeasurableSpace I] (μ : Measure I) [IsProbabilityMeasure μ]
    (ρ : I → Measure ℝ) [∀ i, IsProbabilityMeasure (ρ i)] (ν : Measure ℝ)
    [IsProbabilityMeasure ν] (w h : ℝ) (d : I → ℝ),
    novel ν → 0 ≤ w → AEMeasurable d μ → (∀ᵐ i ∂μ, d i ∈ Icc (0:ℝ) 2) →
    (∀ᵐ i ∂μ, Integrable id (ρ i) ∧ Continuous (F (ρ i))) →
    (∀ᵐ i ∂μ, (0 < d i → right (ρ i) ν w (d i) ≤ 0) ∧
      (d i < 2 → 0 ≤ right (ρ i) ν w (d i))) →
    let R := fun (e : I → ℝ) i => ∫ y, |y-e i| ∂ρ i
    Integrable (R d) μ → total μ ν d = h →
    (∀ᵐ i ∂μ, ∀ x ∈ Icc (0:ℝ) 2, obj (ρ i) ν w (d i) ≤ obj (ρ i) ν w x) ∧
    ∀ e : I → ℝ, AEMeasurable e μ → (∀ᵐ i ∂μ, e i ∈ Icc (0:ℝ) 2) →
      Integrable (R e) μ → total μ ν e ≤ h → (∫ i, R d i ∂μ) ≤ ∫ i, R e i ∂μ

def C042 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (ν : Measure ℝ) [IsProbabilityMeasure ν] (M : Ω → ℝ) (h : ℝ),
    novel ν → Integrable M μ → (∀ᵐ x ∂μ, 0 ≤ M x) → 0 ≤ h →
    (∃ z : ℝ, 0 ≤ z ∧ phi ν z = 0 ∧ (∀ t > z, 0 < phi ν t) ∧
      total μ ν (fun x => min (M x) z) = 0) ∧
    (0 < h → h < total μ ν M →
      ∃ c : ℝ, 0 < c ∧ 0 < 2*F ν c-1 ∧ total μ ν (fun x => min (M x) c) = h) ∧
    (total μ ν M ≤ h → ∀ d : Ω → ℝ, Integrable d μ → gain μ M d ≤ gain μ M M)

def capped : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (ν : Measure ℝ) [IsProbabilityMeasure ν] (M : Ω → ℝ) (h B : ℝ),
    novel ν → Integrable M μ → (∀ᵐ x ∂μ, 0 ≤ M x) → 0 ≤ h → 0 ≤ B →
    let m := fun x => min (M x) B
    ∃ D : Ω → ℝ, AEMeasurable D μ ∧ (∀ᵐ x ∂μ, D x ∈ Icc 0 (m x)) ∧
      total μ ν D ≤ h ∧ (total μ ν m ≤ h → D = m) ∧
      (h < total μ ν m → ∃ c : ℝ, 0 ≤ c ∧ D = (fun x => min (m x) c) ∧ total μ ν D = h) ∧
      ∀ d : Ω → ℝ, Integrable d μ → (∀ᵐ x ∂μ, |d x| ≤ B) →
        total μ ν d ≤ h → gain μ M d ≤ gain μ M D
end Posterior
noncomputable section
open MeasureTheory Decisions Posterior Set Filter
open scoped Topology
namespace Proof
namespace Price
variable {ρ ν : Measure ℝ} [IsProbabilityMeasure ρ] [IsProbabilityMeasure ν]
def loss (ρ : Measure ℝ) (x : ℝ) := ∫ u, |u-x| ∂ρ
def sig (E : Set ℝ) (u : ℝ) := E.indicator (fun _ => (2:ℝ)) u - 1

lemma intLoss (h : Integrable id ρ) (x : ℝ) : Integrable (fun u => |u-x|) ρ :=
  (h.sub (integrable_const x)).abs

lemma sigInt {E : Set ℝ} (h : MeasurableSet E) : Integrable (sig E) ρ :=
  ((integrable_const (2:ℝ)).indicator h).sub (integrable_const _)

lemma sigMean {E : Set ℝ} (h : MeasurableSet E) :
    (∫ u, sig E u ∂ρ) = 2*ρ.real E-1 := by
  unfold sig
  rw [integral_sub ((integrable_const (2:ℝ)).indicator h) (integrable_const _),
    integral_indicator h,setIntegral_const,smul_eq_mul,mul_comm]
  simp [Measure.real]

lemma chord (h : Integrable id ρ) {E : Set ℝ} (he : MeasurableSet E)
    {d : ℝ} (hl : Iio d ⊆ E) (hr : E ⊆ Iic d) (x : ℝ) :
    (2*ρ.real E-1)*(x-d) ≤ loss ρ x-loss ρ d := by
  unfold loss
  rw [← sigMean he,← integral_mul_const,← integral_sub (intLoss h x) (intLoss h d)]
  apply integral_mono ((sigInt he).mul_const _) ((intLoss h x).sub (intLoss h d))
  intro u
  change sig E u*(x-d) ≤ |u-x|-|u-d|
  unfold sig
  by_cases hu : u ∈ E
  · rw [indicator_of_mem hu,abs_of_nonpos (sub_nonpos.mpr (show u ≤ d from hr hu))]
    linarith [neg_le_abs (u-x)]
  · have hdu : d ≤ u := le_of_not_gt fun t => hu (hl t)
    rw [indicator_of_not_mem hu,abs_of_nonneg (sub_nonneg.mpr hdu)]
    linarith [le_abs_self (u-x)]

lemma side (h : Integrable id ρ) {E : Set ℝ} (he : MeasurableSet E)
    (d : ℝ) (l : Filter ℝ) [l.IsCountablyGenerated] (hne : ∀ᶠ x in l, x ≠ d)
    (hp : ∀ u ∈ E, u ≤ d ∧ ∀ᶠ x in l, u ≤ x)
    (hn : ∀ u ∉ E, d ≤ u ∧ ∀ᶠ x in l, x ≤ u) :
    Tendsto (slope (loss ρ) d) l (𝓝 (2*ρ.real E-1)) := by
  let f := fun x u : ℝ => (|u-x|-|u-d|)/(x-d)
  have i (x : ℝ) : Integrable (f x) ρ := ((intLoss h x).sub (intLoss h d)).div_const _
  have e : slope (loss ρ) d = fun x => ∫ u, f x u ∂ρ := by
    funext x
    unfold loss f
    rw [slope_def_field,integral_div,integral_sub (intLoss h x) (intLoss h d)]
  rw [e,← sigMean he]
  apply tendsto_integral_filter_of_dominated_convergence (fun _ => (1:ℝ))
  · exact Eventually.of_forall fun x => (i x).aestronglyMeasurable
  · filter_upwards [hne] with x hx
    filter_upwards with u
    unfold f
    rw [Real.norm_eq_abs,abs_div,div_le_iff₀ (abs_pos.mpr (sub_ne_zero.mpr hx)),one_mul]
    have a := abs_abs_sub_abs_le_abs_sub (u-x) (u-d)
    rwa [show u-x-(u-d) = -(x-d) by ring,abs_neg] at a
  · exact integrable_const _
  · filter_upwards with u
    apply tendsto_const_nhds.congr'
    by_cases hu : u ∈ E
    · obtain ⟨a,b⟩ := hp u hu
      filter_upwards [hne,b] with x hx hux
      unfold f sig
      rw [indicator_of_mem hu,abs_of_nonpos (sub_nonpos.mpr hux),
        abs_of_nonpos (sub_nonpos.mpr a),eq_div_iff (sub_ne_zero.mpr hx)]
      ring
    · obtain ⟨a,b⟩ := hn u hu
      filter_upwards [hne,b] with x hx hxu
      unfold f sig
      rw [indicator_of_not_mem hu,abs_of_nonneg (sub_nonneg.mpr hxu),
        abs_of_nonneg (sub_nonneg.mpr a),eq_div_iff (sub_ne_zero.mpr hx)]
      ring

lemma rightSlope (h : Integrable id ρ) (d : ℝ) :
    Tendsto (slope (loss ρ) d) (𝓝[>] d) (𝓝 (2*F ρ d-1)) := by
  apply side h (measurableSet_Iic (a := d))
  · exact (show ∀ᶠ x in 𝓝[>] d, d < x from self_mem_nhdsWithin).mono fun _ hx => ne_of_gt hx
  · intro u hu
    exact ⟨hu,(show ∀ᶠ x in 𝓝[>] d, d < x from self_mem_nhdsWithin).mono fun _ hx => le_trans hu (le_of_lt hx)⟩
  · intro u hu
    have e : d < u := lt_of_not_ge hu
    exact ⟨e.le,mem_nhdsWithin_of_mem_nhds (ge_mem_nhds e)⟩

lemma leftSlope (h : Integrable id ρ) (d : ℝ) :
    Tendsto (slope (loss ρ) d) (𝓝[<] d) (𝓝 (2*leftF ρ d-1)) := by
  apply side h (measurableSet_Iio (a := d))
  · exact (show ∀ᶠ x in 𝓝[<] d, x < d from self_mem_nhdsWithin).mono fun _ hx => ne_of_lt hx
  · intro u hu
    have e : u < d := hu
    exact ⟨e.le,mem_nhdsWithin_of_mem_nhds (le_mem_nhds e)⟩
  · intro u hu
    have e : d ≤ u := le_of_not_gt hu
    exact ⟨e,(show ∀ᶠ x in 𝓝[<] d, x < d from self_mem_nhdsWithin).mono fun _ hx => le_trans (le_of_lt hx) e⟩

lemma noJump (h : Continuous (F ρ)) (d : ℝ) : leftF ρ d = F ρ d := by
  apply le_antisymm (measureReal_mono Iio_subset_Iic_self)
  apply le_of_tendsto (h.continuousAt.continuousWithinAt (s := Iio d)).tendsto
  filter_upwards [self_mem_nhdsWithin] with x hx
  exact measureReal_mono (Iic_subset_Iio.mpr hx)

lemma derivLoss (h : Integrable id ρ) (hc : Continuous (F ρ)) (d : ℝ) :
    HasDerivAt (loss ρ) (2*F ρ d-1) d := by
  rw [hasDerivAt_iff_tendsto_slope,← nhdsLT_sup_nhdsGT]
  exact (show Tendsto (slope (loss ρ) d) (𝓝[<] d) (𝓝 (2*F ρ d-1)) by
    rw [← noJump hc d]; exact leftSlope h d).sup (rightSlope h d)

lemma priceEq (h : Integrable id ν) (d : ℝ) :
    phi ν d = loss ν d-loss ν 0 := by
  unfold phi loss
  simp only [sub_zero]
  exact integral_sub (intLoss h d) (show Integrable (fun x : ℝ => |x|) ν from h.abs)

lemma derivPrice (h : novel ν) (d : ℝ) :
    HasDerivAt (phi ν) (2*F ν d-1) d := by
  rw [show phi ν = fun x => loss ν x-loss ν 0 from funext (priceEq h.2.1)]
  exact (derivLoss h.2.1 h.2.2 d).sub_const _
end Price
end Proof


namespace Proof
open Price
variable {ρ ν : Measure ℝ} [IsProbabilityMeasure ρ] [IsProbabilityMeasure ν]

lemma objSides (h : Integrable id ρ) (n : novel ν) (w d : ℝ) :
    Tendsto (slope (obj ρ ν w) d) (𝓝[<] d) (𝓝 (left ρ ν w d)) ∧
    Tendsto (slope (obj ρ ν w) d) (𝓝[>] d) (𝓝 (right ρ ν w d)) := by
  have eq : slope (obj ρ ν w) d =
      fun x => slope (Price.loss ρ) d x + w*slope (phi ν) d x := by
    funext x
    simp only [slope_def_field,obj,Price.loss]
    ring
  rw [eq]
  have e := hasDerivAt_iff_tendsto_slope.mp (derivPrice n d)
  rw [← nhdsLT_sup_nhdsGT,tendsto_sup] at e
  exact ⟨(leftSlope h d).add (e.1.const_mul w),(rightSlope h d).add (e.2.const_mul w)⟩

lemma objSupport (h : Integrable id ρ) (n : novel ν) {w : ℝ} (hw : 0 ≤ w)
    (d x : ℝ) : left ρ ν w d*(x-d) ≤ obj ρ ν w x - obj ρ ν w d ∧
      right ρ ν w d*(x-d) ≤ obj ρ ν w x - obj ρ ν w d := by
  have e := mul_le_mul_of_nonneg_left
    (chord n.2.1 measurableSet_Iic (d := d) Iio_subset_Iic_self (Subset.refl _) x) hw
  have a := chord h measurableSet_Iio (d := d) (Subset.refl _) Iio_subset_Iic_self x
  have b := chord h measurableSet_Iic (d := d) Iio_subset_Iic_self (Subset.refl _) x
  change left ρ ν w d*(x-d) ≤ Price.loss ρ x + w*phi ν x - (Price.loss ρ d+w*phi ν d) ∧
    right ρ ν w d*(x-d) ≤ Price.loss ρ x + w*phi ν x - (Price.loss ρ d+w*phi ν d)
  rw [priceEq n.2.1 x,priceEq n.2.1 d]
  unfold left right leftF F
  unfold Measure.real at a b e ⊢
  constructor <;> linarith

theorem posterior : Posterior.C004 := by
  constructor
  · intro ρ ν p q w d n h _ _ hd loc
    obtain ⟨ε,he,pos⟩ := loc
    have mn : IsLocalMin (obj ρ ν w) d := by
      filter_upwards [Metric.ball_mem_nhds d he] with x hx
      exact pos x (by simpa only [Metric.mem_ball,Real.dist_eq] using hx)
    have z : HasDerivAt (obj ρ ν w) 0 d := by
      rw [← mn.deriv_eq_zero]
      exact hd.hasDerivAt
    exact tendsto_nhds_unique (objSides h n w d).2
      ((hasDerivWithinAt_iff_tendsto_slope' not_mem_Ioi_self).mp z.hasDerivWithinAt)
  intro ρ ν p q w d l b n h hw hd
  constructor
  · intro opt
    constructor
    · intro hl
      apply le_of_tendsto (objSides h n w d).1
      filter_upwards [self_mem_nhdsWithin,mem_nhdsWithin_of_mem_nhds (le_mem_nhds hl)] with x hx hxl
      have t : x < d := hx
      rw [slope_def_field]
      exact div_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr (opt x ⟨hxl,t.le.trans hd.2⟩))
        (sub_nonpos.mpr t.le)
    · intro hb
      apply ge_of_tendsto (objSides h n w d).2
      filter_upwards [self_mem_nhdsWithin,mem_nhdsWithin_of_mem_nhds (ge_mem_nhds hb)] with x hx hxb
      have t : d < x := hx
      rw [slope_def_field]
      exact div_nonneg (sub_nonneg.mpr (opt x ⟨hd.1.trans t.le,hxb⟩)) (sub_nonneg.mpr t.le)
  · rintro ⟨hl,hr⟩ x hx
    apply sub_nonneg.mp
    rcases lt_trichotomy x d with t|t|t
    · exact (mul_nonneg_of_nonpos_of_nonpos (hl (hx.1.trans_lt t))
        (sub_nonpos.mpr t.le)).trans (objSupport h n hw d x).1
    · rw [t,sub_self]
    · exact (mul_nonneg (hr (t.trans_le hx.2)) (sub_nonneg.mpr t.le)).trans
        (objSupport h n hw d x).2

theorem constrained : Posterior.C063 := by
  intro I m μ p ρ pr ν pn w h d n hw md bd laws foc R ir cost
  have opt : ∀ᵐ i ∂μ, ∀ x ∈ Icc (0:ℝ) 2, obj (ρ i) ν w (d i) ≤ obj (ρ i) ν w x := by
    filter_upwards [laws,bd,foc] with i law di eq
    apply (posterior.2 (ρ i) ν w _ 0 2 n law.1 hw di).mpr
    rw [show left (ρ i) ν w (d i) = right (ρ i) ν w (d i) by
      unfold left right
      rw [noJump law.2]]
    exact eq
  refine ⟨opt,?_⟩
  intro e me be ie ce
  have ic (a : I → ℝ) (ma : AEMeasurable a μ) (ba : ∀ᵐ i ∂μ, a i ∈ Icc (0:ℝ) 2) :
      Integrable (fun i => phi ν (a i)) μ := by
    have cont : Continuous (phi ν) := continuous_iff_continuousAt.mpr
      fun x => (derivPrice n x).continuousAt
    obtain ⟨C,hC⟩ := isCompact_Icc.exists_bound_of_continuousOn
      (show ContinuousOn (phi ν) (Icc (0:ℝ) 2) from cont.continuousOn)
    exact (integrable_const C).mono' (cont.measurable.comp_aemeasurable ma).aestronglyMeasurable
      (ba.mono fun i hi => hC _ hi)
  have ca := (ic d md bd).const_mul w
  have cb := (ic e me be).const_mul w
  have bound := integral_mono_ae (ir.add ca) (ie.add cb)
    ((opt.and be).mono fun i hi => hi.1 _ hi.2)
  simp only [Pi.add_apply] at bound
  rw [integral_add ir ca,integral_add ie cb,integral_const_mul,integral_const_mul] at bound
  unfold total at ce cost
  linarith [mul_le_mul_of_nonneg_left (ce.trans cost.ge) hw]
end Proof

namespace Proof.Price
variable {ν : Measure ℝ} [IsProbabilityMeasure ν]
variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
variable {M d : Ω → ℝ}
lemma cont (n : novel ν) : Continuous (phi ν) :=
  continuous_iff_continuousAt.mpr fun x => (derivPrice n x).continuousAt

lemma zero (ν : Measure ℝ) : phi ν 0 = 0 := by simp [phi]

lemma supporting (n : novel ν) (x y : ℝ) :
    (2*F ν x-1)*(y-x) ≤ phi ν y-phi ν x := by
  rw [priceEq n.2.1 y,priceEq n.2.1 x,sub_sub_sub_cancel_right]
  exact chord n.2.1 measurableSet_Iic Iio_subset_Iic_self (Subset.refl _) y

lemma even (n : novel ν) (x : ℝ) : phi ν (-x) = phi ν x := by
  rw [priceEq n.2.1,priceEq n.2.1]
  have mc : Continuous (fun u : ℝ => |u-x|) := by fun_prop
  have e := integral_map (μ := ν) (show Measurable (fun t : ℝ => -t) by fun_prop).aemeasurable
    mc.aestronglyMeasurable
  rw [n.1] at e
  unfold loss
  rw [e]
  congr 1
  apply integral_congr_ae
  filter_upwards with u
  rw [show -u-x = -(u- -x) by ring,abs_neg]

lemma nonneg (n : novel ν) (x : ℝ) : 0 ≤ phi ν x := by
  have a := supporting n 0 x
  have b := supporting n 0 (-x)
  rw [even n] at b
  rw [zero] at a b
  linarith

lemma slopePos (n : novel ν) {x : ℝ} (hx : 0 ≤ x) : 0 ≤ 2*F ν x-1 := by
  have e : 2*F ν 0-1 = 0 :=
    (show IsLocalMin (phi ν) 0 from Eventually.of_forall fun y => by
      change phi ν 0 ≤ phi ν y
      rw [zero]; exact nonneg n y).hasDerivAt_eq_zero (derivPrice n 0)
  have le : F ν 0 ≤ F ν x := measureReal_mono (Iic_subset_Iic.mpr hx)
  linarith

lemma mono (n : novel ν) {x y : ℝ} (hx : 0 ≤ x) (h : x ≤ y) : phi ν x ≤ phi ν y :=
  sub_nonneg.mp ((mul_nonneg (slopePos n hx) (sub_nonneg.mpr h)).trans (supporting n x y))

lemma upper (n : novel ν) (x : ℝ) : ‖phi ν x‖ ≤ |x| := by
  rw [Real.norm_eq_abs,abs_of_nonneg (nonneg n x)]
  have h : Integrable (fun u => |u-x|-|u|) ν := (intLoss n.2.1 x).sub n.2.1.abs
  have e : ∀ u : ℝ, |u-x|-|u| ≤ |x| := fun u => by linarith [abs_sub u x]
  simpa [phi,Measure.real] using integral_mono h (integrable_const |x|) e

lemma lower (n : novel ν) (x : ℝ) : |x| ≤ phi ν x+2*loss ν 0 := by
  have pt (u : ℝ) : |x| ≤ |u-x|+|u-0| := by
    simpa [abs_sub_comm u x] using abs_sub_le x u 0
  have e := integral_mono (integrable_const |x|) ((intLoss n.2.1 x).add (intLoss n.2.1 0)) pt
  simp only [Pi.add_apply] at e
  rw [integral_add (intLoss n.2.1 x) (intLoss n.2.1 0)] at e
  rw [priceEq n.2.1]
  unfold loss
  rw [integral_const,show ν.real univ = 1 by simp [Measure.real],one_smul] at e
  linarith

lemma edge (n : novel ν) :
    ∃ z : ℝ, 0 ≤ z ∧ phi ν z = 0 ∧ ∀ t > z, 0 < phi ν t := by
  let E := {x : ℝ | 0 ≤ x ∧ phi ν x = 0}
  have ne : E.Nonempty := ⟨0,le_rfl,zero _⟩
  have cl : IsClosed E := isClosed_le continuous_const continuous_id |>.inter
    (isClosed_eq (cont n) continuous_const)
  have bb : BddAbove E := by
    refine ⟨2*loss ν 0,?_⟩
    intro x hx
    have a := lower n x
    rw [hx.2,zero_add] at a
    exact (le_abs_self _).trans a
  obtain ⟨hp,hz⟩ := cl.csSup_mem ne bb
  refine ⟨sSup E,hp,hz,?_⟩
  intro t ht
  exact lt_of_le_of_ne (nonneg n t) fun e =>
    not_le_of_gt ht (le_csSup bb (show t ∈ E from ⟨hp.trans ht.le,e.symm⟩))

omit [IsProbabilityMeasure μ] in
lemma intPrice (n : novel ν) (i : Integrable d μ) :
    Integrable (fun x => phi ν (d x)) μ :=
  i.abs.mono' ((cont n).measurable.comp_aemeasurable i.aemeasurable).aestronglyMeasurable
    (Eventually.of_forall fun x => upper n _)

lemma capInt (i : Integrable M μ) (c : ℝ) :
    Integrable (fun x => min (M x) c) μ := i.inf (integrable_const c)

omit [IsProbabilityMeasure μ] in
lemma capEdge (n : novel ν) (hm : ∀ᵐ x ∂μ, 0 ≤ M x) {z : ℝ} (hz : 0 ≤ z)
    (e : phi ν z = 0) : total μ ν (fun x => min (M x) z) = 0 := by
  apply integral_eq_zero_of_ae
  filter_upwards [hm] with x h
  exact le_antisymm ((mono n (le_min h hz) (min_le_right _ _)).trans e.le) (nonneg n _)

lemma capExists (n : novel ν) (i : Integrable M μ) (hm : ∀ᵐ x ∂μ, 0 ≤ M x)
    {h : ℝ} (hp : 0 < h) (hf : h < total μ ν M) :
    ∃ c : ℝ, 0 < c ∧ 0 < 2*F ν c-1 ∧ total μ ν (fun x => min (M x) c) = h := by
  let g := fun c x => phi ν (min (M x) (max c 0))
  let G := fun c => ∫ x, g c x ∂μ
  have bound (c : ℝ) : ∀ᵐ x ∂μ, ‖g c x‖ ≤ |M x| := by
    filter_upwards [hm] with x hx
    refine (upper n _).trans ?_
    rw [abs_of_nonneg (le_min hx (le_max_right c 0)),abs_of_nonneg hx]
    exact min_le_left _ _
  have meas (c : ℝ) : AEStronglyMeasurable (g c) μ :=
    (intPrice n (capInt i _)).aestronglyMeasurable
  have ct : Continuous G := by
    have cp := cont n
    exact continuous_of_dominated meas bound i.abs
      (Eventually.of_forall fun x => by unfold g; fun_prop)
  have lim : Tendsto G atTop (𝓝 (total μ ν M)) := by
    apply tendsto_integral_filter_of_dominated_convergence (fun x => |M x|)
    · exact Eventually.of_forall meas
    · exact Eventually.of_forall bound
    · exact i.abs
    · filter_upwards with x
      apply tendsto_const_nhds.congr'
      filter_upwards [eventually_ge_atTop (M x)] with c hc
      exact congrArg (phi ν) (min_eq_left (hc.trans (le_max_left c 0))).symm
  obtain ⟨b,hb,hg⟩ := ((eventually_gt_atTop (0:ℝ)).and (lim.eventually (lt_mem_nhds hf))).exists
  have z : G 0 = 0 := by
    simp only [G,g,max_self]
    exact capEdge n hm le_rfl (zero ν)
  obtain ⟨c,⟨hc,_⟩,he⟩ := intermediate_value_Icc hb.le ct.continuousOn
    (show h ∈ Icc (G 0) (G b) from ⟨z.le.trans hp.le,hg.le⟩)
  have cp : 0 < c := lt_of_le_of_ne hc (fun e => hp.ne (z.symm.trans (e.symm ▸ he)))
  have cost : total μ ν (fun x => min (M x) c) = h := by
    simpa only [G,g,total,max_eq_left hc] using he
  refine ⟨c,cp,?_,cost⟩
  by_contra! neg
  have e := supporting n c 0
  rw [zero] at e
  have ez : phi ν c = 0 := by nlinarith [nonneg n c]
  exact hp.ne ((capEdge n hm hc ez).symm.trans cost)
end Proof.Price

namespace Proof
open Price
variable {ν : Measure ℝ} [IsProbabilityMeasure ν]
variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
variable {M d : Ω → ℝ}

omit [IsProbabilityMeasure μ] in
lemma gainInt (i : Integrable M μ) (j : Integrable d μ) :
    Integrable (fun x => |M x|-|M x-d x|) μ := i.abs.sub (i.sub j).abs

omit [IsProbabilityMeasure μ] in
lemma gainEq (_i : Integrable M μ) (_j : Integrable d μ)
    (hd : ∀ᵐ x ∂μ, d x ∈ Icc 0 (M x)) : gain μ M d = ∫ x, d x ∂μ := by
  apply integral_congr_ae
  filter_upwards [hd] with x h
  rw [abs_of_nonneg (h.1.trans h.2),abs_of_nonneg (sub_nonneg.mpr h.2)]
  ring

lemma gainLe (i : Integrable M μ) (j : Integrable d μ)
    (hm : ∀ᵐ x ∂μ, 0 ≤ M x) : gain μ M d ≤ ∫ x, min (M x) (d x) ∂μ := by
  apply integral_mono_ae (gainInt i j) (i.inf j)
  filter_upwards [hm] with x h
  change |M x|-|M x-d x| ≤ min (M x) (d x)
  rw [abs_of_nonneg h]
  exact le_min (sub_le_self _ (abs_nonneg _)) (by linarith [le_abs_self (M x-d x)])

lemma fullBest (i : Integrable M μ) (j : Integrable d μ) (hm : ∀ᵐ x ∂μ, 0 ≤ M x) :
    gain μ M d ≤ gain μ M M := by
  rw [gainEq i i (hm.mono fun x hx => ⟨hx,le_rfl⟩)]
  exact (gainLe i j hm).trans (integral_mono (i.inf j) i fun x => min_le_left _ _)

theorem endpoints : Posterior.C042 := by
  intro Ω inst μ p ν pn M h n i hm hh
  obtain ⟨z,hz,ez,strict⟩ := edge n
  exact ⟨⟨z,hz,ez,strict,capEdge n hm hz ez⟩,capExists n i hm,fun _ _ j => fullBest i j hm⟩

lemma optimalCap (n : novel ν) (i : Integrable M μ) (hm : ∀ᵐ x ∂μ, 0 ≤ M x)
    (j : Integrable d μ) {c : ℝ} (hc : 0 ≤ c) (hp : 0 < 2*F ν c-1)
    (cost : total μ ν d ≤ total μ ν (fun x => min (M x) c)) :
    gain μ M d ≤ gain μ M (fun x => min (M x) c) := by
  let D := fun x => min (M x) c
  let g := fun x => min (M x) (d x)
  let k := 2*F ν c-1
  have di : Integrable D μ := capInt i c
  have gi : Integrable g μ := i.inf j
  have db : ∀ᵐ x ∂μ, D x ∈ Icc 0 (M x) :=
    hm.mono fun x hx => ⟨le_min hx hc,min_le_left _ _⟩
  have point : ∀ᵐ x ∂μ, k*(g x-D x) ≤ phi ν (d x)-phi ν (D x) := by
    filter_upwards [hm] with x hx
    unfold D g k
    rcases le_total c (M x) with h|h
    · rw [min_eq_right h]
      exact (mul_le_mul_of_nonneg_left (sub_le_sub (min_le_right _ _) le_rfl) hp.le).trans
        (supporting n c (d x))
    · rw [min_eq_left h]
      have le : 2*F ν (M x)-1 ≤ 2*F ν c-1 := by
        have a : F ν (M x) ≤ F ν c := measureReal_mono (Iic_subset_Iic.mpr h)
        linarith
      exact (mul_le_mul_of_nonpos_right le (sub_nonpos.mpr (min_le_left _ _))).trans
        ((mul_le_mul_of_nonneg_left (sub_le_sub (min_le_right _ _) le_rfl)
          (slopePos n hx)).trans (supporting n (M x) (d x)))
  have ig : Integrable (fun x => g x-D x) μ := gi.sub di
  have h := integral_mono_ae (ig.const_mul k) ((intPrice n j).sub (intPrice n di)) point
  simp only [Pi.sub_apply] at h
  rw [integral_const_mul,integral_sub gi di,integral_sub (intPrice n j) (intPrice n di)] at h
  rw [gainEq i di db]
  exact (gainLe i j hm).trans (sub_nonpos.mp
    (nonpos_of_mul_nonpos_right (h.trans (sub_nonpos.mpr cost)) hp))

theorem clipped : Decisions.C003 := by
  intro Ω inst μ p ν pn M h n i hm hh
  constructor
  · intro d hd
    have hc := n.2.2
    have e := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := 0) (b := d)
      (f := phi ν) (f' := fun x => 2*F ν x-1) (fun x _ => derivPrice n x)
      ((show Continuous (fun x => 2*F ν x-1) by fun_prop).intervalIntegrable _ _)
    rwa [zero,sub_zero,eq_comm] at e
  rcases le_or_gt (total μ ν M) h with hf|hf
  · exact ⟨M,i.aemeasurable,hf,fun _ => rfl,fun e => False.elim (not_le_of_gt e hf),
      fun _ j _ => fullBest i j hm⟩
  rcases hh.eq_or_lt with e|hp
  · subst h
    obtain ⟨z,hz,ez,strict⟩ := edge n
    have ze := capEdge n hm hz ez
    refine ⟨fun x => min (M x) z,(capInt i z).aemeasurable,ze.le,
      fun h => False.elim (not_le_of_gt hf h),fun _ => ⟨z,hz,rfl,ze,fun _ => ⟨ez,strict⟩⟩,?_⟩
    intro d j cost
    have nn : 0 ≤ᵐ[μ] fun x => phi ν (d x) := Eventually.of_forall fun x => nonneg n _
    have eq := (integral_eq_zero_iff_of_nonneg_ae nn (intPrice n j)).mp
      (le_antisymm cost (integral_nonneg_of_ae nn))
    rw [gainEq i (capInt i z) (hm.mono fun x hx => ⟨le_min hx hz,min_le_left _ _⟩)]
    refine (gainLe i j hm).trans (integral_mono_ae (i.inf j) (capInt i z) ?_)
    filter_upwards [eq] with x he
    have dz : d x ≤ z := le_of_not_gt fun h => (strict _ h).ne' he
    exact min_le_min le_rfl dz
  · obtain ⟨c,hc,pos,cost⟩ := capExists n i hm hp hf
    exact ⟨fun x => min (M x) c,(capInt i c).aemeasurable,cost.le,
      fun h => False.elim (not_le_of_gt hf h),fun _ => ⟨c,hc.le,rfl,cost,fun e => False.elim (hp.ne' e)⟩,
      fun _ j h => optimalCap n i hm j hc.le pos (h.trans cost.ge)⟩

theorem capped : Posterior.capped := by
  intro Ω inst μ p ν pn M h B n i hm hh hb m
  have im : Integrable m μ := capInt i B
  have bm : ∀ᵐ x ∂μ, 0 ≤ m x := hm.mono fun x hx => le_min hx hb
  obtain ⟨D,md,cost,full,part,best⟩ := (clipped μ ν m h n im bm hh).2
  have bd : ∀ᵐ x ∂μ, D x ∈ Icc 0 (m x) := by
    rcases le_or_gt (total μ ν m) h with hf|hf
    · rw [full hf]
      exact bm.mono fun x hx => ⟨hx,le_rfl⟩
    · obtain ⟨c,hc,e,_⟩ := part hf
      rw [e]
      exact bm.mono fun x hx => ⟨le_min hx hc,min_le_left _ _⟩
  have di : Integrable D μ := im.mono' md.aestronglyMeasurable (by
    filter_upwards [bd] with x hx
    rw [Real.norm_eq_abs,abs_of_nonneg hx.1]
    exact hx.2)
  refine ⟨D,md,bd,cost,full,?_,?_⟩
  · intro hf
    obtain ⟨c,hc,e,a,_⟩ := part hf
    exact ⟨c,hc,e,a⟩
  · intro d j db dc
    have eq : gain μ M d = gain μ m d := by
      apply integral_congr_ae
      filter_upwards [hm,db] with x hx hd
      unfold m
      rcases le_total (M x) B with a|a
      · rw [min_eq_left a]
      · have hle := (le_abs_self (d x)).trans hd
        rw [min_eq_right a,abs_of_nonneg hx,abs_of_nonneg hb,
          abs_of_nonneg (sub_nonneg.mpr (hle.trans a)),abs_of_nonneg (sub_nonneg.mpr hle)]
        ring
    rw [eq,gainEq i di (bd.mono fun x hx => ⟨hx.1,hx.2.trans (min_le_left _ _)⟩),
      ← gainEq im di bd]
    exact best d j dc
end Proof


open MeasureTheory Candidate Set
noncomputable section
namespace LocalLoad
def localLoad : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (M : Ω → ℝ) (c : ℝ) (ν : Measure ℝ) [IsProbabilityMeasure ν],
    magnitude μ M → binding μ M c → symmetric ν → Integrable id ν →
    (∃ f : ℝ → ℝ, Measurable f ∧ (∀ x, 0 ≤ f x) ∧
      ν.restrict (Ioo 0 6) = (volume.withDensity (fun x => ENNReal.ofReal (f x))).restrict (Ioo 0 6) ∧
      (∀ x ∈ Ioo (0:ℝ) 6, 0 < f x) ∧ AntitoneOn f (Ioo 0 6)) →
    ∃ b : ℝ, slope μ M c ≤ b ∧ b < 1 ∧
      harm μ ν (line M b) = harm μ ν (clip M c) ∧
      (∀ a ∈ Icc (0:ℝ) 1, harm μ ν (line M a) = harm μ ν (clip M c) → a = b) ∧
      reverses (risk μ M (clip M c)) (risk μ M (line M b))

end LocalLoad
open MeasureTheory Candidate Decisions Set Filter Posterior Steps
open scoped Topology ENNReal
noncomputable section
namespace Proof
namespace LoadCalc
open Price
variable {ν : Measure ℝ} [IsProbabilityMeasure ν] {f : ℝ → ℝ}
structure Law (ν : Measure ℝ) (f : ℝ → ℝ) : Prop where
  sym : symmetric ν
  int : Integrable id ν
  meas : Measurable f
  nn : ∀ x, 0 ≤ f x
  loc : ν.restrict (Ioo 0 6) = (volume.withDensity (fun x => ENNReal.ofReal (f x))).restrict (Ioo 0 6)
  pos : ∀ x ∈ Ioo (0:ℝ) 6, 0 < f x
  anti : AntitoneOn f (Ioo 0 6)

def S (ν : Measure ℝ) (d : ℝ) := 2*F ν d-1

lemma mass (h : Law ν f) {A : Set ℝ} (ha : MeasurableSet A) (hs : A ⊆ Ioo 0 6) :
    ν A = ∫⁻ x in A, ENNReal.ofReal (f x) := by
  have e := congrArg (fun ρ : Measure ℝ => ρ A) h.loc
  simpa only [Measure.restrict_apply ha, inter_eq_self_of_subset_left hs,
    withDensity_apply _ ha] using e

lemma massBounds (h : Law ν f) {a b : ℝ} (ha : 0 ≤ a) (hab : a < b) (hb : b < 6) :
    f b*(b-a) ≤ F ν b-F ν a ∧
    (0 < a → F ν b-F ν a ≤ f a*(b-a)) := by
  have hs : Ioc a b ⊆ Ioo 0 6 := fun x hx => ⟨ha.trans_lt hx.1,hx.2.trans_lt hb⟩
  have diff : F ν b-F ν a = (ν (Ioc a b)).toReal := by
    change ν.real (Iic b)-ν.real (Iic a) = ν.real (Ioc a b)
    rw [← measureReal_diff (Iic_subset_Iic.mpr hab.le) measurableSet_Iic,Iic_diff_Iic]
  have eq (z : ℝ) : (∫⁻ _ in Ioc a b, ENNReal.ofReal (f z)) =
      ENNReal.ofReal (f z*(b-a)) := by
    rw [setLIntegral_const,Real.volume_Ioc,ENNReal.ofReal_mul (h.nn _)]
  rw [diff]
  constructor
  · have le : ENNReal.ofReal (f b*(b-a)) ≤ ν (Ioc a b) := by
      rw [← eq,mass h measurableSet_Ioc hs]
      apply lintegral_mono_ae
      filter_upwards [ae_restrict_mem measurableSet_Ioc] with x hx
      exact ENNReal.ofReal_le_ofReal (h.anti (hs hx) ⟨ha.trans_lt hab,hb⟩ hx.2)
    simpa only [ENNReal.toReal_ofReal (mul_nonneg (h.nn b) (sub_nonneg.mpr hab.le))]
      using ENNReal.toReal_mono (measure_ne_top ν _) le
  · intro ap
    have le : ν (Ioc a b) ≤ ENNReal.ofReal (f a*(b-a)) := by
      rw [← eq,mass h measurableSet_Ioc hs]
      apply lintegral_mono_ae
      filter_upwards [ae_restrict_mem measurableSet_Ioc] with x hx
      exact ENNReal.ofReal_le_ofReal (h.anti ⟨ap,hab.trans hb⟩ (hs hx) hx.1.le)
    simpa only [ENNReal.toReal_ofReal (mul_nonneg (h.nn a) (sub_nonneg.mpr hab.le))]
      using ENNReal.toReal_mono ENNReal.ofReal_ne_top le

lemma origin (h : Law ν f) : 0 ≤ S ν 0 := by
  have e : ν (Iic 0) = ν (Ici 0) := by
    calc
      _ = (Measure.map (fun x : ℝ => -x) ν) (Iic 0) := by rw [h.sym]
      _ = _ := by
        rw [Measure.map_apply (by fun_prop) measurableSet_Iic]
        congr 1
        ext x
        simp
  have c := measureReal_compl (μ := ν) (measurableSet_Iic (a := (0:ℝ)))
  rw [compl_Iic,measureReal_univ_eq_one] at c
  have l : ν.real (Ioi 0) ≤ ν.real (Ici 0) := measureReal_mono Ioi_subset_Ici_self
  change 0 ≤ 2*ν.real (Iic 0)-1
  rw [show ν.real (Iic 0) = ν.real (Ici 0) from congrArg ENNReal.toReal e] at c ⊢
  linarith

lemma increasing (h : Law ν f) {a b : ℝ} (ha : 0 ≤ a) (hab : a < b) (hb : b < 6) :
    S ν a < S ν b := by
  unfold S
  linarith [(massBounds h ha hab hb).1,mul_pos (h.pos b ⟨ha.trans_lt hab,hb⟩) (sub_pos.mpr hab)]

lemma ratio (h : Law ν f) {a b : ℝ} (ha : 0 < a) (hab : a < b) (hb : b < 6) :
    S ν b*a ≤ S ν a*b := by
  have l := (massBounds h le_rfl ha (hab.trans hb)).1
  have u := (massBounds h ha.le hab hb).2 ha
  have z := origin h
  unfold S at *
  have z' : 2*f a*a ≤ 2*F ν a-1 := by linarith
  nlinarith [mul_le_mul_of_nonneg_right z' (sub_nonneg.mpr hab.le),
    mul_le_mul_of_nonneg_right u ha.le]

lemma derivCost (h : Law ν f) {x : ℝ} (hx : x ∈ Ioo (0:ℝ) 6) :
    HasDerivAt (cost ν) (S ν x) x := by
  have ez : ν {x} = 0 := by
    rw [mass h (measurableSet_singleton x) (singleton_subset_iff.mpr hx)]
    simp
  have j : leftF ν x = F ν x := by
    have e := measureReal_diff (μ := ν) (Iio_subset_Iic_self (a := x)) measurableSet_Iio
    rw [Iic_diff_Iio_same,Measure.real,ez,ENNReal.toReal_zero] at e
    exact (sub_eq_zero.mp e.symm).symm
  have hd : HasDerivAt (loss ν) (S ν x) x := by
    rw [hasDerivAt_iff_tendsto_slope,← nhdsLT_sup_nhdsGT]
    have l := leftSlope h.int x
    rw [j] at l
    exact l.sup (rightSlope h.int x)
  rw [show cost ν = fun d => loss ν d-loss ν 0 from funext (priceEq h.int)]
  exact hd.sub_const _

lemma contCost (h : Law ν f) : Continuous (cost ν) := by
  rw [show cost ν = fun d => loss ν d-loss ν 0 from funext (priceEq h.int)]
  apply Continuous.sub _ continuous_const
  apply continuous_iff_continuousAt.mpr
  intro x
  rw [Metric.continuousAt_iff]
  intro ε he
  refine ⟨ε,he,?_⟩
  intro y hy
  rw [Real.dist_eq] at hy ⊢
  unfold Price.loss
  rw [← integral_sub (intLoss h.int y) (intLoss h.int x)]
  apply lt_of_le_of_lt _ hy
  rw [← Real.norm_eq_abs]
  apply le_trans (norm_integral_le_integral_norm _)
  have hi := ((intLoss h.int y).sub (intLoss h.int x)).norm
  refine le_trans (integral_mono hi (integrable_const |y-x|) ?_) (by simp)
  intro u
  simp only [Pi.sub_apply,Real.norm_eq_abs]
  simpa only [show u-y-(u-x) = -(y-x) by ring,abs_neg] using abs_abs_sub_abs_le_abs_sub (u-y) (u-x)

lemma secant (h : Law ν f) {a b : ℝ} (ha : 0 ≤ a) (hab : a < b) (hb : b ≤ 6) :
    ∃ z ∈ Ioo a b, S ν z * (b-a) = cost ν b-cost ν a := by
  obtain ⟨z,hz,e⟩ := exists_hasDerivAt_eq_slope (cost ν) (S ν) hab
    (contCost h).continuousOn (fun _ u => derivCost h ⟨ha.trans_lt u.1,u.2.trans_le hb⟩)
  exact ⟨z,hz,(eq_div_iff (sub_pos.mpr hab).ne').mp e⟩

lemma strictCost (h : Law ν f) {a b : ℝ} (ha : 0 ≤ a) (hab : a < b) (hb : b ≤ 6) :
    cost ν a < cost ν b := by
  obtain ⟨z,hz,e⟩ := secant h ha hab hb
  exact sub_pos.mp (e ▸ mul_pos ((origin h).trans_lt
    (increasing h le_rfl (ha.trans_lt hz.1) (hz.2.trans_le hb))) (sub_pos.mpr hab))

lemma penalty (h : Law ν f) {c x m : ℝ} (hc : c ∈ Ioo (0:ℝ) 6)
    (hx : 0 ≤ x) (hxm : x ≤ m) (hm : m ≤ 6) (ne : x ≠ min m c) :
    S ν c*(x-min m c) < cost ν x-cost ν (min m c) := by
  rcases lt_or_gt_of_ne ne with lt|lt
  · obtain ⟨z,hz,e⟩ := secant h hx lt ((min_le_right m c).trans hc.2.le)
    have l := increasing h (hx.trans hz.1.le) (hz.2.trans_le (min_le_right _ _)) hc.2
    linarith [mul_lt_mul_of_pos_right l (sub_pos.mpr lt)]
  · have ec : min m c = c := min_eq_right (le_of_not_gt fun l => by
      rw [min_eq_left l.le] at lt
      exact (not_lt_of_ge hxm) lt)
    rw [ec] at lt ⊢
    obtain ⟨z,hz,e⟩ := secant h hc.1.le lt (hxm.trans hm)
    rw [← e]
    exact mul_lt_mul_of_pos_right (increasing h hc.1.le hz.1
      (hz.2.trans_le (hxm.trans hm))) (sub_pos.mpr lt)

lemma squareChord (h : Law ν f) {a b : ℝ} (ha : 0 ≤ a) (hab : a < b) (hb : b ≤ 6) :
    ∃ z ∈ Ioo a b, (b^2-a^2)*S ν z = (cost ν b-cost ν a)*(2*z) := by
  apply exists_ratio_hasDerivAt_eq_ratio_slope (cost ν) (S ν) hab
    (contCost h).continuousOn (fun _ u => derivCost h ⟨ha.trans_lt u.1,u.2.trans_le hb⟩)
    (fun x => x^2) (fun x => 2*x) (by fun_prop)
  intro x _
  simpa using (hasDerivAt_id' x).pow 2

lemma squareBound (h : Law ν f) {c x m : ℝ} (hc : c ∈ Ioo (0:ℝ) 6)
    (hx : 0 ≤ x) (hxm : x ≤ m) (hm : m ≤ 6) :
    2*c*(cost ν x-cost ν (min m c)) ≤ S ν c*(x^2-(min m c)^2) := by
  rcases lt_trichotomy x (min m c) with lt|eq|lt
  · obtain ⟨z,hz,e⟩ := squareChord h hx lt ((min_le_right m c).trans hc.2.le)
    have hz0 := hx.trans_lt hz.1
    have l := ratio h hz0 (hz.2.trans_le (min_le_right _ _)) hc.2
    have g := mul_le_mul_of_nonneg_left l (sub_nonneg.mpr (pow_le_pow_left₀ hx lt.le 2))
    apply le_of_mul_le_mul_left _ hz0
    linarith only [g,congrArg (fun r => r*c) e]
  · simp [eq]
  · have ec : min m c = c := min_eq_right (le_of_not_gt fun l => by
      rw [min_eq_left l.le] at lt
      exact (not_lt_of_ge hxm) lt)
    rw [ec] at lt ⊢
    obtain ⟨z,hz,e⟩ := squareChord h hc.1.le lt (hxm.trans hm)
    have l := ratio h hc.1 hz.1 (hz.2.trans_le (hxm.trans hm))
    have g := mul_le_mul_of_nonneg_left l (sub_nonneg.mpr (pow_le_pow_left₀ hc.1.le lt.le 2))
    apply le_of_mul_le_mul_left _ (hc.1.trans hz.1)
    linarith only [g,congrArg (fun r => r*c) e]

open Cross
variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {M d : Ω → ℝ} {c : ℝ}

lemma bounded (hd : good μ d) :
    Integrable d μ ∧ Integrable (fun ω => (d ω)^2) μ := by
  have b : ∀ᵐ ω ∂μ, ‖d ω‖ ≤ (6:ℝ) := by
    filter_upwards [hd.2] with ω hw
    rw [Real.norm_eq_abs, abs_of_nonneg hw.1]; exact hw.2
  have hi : Integrable d μ := (integrable_const (6:ℝ)).mono' hd.1.aestronglyMeasurable b
  exact ⟨hi, by simpa only [pow_two] using hi.bdd_mul' hd.1.aestronglyMeasurable b⟩

lemma priceBound (h : Law ν f) {x : ℝ} (hx : x ∈ Icc (0:ℝ) 6) :
    ‖cost ν x‖ ≤ 6 := by
  unfold cost
  rw [← show (∫ _ : ℝ, (6:ℝ) ∂ν) = 6 by simp]
  refine le_trans (norm_integral_le_integral_norm _) ?_
  have i : Integrable (fun u : ℝ => |u-x|-|u|) ν := (intLoss h.int x).sub h.int.abs
  apply integral_mono i.norm (integrable_const _)
  intro u
  change ‖|u-x|-|u|‖ ≤ (6:ℝ)
  rw [Real.norm_eq_abs]
  refine (abs_abs_sub_abs_le_abs_sub (u-x) u).trans ?_
  rw [show u-x-u = -x by ring,abs_neg,abs_of_nonneg hx.1]; exact hx.2

lemma priceInt (h : Law ν f) (hd : good μ d) : Integrable (fun ω => cost ν (d ω)) μ :=
  (integrable_const (6:ℝ)).mono' ((contCost h).measurable.comp_aemeasurable hd.1).aestronglyMeasurable
    (hd.2.mono fun _ e => priceBound h e)

lemma lineGood (hm : magnitude μ M) {a : ℝ} (ha : a ∈ Icc (0:ℝ) 1) :
    good μ (line M a) := by
  refine ⟨aemeasurable_const.mul hm.1,?_⟩
  filter_upwards [hm.2.1] with ω r
  exact ⟨mul_nonneg ha.1 r.1,(mul_le_of_le_one_left r.1 ha.2).trans r.2⟩

lemma capGood (hm : magnitude μ M) (hb : binding μ M c) : good μ (clip M c) := by
  refine ⟨hm.1.min aemeasurable_const,?_⟩
  filter_upwards [hm.2.1] with ω r
  exact ⟨le_min r.1 hb.1.le,(min_le_left _ _).trans r.2⟩

lemma capLt (hm : magnitude μ M) (hb : binding μ M c) : c < 6 := by
  apply lt_of_not_ge
  intro e
  apply hb.2.ne'
  refine measure_mono_null ?_ (ae_iff.mp hm.2.1)
  intro ω hw a
  exact (not_lt_of_ge (a.2.trans e)) hw

lemma strictMean {X Y : Ω → ℝ} (ix : Integrable X μ) (iy : Integrable Y μ)
    (le : ∀ᵐ ω ∂μ, X ω ≤ Y ω) (ne : ¬ ∀ᵐ ω ∂μ, X ω = Y ω) :
    (∫ ω, X ω ∂μ) < ∫ ω, Y ω ∂μ := by
  refine lt_of_le_of_ne (integral_mono_ae ix iy le) ?_
  intro e
  have nn : 0 ≤ᵐ[μ] Y-X := le.mono fun _ h => sub_nonneg.mpr h
  have eq := (integral_eq_zero_iff_of_nonneg_ae nn (iy.sub ix)).mp
    (by simp only [Pi.sub_apply,integral_sub iy ix,e,sub_self])
  apply ne
  filter_upwards [eq] with ω a
  exact (sub_eq_zero.mp a).symm

lemma slopeStrict (h : Law ν f) (hm : magnitude μ M) (hb : binding μ M c) :
    StrictMonoOn (fun b => harm μ ν (line M b)) (Icc (0:ℝ) 1) := by
  intro a ha b hb' ab
  have l (ω : Ω) (r : M ω ∈ Icc (0:ℝ) 6) (p : 0 < M ω) :
      cost ν (a*M ω) < cost ν (b*M ω) :=
    strictCost h (mul_nonneg ha.1 r.1) (mul_lt_mul_of_pos_right ab p)
      ((mul_le_of_le_one_left r.1 hb'.2).trans r.2)
  apply strictMean (priceInt h (lineGood hm ha)) (priceInt h (lineGood hm hb'))
  · filter_upwards [hm.2.1] with ω r
    rcases r.1.eq_or_lt with eq|p
    · simp [line,← eq]
    · exact (l ω r p).le
  · intro eq
    apply hb.2.ne'
    refine measure_mono_null ?_ (ae_iff.mp (eq.and hm.2.1))
    intro ω p e
    exact (l ω e.2 (hb.1.trans p)).ne e.1

lemma matchCost (h : Law ν f) (hm : magnitude μ M) (hb : binding μ M c) :
    ∃ b : ℝ, Candidate.slope μ M c ≤ b ∧ b < 1 ∧
      harm μ ν (line M b) = harm μ ν (clip M c) ∧
      (∀ a ∈ Icc (0:ℝ) 1, harm μ ν (line M a) = harm μ ν (clip M c) → a = b) := by
  let a := Candidate.slope μ M c
  obtain ⟨ha,ha1,he,_,_⟩ := (branches μ M c hm).1 hb
  have hl := lineGood hm (a := a) ⟨ha.le,ha1.le⟩
  have hc := capGood hm hb
  have low : harm μ ν (line M a) ≤ harm μ ν (clip M c) := by
    have i := (priceInt h hl).sub (priceInt h hc)
    have j := (bounded hl).2.sub (bounded hc).2
    have step := integral_mono_ae (i.const_mul (2*c)) (j.const_mul (S ν c)) (by
      filter_upwards [hm.2.1] with ω r
      exact squareBound h ⟨hb.1,capLt hm hb⟩ (mul_nonneg ha.le r.1)
        (mul_le_of_le_one_left r.1 ha1.le) r.2)
    simp only [Pi.sub_apply,integral_const_mul,integral_sub (priceInt h hl) (priceInt h hc),
      integral_sub (bounded hl).2 (bounded hc).2] at step
    change 2*c*(harm μ ν (line M a)-harm μ ν (clip M c)) ≤
      S ν c*(energy μ (line M a)-energy μ (clip M c)) at step
    rw [show energy μ (line M a) = energy μ (clip M c) from he, sub_self,mul_zero] at step
    exact sub_nonpos.mp (nonpos_of_mul_nonpos_right step (by linarith [hb.1]))
  have high : harm μ ν (clip M c) < harm μ ν (line M 1) := by
    simp only [show line M 1 = M by funext ω; simp [line]]
    apply strictMean (priceInt h hc) (priceInt h ⟨hm.1,hm.2.1⟩)
    · filter_upwards [hm.2.1] with ω r
      unfold clip
      rcases le_or_gt (M ω) c with l|l
      · rw [min_eq_left l]
      · rw [min_eq_right l.le]
        exact (strictCost h hb.1.le l r.2).le
    · intro eq
      apply hb.2.ne'
      refine measure_mono_null ?_ (ae_iff.mp (eq.and hm.2.1))
      intro ω p e
      have k := e.1
      change c < M ω at p
      simp only [clip,min_eq_right p.le] at k
      exact (strictCost h hb.1.le p e.2.2).ne k
  let g := fun b : ℝ => min (max b 0) 1
  have bg (b : ℝ) : g b ∈ Icc (0:ℝ) 1 :=
    ⟨le_min (le_max_right _ _) zero_le_one,min_le_right _ _⟩
  have ct : Continuous (fun b => harm μ ν (line M (g b))) := by
    have cc := contCost h
    exact continuous_of_dominated
      (fun b => (priceInt h (lineGood hm (bg b))).aestronglyMeasurable)
      (fun b => (lineGood hm (bg b)).2.mono fun _ r => priceBound h r)
      (integrable_const (6:ℝ)) (Eventually.of_forall fun ω => by unfold line g; fun_prop)
  have ga : g a = a := min_eq_left (by rw [max_eq_left ha.le]; exact ha1.le) |>.trans
    (max_eq_left ha.le)
  have go : g 1 = 1 := by simp [g]
  obtain ⟨b,r,eb⟩ := intermediate_value_Icc (show a ≤ 1 from ha1.le) ct.continuousOn
    (show harm μ ν (clip M c) ∈ Icc (harm μ ν (line M (g a))) (harm μ ν (line M (g 1))) by
      rw [ga,go]; exact ⟨low,high.le⟩)
  have br : b ∈ Icc (0:ℝ) 1 := ⟨ha.le.trans r.1,r.2⟩
  have gb : g b = b := by simp [g,max_eq_left br.1,min_eq_left br.2]
  change harm μ ν (line M (g b)) = _ at eb
  rw [gb] at eb
  refine ⟨b,r.1,lt_of_le_of_ne r.2 ?_,eb,?_⟩
  · intro e
    rw [e] at eb
    exact high.ne eb.symm
  · intro y yr ye
    exact (slopeStrict h hm hb).injOn yr br (ye.trans eb.symm)

private theorem supportEq {a x : ℝ} (ha : a < 1) (hx : 0 < x)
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

private theorem riskZero (μ : Measure Ω) (M d : Ω → ℝ) :
    risk μ M d 0 = ∫ ω, |M ω - d ω| ∂μ := by
  simp [risk]


lemma residualGood (hm : magnitude μ M) {b : ℝ} (hb : b ∈ Icc (0:ℝ) 1) :
    good μ (fun ω => M ω-line M b ω) := by
  refine ⟨hm.1.sub (aemeasurable_const.mul hm.1),?_⟩
  filter_upwards [hm.2.1] with ω h
  exact ⟨sub_nonneg.mpr (mul_le_of_le_one_left h.1 hb.2),
    (sub_le_self _ (mul_nonneg hb.1 h.1)).trans h.2⟩

lemma zeroBetter (h : Law ν f) (hm : magnitude μ M) (hb : binding μ M c)
    {a : ℝ} (ha : 0 < a) (ha1 : a < 1)
    (eq : harm μ ν (line M a) = harm μ ν (clip M c)) :
    risk μ M (clip M c) 0 < risk μ M (line M a) 0 := by
  let C := clip M c
  let L := line M a
  have gc := capGood hm hb
  have gl := lineGood hm (a := a) ⟨ha.le,ha1.le⟩
  have ic : Integrable C μ := (bounded gc).1
  have il : Integrable L μ := (bounded gl).1
  have hc : c ∈ Ioo (0:ℝ) 6 := ⟨hb.1,capLt hm hb⟩
  have ps := (origin h).trans_lt (increasing h le_rfl hb.1 hc.2)
  have ip : Integrable (fun ω => cost ν (L ω)) μ := priceInt h gl
  have iq : Integrable (fun ω => cost ν (C ω)) μ := priceInt h gc
  have step (ω : Ω) (r : M ω ∈ Icc (0:ℝ) 6) (ne : L ω ≠ C ω) :
      S ν c*(L ω-C ω) < cost ν (L ω)-cost ν (C ω) :=
    penalty h hc (mul_nonneg ha.le r.1) (mul_le_of_le_one_left r.1 ha1.le) r.2 ne
  have lt : (∫ ω, S ν c*(L ω-C ω) ∂μ) < ∫ ω, cost ν (L ω)-cost ν (C ω) ∂μ := by
    apply strictMean ((il.sub ic).const_mul _) (ip.sub iq)
    · filter_upwards [hm.2.1] with ω r
      change S ν c*(L ω-C ω) ≤ cost ν (L ω)-cost ν (C ω)
      by_cases e : L ω = C ω
      · simp [e]
      exact (step ω r e).le
    · intro e
      have ae : ∀ᵐ ω ∂μ, clip M c ω = line M a ω := by
        filter_upwards [e,hm.2.1] with ω k r
        exact (Classical.byContradiction fun ne => (step ω r ne).ne k : L ω = C ω).symm
      obtain ⟨x,y,hx,hxy,sx,sy⟩ := hm.2.2
      exact (mul_lt_mul_of_pos_left hxy ha).ne
        ((supportEq ha1 hx sx ae).trans (supportEq ha1 (hx.trans hxy) sy ae).symm)
  rw [integral_const_mul,integral_sub il ic,integral_sub ip iq] at lt
  change (∫ ω, cost ν (L ω) ∂μ) = ∫ ω, cost ν (C ω) ∂μ at eq
  rw [eq,sub_self] at lt
  have better := sub_neg.mp (neg_of_mul_neg_right lt ps.le)
  have im := (bounded (show good μ M from ⟨hm.1,hm.2.1⟩)).1
  rw [riskZero,riskZero]
  have ea : (∫ ω, |M ω-C ω| ∂μ) = ∫ ω, M ω-C ω ∂μ :=
    integral_congr_ae (Eventually.of_forall fun _ => abs_of_nonneg (sub_nonneg.mpr (min_le_left _ _)))
  have eb : (∫ ω, |M ω-L ω| ∂μ) = ∫ ω, M ω-L ω ∂μ :=
    integral_congr_ae ((residualGood hm (b := a) ⟨ha.le,ha1.le⟩).2.mono fun _ r =>
      abs_of_nonneg r.1)
  rw [ea,eb,integral_sub im ic,integral_sub im il]
  exact sub_lt_sub_left better _

lemma crossing (hm : magnitude μ M) (hb : binding μ M c)
    {a : ℝ} (ha : 0 < a) (ha1 : a < 1)
    (h0 : risk μ M (clip M c) 0 < risk μ M (line M a) 0)
    (hen : energy μ (fun ω => M ω-line M a ω) < energy μ (fun ω => M ω-clip M c ω)) :
    reverses (risk μ M (clip M c)) (risk μ M (line M a)) := by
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
      risk μ M L s - risk μ M C s = coeff s * Cross.total J s := by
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

end LoadCalc
open LoadCalc

theorem unimodal : LocalLoad.localLoad := by
  intro Ω inst μ prob M c ν n hm hb sym i den
  obtain ⟨f,m,nn,loc,pos,anti⟩ := den
  have h : Law ν f := ⟨sym,i,m,nn,loc,pos,anti⟩
  obtain ⟨b,ab,b1,eq,uniq⟩ := matchCost h hm hb
  obtain ⟨ha,ha1,_,_,hen⟩ := (branches μ M c hm).1 hb
  have bp := ha.trans_le ab
  refine ⟨b,ab,b1,eq,uniq,crossing hm hb bp b1 (zeroBetter h hm hb bp b1 eq) ?_⟩
  apply lt_of_le_of_lt _ hen
  apply integral_mono_ae (bounded (residualGood hm (b := b) ⟨bp.le,b1.le⟩)).2
    (bounded (residualGood hm (b := Candidate.slope μ M c) ⟨ha.le,ha1.le⟩)).2
  filter_upwards [hm.2.1] with ω r
  exact pow_le_pow_left₀ (sub_nonneg.mpr (mul_le_of_le_one_left r.1 b1.le))
    (sub_le_sub_left (mul_le_mul_of_nonneg_right ab r.1) _) 2

theorem globalLoad : Candidate.C006 := by
  intro Ω inst μ prob M c ν n hm hb sym i den
  obtain ⟨f,m,nn,loc,pos,anti⟩ := den
  exact unimodal μ M c ν hm hb sym i ⟨f,m,nn,by rw [loc],pos,anti⟩
end Proof
example : LocalLoad.localLoad := Proof.unimodal
#print axioms Proof.unimodal
example : Candidate.C006 := Proof.globalLoad
#print axioms Proof.globalLoad
