// Focused replay of the positive-defect rays. Run in this directory.
static partial class Program
{
    static int Special()
    {
        var board = new HashSet<Point>();
        var blank = Prove(null, 20000, board);
        if (blank != new Result(9977, 9977, new(-15,10), 3, new(-2,-2), false, 4542))
            throw new Exception("Invalid blank trace");
        Pump.CheckThreshold(blank, 22);

        static Point Shift(Point q, int n) => q + new Point(-2*n, -2*n);
        int count = 0;
        (Seed, Result) Check(int mask, Point q, int onset, int defects)
        {
            var shape = new Shape(mask);
            int hit = Hit(shape, q, blank) ?? throw new Exception("Unexpectedly inert seed");
            var s = new Seed(shape, q, hit);
            var r = Prove(s, 1500000, board);
            if (r.Onset != onset || r.Defects != defects)
                throw new Exception($"Mismatch at {s}: {r}");
            ++count;
            return (s, r);
        }

        void Certify(int mask, Point q, int onset, int defects, int periods, Cut expected, AuditLog log)
        {
            var (s, r) = Check(mask, q, onset, defects);
            if (MinHeight(s) <= 21 || Pump.Certify(s, r, periods, log) != expected)
                throw new Exception($"Invalid strip at {s}");
            var (shifted, next) = Check(mask, Shift(q, periods), onset + expected.Delay, defects + expected.Bad);
            if (shifted.Hit != s.Hit + periods * P || next.V != r.V)
                throw new Exception("Unexpected shifted orbit");
        }

        var four = new AuditLog("strip-220");
        Cut c4 = new(22, 60, 220, 47, "inner", "inner");
        Certify(0x1176, new(-144,-117), 34095, 12705, 1, c4, four);
        Certify(0x9602, new(-141,-124), 25959, 8437, 1, c4, four);
        Certify(0x1176, new(-42,-15), 22875, 10308, 1, c4, four);
        Certify(0x9602, new(-31,-14), 13859, 5852, 1, c4, four);
        four.Compare();
        Check(0x1176, Shift(new(-144,-117), 5000), 34095+220*5000, 12705+47*5000);
        Check(0x9602, Shift(new(-141,-124), 5000), 25959+220*5000, 8437+47*5000);

        int[] e = [142388,125481,141339,128776,125320,143616,137776,149312,138972,180588];
        int[] d = [61814,52277,61029,53682,51532,61079,58322,64484,58188,81873];
        var forty = new AuditLog("strip-4238");
        Cut c40 = new(65, 145, 6912, 1324, "outer", "outer");
        Point anchor = new(-146,-117);
        for (int j = 0; j < 10; ++j)
        {
            // Residue 7 has one finite exception to the choice of cuts,
            // and no exception to the arithmetic law.
            if (j == 7) Check(0x4238, Shift(anchor, j), e[j], d[j]);
            int k = j == 7 ? 1 : 0;
            Certify(0x4238, Shift(anchor, j + 10*k), e[j] + k*6912, d[j] + k*1324, 10, c40, forty);
        }
        forty.Compare();
        Console.WriteLine($"verified {count} direct seed replays and 14 infinite-family certificates");
        return 0;
    }
}
