import ExSpecial
import Blank

/-! Exact onset and both original counts on the normalized half-lines.
    Indices are shifted because the present partition uses h(anchor) ≥ 272. -/

namespace Langton.Exclusion

theorem original_blank : allWhite = Blank.initial := rfl

def Values (s : State) (e count5 count10 : Nat) : Prop :=
  StandardFrom s e ∧ (∀ n, StandardFrom s n → e ≤ n) ∧
  ∀ n ≥ e, Motif.defects s 5 n = count5 ∧ Motif.defects s 10 n = count10

private theorem exact_values {s : State} {e d f : Nat} (ok : Deep.Exact s e d)
    (low : ∀ n ≥ e, Motif.count s n = f) : Values s e f d := by
  refine ⟨ok.1,ok.2.1,?_⟩
  intro n hn
  obtain ⟨b,constant⟩ := ok.2.2
  refine ⟨(Motif.five_exact s n).trans (low n hn),?_⟩
  rw [Motif.defects_stable s 10 e n ok.1 hn,
      ←Motif.defects_stable s 10 e (n+b) ok.1 (by omega),Blank.defects_ten]
  exact constant _ (by omega)

theorem short_values (j : Fin 17) (k : Nat) :
    Values (seed (translates (shortCase j).1 (later (shortCase j).2 k)))
      (Short.E j (offset j+k)) (Motif.shortTotal j (offset j+k))
      (Short.D j (offset j+k)) := by
  rw [short_eq]
  exact exact_values (Short.exact_all _ _) (Motif.short_count _ _)

theorem deep_values (k : Nat) :
    Values (seed (translates deepCase.1 (later deepCase.2 k)))
      (Deep.E (3+k)) (Motif.deepTotal (3+k)) (Deep.D (3+k)) := by
  rw [deep_eq]
  exact exact_values (Deep.exact_all _) (Motif.deep_count _)

end Langton.Exclusion
