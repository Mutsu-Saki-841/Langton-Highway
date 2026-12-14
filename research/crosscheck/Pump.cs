// Independent reconstruction of a strip witness for each frontier seed.
// Coordinates rather than projected channel indices, literal suffixes rather
// than packed masks, and full replay of both base and next translated seed.
using static Program;
using static Highway;

readonly record struct Cut(int C, int Crossings, int Delay, int Bad, string Entry, string Side);

static class Pump
{
    static readonly Point Shift = new(-2, -2);
    readonly record struct Crossing(Point Arrival, int Head, string History, int Phase);

    // Every seed with minimum h >= H avoids the transient and the first
    // highway block. Translating it by (-2,-2) delays first contact by 104.
    public static void CheckThreshold(Result blank, int h)
    {
        if (blank.V != Shift) throw new Exception("Unexpected blank displacement");
        var board = new HashSet<Point>();
        Ant a = default;
        int highest = int.MinValue;
        for (int t = 0; t < blank.Phase + Period; ++t)
        {
            highest = Math.Max(highest, Height(a.P));
            a.Step(board);
        }
        if (h <= highest) throw new Exception($"Choose H > {highest}");
        Console.WriteLine($"max_blank_prefix_height={highest}");
    }

    public static Cut Certify(Seed s, Result r, int copies, AuditLog? audit)
    {
        if (r.Onset <= 0) throw new Exception("Need a final mismatch");
        int m = MinHeight(s);
        int width = 4 * copies;
        Point jump = new(Shift.X * copies, Shift.Y * copies);
        var board = s.Shape.Offsets.Select(z => s.Anchor + z).ToHashSet();
        var logs = new List<Crossing>[m + 1];
        for (int i = 0; i <= m; ++i) logs[i] = new();
        int[] visits = new int[m], bad = new int[m];
        int lo = int.MaxValue, hi = int.MinValue;
        // Replay all crossings on the periodic tail, including any final
        // return through the strip. Once a whole block lies beyond all cuts
        // in its direction of drift, no later block can meet a cut.
        Ant tail = new() { P = r.Start, Head = r.Head };
        foreach (char bit in Word)
        {
            lo = Math.Min(lo, Height(tail.P));
            hi = Math.Max(hi, Height(tail.P));
            tail.Move(bit == '1');
        }
        int drift = Height(r.V), k = 0;
        while ((drift > 0 && lo < m) || (drift < 0 && hi >= 1))
        {
            lo += drift; hi += drift; k++;
        }
        Ant a = default;
        int lastMismatchHeight = int.MinValue, onsetHeight = int.MinValue;
        var reads = new char[r.Phase + (1 + k) * Period];
        for (int t = 0; t < reads.Length; ++t)
        {
            int src = Height(a.P);
            reads[t] = a.Step(board) ? '1' : '0';
            if (t == r.Onset - 1) lastMismatchHeight = src;
            if (t == r.Onset) onsetHeight = src;
            if (t >= r.Onset && reads[t] != Word[((t - r.Phase) % Period + Period) % Period])
                throw new Exception("Inconsistent tail phase");
            if (src >= 0 && src < m)
            {
                if (t < r.Onset) visits[src]++;
                if (t >= 9 && !(Word + Word).AsSpan().Contains(reads.AsSpan(t-9, 10), StringComparison.Ordinal))
                    bad[src]++;
            }
            int boundary = Math.Max(src, Height(a.P));
            if (boundary < 1 || boundary > m) continue;
            int n = Math.Min(9, t + 1);
            int phase = t + 1 < r.Onset ? -1 : ((t + 1 - r.Phase) % Period + Period) % Period;
            logs[boundary].Add(new(a.P, a.Head, new string(reads, t + 1 - n, n), phase));
        }
        if (reads[r.Onset - 1] == reads[r.Onset - 1 + Period]) throw new Exception("Invalid replay");
        Cut? proof = null;
        for (int c = 1; c + width <= m; ++c)
        {
            bool inner = hi < c && drift <= 0;
            bool outer = lo >= c + width && drift >= 0;
            if (!(inner || outer) || logs[c].Count == 0 ||
                logs[c].Count != logs[c+width].Count) continue;
            bool startsInner = Math.Max(lastMismatchHeight, onsetHeight) < c;
            bool startsOuter = Math.Min(lastMismatchHeight, onsetHeight) >= c+width;
            if (!startsInner && !startsOuter) continue;
            if (!logs[c].Select(e => e with { Arrival = e.Arrival + jump }).SequenceEqual(logs[c+width])) continue;
            if (logs[c].Count % 2 != (inner ? 0 : 1)) throw new Exception("Crossing parity");
            int delay = visits[c..(c+width)].Sum();
            int extra = bad[c..(c+width)].Sum();
            if (proof is Cut other && (other.Delay != delay || other.Bad != extra))
                throw new Exception("Inconsistent cut witnesses");
            proof ??= new Cut(c, logs[c].Count, delay, extra, startsInner ? "inner" : "outer", inner ? "inner" : "outer");
        }
        Cut ok = proof ?? throw new Exception($"No matching cuts for {s}");
        if (audit != null)
        {
            int c = ok.C;
            List<string> events = ["index,x1,y1,x2,y2,heading,phase,history"];
            for (int i = 0; i < logs[c].Count; i++)
            {
                var a1 = logs[c][i]; var a2 = logs[c + width][i];
                events.Add($"{i+1},{a1.Arrival.X},{a1.Arrival.Y},{a2.Arrival.X},{a2.Arrival.Y},{a1.Head},{a1.Phase},{a1.History}");
            }
            List<string> layers = ["height,pre_onset_visits,defects"];
            for (int j = c; j < c+width; j++) layers.Add($"{j},{visits[j]},{bad[j]}");
            audit.Add(events, layers);
        }
        return ok;
    }
}

// For selected families, check whether a single literal record suffices.
// No hash equality is used to establish agreement.
sealed class AuditLog(string prefix)
{
    List<string>? events, layers;
    int cases;

    public void Add(List<string> arrivals, List<string> levels)
    {
        events ??= arrivals;
        layers ??= levels;
        if (!events.SequenceEqual(arrivals) || !layers.SequenceEqual(levels))
            throw new Exception("The requested cuts have different records. Rerun without --common-log.");
        ++cases;
    }

    public void Write()
    {
        if (events == null || layers == null) throw new Exception("Empty crossing record");
        File.WriteAllText(prefix + "-events.csv", string.Join("\n", events) + "\n");
        File.WriteAllText(prefix + "-layers.csv", string.Join("\n", layers) + "\n");
        Console.WriteLine($"matching_cases={cases} events={events.Count-1} layers={layers.Count-1}");
    }

    public void Compare()
    {
        if (events == null || layers == null ||
            !events.SequenceEqual(File.ReadLines(prefix + "-events.csv")) ||
            !layers.SequenceEqual(File.ReadLines(prefix + "-layers.csv")))
            throw new Exception("The reconstructed crossing logs differ from the supplied tables");
        Console.WriteLine($"{prefix} matched {cases} cases, {events.Count-1} events, {layers.Count-1} layers");
    }
}
