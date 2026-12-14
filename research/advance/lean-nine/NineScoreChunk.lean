import NineScoreQuick

namespace Langton.Nine.Elim
set_option maxRecDepth 100000
set_option maxHeartbeats 100000000

def advanceList (ms : List Message) (ls : List Factor) : List Factor :=
  match ms with
  | [] => ls
  | m::rest =>
    let pair := ls.partition (fun e => e.vars.contains m.cell)
    advanceList rest (packed m.vars m.code :: pair.2)

def valid (ms : List Message) (ls : List Factor) : Bool :=
  match ms with
  | [] => true
  | m::rest =>
    let pair := ls.partition (fun e => e.vars.contains m.cell)
    let out := packed m.vars m.code
    localLE pair.1 out && valid rest (out :: pair.2)

theorem combine (limit : Int) (a b : List Message) (ls : List Factor)
    (good : valid a ls = true)
    (next : cert limit b (advanceList a ls) = true) : cert limit (a ++ b) ls = true := by
  induction a generalizing ls with
  | nil => exact next
  | cons m a ih =>
    let pair := ls.partition (fun e => e.vars.contains m.cell)
    let out := packed m.vars m.code
    have step : localLE pair.1 out = true ∧ valid a (out :: pair.2) = true :=
      (Bool.and_eq_true _ _).mp good
    rw [List.cons_append,cert,Bool.and_eq_true]
    exact ⟨step.1,ih _ step.2 next⟩

def initial (x y z : Token) : List Factor :=
  let k := cuts x y z
  fastItems k (fastAnchors k.H)

open Entry

theorem edgeVerified (x y z : Token) (ms : List Message)
    (good : cert (rank9 y z - rank9 x y - 1) ms (initial x y z) = true)
    (B : Tape)
    (fit : ∀ q b, probe q (history (mark ++ tok x ++ tok y ++ tok z)) = some b → B q = b) :
    EdgeClaim x y z B := by
  apply edgeSound x y z ms _ B fit
  simp only [initial,fastItems_eq] at good
  exact good

end Langton.Nine.Elim
