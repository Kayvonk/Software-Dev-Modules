using Xunit;

namespace Testing.Tests;

// ============================================================
// Calculator Tests
// ============================================================

public class CalculatorTests
{
    // xUnit creates a new instance of the test class for EACH test method.
    // This is different from NUnit/MSTest where the class is shared.
    // As a result, any field initialised in the constructor is "fresh" per test.
    private readonly Calculator _calc = new();

    // [Fact] marks a single test case with no parameters
    [Fact]
    public void Add_TwoPositiveIntegers_ReturnsSum()
    {
        // Arrange
        double a = 2, b = 3;

        // Act
        double result = _calc.Add(a, b);

        // Assert
        Assert.Equal(5, result);
    }

    [Fact]
    public void Add_NegativeNumbers_ReturnsCorrectSum()
    {
        Assert.Equal(-2, _calc.Add(-1, -1));
    }

    [Fact]
    public void Add_Floats_ReturnsApproximateResult()
    {
        // Assert.Equal with a precision parameter handles floating-point
        Assert.Equal(0.3, _calc.Add(0.1, 0.2), precision: 10);
    }

    [Fact]
    public void Divide_ValidNumbers_ReturnsQuotient()
    {
        Assert.Equal(5.0, _calc.Divide(10, 2));
    }

    [Fact]
    public void Divide_ByZero_ThrowsDivideByZeroException()
    {
        // Assert.Throws<T> verifies the exception type is thrown
        Assert.Throws<DivideByZeroException>(() => _calc.Divide(10, 0));
    }

    [Fact]
    public void Divide_ByZero_ExceptionMessageContainsZero()
    {
        var exception = Assert.Throws<DivideByZeroException>(
            () => _calc.Divide(10, 0));
        Assert.Contains("zero", exception.Message, StringComparison.OrdinalIgnoreCase);
    }

    [Fact]
    public void Power_ZeroExponent_ReturnsOne()
    {
        Assert.Equal(1.0, _calc.Power(5, 0));
    }

    [Fact]
    public void Power_PositiveExponent_ReturnsCorrectResult()
    {
        Assert.Equal(8.0, _calc.Power(2, 3));
    }

    [Fact]
    public void Power_NegativeExponent_ThrowsArgumentException()
    {
        Assert.Throws<ArgumentException>(() => _calc.Power(2, -1));
    }

    [Fact]
    public void SquareRoot_PerfectSquare_ReturnsInteger()
    {
        Assert.Equal(3.0, _calc.SquareRoot(9));
    }

    [Fact]
    public void SquareRoot_Negative_ThrowsArgumentOutOfRangeException()
    {
        Assert.Throws<ArgumentOutOfRangeException>(() => _calc.SquareRoot(-1));
    }

    // [Theory] marks a parameterized test — runs once per [InlineData] row
    [Theory]
    [InlineData(1,    2,    3)]
    [InlineData(-1,  -1,   -2)]
    [InlineData(0,    0,    0)]
    [InlineData(100, -50,  50)]
    [InlineData(0.5,  0.5,  1.0)]
    public void Add_VariousInputs_ReturnsCorrectSum(double a, double b, double expected)
    {
        Assert.Equal(expected, _calc.Add(a, b), precision: 10);
    }

    [Theory]
    [InlineData(10, 2, 5)]
    [InlineData(7,  2, 3.5)]
    [InlineData(-10, 5, -2)]
    public void Divide_VariousInputs_ReturnsCorrectQuotient(
        double a, double b, double expected)
    {
        Assert.Equal(expected, _calc.Divide(a, b), precision: 10);
    }
}

// ============================================================
// StringHelper Tests
// ============================================================

public class StringHelperTests
{
    private readonly StringHelper _helper = new();

    [Fact]
    public void Reverse_SimpleString_ReturnsReversed()
    {
        Assert.Equal("olleh", _helper.Reverse("hello"));
    }

    [Fact]
    public void Reverse_EmptyString_ReturnsEmpty()
    {
        Assert.Equal("", _helper.Reverse(""));
    }

    [Fact]
    public void Reverse_NullInput_ThrowsArgumentNullException()
    {
        Assert.Throws<ArgumentNullException>(() => _helper.Reverse(null!));
    }

    [Theory]
    [InlineData("racecar", true)]
    [InlineData("hello",   false)]
    [InlineData("A man a plan a canal Panama", true)]
    [InlineData("",        true)]
    [InlineData("a",       true)]
    public void IsPalindrome_VariousInputs_ReturnsExpected(string input, bool expected)
    {
        Assert.Equal(expected, _helper.IsPalindrome(input));
    }

    [Fact]
    public void WordCount_MultipleWords_ReturnsCount()
    {
        Assert.Equal(3, _helper.WordCount("hello world foo"));
    }

    [Fact]
    public void WordCount_EmptyString_ReturnsZero()
    {
        Assert.Equal(0, _helper.WordCount(""));
    }

    [Fact]
    public void WordCount_WhitespaceOnly_ReturnsZero()
    {
        Assert.Equal(0, _helper.WordCount("   "));
    }

    [Fact]
    public void Truncate_ShortString_ReturnsUnchanged()
    {
        Assert.Equal("hello", _helper.Truncate("hello", 10));
    }

    [Fact]
    public void Truncate_LongString_TruncatesWithSuffix()
    {
        string result = _helper.Truncate("Hello, World!", 8);
        Assert.Equal("Hello...", result);
        Assert.Equal(8, result.Length);
    }
}

// ============================================================
// BankAccount Tests
// ============================================================

public class BankAccountTests
{
    // Using a constructor factory method to share setup — idiomatic xUnit
    private BankAccount CreateAccount(double balance = 100.0)
        => new(balance);

    [Fact]
    public void Constructor_ValidBalance_SetsBalance()
    {
        var account = CreateAccount(500.0);
        Assert.Equal(500.0, account.Balance);
    }

    [Fact]
    public void Constructor_NegativeBalance_ThrowsArgumentOutOfRangeException()
    {
        Assert.Throws<ArgumentOutOfRangeException>(() => new BankAccount(-100));
    }

    [Fact]
    public void Constructor_TransactionCountStartsAtZero()
    {
        var account = CreateAccount();
        Assert.Equal(0, account.TransactionCount);
    }

    [Fact]
    public void Deposit_PositiveAmount_IncreasesBalance()
    {
        var account = CreateAccount(100);
        account.Deposit(50);
        Assert.Equal(150, account.Balance);
    }

    [Fact]
    public void Deposit_IncreasesTransactionCount()
    {
        var account = CreateAccount();
        account.Deposit(50);
        Assert.Equal(1, account.TransactionCount);
    }

    [Fact]
    public void Deposit_ZeroAmount_ThrowsArgumentOutOfRangeException()
    {
        var account = CreateAccount();
        Assert.Throws<ArgumentOutOfRangeException>(() => account.Deposit(0));
    }

    [Fact]
    public void Deposit_NegativeAmount_ThrowsArgumentOutOfRangeException()
    {
        var account = CreateAccount();
        Assert.Throws<ArgumentOutOfRangeException>(() => account.Deposit(-10));
    }

    [Fact]
    public void Withdraw_SufficientFunds_DecreasesBalance()
    {
        var account = CreateAccount(100);
        account.Withdraw(30);
        Assert.Equal(70, account.Balance);
    }

    [Fact]
    public void Withdraw_EntireBalance_LeavesZero()
    {
        var account = CreateAccount(100);
        account.Withdraw(100);
        Assert.Equal(0, account.Balance);
    }

    [Fact]
    public void Withdraw_InsufficientFunds_ThrowsInsufficientFundsException()
    {
        var account = CreateAccount(100);
        Assert.Throws<InsufficientFundsException>(() => account.Withdraw(200));
    }

    [Fact]
    public void Withdraw_InsufficientFunds_ExceptionContainsAmounts()
    {
        var account = CreateAccount(100);
        var ex = Assert.Throws<InsufficientFundsException>(
            () => account.Withdraw(200));
        Assert.Equal(200, ex.AttemptedAmount);
        Assert.Equal(100, ex.AvailableBalance);
    }

    [Fact]
    public void Transfer_SufficientFunds_MovesMoney()
    {
        var source = CreateAccount(100);
        var target = new BankAccount(0);

        source.Transfer(target, 30);

        Assert.Equal(70, source.Balance);
        Assert.Equal(30, target.Balance);
    }

    [Fact]
    public void Transfer_InsufficientFunds_TargetBalanceUnchanged()
    {
        var source = CreateAccount(100);
        var target = new BankAccount(0);

        Assert.Throws<InsufficientFundsException>(() => source.Transfer(target, 200));
        Assert.Equal(0, target.Balance);   // target must be unchanged
    }

    // Using MemberData for complex test data (cannot use InlineData with objects)
    public static IEnumerable<object[]> TransferAmounts =>
        new[]
        {
            new object[] { 100.0, 10.0,  90.0, 10.0 },
            new object[] { 100.0, 50.0,  50.0, 50.0 },
            new object[] { 100.0, 100.0,  0.0, 100.0 },
        };

    [Theory]
    [MemberData(nameof(TransferAmounts))]
    public void Transfer_VariousAmounts_BalancesCorrect(
        double initial, double amount, double expectedSource, double expectedTarget)
    {
        var source = new BankAccount(initial);
        var target = new BankAccount(0);

        source.Transfer(target, amount);

        Assert.Equal(expectedSource, source.Balance);
        Assert.Equal(expectedTarget, target.Balance);
    }
}
