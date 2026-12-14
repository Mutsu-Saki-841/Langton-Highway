import RadiusReview

/-! Every ordinary base before copying has a bounded entry time
    and the given simultaneous bounds at window lengths 5–21. -/

namespace Langton.Exclusion.Radius
open Fast Motif

theorem passes_limit {s : Shape} {e f g r : Nat} (fit : fits s)
    (stop : Cost.Stop (seed s) e) (endAt : Cost.End (seed s) e f g)
    (late : 20 ≤ e) (hr : r ≤ 21) (p : passes s e g r) :
    defects (seed s) r e ≤ peak r := by
  simp only [passes,Bool.or_eq_true,decide_eq_true_eq,Option.any_eq_true] at p
  rcases p with cap | ⟨v,test,le⟩
  · refine Nat.le_trans ?_ cap
    split
    · rw [←endAt.ten]
      exact nested _ ‹r ≤ 10› _
    · exact length_le .. 
  · rw [recount_exact fit stop late hr test]
    exact le

theorem small_of_good {s : Shape} {e f g : Nat} (fit : fits s) (stop : Cost.Stop (seed s) e)
    (endAt : Cost.End (seed s) e f g) (ok : good s e f g) : Small (seed s) e := by
  simp only [good,Bool.and_eq_true,decide_eq_true_eq,List.all_eq_true] at ok
  intro r low high
  have parts := selected ⟨r,by omega⟩ low
  dsimp only at parts
  by_cases late : 20 ≤ e
  · rcases parts.2 with rfl | rfl | ⟨mem,le,bnd,eq⟩
    · rw [endAt.five]; exact ok.1.1
    · rw [endAt.ten]; exact ok.1.2
    · rw [←eq]
      exact Nat.le_trans (nested _ le _) (passes_limit fit stop endAt late bnd (ok.2 _ mem))
  · exact Nat.le_trans (length_le ..) (by omega)

theorem single_sound {s : Shape} (ok : single s) : Direct (seed s) := by
  simp only [single,Option.any_eq_true] at ok
  obtain ⟨z,found,cert⟩ := ok
  obtain ⟨_,fit,bound,stop,endAt⟩ := tryBoard_sound (j:=1) virgin (by decide) (by decide) found
  exact ⟨_,bound,endAt.standard,small_of_good fit stop endAt cert⟩

theorem batch_sound {s : Shape} {ps : List Site} {j : Nat} {a : ByteArray}
    (safe : Safe a (j-1)) (low : 1 ≤ j) (high : j ≤ 255)
    (done : batch s ps j a) : ∀ p ∈ ps, Direct (seed (translates s p)) := by
  induction ps generalizing j a with
  | nil => simp
  | cons p ps ih =>
    rw [batch] at done
    split at done
    · contradiction
    · rename_i z found
      obtain ⟨next,fit,bound,stop,endAt⟩ := tryBoard_sound safe low high found
      obtain ⟨ok,rest⟩ := (Bool.and_eq_true _ _).mp done
      intro q hq
      rcases List.mem_cons.mp hq with rfl | hq
      · exact ⟨_,bound,endAt.standard,small_of_good fit stop endAt ok⟩
      · split at rest
        · exact ih (j:=1) virgin (by decide) (by decide) rest q hq
        · exact ih (j:=j+1) next (by omega) (by omega) rest q hq

theorem near_sound {s : Shape} (done : near s) :
    ∀ p ∈ direct s, Direct (seed (translates s p)) :=
  batch_sound (j:=1) virgin (by decide) (by decide) done

end Langton.Exclusion.Radius
