namespace TestLab;

public static class DiscountCalculator
{
    public static decimal Calculate(decimal total)
    {
        if (total > 500)
        {
            return total * 0.8m;
        }

        if (total > 100)
        {
            return total * 0.9m;
        }

        return total;
    }
}
