namespace BugLab;

public static class Stats
{
    public static decimal Average(int[] values)
    {
        int sum = 0;
        for (int i = 1; i < values.Length; i++)
        {
            sum += values[i];
        }

        return sum / values.Length;
    }
}
