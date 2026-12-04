using System;

namespace BuildLab;

internal static class Program
{
    private static void Main()
    {
        Console.WriteLine("Лаборатория сборки");
        int a = 12;
        int b = 30;
        int sum = Calculator.Add(a, b);
        Console.WriteLine($"{a} + {b} = {sum}");
        Console.WriteLine($"Платформа: {Environment.Version}");
    }
}
