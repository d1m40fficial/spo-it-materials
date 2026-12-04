using System;

namespace BugLab;

internal static class Program
{
    private static void Main()
    {
        int[] values = { 10, 20, 30, 40 };
        Console.WriteLine("Среднее: " + Stats.Average(values));
    }
}
