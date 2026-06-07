namespace Testing;

/// <summary>
/// Performs basic arithmetic operations.
/// </summary>
public class Calculator
{
    public double Add(double a, double b) => a + b;
    public double Subtract(double a, double b) => a - b;
    public double Multiply(double a, double b) => a * b;

    public double Divide(double a, double b)
    {
        if (b == 0)
            throw new DivideByZeroException("Cannot divide by zero");
        return a / b;
    }

    public double Power(double @base, int exp)
    {
        if (exp < 0)
            throw new ArgumentException("Negative exponents are not supported", nameof(exp));
        return Math.Pow(@base, exp);
    }

    public double SquareRoot(double n)
    {
        if (n < 0)
            throw new ArgumentOutOfRangeException(nameof(n),
                "Cannot take the square root of a negative number");
        return Math.Sqrt(n);
    }
}

/// <summary>
/// Provides string analysis and transformation utilities.
/// </summary>
public class StringHelper
{
    public string Reverse(string s)
    {
        if (s is null) throw new ArgumentNullException(nameof(s));
        return new string(s.Reverse().ToArray());
    }

    public bool IsPalindrome(string s)
    {
        if (s is null) throw new ArgumentNullException(nameof(s));
        string clean = new(s.ToLower().Where(c => c != ' ').ToArray());
        return clean == Reverse(clean);
    }

    public int WordCount(string s)
    {
        if (string.IsNullOrWhiteSpace(s)) return 0;
        return s.Split(' ', StringSplitOptions.RemoveEmptyEntries).Length;
    }

    public string Truncate(string s, int maxLength, string suffix = "...")
    {
        if (s is null) throw new ArgumentNullException(nameof(s));
        if (maxLength <= 0) throw new ArgumentOutOfRangeException(nameof(maxLength));
        if (s.Length <= maxLength) return s;
        return s[..(maxLength - suffix.Length)] + suffix;
    }
}

/// <summary>
/// Thrown when a withdrawal exceeds the available balance.
/// </summary>
public class InsufficientFundsException : Exception
{
    public double AttemptedAmount { get; }
    public double AvailableBalance { get; }

    public InsufficientFundsException(double attempted, double available)
        : base($"Cannot withdraw {attempted:C} — balance is only {available:C}")
    {
        AttemptedAmount = attempted;
        AvailableBalance = available;
    }
}

/// <summary>
/// A simple bank account with deposit, withdrawal, and transfer operations.
/// </summary>
public class BankAccount
{
    private double _balance;
    private int _transactionCount;

    public double Balance => _balance;
    public int TransactionCount => _transactionCount;

    public BankAccount(double initialBalance = 0)
    {
        if (initialBalance < 0)
            throw new ArgumentOutOfRangeException(
                nameof(initialBalance), "Initial balance cannot be negative");
        _balance = initialBalance;
    }

    /// <summary>
    /// Deposits the given amount into the account.
    /// </summary>
    /// <param name="amount">The amount to deposit. Must be positive.</param>
    /// <exception cref="ArgumentOutOfRangeException">If amount is not positive.</exception>
    public void Deposit(double amount)
    {
        if (amount <= 0)
            throw new ArgumentOutOfRangeException(
                nameof(amount), "Deposit amount must be positive");
        _balance += amount;
        _transactionCount++;
    }

    /// <summary>
    /// Withdraws the given amount from the account.
    /// </summary>
    /// <param name="amount">The amount to withdraw. Must be positive.</param>
    /// <exception cref="ArgumentOutOfRangeException">If amount is not positive.</exception>
    /// <exception cref="InsufficientFundsException">If amount exceeds the balance.</exception>
    public void Withdraw(double amount)
    {
        if (amount <= 0)
            throw new ArgumentOutOfRangeException(
                nameof(amount), "Withdrawal amount must be positive");
        if (amount > _balance)
            throw new InsufficientFundsException(amount, _balance);
        _balance -= amount;
        _transactionCount++;
    }

    /// <summary>
    /// Transfers the given amount from this account to the target account.
    /// </summary>
    /// <param name="target">The account to transfer to.</param>
    /// <param name="amount">The amount to transfer.</param>
    /// <exception cref="InsufficientFundsException">If amount exceeds this account's balance.</exception>
    public void Transfer(BankAccount target, double amount)
    {
        Withdraw(amount);       // throws if insufficient — Deposit not reached
        target.Deposit(amount);
    }
}
