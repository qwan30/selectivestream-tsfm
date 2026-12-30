import Solution.Stability
import Spec.Targets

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

