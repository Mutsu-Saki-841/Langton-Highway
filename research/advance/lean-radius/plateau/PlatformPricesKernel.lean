import RadiusLawKernel

/-! Five small columns at the 17 short roots. Independently
    replayed from black-cell coordinates up to E+20. -/

namespace Langton.Exclusion.Radius.Joint.Platform

def basis (j : Fin 17) (r : Nat) : Nat :=
  let table := [
    [2378,4770,7670,10427,12705],
    [1441,2954,4741,6545,8064],
    [1485,3039,4855,6711,8290],
    [1486,3040,4858,6713,8292],
    [1409,2889,4632,6419,7932],
    [1697,3457,5521,7625,9385],
    [4111,8033,12900,17369,20978],
    [1634,3317,5323,7353,9065],
    [3606,7037,11142,14947,18056],
    [1512,3090,4954,6847,8437],
    [1516,3095,4962,6855,8445],
    [1510,3088,4955,6842,8430],
    [1507,3083,4951,6845,8433],
    [2265,4531,7310,9993,12212],
    [2586,5154,8268,11216,13611],
    [2218,4428,7122,9696,11795],
    [1460,2962,4733,6554,8094]]
  ((table[j.val]?).getD [])[r-6]?.getD 0

def readRoot (j : Fin 17) :=
  fits (Law.shortShape j) &&
  [6,7,8,9,10].all fun r =>
    recount (Law.shortShape j) (Law.shortTime j+20) r == some (basis j r)

end Langton.Exclusion.Radius.Joint.Platform
