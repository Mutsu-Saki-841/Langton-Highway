// Standalone certificate verifier. No dependencies outside the .NET 8 SDK.
using System.Globalization;
using System.Text;

readonly record struct Point(int X, int Y)
{
    public static Point operator +(Point a, Point b) => new(a.X + b.X, a.Y + b.Y);
    public static Point operator -(Point a, Point b) => new(a.X - b.X, a.Y - b.Y);
    // Number of clockwise quarter-turns. North = 0, east = 1.
    public Point Turn(int h) => (h & 3) switch
    {
        0 => this, 1 => new(Y, -X), 2 => new(-X, -Y), _ => new(-Y, X)
    };
}

struct Ant
{
    public Point P;
    public int Head;
    public void Move(bool black)
    {
        Head = (Head + (black ? 3 : 1)) & 3;
        P += new Point(0, 1).Turn(Head);
    }

    // Returns the color before flipping. Coordinates are unbounded within
    // the command-line limits and all coordinate arithmetic is checked.
    public bool Step(HashSet<Point> ink)
    {
        bool black = ink.Remove(P);
        if (!black) ink.Add(P);
        Move(black);
        return black;
    }
}

// Exact continuation test in the frame in which the ant faces north.
sealed class Highway
{
    public const int Period = 104;
    public const string Word =
        "10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
    public readonly UInt128 Bits;
    public readonly Point V;
    public readonly bool[] Allowed = new bool[1 << 10];
    // U is the union of all future read rays. The key distinguishes full
    // lattice lines modulo V. Each value is the first point along that ray.
    readonly Dictionary<(int, int), int> rays = new();
    readonly HashSet<Point> required = new();
    (int, int) Key(Point p) => (p.X * (V.X / 2) - p.Y * (V.Y / 2), p.X & 1);
    int Along(Point p) => p.X * (V.X / 2);
    bool WillRead(Point p) => rays.TryGetValue(Key(p), out int a) && Along(p) >= a;
    static void Toggle(HashSet<Point> b, Point p) { if (!b.Add(p)) b.Remove(p); }

    public Highway()
    {
        if (Word.Length != Period || Word.Any(x => x != '0' && x != '1') ||
            (Word + Word).IndexOf(Word, 1, StringComparison.Ordinal) != Period)
            throw new Exception("Invalid or imprimitive reference word");
        for (int i = 0; i < Period; ++i)
            Allowed[Convert.ToInt32((Word + Word).Substring(i, 10), 2)] = true;
        Ant a = default;
        var reads = new HashSet<Point>();
        var odd = new HashSet<Point>();
        foreach (char bit in Word)
        {
            Bits = (Bits << 1) | (uint)(bit - '0');
            reads.Add(a.P);
            Toggle(odd, a.P);
            a.Move(bit == '1');
        }
        V = a.P;
        if (a.Head != 0 || Math.Abs(V.X) != 2 || Math.Abs(V.Y) != 2)
            throw new Exception("Invalid net pose");
        foreach (var z in reads)
        {
            var key = Key(z);
            rays[key] = Math.Min(rays.GetValueOrDefault(key, int.MaxValue), Along(z));
        }

        // c(z) = XOR_{k >= 1} [z+kV in odd], for z in U. See README.
        foreach (var m in odd)
            for (var z = m - V; WillRead(z); z -= V)
                Toggle(required, z);

        // Verify the hypothesized colors before using the fixed-point rule.
        var board = new HashSet<Point>(required);
        a = default;
        foreach (char bit in Word)
            if (a.Step(board) != (bit == '1')) throw new Exception("Invalid color template");
        if (!Matches(board, a)) throw new Exception("Template does not regenerate");
        // A black obstruction far along a ray is not visible in a short replay.
        foreach (int h in new[] { 0, 1, 2, 3 })
        {
            a = new Ant { P = new(23, -7), Head = h };
            board = required.Select(z => a.P + z.Turn(h)).ToHashSet();
            if (!Matches(board, a)) throw new Exception("Rotation failed");
            board.Add(a.P + new Point(999 * V.X, 999 * V.Y).Turn(h));
            if (Matches(board, a)) throw new Exception("Missed distant obstruction");
        }
    }

    public bool Matches(HashSet<Point> board, Ant a)
    {
        int found = 0;
        foreach (var p in board)
        {
            var z = (p - a.P).Turn(-a.Head);
            if (!WillRead(z)) continue;
            if (!required.Contains(z)) return false;
            found++;
        }
        return found == required.Count;
    }

    public override string ToString() =>
        $"period={Period} north_frame_v=({V.X},{V.Y}) rays={rays.Count} required_black={required.Count} cyclic10={Allowed.Count(x => x)}";
}

sealed class Shape
{
    public readonly string Label;
    public readonly Point[] Offsets;
    public readonly int Low, Span;
    readonly int mask;

    public Shape(int mask, string? name = null)
    {
        if (mask is <= 0 or > 0xffff) throw new ArgumentException("Require a nonempty 4x4 mask");
        this.mask = mask;
        Label = name ?? mask.ToString("X4");
        Offsets = Enumerable.Range(0, 16).Where(i => (mask & (1 << i)) != 0)
            .Select(i => new Point(i % 4, i / 4)).ToArray();
        Low = Offsets.Min(Program.Height);
        Span = Offsets.Max(Program.Height) - Low;
    }

    public bool Covers(Point d) => d.X is >= 0 and < 4 && d.Y is >= 0 and < 4 &&
        (mask & (1 << (d.Y * 4 + d.X))) != 0;
    public override string ToString() => Label;
    public static readonly Shape[] All = [
        new(0x0007, "Ih"), new(0x0111, "Iv"),
        // L suffix specifies the *missing* corner of the unit square.
        new(0x0013, "Lne"), new(0x0023, "Lnw"),
        new(0x0031, "Lse"), new(0x0032, "Lsw")
    ];
}
readonly record struct Seed(Shape Shape, Point Anchor, int Hit);
readonly record struct Result(int Onset, int Phase, Point Start, int Head, Point V, bool FalseFour, int Defects);

static partial class Program
{
    const int P = Highway.Period;
    static readonly Highway Road = new();
    // Initial support is exactly Anchor + Shape. No prefix is copied from
    // another seed, including the entirely white run used for normalization.
    static Result Prove(Seed? seed, int budget, HashSet<Point> board)
    {
        board.Clear();
        int contact = 0;
        if (seed is Seed s)
        {
            contact = s.Hit;
            foreach (var off in s.Shape.Offsets) board.Add(s.Anchor + off);
            if (board.Count != s.Shape.Offsets.Length) throw new Exception("Bad seed");
        }
        Ant a = default;
        UInt128 tail = 0, mask = ((UInt128)1 << P) - 1, first = (UInt128)1 << (P - 1);
        int onset = 0, previous = -2 * P, chain = 0, defects = 0;
        bool falseFour = false;
        for (int t = 0; t < contact + budget; ++t)
        {
            if (seed is Seed init && t <= contact &&
                init.Shape.Covers(a.P - init.Anchor) != (t == contact))
                throw new Exception($"Wrong first contact {seed} at {t}");
            bool color = a.Step(board);
            if (t >= P && color != ((tail & first) != 0)) onset = t + 1 - P;
            tail = ((tail << 1) & mask) | (color ? 1u : 0u);
            if (t >= 9 && !Road.Allowed[(int)(tail & 1023)]) ++defects;
            if (t + 1 < contact + P || tail != Road.Bits) continue;
            chain = previous + P == t ? chain + 1 : 1;
            previous = t;
            // If W was rejected exactly one block earlier, this candidate
            // must be rejected too. Otherwise that earlier W also lasted.
            if (chain > 1) { falseFour |= chain >= 4; continue; }
            if (!Road.Matches(board, a)) continue;
            Point delta = Road.V.Turn(a.Head);
            return new(onset, t + 1 - P, a.P - delta, a.Head, delta, falseFour, defects);
        }
        throw new Exception($"Inconclusive within budget {budget} for {seed}");
    }

    public static int Height(Point p) => -p.X - p.Y;

    public static int MinHeight(Seed s) => Height(s.Anchor) + s.Shape.Low;

    // The minimum blank-trajectory height increases by 4 with each
    // certified period. Include all masks' full height ranges.
    static int HeightCutoff(Result blank, int h, int width)
    {
        Ant a = new() { P = blank.Start, Head = blank.Head };
        int low = int.MaxValue;
        foreach (char bit in Highway.Word)
        {
            low = Math.Min(low, Height(a.P));
            a.Move(bit == '1');
        }
        int blocks = 0;
        while (low + 4 * blocks < h + 4 + width) ++blocks;
        Console.WriteLine($"min_seed_height<{h + 4} blank_first_cycle_min_height={low} blocks={blocks}");
        return blank.Phase + P * blocks;
    }

    static IEnumerable<Seed> Enumerate(Shape shape, int from, int until, int? h, bool frontier)
    {
        Ant blank = default;
        var board = new HashSet<Point>();
        var seen = new HashSet<Point>();
        for (int t = 0; t < until; ++t)
        {
            foreach (var o in shape.Offsets)
            {
                Point q = blank.P - o;
                int low = Height(q) + shape.Low;
                if (h is int floor && (low >= floor + 4 || frontier && low < floor)) continue;
                if (seen.Add(q) && t >= from) yield return new(shape, q, t);
            }
            blank.Step(board);
        }
    }

    // Exact first hit for one arbitrary translate. Inert seeds have a
    // separate proof by complete avoidance of the blank orbit.
    static int? Hit(Shape shape, Point q, Result white)
    {
        if (Math.Abs(q.X) > 100000 || Math.Abs(q.Y) > 100000)
            throw new ArgumentException("Point coordinates must be within +/-100000");
        Ant blank = default;
        var board = new HashSet<Point>();
        int best = int.MaxValue;
        for (int t = 0; t < white.Phase + P; ++t)
        {
            if (shape.Covers(blank.P - q)) return t;
            if (t >= white.Phase)
                foreach (var z in shape.Offsets)
                {
                    var d = q + z - blank.P;
                    if (d.X == d.Y && d.X < 0 && d.X % 2 == 0)
                        best = Math.Min(best, t + P * (-d.X / 2));
                }
            blank.Step(board);
        }
        return best == int.MaxValue ? null : best;
    }

    static Shape ParseMask(string hex) => new(Convert.ToInt32(hex, 16));

    static int Main(string[] args)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        if (args is ["--special"]) return Special();
        int from = 0, until = 10081, budget = 250000, periods = 1;
        int? height = null;
        bool timeCut = false, frontier = false;
        List<Shape> masks = new();
        List<(Shape, Point)> samples = new();
        List<Point> points = new();
        string? path = null, pumpPath = null;
        AuditLog? audit = null;
        for (int k = 0; k < args.Length; k++)
        {
            switch (args[k])
            {
                case "--from": from = int.Parse(args[++k]); timeCut = true; break;
                case "--until": until = int.Parse(args[++k]); timeCut = true; break;
                case "--height": height = int.Parse(args[++k]); break;
                case "--frontier": height = int.Parse(args[++k]); frontier = true; break;
                case "--mask": masks.Add(ParseMask(args[++k])); break;
                case "--point": points.Add(new(int.Parse(args[++k]), int.Parse(args[++k]))); break;
                case "--samples":
                    int n = samples.Count;
                    foreach (string text in File.ReadLines(args[++k]))
                    {
                        if (text.Length == 0 || text.StartsWith("mask,") || text.StartsWith('#')) continue;
                        string[] row = text.Split(',');
                        samples.Add((ParseMask(row[0]), new(int.Parse(row[1]), int.Parse(row[2]))));
                    }
                    if (samples.Count == n) throw new ArgumentException("Empty sample file");
                    break;
                case "--budget": budget = int.Parse(args[++k]); break;
                case "--csv": path = args[++k]; break;
                case "--pump-csv": pumpPath = args[++k]; break;
                case "--periods": periods = int.Parse(args[++k]); break;
                case "--common-log": audit = new AuditLog(args[++k]); break;
                default: throw new ArgumentException("See README.md for command-line modes.");
            }
        }
        if (from < 0 || until <= from || until > 10000000 || budget < P || budget > 100000000)
            throw new ArgumentOutOfRangeException("Require 0 <= from < until <= 10^7 and 104 <= budget <= 10^8.");
        if (height.HasValue && (timeCut || height.Value < 0 || height.Value > 380000))
            throw new ArgumentOutOfRangeException("Use --height 0..380000 without --from or --until.");
        var board = new HashSet<Point>();
        var blank = Prove(null, 20000, board);
        if (blank != new Result(9977, 9977, new(-15,10), 3, new(-2,-2), false, 4542))
            throw new Exception($"Unexpected blank certificate {blank}");
        Console.WriteLine(Road);
        Console.WriteLine($"blank {blank}");
        var shapes = masks.Count == 0 ? Shape.All : masks.ToArray();
        if (height is int h) until = HeightCutoff(blank, h, shapes.Max(s => s.Span));
        foreach (Point p in points)
            foreach (Shape shape in shapes) samples.Add((shape, p));
        if (samples.Count > 0 && (timeCut || height != null))
            throw new ArgumentException("Select either sample mode or enumeration");
        if (periods < 1 || periods > 1000 || periods > 1 && (samples.Count == 0 || pumpPath == null))
            throw new ArgumentException("--periods 2..1000 needs explicit samples and --pump-csv");
        if (audit != null && (samples.Count == 0 || pumpPath == null))
            throw new ArgumentException("--common-log needs explicit samples and --pump-csv");
        if (pumpPath != null)
        {
            int floor = samples.Count > 0 ? samples.Min(s => Height(s.Item2) + s.Item1.Low)
                : height ?? throw new ArgumentException("--pump-csv needs --height, --frontier or explicit samples");
            Pump.CheckThreshold(blank, floor);
        }
        using var writer = path == null ? null : new StreamWriter(path, false, new UTF8Encoding(false)) { NewLine = "\n" };
        using var pump = pumpPath == null ? null : new StreamWriter(pumpPath, false, new UTF8Encoding(false)) { NewLine = "\n" };
        pump?.WriteLine("shape,qx,qy,min_h,hit,onset,defects,cut,crossings,delay,extra_defects,entry_side,tail_side");
        writer?.WriteLine("shape,qx,qy,hit,onset,phase,x,y,heading,dx,dy,false_four,defects");
        void Write(Shape shape, Point q, int? hit, Result r) =>
            writer?.WriteLine($"{shape.Label},{q.X},{q.Y},{hit},{r.Onset},{r.Phase},{r.Start.X},{r.Start.Y},{r.Head},{r.V.X},{r.V.Y},{(r.FalseFour ? 1 : 0)},{r.Defects}");
        var slopes = new SortedDictionary<(int, int), int>();
        void VerifyRay(Seed s, Result r)
        {
            var cut = Pump.Certify(s, r, periods, audit);
            // In addition to the symbolic certificate, test its first
            // prediction using a completely fresh simulation.
            Point jump = new(blank.V.X * periods, blank.V.Y * periods);
            Result next = Prove(new Seed(s.Shape, s.Anchor + jump, s.Hit + periods * P), budget, board);
            if (next.Onset != r.Onset + cut.Delay || next.Defects != r.Defects + cut.Bad ||
                next.V != r.V) throw new Exception($"Translated seed failed {s}");
            var key = (cut.Delay, cut.Bad);
            slopes[key] = slopes.GetValueOrDefault(key) + 1;
            pump!.WriteLine($"{s.Shape.Label},{s.Anchor.X},{s.Anchor.Y},{MinHeight(s)},{s.Hit},{r.Onset},{r.Defects},{cut.C},{cut.Crossings},{cut.Delay},{cut.Bad},{cut.Entry},{cut.Side}");
        }
        if (samples.Count > 0)
        {
            foreach (var (shape, q) in samples)
            {
                int? hit = Hit(shape, q, blank);
                Result r = hit is int t ? Prove(new Seed(shape, q, t), budget, board) : blank;
                Write(shape, q, hit, r);
                if (pump != null)
                    VerifyRay(new Seed(shape, q, hit ?? throw new Exception("No ray for an inert seed")), r);
                if (writer == null) Console.WriteLine($"{shape}@({q.X},{q.Y}) hit={hit} {r}");
            }
            audit?.Write();
            Console.WriteLine($"samples={samples.Count}");
            return 0;
        }

        Console.WriteLine($"first_contact=[{from},{until}) frontier_only={frontier} budget={budget}");
        int total = 0, falseCount = 0;
        foreach (Shape shape in shapes)
        {
            int count = 0, pseudo = 0, latest = -1, longest = -1, most = -1;
            Point qLatest = default, qLongest = default, qMost = default;
            foreach (Seed s in Enumerate(shape, from, until, height, frontier))
            {
                Result r = Prove(s, budget, board);
                var q = s.Anchor;
                Write(shape, q, s.Hit, r);
                if (pump != null && MinHeight(s) >= height) VerifyRay(s, r);
                if (r.Onset > latest) { latest = r.Onset; qLatest = q; }
                if (r.Onset - s.Hit > longest) { longest = r.Onset - s.Hit; qLongest = q; }
                if (r.Defects > most) { most = r.Defects; qMost = q; }
                if (r.FalseFour) pseudo++;
                count++;
            }
            total += count; falseCount += pseudo;
            if (count == 0) { Console.WriteLine($"{shape.Label} verified=0"); continue; }
            Console.WriteLine($"{shape.Label} verified={count} max_onset={latest}@({qLatest.X},{qLatest.Y}) max_post_contact={longest}@({qLongest.X},{qLongest.Y}) false_four={pseudo} max_defects={most}@({qMost.X},{qMost.Y})");
        }
        Console.WriteLine($"verified={total} false_four={falseCount}");
        if (pump != null)
        {
            if (slopes.Count == 0) throw new Exception("Empty frontier");
            foreach (var pair in slopes) Console.WriteLine($"slope={pair.Key} count={pair.Value}");
        }
        return 0;
    }
}
