import PlusKernel
import RadiusWords

/-! Recover all six exact costs from the rolling word. In particular
    neither the sentinel nor a start before time zero is charged. -/

namespace Langton.Exclusion.Radius.Plus
open Motif
open Cost (hist score)

theorem credit {r : Nat} (hr : r ≤ 10) (s : State) (i : Nat) :
    fee r (hist s (i+10)) = if missing s r i then 1 else 0 := by
  have first : block s 10 i / 2^(10-r) = block s r i :=
    pack_prefix _ (fun _ => Nat.lt_succ_of_le (Windows.bit_bound _)) hr
  have phases : (fun z => z / 2^(10-r)) ∘ cycle 10 = cycle r := by
    funext a
    exact pack_prefix _ (fun _ => Nat.lt_succ_of_le (Windows.letter_bound _)) hr
  have eq : (Cost.ten.map (· / 2^(10-r))).contains (block s r i) = !missing s r i := by
    rw [Bool.eq_iff_iff,List.contains_iff_mem,Cost.ten_list,List.map_map,phases]
    simp only [List.mem_map,missing,Bool.not_not,List.any_eq_true,beq_iff_eq]
    apply exists_congr; intro j; exact and_congr Iff.rfl eq_comm
  simp only [fee,Cost.hist10,first,eq]
  cases missing s r i <;> rfl

theorem progress {r : Nat} (hr : r ≤ 10) (s : State) (n : Nat) :
    score s r (n+1) = score s r n + (if 9 ≤ n then fee r (hist s (n+1)) else 0) := by
  unfold score
  by_cases late : 9 ≤ n
  · rw [if_pos late,show n+1-9 = n-9+1 by omega,
        show hist s (n+1) = hist s (n-9+10) by rw [show n-9+10=n+1 by omega],
        credit hr,Cost.defects_add]
  · simp [late,show n+1-9=0 by omega,show n-9=0 by omega]

theorem small (r u : Nat) : fee r u ≤ 1 := by
  unfold fee
  dsimp only
  split <;> decide

theorem packet_small (u : Nat) : packet u ≤ 63 := by
  have := small 5 u
  have := small 6 u
  have := small 7 u
  have := small 8 u
  have := small 9 u
  have := small 10 u
  unfold packet
  omega

theorem rate_ok (u : Nat) : (rate (u%1024)).toNat = packet u := by
  have addr : u%1024 < fares.size := by simp [fares,ByteArray.size]; omega
  rw [rate,dif_pos addr]
  have unchanged (r : Nat) : fee r (u%1024) = fee r u := by simp [fee]
  have same : packet (u%1024) = packet u := by simp only [packet,unchanged]
  have := packet_small u
  simp [fares,ByteArray.get,same]
  omega

theorem coin_split (u : UInt32) :
    (coin u/32).toNat = fee 5 u.toNat ∧
    (coin u/16%2).toNat = fee 6 u.toNat ∧
    (coin u/8%2).toNat = fee 7 u.toNat ∧
    (coin u/4%2).toNat = fee 8 u.toNat ∧
    (coin u/2%2).toNat = fee 9 u.toNat ∧
    (coin u%2).toNat = fee 10 u.toNat := by
  have h : (coin u).toNat = packet u.toNat := by simp [coin,UInt32.toNat_mod,rate_ok]
  have := small 5 u.toNat
  have := small 6 u.toNat
  have := small 7 u.toNat
  have := small 8 u.toNat
  have := small 9 u.toNat
  have := small 10 u.toNat
  simp [UInt32.toNat_div,UInt32.toNat_mod,h,packet]
  omega

def Billing (s : State) (n : Nat) (f g i j l v : UInt32) : Prop :=
  score s 5 n = f.toNat ∧ score s 6 n = g.toNat ∧ score s 7 n = i.toNat ∧
  score s 8 n = j.toNat ∧ score s 9 n = l.toNat ∧ score s 10 n = v.toNat

theorem increment {s n k r} {f w : UInt32} (clock : n+(k+1) = cap)
    (hr : r ≤ 10) (prev : score s r n = f.toNat)
    (split : w.toNat = fee r (hist s (n+1))) :
    score s r (n+1) = (f+(if k ≤ cap-10 then w else 0)).toNat := by
  have := Cost.score_le s r n
  have := small r (hist s (n+1))
  rw [progress hr,prev,UInt32.toNat_add]
  by_cases late : 9 ≤ n
  · rw [if_pos late,if_pos (by omega : k ≤ cap-10),split]
    unfold cap at clock
    omega
  · have no : ¬ k ≤ cap-10 := by unfold cap at *; omega
    rw [if_neg late,if_neg no]
    simp

theorem Billing.next {s n k} {f g i j l v z : UInt32} (fees : Billing s n f g i j l v)
    (clock : n+(k+1) = cap) (seen : hist s (n+1) = z.toNat) :
    let w := if k ≤ cap-10 then coin z else 0
    Billing s (n+1) (f+w/32) (g+w/16%2) (i+w/8%2) (j+w/4%2) (l+w/2%2) (v+w%2) := by
  have parts := coin_split z
  rw [←seen] at parts
  obtain ⟨a,b,c,d,e,h⟩ := parts
  obtain ⟨a',b',c',d',e',h'⟩ := fees
  have next := And.intro (increment clock (by decide) a' a) (And.intro
    (increment clock (by decide) b' b) (And.intro (increment clock (by decide) c' c)
    (And.intro (increment clock (by decide) d' d) (And.intro
      (increment clock (by decide) e' e) (increment clock (by decide) h' h)))))
  by_cases test : k ≤ cap-10
  · simpa only [Billing,if_pos test] using next
  · simpa [Billing,test] using next

end Langton.Exclusion.Radius.Plus
