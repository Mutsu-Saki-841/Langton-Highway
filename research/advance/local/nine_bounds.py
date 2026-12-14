"""Refine constants for the same 63/2044 certificate as nine_linear.py."""
from nine_linear import scores, REWARD, require

ORBIT = (0, 1, 2, 0, 2, 3, 3, 1, 1, 3, 3, 2, 0, 2, 1, 0)
PRICES = ((1064, 1632, 980, 917), (0, 741, 741, 741))


def budgets(tables, prices):
    maxima = tuple(map(max, tables))
    # An offset is indexed by 4*x+y, so its parity is x+y modulo 2.
    parity = [(i//4 + i%4) % 2 for i in range(16)]
    for p, table in enumerate(tables):
        for mask, val in enumerate(table):
            if val:
                require(val <= sum(prices[p][ORBIT[i]]
                                   for i in range(16) if mask & (1 << i)))
    init, flip = [], []
    for z in (0, 1):
        init.append(sum(prices[z ^ parity[i]][ORBIT[i]] for i in range(16)))
        for before in (0, 1):
            charge = 0
            for i in range(16):
                table = tables[z ^ parity[i]]
                charge += max(table[mask ^ (1 << i)] - val
                              for mask, val in enumerate(table) if (mask >> i) & 1 == before)
            flip.append(charge)
    print("Parity maxima", maxima)
    print("Initial charge per black cell", init)
    print("Per-step bounds by cell parity and before colour", flip)
    # At both W ends together there are at most 20 choices for -x,
    # and x+y is in [-13,3], i.e. eight even and nine odd choices.
    w = 20 * (8*maxima[0] + 9*maxima[1])
    boundary = 8*sum(maxima)
    return max(init), max(flip), w, boundary


def check():
    init, flip, w, boundary = budgets(scores(), PRICES)
    require(init == 13632 and flip == 19818)
    require(w == 20*(8*2044 + 9*995) <= 170*(2044+995))
    require(boundary == 8*(2044+995))
    # Heights independently reconstructed and checked by nine_linear.py.
    gt, gh = 2129, 15593
    c = 718*flip + w + 2*149*(boundary + REWARD) + gt + gh
    require(init <= 217*REWARD and c+718*REWARD <= 351000*REWARD)
    print("W end charge", w, "uncharged-cluster step", boundary)
    print("Budget numerator before adding literals", c)
    print("N_l <= 217m + (351000 + l - 1)(N_9 + 1)")
    print("PASS")


if __name__ == "__main__":
    check()
