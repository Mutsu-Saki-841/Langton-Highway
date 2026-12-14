import EntryCheck

/-! A transparent census. This audit is separate from the soundness
proof, which only needs the one-sided inclusion given by passes. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 60000
set_option exponentiation.threshold 512
set_option maxHeartbeats 100000000

theorem mask9Check :
    (List.range 104).foldl (fun z p => z ||| 2^index9 (stdWord p 9)) 0 = mask9 := by decide

def census (k : Kind) : Nat → Cursor → Nat × Nat
  | 0, _ => (1,1)
  | n+1, r =>
    let l := if permits k r false then census k n (r.before false) else (0,0)
    let h := if permits k r true then census k n (r.before true) else (0,0)
    (1+l.1+h.1, l.2+h.2)

theorem treeSizes :
    census .z 24 (root .z) = (33,1) ∧
    census .a 47 (root .a) = (133,3) ∧
    census .d 48 (root .d) = (134,3) := by decide

#print axioms mask9Check
#print axioms treeSizes
end Langton.Entry
