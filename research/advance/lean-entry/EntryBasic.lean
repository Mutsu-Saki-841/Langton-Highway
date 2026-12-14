import Period13

/-! Finite words, exact entry, and the cardinality of a whole-plane tape.
The upper bound below is conditional on eventual entry. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 30000
set_option maxHeartbeats 50000000

abbrev Word := List Bool

def A : Word := [true,false,true,true,false,false,false,false,true,true,false,true,true,false,false,false,false,true,true,false,false,false,false,true]
def D : Word := [false,true,true,false,false,false,false,true,true,false,true,true,false,false,false,false,true,true,false,false,false,false,true,true]
def C : Word := [false,false,false,false,true,true,false,false,false,false,true]
def Q : Word := false :: true :: true :: C

def copies (g : Word) : Nat → Word
  | 0 => []
  | n+1 => g ++ copies g n

theorem copiesLen (g : Word) (n : Nat) : (copies g n).length = g.length*n := by
  induction n with
  | zero => simp [copies]
  | succ n ih => simp [copies,ih,Nat.mul_succ,Nat.add_comm]

theorem copiesEnd (g : Word) (n : Nat) : copies g (n+1) = copies g n ++ g := by
  induction n with
  | zero => simp [copies]
  | succ n ih =>
    rw [copies,ih,← List.append_assoc,← copies,ih]

def see : Nat → State → Word
  | 0, _ => []
  | n+1, s => black s :: see n (step s)

def stdWord (p : Nat) : Nat → Word
  | 0 => []
  | n+1 => decide (letter p = 1) :: stdWord (p+1) n

theorem seeLen (s : State) (n : Nat) : (see n s).length = n := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih => simp [see,ih]

theorem stdLen (p n : Nat) : (stdWord p n).length = n := by
  induction n generalizing p with
  | zero => rfl
  | succ n ih => simp [stdWord,ih]

theorem read_split (s : State) (n i : Nat) :
    reads s (n+i) = reads (run n s) i := by rw [reads,run_split]; rfl

theorem read_next (s : State) (i : Nat) :
    reads s (i+1) = reads (step s) i := rfl

theorem see_split (s : State) (m n : Nat) :
    see (m+n) s = see m s ++ see n (run m s) := by
  induction m generalizing s with
  | zero => simp [see,run]
  | succ m ih => rw [Nat.succ_add,see,ih,see,run,List.cons_append]

theorem seeTake (s : State) (i n : Nat) (le : i ≤ n) :
    (see n s).take i = see i s := by
  have e := see_split s i (n-i)
  rw [Nat.add_sub_of_le le] at e
  rw [e,List.take_append_of_le_length (by simp [seeLen])]
  exact List.take_of_length_le (by simp [seeLen])

theorem see_std (s : State) (p n : Nat) :
    see n s = stdWord p n ↔ ∀ i, i < n → reads s i = letter (p+i) := by
  induction n generalizing s p with
  | zero => simp [see,stdWord]
  | succ n ih =>
    rw [see,stdWord,List.cons.injEq,ih]
    have first : black s = decide (letter p = 1) ↔ reads s 0 = letter p := by
      change _ ↔ bit s = _
      rw [← bit_black s]
      have := bit_bound s
      have := letter_bound p
      simp only [decide_eq_decide]
      omega
    rw [first]
    constructor
    · rintro ⟨h,q⟩ (i|i) hi
      · exact h
      · rw [read_next,show p+(i+1)=p+1+i by omega]; exact q _ (by omega)
    · intro h
      refine ⟨h 0 (by omega),?_⟩
      intro i hi
      rw [← read_next,show p+1+i=p+(i+1) by omega]
      exact h _ (by omega)

theorem see_eq (s t : State) (n : Nat) :
    see n s = see n t ↔ ∀ i, i < n → reads s i = reads t i := by
  induction n generalizing s t with
  | zero => simp [see]
  | succ n ih =>
    rw [see,see,List.cons.injEq,ih]
    constructor
    · rintro ⟨u,v⟩ (i|i) hi
      · change bit s = bit t
        simp [bit,u]
      · exact v _ (by omega)
    · intro h
      have b : bit s = bit t := h 0 (by omega)
      exact ⟨by rw [← bit_black s,← bit_black t,b],fun i hi => h (i+1) (by omega)⟩

def Block (s : State) (w : Word) : Prop := see w.length s = w

theorem blockAppend (s : State) (u v : Word) :
    Block s (u++v) ↔ Block s u ∧ Block (run u.length s) v := by
  unfold Block
  rw [List.length_append,see_split]
  exact ⟨fun h => List.append_inj h (seeLen _ _),fun ⟨h,k⟩ => by rw [h,k]⟩

theorem blockCons (s : State) (b : Bool) (u : Word) :
    Block s (b::u) ↔ black s = b ∧ Block (step s) u := by
  simp only [Block,see,List.cons.injEq]

def Recurs (s : State) (p : Nat) : Prop := ∀ t, reads s t = letter (p+t)

def StandardAt (s : State) (e : Nat) : Prop := ∃ p, p < 104 ∧ Recurs (run e s) p

def Exact (s : State) (e : Nat) : Prop :=
  StandardAt s e ∧ ∀ i, i < e → ¬StandardAt s i

def Nine (s : State) : Prop := ∀ i, atStart (run i s) 9

def Complete (s : State) (w : Word) (p : Nat) : Prop :=
  Block s w ∧ Recurs (run w.length s) p

theorem completeAppend (s : State) (u v : Word) (p : Nat) :
    Complete s (u++v) p ↔ Block s u ∧ Complete (run u.length s) v p := by
  simp only [Complete,blockAppend,List.length_append,run_split,and_assoc]

theorem completeCons (s : State) (b : Bool) (v : Word) (p : Nat) :
    Complete s (b::v) p ↔ black s = b ∧ Complete (step s) v p := by
  simp only [Complete,blockCons,run,and_assoc]

theorem completeNil (s : State) (p : Nat) : Complete s [] p ↔ Recurs s p := by
  simp [Complete,Block,see,run]

theorem Complete.withMore {s : State} {w : Word} {p : Nat}
    (h : Complete s w p) (n : Nat) : Block s (w ++ stdWord p n) := by
  apply (blockAppend _ _ _).mpr
  refine ⟨h.1,?_⟩
  rw [Block,stdLen,see_std]
  exact fun i _ => h.2 i

theorem Complete.same {s t : State} {w : Word} {p : Nat}
    (a : Complete s w p) (b : Complete t w p) : reads s = reads t := by
  funext i
  by_cases h : i < w.length
  · exact (see_eq _ _ _).mp (a.1.trans b.1.symm) _ h
  · rw [show i=w.length+(i-w.length) by omega,read_split,read_split,a.2,b.2]

theorem Complete.transfer {s t : State} {w : Word} {p : Nat}
    (a : Complete s w p) (e : reads s = reads t) : Complete t w p := by
  refine ⟨?_,?_⟩
  · exact ((see_eq _ _ _).mpr (fun i _ => congrFun e.symm i)).trans a.1
  · intro i
    rw [← read_split,← e,read_split,a.2]

def gate (u : Word) : Bool :=
  (List.range 104).any fun p => stdWord p 9 == u

theorem gate_iff (s : State) : gate (see 9 s) = true ↔ atStart s 9 := by
  simp only [gate,List.any_eq_true,List.mem_range,beq_iff_eq,atStart,legal]
  exact exists_congr fun p => and_congr_right fun _ => eq_comm.trans (see_std s p 9)

def Mass (s : State) (m : Nat) : Prop := ∃ l : List Point,
  l.Nodup ∧ l.length = m ∧ ∀ p, s.tape p = true ↔ p ∈ l

def latest (m : Nat) := if m % 2 = 1 then 12*m-97 else 12*m-106

def Peak (s : State) (m : Nat) : Prop := ∃ n, 1 ≤ n ∧
  ((m = 9+2*n ∧ Complete s (C ++ copies A n) 0) ∨
   (m = 10+2*n ∧ Complete s (Q ++ copies A n) 0))

def Limit (s : State) (m e : Nat) : Prop :=
  11 ≤ m ∧ e ≤ latest m ∧ (e = latest m → Peak s m)

theorem latestStrict {a b : Nat} (ha : 11 ≤ a) (h : a < b) :
    latest a < latest b := by
  unfold latest
  split <;> split <;> omega

theorem distinctMap {l : List Point} (h : l.Nodup) (f : Point → Point)
    (inj : ∀ a b, f a = f b → a = b) : (l.map f).Nodup :=
  List.pairwise_map.mpr (List.Pairwise.imp (fun {a b} ne eq => ne (inj a b eq)) h)

theorem sizeBound {l t : List Point} (h : l.Nodup)
    (sub : ∀ a, a ∈ l → a ∈ t) : l.length ≤ t.length := by
  induction l generalizing t with
  | nil => simp
  | cons a l ih =>
    obtain ⟨ne,dis⟩ := List.nodup_cons.mp h
    have mem := sub a (by simp)
    have k := ih (t:=t.erase a) dis (by
      intro b hb
      exact (List.mem_erase_of_ne (show b ≠ a from fun e => ne (e ▸ hb))).mpr
        (sub b (by simp [hb])))
    rw [List.length_erase_of_mem mem] at k
    have pos : 0 < t.length := List.length_pos_of_mem mem
    simp only [List.length_cons]
    omega

theorem Mass.bound {s : State} {m : Nat} (mass : Mass s m) (l : List Point)
    (nodup : l.Nodup) (sub : ∀ q, q ∈ l → s.tape q = true) : l.length ≤ m := by
  obtain ⟨t,_,rfl,all⟩ := mass
  exact sizeBound nodup (fun a ha => (all a).mp (sub _ ha))

end Langton.Entry
