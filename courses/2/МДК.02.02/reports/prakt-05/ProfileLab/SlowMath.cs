namespace ProfileLab;

public static class SlowMath
{
    public static long SumSquares(int n)
    {
        long sum = 0;
        for (int i = 0; i < n; i++)
        {
            for (int j = 0; j < n; j++)
            {
                sum += (long)i * j;
            }
        }

        return sum;
    }
}
