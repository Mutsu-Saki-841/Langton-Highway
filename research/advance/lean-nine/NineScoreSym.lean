import NineScoreBase

namespace Langton.Nine
set_option maxRecDepth 30000
set_option maxHeartbeats 100000000

private theorem half_bits : ∀ a b c d e f g h i : Bool,
    rawValue (rot (rot ⟨a,b,c,d,e,f,g,h,i⟩)) = rawValue ⟨a,b,c,d,e,f,g,h,i⟩ := by
  decide

theorem rawValue_half (s : Face) : rawValue (rot (rot s)) = rawValue s :=
  half_bits s.a s.b s.c s.d s.e s.f s.g s.h s.i

theorem rawValue_blank : rawValue ⟨false,false,false,false,false,false,false,false,false⟩ = 0 :=
  by decide

end Langton.Nine
