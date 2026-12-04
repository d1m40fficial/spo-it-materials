using System;
using System.Diagnostics;

namespace ProfileLab;

internal static class Program
{
    private static void Main()
    {
        const int n = 20_000;
        var watch = Stopwatch.StartNew();
        long result = SlowMath.SumSquares(n);
        watch.Stop();
        Console.WriteLine($"n = {n}");
        Console.WriteLine($"result = {result}");
        Console.WriteLine($"time = {watch.ElapsedMilliseconds} ms");
    }
}
