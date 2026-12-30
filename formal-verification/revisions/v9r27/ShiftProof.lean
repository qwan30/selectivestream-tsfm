import Spec.Shift
open Revision
namespace Proof
theorem shift : Revision.C050 := by
  intro I y b u t fit g
  have e : (fun i => ((y i+t) - (b i+t), (u i+t) - (b i+t))) =
      (fun i => (y i - b i, u i - b i)) := by
    funext i
    simp only [add_sub_add_right_eq_sub]
  dsimp only
  rw [e]
  refine ⟨rfl, ?_⟩
  intro Y B U
  unfold excess predict
  rw [add_sub_add_right_eq_sub, add_sub_add_right_eq_sub]
  constructor
  · ring
  · congr 2
    ring
end Proof
