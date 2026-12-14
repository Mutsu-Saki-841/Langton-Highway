import NineAlphabet

/-! Shared definitions for the three-token local potential. -/
namespace Langton.Nine
open Entry
set_option maxRecDepth 50000
set_option maxHeartbeats 60000000

structure Face where
  a : Bool
  b : Bool
  c : Bool
  d : Bool
  e : Bool
  f : Bool
  g : Bool
  h : Bool
  i : Bool
  deriving BEq, DecidableEq, Repr

def sample (B : Tape) (p : Point) : Face :=
  ⟨B (p.1+0,p.2+0), B (p.1+0,p.2+1), B (p.1+0,p.2+2),
   B (p.1+1,p.2+0), B (p.1+1,p.2+1), B (p.1+1,p.2+2),
   B (p.1+2,p.2+0), B (p.1+2,p.2+1), B (p.1+2,p.2+2)⟩

def rot (s : Face) : Face := ⟨s.g,s.d,s.a,s.h,s.e,s.b,s.i,s.f,s.c⟩

theorem rot_four (s : Face) : rot (rot (rot (rot s))) = s := rfl

def pack (s : Face) : Nat :=
  s.a.toNat + 2*s.b.toNat + 4*s.c.toNat + 8*s.d.toNat + 16*s.e.toNat +
    32*s.f.toNat + 64*s.g.toNat + 128*s.h.toNat + 256*s.i.toNat

/-- Twelve bits per entry, least significant entry first. -/
def scoreWord : Nat :=
  0x0000000000000000000002b10000000000680000000000000000e000000000000000000008200000005911707f17100000000000000000031f00000000000000000000d00000010608200001e0000000240001c800000200007c0000020fa0ec00000000013102c0002f13130000000003dd00000014c30300010e04600000010e0000000000000000840a32b400000000008e00003c0003200d13d100d0b30ec29e1b31100fc2dd11700004f0000a31140ca3000000000002360000cb0001830001e021900000000030b3690000000001cd0000ad1851890001d600006e0461d600000001e00002b15204f5c303b1520001140000000000b50000000001b00bd16a0ec42024253100000002b03b00000000000000000e34623b00001903c20100011d30b0002f12d835127b00000000068b0d13f11855920000430000b00000e30002950001b500008a0ca3c000008a00005b18500014c21518500000078224245e0fc3412a894a17100003b0a20000000000f20fa24203c2a70001903181df0000001e02cf00001611d24a0001a311420208e16d05b0090e02ad1d61bb10e1e40431640000000001950000f00001e40001a30001c400000000012b00035e1b02140b302e7821350000000000ec0000001b533a00200000e0000001ee24237e0000160001310001552d82c931f0000b54353200002153280001e41d619010e10e0e31360240000000841140e500011600016d0ad34e0000003f14a100002e42047211013a3414bf07f0f05c32142b40e53c07860021ee01924f0cb0661903420002cf0000001311310003e00001c400015903c34e0003440001bb06e11a0001900b00000000ec03b0000002140a210c0682021cd1593dd43568b46400021416a16b29e47245e58405919515200008408408a17607c00023b0e923624f2a70c82b124a3693e03132c927b4ef00012b0004643d14a10008bb0001640000000001362950001c833a0001763007860f25fd0000091893443033285928bb1061355315842dd4bf94a76b0001e415210c00011608a5fd0ec37e2010c81833421df000

def rawValue (s : Face) : Nat := (scoreWord >>> (12 * pack s)) % 4096

def value (p : Point) (s : Face) : Int :=
  Int.ofNat (if (p.1+p.2)%2 = 0 then rawValue s else rawValue (rot s))

def patch (U V W : Tape) (p : Point) : Int :=
  value p (if sample V p = sample W p then sample V p else sample U p)

def corners (p : Point) : List Point :=
  [(p.1-0,p.2-0), (p.1-0,p.2-1), (p.1-0,p.2-2),
   (p.1-1,p.2-0), (p.1-1,p.2-1), (p.1-1,p.2-2),
   (p.1-2,p.2-0), (p.1-2,p.2-1), (p.1-2,p.2-2)]

def anchors (H : Table) : List Point := (H.flatMap fun z => corners z.1).eraseDups

def stamp (l : Table) (B : Tape) (q : Point) : Bool :=
  match probe q l.reverse with
  | some b => !b
  | none => B q

def rank9 : Token → Token → Int
  | .a,.a => 3871
  | .a,.b => 3319
  | .b,.a => 2899
  | .b,.b => 4163
  | .b,.c => 1704
  | .b,.d => 0
  | .c,.a => 4164
  | .c,.b => 3965
  | .c,.c => 1701
  | .c,.d => 1846
  | .d,.b => 4036
  | .d,.c => 3951
  | _,_ => 0

def EdgeClaim (x y z : Token) (B : Tape) : Prop :=
  let L₀ := history mark
  let L₁ := history (mark ++ tok x)
  let L₂ := history (mark ++ tok x ++ tok y)
  let H := history (mark ++ tok x ++ tok y ++ tok z)
  let B₀ := stamp L₀ B
  let B₁ := stamp L₁ B
  let B₂ := stamp L₂ B
  let B₃ := stamp H B
  ((anchors H).map fun p => patch B₁ B₂ B₃ p - patch B₀ B₁ B₂ p).sum + 1 ≤
    rank9 y z - rank9 x y

def LocalCertificate : Prop :=
  ∀ (x y z : Token) (B : Tape), ok x y z = true →
    (∀ q b, probe q (history (mark ++ tok x ++ tok y ++ tok z)) = some b → B q = b) →
    EdgeClaim x y z B

end Langton.Nine
