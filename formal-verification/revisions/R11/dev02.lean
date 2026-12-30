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

open MeasureTheory Candidate Set
noncomputable section
namespace Next
variable {Ω : Type} [MeasurableSpace Ω]

def mixture (μ : Measure Ω) (p : ℝ) (r n : Ω → ℝ) :=
  ∫ x, (1-p)*r x + p*n x ∂μ
def objective (μ : Measure Ω) (p : ℝ) (r n b : Ω → ℝ) :=
  (∫ x, r x ∂μ) + p/(1-p)*(∫ x, n x-b x ∂μ)

def C052 : Prop :=
  ∀ {Ω I : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (p : ℝ) (R N : I → Ω → ℝ) (B : Ω → ℝ),
    0 ≤ p → p < 1 → Integrable B μ →
    (∀ i, Integrable (R i) μ) → (∀ i, Integrable (N i) μ) →
    let A := fun i => mixture μ p (R i) (N i)
    let D := fun i => objective μ p (R i) (N i) B
    (∀ i j, A i ≤ A j ↔ D i ≤ D j) ∧
    (∀ i, (∀ j, A i ≤ A j) ↔ ∀ j, D i ≤ D j)

def sameBin (k : ℕ) (x y : ℝ) :=
  ∀ j : ℕ, 0 < j → j < k → (x < (3/2:ℝ)*j/k ↔ y < (3/2:ℝ)*j/k)
def step (k : ℕ) (d : ℝ → ℝ) :=
  (∀ x, 0 ≤ x → d x ∈ Icc (0:ℝ) 2) ∧
  ∀ x y, 0 ≤ x → 0 ≤ y → sameBin k x y → d x = d y
def scores (k : ℕ) (risk harm : (ℝ → ℝ) → ℝ) (h : ℝ) :=
  {v : ℝ | ∃ d, step k d ∧ harm d ≤ h ∧ risk d = v}
def C060 : Prop :=
  ∀ (k r : ℕ), 0 < k → 0 < r →
    (∀ d, step k d → step (k*r) d) ∧
    ∀ (risk harm : (ℝ → ℝ) → ℝ) (h : ℝ),
      (scores k risk harm h).Nonempty → BddBelow (scores (k*r) risk harm h) →
      sInf (scores (k*r) risk harm h) ≤ sInf (scores k risk harm h)

def regret (ν : Measure Ω) (q : Ω → ℝ) (u v : ℝ) :=
  ∫ x, q x*u + (1-q x)*v - min u v ∂ν
def C014 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (M : Ω → ℝ) (c : ℝ), magnitude μ M → binding μ M c →
    let C := risk μ M (clip M c)
    let L := risk μ M (line M (slope μ M c))
    ∃ t : ℝ, reverses C L ∧ 0 < t ∧ C t = L t ∧
      ∀ s b : ℝ, 0 ≤ s → s < t → t < b →
      let a := L s-C s
      let g := C b-L b
      0 < a ∧ 0 < g ∧
      ∀ {T X : Type} [MeasurableSpace T] [MeasurableSpace X]
        (ν : Measure T) [IsProbabilityMeasure ν] (obs : T → X)
        (hidden : T → ℝ → ℝ) (select : X → ℝ),
        let world := fun z x => (obs x, hidden x z)
        let data := fun z x => (world z x).1
        let q := fun z x => select (data z x)
        AEMeasurable obs ν → Measurable select → (∀ x, select x ∈ Icc (0:ℝ) 1) →
        let p := ∫ x, q s x ∂ν
        Measure.map (data s) ν = Measure.map (data b) ν ∧
        p = (∫ x, q b x ∂ν) ∧
        regret ν (q s) (C s) (L s) = (1-p)*a ∧
        regret ν (q b) (C b) (L b) = p*g ∧
        0 < a*g/(a+g) ∧ a*g/(a+g) ≤
          max (regret ν (q s) (C s) (L s)) (regret ν (q b) (C b) (L b))
end Next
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



open MeasureTheory Decisions Candidate
noncomputable section
namespace PairLaw
def C002 : Prop :=
  Decisions.C002 ∧
  (∀ {T : Type} [MeasurableSpace T] (ν : Measure T) [IsProbabilityMeasure ν]
     (d : T → ℝ), AEMeasurable d ν → (∀ᵐ x ∂ν, |d x| ≤ 6) →
     Integrable (fun x => pairGain (d x) (d x)) ν ∧
     (∫ x, pairGain (d x) (d x) ∂ν) ≤ 1/10) ∧
  (1/10 ≤ Real.sqrt (6/10) ∧ Real.sqrt (6/10) ≤ 2 ∧
   1/10 < Real.sqrt (119/100) ∧ Real.sqrt (119/100) < 2)

def C061 : Prop :=
  ∀ {Ω : Type} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (M : Ω → ℝ), AEMeasurable M μ → (∀ᵐ x ∂μ, 0 ≤ M x) →
    (∀ c : ℝ, 0 ≤ c → (∀ᵐ x ∂μ, c ≤ M x) → ∀ᵐ x ∂μ, clip M c x = c) ∧
    (∀ c : ℝ, 0 ≤ c → (∀ᵐ x ∂μ, clip M c x ≤ 6) →
      price μ (clip M c) 6 = energy μ (clip M c)/12) ∧
    ((∀ᵐ x ∂μ, M x = 1/10 ∨ M x = 2) → μ.real {x | M x = 1/10} = 1/2 →
      let c := Real.sqrt (119/100)
      let C := clip M c
      (∀ᵐ x ∂μ, |C x| ≤ 6) ∧ price μ C 6 = 1/20 ∧
      gain μ M C = (1/10+c)/2 ∧
      ∀ d : Ω → ℝ, AEMeasurable d μ → (∀ᵐ x ∂μ, |d x| ≤ 6) →
       price μ d 6 ≤ 1/20 → gain μ M d ≤ gain μ M C)
end PairLaw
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



open MeasureTheory Decisions Candidate Set
noncomputable section
namespace Proof.Quant
def deficit (p : ℕ) (r v x : ℝ) := max (r^p-|x-v|^p) 0

lemma deficitCont (p : ℕ) (r v : ℝ) : Continuous (deficit p r v) := by
  unfold deficit
  fun_prop

lemma deficitInt (p : ℕ) {r : ℝ} (hr : 0 ≤ r) (v : ℝ) :
    (∫ x, deficit p r v x) = 2*(r*r^p-r^(p+1)/((p:ℝ)+1)) := by
  have shift : (∫ x, deficit p r v x) = ∫ x, deficit p r 0 x := by
    simpa [deficit,sub_eq_add_neg] using
      (integral_add_right_eq_self (fun x : ℝ => max (r^p-|x|^p) 0) (-v))
  have trim : (∫ x in Icc (-r) r, deficit p r 0 x) = ∫ x, deficit p r 0 x := by
    apply setIntegral_eq_integral_of_forall_compl_eq_zero
    intro x hx
    have h : r ≤ |x| := le_of_not_ge fun a => hx (abs_le.mp a)
    unfold deficit
    rw [sub_zero]
    exact max_eq_right (sub_nonpos.mpr (pow_le_pow_left₀ hr h p))
  have pos : (∫ x in (0:ℝ)..r, deficit p r 0 x) = r*r^p-r^(p+1)/((p:ℝ)+1) := by
    have e : (∫ x in (0:ℝ)..r, deficit p r 0 x) = ∫ x in (0:ℝ)..r, r^p-x^p := by
      apply intervalIntegral.integral_congr
      rw [uIcc_of_le hr]
      intro x hx
      unfold deficit
      rw [sub_zero,abs_of_nonneg hx.1,max_eq_left (sub_nonneg.mpr
        (pow_le_pow_left₀ hx.1 hx.2 p))]
    rw [e,intervalIntegral.integral_sub (continuous_const.intervalIntegrable _ _)
      ((show Continuous (fun x : ℝ => x^p) by fun_prop).intervalIntegrable _ _),
      intervalIntegral.integral_const,integral_pow,smul_eq_mul]
    simp
  have neg : (∫ x in (-r)..0, deficit p r 0 x) = r*r^p-r^(p+1)/((p:ℝ)+1) := by
    have e := intervalIntegral.integral_comp_neg (a := 0) (b := r) (deficit p r 0)
    simp only [neg_zero,deficit,sub_zero,abs_neg] at e
    simpa only [deficit,sub_zero] using e.symm.trans (by simpa only [deficit,sub_zero] using pos :
      (∫ x in (0:ℝ)..r, max (r^p-|x|^p) 0) = r*r^p-r^(p+1)/((p:ℝ)+1))
  have h := deficitCont p r 0
  rw [shift,← trim,integral_Icc_eq_integral_Ioc,← intervalIntegral.integral_of_le
    (show -r ≤ r by linarith),← intervalIntegral.integral_add_adjacent_intervals
    (h.intervalIntegrable (-r) 0) (h.intervalIntegrable 0 r),neg,pos,two_mul]

lemma deficitBound (p : ℕ) {r : ℝ} (hr : 0 ≤ r) (v a : ℝ) :
    (∫ x in Icc (0:ℝ) a, deficit p r v x) ≤ 2*(r*r^p-r^(p+1)/((p:ℝ)+1)) := by
  have trim : Integrable (deficit p r v) := by
    have e : (Icc (v-r) (v+r)).indicator (deficit p r v) = deficit p r v := by
      funext x
      by_cases hx : x ∈ Icc (v-r) (v+r)
      · exact indicator_of_mem hx _
      rw [indicator_of_not_mem hx]
      have h : r ≤ |x-v| := by
        by_contra! lt
        obtain ⟨l,u⟩ := abs_lt.mp lt
        exact hx ⟨by linarith,by linarith⟩
      exact (max_eq_right (sub_nonpos.mpr (pow_le_pow_left₀ hr h p))).symm
    rw [← e]
    exact (integrable_indicator_iff measurableSet_Icc).mpr (deficitCont p r v).integrableOn_Icc
  rw [← deficitInt p hr v]
  exact setIntegral_le_integral trim (Filter.Eventually.of_forall fun x => le_max_right _ _)

def envelope {K : ℕ} (p : ℕ) (r : ℝ) (v : Fin K → ℝ) (x : ℝ) :=
  r^p - ∑ i, deficit p r (v i) x

lemma below {K : ℕ} (p : ℕ) (r : ℝ) (v : Fin K → ℝ) (x : ℝ) (j : Fin K) :
    envelope p r v x ≤ |x-v j|^p := by
  have e : deficit p r (v j) x ≤ ∑ i, deficit p r (v i) x :=
    Finset.single_le_sum (f := fun i => deficit p r (v i) x)
      (fun _ _ => le_max_right _ _) (Finset.mem_univ j)
  unfold envelope
  linarith [(show r^p-|x-v j|^p ≤ deficit p r (v j) x from le_max_left _ _)]

lemma areaBound {K : ℕ} (p : ℕ) {r a : ℝ} (hr : 0 ≤ r) (ha : 0 ≤ a) (v : Fin K → ℝ) :
    a*r^p-(K:ℝ)*(2*(r*r^p-r^(p+1)/((p:ℝ)+1))) ≤
      ∫ x in Icc (0:ℝ) a, envelope p r v x := by
  have i (j : Fin K) (_ : j ∈ Finset.univ) :
      IntegrableOn (deficit p r (v j)) (Icc (0:ℝ) a) := (deficitCont _ _ _).integrableOn_Icc
  have sum := Finset.sum_le_sum (s := Finset.univ) fun j _ => deficitBound p hr (v j) a
  simp only [Finset.sum_const,Finset.card_univ,Fintype.card_fin,nsmul_eq_mul] at sum
  unfold envelope
  rw [integral_sub (integrable_const _) (integrable_finset_sum _ i),
    integral_finset_sum _ i,setIntegral_const,smul_eq_mul,Real.volume_real_Icc_of_le ha,sub_zero]
  exact sub_le_sub le_rfl sum
end Proof.Quant

namespace Proof.Quant
variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
variable {M d : Ω → ℝ} {L c : ℝ} {K : ℕ}

lemma lawBound (m : AEMeasurable M μ)
    (law : Measure.map M μ = (ENNReal.ofReal L)⁻¹ • volume.restrict (Icc 0 L)) :
    ∀ᵐ x ∂μ, M x ∈ Icc 0 L := by
  apply ae_of_ae_map m
  rw [law]
  exact Measure.ae_smul_measure (ae_restrict_mem measurableSet_Icc) _

omit [IsProbabilityMeasure μ] in
lemma lower (m : AEMeasurable M μ)
    (law : Measure.map M μ = (ENNReal.ofReal L)⁻¹ • volume.restrict (Icc 0 L))
    (hL : 0 < L) {p : ℕ} {r a : ℝ} (hr : 0 ≤ r) (ha : 0 ≤ a) (hal : a ≤ L)
    (v : Fin K → ℝ) (hv : ∀ᵐ x ∂μ, ∃ i, d x = v i)
    {f : Ω → ℝ} (hf : Integrable f μ) (hn : ∀ᵐ x ∂μ, 0 ≤ f x)
    (hb : ∀ᵐ x ∂μ, M x ≤ a → |M x-d x|^p ≤ f x) :
    (a*r^p-(K:ℝ)*(2*(r*r^p-r^(p+1)/((p:ℝ)+1))))/L ≤ ∫ x, f x ∂μ := by
  let g := envelope p r v
  let t := Icc 0 a
  have ct : Continuous g := by
    unfold g envelope deficit
    fun_prop
  have mt : MeasurableSet t := measurableSet_Icc
  have mg : Measurable (t.indicator g) := ct.measurable.indicator mt
  have inc : t ⊆ Icc 0 L := Icc_subset_Icc le_rfl hal
  have ints : Integrable (t.indicator g) (Measure.map M μ) := by
    rw [law]
    apply Integrable.smul_measure _ (ENNReal.inv_ne_top.mpr (ENNReal.ofReal_ne_zero_iff.mpr hL))
    rw [integrable_indicator_iff mt]
    exact ct.integrableOn_Icc.mono_set (Subset.refl _) |>.mono_measure
      (Measure.restrict_le_self)
  have ig := (integrable_map_measure mg.aestronglyMeasurable m).mp ints
  have eq : (∫ x, (t.indicator g ∘ M) x ∂μ) = (∫ x in Icc (0:ℝ) a, g x)/L := by
    change (∫ x, t.indicator g (M x) ∂μ) = _
    rw [← integral_map m mg.aestronglyMeasurable,law,integral_smul_measure,
      ENNReal.toReal_inv,ENNReal.toReal_ofReal hL.le,smul_eq_mul,integral_indicator mt,
      Measure.restrict_restrict mt,inter_eq_left.mpr inc,div_eq_inv_mul]
  refine (div_le_div_of_nonneg_right (areaBound p hr ha v) hL.le).trans ?_
  rw [← eq]
  apply integral_mono_ae ig hf
  filter_upwards [hv,hn,hb] with x h1 h2 h3
  rw [Function.comp_apply]
  by_cases hx : M x ∈ t
  · obtain ⟨j,hj⟩ := h1
    rw [indicator_of_mem hx]
    have h := h3 hx.2
    rw [hj] at h
    exact (below p r v (M x) j).trans h
  · rwa [indicator_of_not_mem hx]

lemma bounded (m : AEMeasurable M μ) (h : ∀ᵐ x ∂μ, M x ∈ Icc (0:ℝ) 6) :
    Integrable M μ ∧ Integrable (fun x => M x^2) μ := by
  have b : ∀ᵐ x ∂μ, ‖M x‖ ≤ (6:ℝ) := by
    filter_upwards [h] with x hx
    rw [Real.norm_eq_abs,abs_of_nonneg hx.1]
    exact hx.2
  have i := (integrable_const (6:ℝ)).mono' m.aestronglyMeasurable b
  exact ⟨i,by simpa only [pow_two] using i.bdd_mul' m.aestronglyMeasurable b⟩

omit [IsProbabilityMeasure μ] in
lemma price (h : ∀ᵐ x ∂μ, d x ∈ Icc (0:ℝ) 6) :
    Decisions.price μ d 6 = energy μ d / 12 := by
  apply priceSix
  filter_upwards [h] with x hx
  rw [abs_of_nonneg hx.1]; exact hx.2

lemma grid (m : AEMeasurable M μ) (hm : ∀ᵐ x ∂μ, M x ∈ Icc (0:ℝ) 6)
    (hc : 0 < c) (hk : 2 ≤ K) :
    let C := fun x => min (M x) c
    ∃ d, steps μ d K ∧ Decisions.price μ d 6 ≤ Decisions.price μ C 6 ∧
      gain μ M C-gain μ M d ≤ c/((K:ℝ)-1) := by
  intro C
  let r := c/((K:ℝ)-1)
  have kt : (2:ℝ) ≤ K := by exact_mod_cast hk
  have kp : 0 < (K:ℝ)-1 := by linarith
  have hr : 0 < r := div_pos hc kp
  have eq : r*((K:ℝ)-1) = c := div_mul_cancel₀ _ kp.ne'
  let j := fun x => ⌊C x/r⌋₊
  let D := fun x => (j x:ℝ)*r
  have mc : AEMeasurable C μ := m.min aemeasurable_const
  have md : AEMeasurable D μ := by
    have mon : Monotone (fun t : ℝ => (⌊t/r⌋₊:ℝ)*r) := by
      intro a b hab
      exact mul_le_mul_of_nonneg_right
        (Nat.cast_le.mpr (Nat.floor_mono (div_le_div_of_nonneg_right hab hr.le))) hr.le
    have me := mon.measurable
    exact me.comp_aemeasurable mc
  have bc : ∀ᵐ x ∂μ, C x ∈ Icc (0:ℝ) 6 :=
    hm.mono fun x h => ⟨le_min h.1 hc.le,(min_le_left _ _).trans h.2⟩
  have point : ∀ᵐ x ∂μ, j x < K ∧ D x ∈ Icc 0 (C x) ∧ C x-D x ≤ r := by
    filter_upwards [bc] with x hx
    have a : (j x:ℝ)*r ≤ C x := (le_div_iff₀ hr).mp (Nat.floor_le (div_nonneg hx.1 hr.le))
    have b : C x < ((j x:ℝ)+1)*r := (div_lt_iff₀ hr).mp (Nat.lt_floor_add_one (C x/r))
    have e : C x ≤ c := min_le_right _ _
    have k : (j x:ℝ) < K := by
      apply lt_of_not_ge
      intro hh
      nlinarith [mul_le_mul_of_nonneg_right hh hr.le]
    exact ⟨by exact_mod_cast k,⟨by unfold D; positivity,a⟩,by unfold D; linarith⟩
  have bd : ∀ᵐ x ∂μ, D x ∈ Icc (0:ℝ) 6 :=
    (point.and bc).mono fun x h => ⟨h.1.2.1.1,h.1.2.1.2.trans h.2.2⟩
  obtain ⟨im,_⟩ := bounded m hm
  obtain ⟨ic,ic2⟩ := bounded mc bc
  obtain ⟨id',id2⟩ := bounded md bd
  refine ⟨D,⟨md,bd,⟨fun i => (i.val:ℝ)*r,point.mono fun x h => ⟨⟨j x,h.1⟩,rfl⟩⟩⟩,?_,?_⟩
  · rw [price bd,price bc]
    apply div_le_div_of_nonneg_right _ (by norm_num)
    exact integral_mono_ae id2 ic2 (point.mono fun x h => pow_le_pow_left₀ h.2.1.1 h.2.1.2 _)
  · have ig : Integrable (fun x => |M x|-|M x-C x|) μ := im.abs.sub (im.sub ic).abs
    have ih : Integrable (fun x => |M x|-|M x-D x|) μ := im.abs.sub (im.sub id').abs
    unfold gain
    rw [← integral_sub ig ih]
    have cmp := integral_mono_ae (ig.sub ih) (integrable_const r) (by
      filter_upwards [point] with x h
      change |M x|-|M x-C x|-(|M x|-|M x-D x|) ≤ r
      have a : C x ≤ M x := min_le_left _ _
      rw [abs_of_nonneg (sub_nonneg.mpr a),abs_of_nonneg (sub_nonneg.mpr (h.2.1.2.trans a))]
      linarith [h.2.2])
    simpa [Measure.real] using cmp
end Proof.Quant


namespace Proof
open Quant
theorem quant : Decisions.C015 := by
  intro Ω inst μ prob M c L K hc hL h6 hk m law C
  have lp := hc.trans hL
  have c6 := hL.le.trans h6
  have kp : (0:ℝ) < K := by exact_mod_cast (show 0 < K from hk)
  have hm : ∀ᵐ x ∂μ, M x ∈ Icc (0:ℝ) 6 :=
    (lawBound m law).mono fun x hx => ⟨hx.1,hx.2.trans h6⟩
  have mc : AEMeasurable C μ := m.min aemeasurable_const
  have bc : ∀ᵐ x ∂μ, C x ∈ Icc (0:ℝ) 6 :=
    hm.mono fun x h => ⟨le_min h.1 hc.le,(min_le_left _ _).trans h.2⟩
  refine ⟨?_,grid m hm hc⟩
  rintro d ⟨md,bd,v,hv⟩ cost
  rw [Quant.price bd,Quant.price bc] at cost
  have eb : energy μ d ≤ energy μ C := by linarith
  obtain ⟨im,_⟩ := bounded m hm
  obtain ⟨ic,ic2⟩ := bounded mc bc
  obtain ⟨id',id2⟩ := bounded md bd
  let f := fun x => (d x-C x)^2
  let g := fun x => |M x-d x|-|M x-C x|
  have il : Integrable (fun x => |M x-d x|) μ := (im.sub id').abs
  have ir : Integrable (fun x => |M x-C x|) μ := (im.sub ic).abs
  have ig : Integrable g μ := il.sub ir
  have gap : gain μ M C - gain μ M d = ∫ x, g x ∂μ := by
    unfold gain g
    rw [integral_sub im.abs ir,integral_sub im.abs il,integral_sub il ir]
    ring
  have fi : Integrable f μ := by
    have h : Integrable (fun x => d x-C x) μ := id'.sub ic
    have b : ∀ᵐ x ∂μ, ‖d x-C x‖ ≤ (6:ℝ) := by
      filter_upwards [bd,bc] with x a b
      rw [Real.norm_eq_abs,abs_le]
      constructor <;> linarith [a.1,a.2,b.1,b.2]
    simpa only [f,pow_two] using h.bdd_mul' h.aestronglyMeasurable b
  refine ⟨?_,?_,?_⟩
  · rw [gap]
    exact c039 μ M d c m md hm bd hc c6 eb
  · have lo := lower m law lp (p := 2) (r := c/(2*K)) (by positivity)
      hc.le hL.le v hv fi (Filter.Eventually.of_forall fun x => sq_nonneg _) (by
        filter_upwards with x
        intro hx
        unfold f C
        rw [min_eq_left hx,sq_abs,sub_sq_comm])
    have a : c^2/(24*L*(K:ℝ)^2) =
        ((c*(c/(2*K))^2-(K:ℝ)*(2*((c/(2*K))*(c/(2*K))^2-
        (c/(2*K))^(2+1)/((2:ℕ)+1:ℝ))))/L)/(2*c) := by
      norm_num
      field_simp
      ring
    rw [a]
    exact div_le_div_of_nonneg_right lo (by positivity)
  · let D := fun x => (d x)^2
    let E := fun x => (C x)^2
    let z := fun x => g x + (D x-E x)/(2*c)
    have diff : Integrable (fun x => D x-E x) μ := id2.sub ic2
    have iz : Integrable z μ := ig.add (diff.div_const _)
    have nn : ∀ᵐ x ∂μ, 0 ≤ z x := by
      filter_upwards [hm,bd] with x a b
      have e := c028 (M x) c (d x) a.1 a.2 hc c6 b.1 b.2
      unfold z g E D C
      rw [sub_div]
      linarith [div_nonneg (sq_nonneg (d x-min (M x) c)) (show 0 ≤ 2*c by positivity)]
    have lo := lower m law lp (p := 1) (r := c/(4*K)) (by positivity)
      (show 0 ≤ c/2 by positivity) (by linarith) v hv (iz.const_mul 2)
      (nn.mono fun x h => mul_nonneg (by norm_num) h) (by
        filter_upwards [hm,bd] with x a b
        intro hx
        have e := c029 (M x) c (d x) hc c6 a.1 hx b.1 b.2
        unfold z g D E C
        rw [min_eq_left (by linarith : M x ≤ c),sub_self,abs_zero,pow_one]
        linarith)
    rw [integral_const_mul] at lo
    have zle : (∫ x, z x ∂μ) ≤ ∫ x, g x ∂μ := by
      unfold z
      rw [integral_add ig (diff.div_const _),integral_div,integral_sub id2 ic2]
      exact add_le_of_nonpos_right (div_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr eb)
        (by positivity))
    have a : (c/2*(c/(4*K))^1-(K:ℝ)*(2*((c/(4*K))*(c/(4*K))^1-
        (c/(4*K))^(1+1)/((1:ℕ)+1:ℝ))))/L = 2*(c^2/(32*L*(K:ℝ))) := by
      norm_num
      field_simp
      ring
    rw [a] at lo
    rw [gap]
    linarith
end Proof
example : Decisions.C015 := Proof.quant
#print axioms Proof.quant
