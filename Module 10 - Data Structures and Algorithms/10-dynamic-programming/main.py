"""
Lesson 10: Dynamic Programming
Module 10 — Data Structures and Algorithms

Dynamic Programming (DP) solves problems by breaking them into subproblems,
solving each subproblem ONCE, and storing the result (memoization/tabulation).

Two necessary conditions for DP:
  1. OVERLAPPING SUBPROBLEMS — the same subproblem recurs many times
  2. OPTIMAL SUBSTRUCTURE   — optimal solution = optimal solutions to subproblems

This file covers:
  • Fibonacci: naive → memoized → tabulated → space-optimised
  • Coin Change: minimum coins to reach a target amount
  • 0/1 Knapsack: maximise value under a weight constraint

For each problem we show HOW the DP table is built, not just the answer.
"""

from __future__ import annotations
from functools import lru_cache
import time
import sys

# Prevent hitting Python's recursion limit in demos
sys.setrecursionlimit(10_000)


# =============================================================================
# FIBONACCI — the canonical DP teaching example
#
# Recurrence:  fib(n) = fib(n-1) + fib(n-2),  fib(0)=0, fib(1)=1
# =============================================================================

def fib_naive(n: int) -> int:
    """
    Naive recursion — O(2^n) time.

    Every call spawns two more calls. fib(5) calls fib(4) AND fib(3).
    fib(4) calls fib(3) AND fib(2). fib(3) is computed TWICE.
    For fib(40), fib(2) is computed over 100 million times.
    This is the OVERLAPPING SUBPROBLEMS problem that DP solves.
    """
    if n <= 1:
        return n
    return fib_naive(n - 1) + fib_naive(n - 2)


@lru_cache(maxsize=None)
def fib_memoized(n: int) -> int:
    """
    Top-down DP (memoization) — O(n) time, O(n) space.

    @lru_cache is Python's decorator for automatic memoization.
    The first time fib_memoized(k) is called, it computes the result.
    Every subsequent call for the same k returns the cached result in O(1).

    Call tree for fib(5):
      fib(5)
        fib(4)
          fib(3)
            fib(2)
              fib(1) → 1   [computed once, cached]
              fib(0) → 0   [computed once, cached]
            → 1
          fib(2) → 1       [cache HIT — no recursion]
        → 3
      fib(3) → 2           [cache HIT — no recursion]
    → 5

    Without cache: 15 calls. With cache: 9 calls (and fewer every time we call again).
    """
    if n <= 1:
        return n
    return fib_memoized(n - 1) + fib_memoized(n - 2)


def fib_tabulated(n: int) -> int:
    """
    Bottom-up DP (tabulation) — O(n) time, O(n) space.

    Instead of recursing down, we build the table UP from the base cases.
    We know fib(0) and fib(1); from those we can compute fib(2); from
    fib(1) and fib(2) we compute fib(3); and so on.

    The table for n=7:
      index:  0  1  2  3  4  5  6  7
      dp:     0  1  1  2  3  5  8  13

    Every cell depends only on the two cells to its left — so we can
    fill it left to right, and by the time we need dp[i], dp[i-1] and
    dp[i-2] are already filled.
    """
    if n <= 1:
        return n

    # Allocate the full table (we keep it here so you can inspect it)
    dp = [0] * (n + 1)
    dp[0] = 0   # base case
    dp[1] = 1   # base case

    for i in range(2, n + 1):
        # dp[i] depends on the two preceding values — both already computed
        dp[i] = dp[i - 1] + dp[i - 2]

    return dp[n]


def fib_optimised(n: int) -> int:
    """
    Space-optimised bottom-up DP — O(n) time, O(1) space.

    We notice that dp[i] only needs dp[i-1] and dp[i-2].
    We don't need the full table — just the last two values.
    Swap them forward each iteration.

    This is the trade-off: less code, same speed, but we lose the
    ability to look up any intermediate result.
    """
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(n - 1):
        a, b = b, a + b   # shift the window forward by one
    return b


def demo_fibonacci() -> None:
    print("=" * 60)
    print("FIBONACCI")
    print("=" * 60)

    # Show the full table for a small n
    n = 10
    dp = [0, 1]
    for i in range(2, n + 1):
        dp.append(dp[-1] + dp[-2])

    print(f"\nDP table for n=0..{n}:")
    print("  index: " + "  ".join(f"{i:2d}" for i in range(n + 1)))
    print("  value: " + "  ".join(f"{v:2d}" for v in dp))

    # Speed comparison — naive is exponential, others are linear
    print("\nSpeed comparison (fib(30)):")
    test_n = 30

    start = time.perf_counter()
    result_naive = fib_naive(test_n)
    naive_time = time.perf_counter() - start

    start = time.perf_counter()
    result_memo = fib_memoized(test_n)
    memo_time = time.perf_counter() - start

    start = time.perf_counter()
    result_tab = fib_tabulated(test_n)
    tab_time = time.perf_counter() - start

    start = time.perf_counter()
    result_opt = fib_optimised(test_n)
    opt_time = time.perf_counter() - start

    print(f"  naive:     fib({test_n}) = {result_naive:8d}  time: {naive_time*1000:.3f} ms")
    print(f"  memoized:  fib({test_n}) = {result_memo:8d}  time: {memo_time*1000:.3f} ms")
    print(f"  tabulated: fib({test_n}) = {result_tab:8d}  time: {tab_time*1000:.3f} ms")
    print(f"  optimised: fib({test_n}) = {result_opt:8d}  time: {opt_time*1000:.3f} ms")

    assert result_naive == result_memo == result_tab == result_opt, "Results disagree!"
    print("\n  All implementations agree.")


# =============================================================================
# COIN CHANGE — find the MINIMUM number of coins to make a target amount
#
# Problem: given coins = [1, 5, 6, 9] and amount = 11,
#          what is the fewest coins to make 11?
#
# Greedy fails here: greedy picks 9 (leaving 2 = 1+1 = 3 coins total)
# DP finds: 6+5 = 2 coins (optimal)
# =============================================================================

def coin_change(coins: list[int], amount: int) -> int:
    """
    Bottom-up DP — O(amount * len(coins)) time, O(amount) space.

    STATE:  dp[a] = minimum number of coins to make amount a
    BASE:   dp[0] = 0  (zero coins needed to make 0)
    INIT:   dp[a] = infinity for a > 0  (not yet proven reachable)

    RECURRENCE:
      For each amount a (1 to amount):
        For each coin c in coins:
          If c <= a:                    ← can we use this coin?
            dp[a] = min(dp[a],          ← current best for this amount
                        dp[a - c] + 1)  ← use coin c, plus best for remainder

    We fill the table LEFT TO RIGHT. When we compute dp[a], every dp[a-c]
    for c in coins is already computed (because a-c < a).

    Let's trace coins=[1,5,6], amount=11:

      dp[0]  = 0
      dp[1]  = min(∞, dp[1-1]+1) = min(∞, 0+1) = 1         [one 1-coin]
      dp[2]  = min(∞, dp[2-1]+1) = 2                         [two 1-coins]
      dp[3]  = 3
      dp[4]  = 4
      dp[5]  = min(5, dp[5-1]+1, dp[5-5]+1) = min(5,5,1) = 1 [one 5-coin]
      dp[6]  = min(∞, dp[5]+1, dp[1]+1, dp[0]+1) = 1         [one 6-coin]
      dp[7]  = min(∞, dp[6]+1, dp[2]+1, dp[1]+1) = 2         [6+1]
      dp[8]  = 3
      dp[9]  = 4
      dp[10] = min(∞, dp[9]+1, dp[5]+1, dp[4]+1) = 2         [5+5]
      dp[11] = min(∞, dp[10]+1, dp[6]+1, dp[5]+1) = 2        [5+6]
    """
    # Initialise with infinity to signal "not yet reachable"
    dp = [float('inf')] * (amount + 1)
    dp[0] = 0   # base case: 0 coins to make 0

    for a in range(1, amount + 1):
        for coin in coins:
            if coin <= a:
                # If we use this coin, we need dp[a-coin] more coins
                candidate = dp[a - coin] + 1
                if candidate < dp[a]:
                    dp[a] = candidate   # update to better solution

    return dp[amount] if dp[amount] != float('inf') else -1


def coin_change_with_trace(coins: list[int], amount: int) -> tuple[int, list[int]]:
    """
    Same algorithm, but also reconstructs WHICH coins were used.

    We store a 'choice' table: choice[a] = which coin we used to achieve dp[a].
    After filling the DP table, we backtrack through choice[] to find the coins.
    """
    dp     = [float('inf')] * (amount + 1)
    choice = [-1] * (amount + 1)   # choice[a] = coin that gave us dp[a]
    dp[0]  = 0

    for a in range(1, amount + 1):
        for coin in coins:
            if coin <= a and dp[a - coin] + 1 < dp[a]:
                dp[a]     = dp[a - coin] + 1
                choice[a] = coin   # remember which coin improved this cell

    if dp[amount] == float('inf'):
        return -1, []

    # Backtrack: follow the choice array from amount back to 0
    coins_used = []
    current = amount
    while current > 0:
        c = choice[current]
        coins_used.append(c)
        current -= c

    return dp[amount], coins_used


def demo_coin_change() -> None:
    print("\n" + "=" * 60)
    print("COIN CHANGE")
    print("=" * 60)

    # Show the full DP table
    coins = [1, 5, 6]
    amount = 11
    dp = [float('inf')] * (amount + 1)
    dp[0] = 0
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1

    print(f"\ncoins = {coins}, amount = {amount}")
    print("DP table (dp[a] = min coins for amount a):")
    print("  amount: " + "  ".join(f"{i:2d}" for i in range(amount + 1)))
    row = []
    for v in dp:
        row.append(f"{int(v):2d}" if v != float('inf') else " ∞")
    print("  dp:     " + "  ".join(row))

    count, used = coin_change_with_trace(coins, amount)
    print(f"\nMinimum coins for {amount}: {count}  →  coins used: {sorted(used, reverse=True)}")

    # Additional test cases
    print("\nMore tests:")
    cases = [
        ([1, 5, 6, 9], 11),
        ([2],          3),    # impossible — should return -1
        ([1, 2, 5],    11),
        ([186, 419, 83, 408], 6249),
    ]
    for c, a in cases:
        result = coin_change(c, a)
        print(f"  coin_change({c}, {a}) = {result}")


# =============================================================================
# 0/1 KNAPSACK — maximise value without exceeding weight capacity
#
# Problem: items with (weight, value); bag capacity W.
#          Each item can be taken (1) or left (0) — not split.
#          Maximise total value.
#
# This is NP-hard in general, but DP solves it in O(n * W) — pseudopolynomial.
# =============================================================================

def knapsack_01(weights: list[int], values: list[int], capacity: int) -> int:
    """
    Bottom-up DP — O(n * capacity) time, O(n * capacity) space.

    STATE: dp[i][w] = max value using the first i items with weight limit w

    BASE:  dp[0][w] = 0 for all w  (no items → no value)
           dp[i][0] = 0 for all i  (no capacity → no value)

    RECURRENCE: for item i (1-indexed), weight wi, value vi:
      Option A — don't take item i:  dp[i][w] = dp[i-1][w]
      Option B — take item i (if wi <= w):
                                     dp[i][w] = dp[i-1][w - wi] + vi

      dp[i][w] = max(option A, option B)

    KEY INSIGHT: when we consider item i, we use dp[i-1][...] — the best
    we could do WITHOUT item i. This is why it's called 0/1: we decide
    for each item independently, and each "previous row" reflects a world
    where we haven't yet considered item i.

    Contrast with UNBOUNDED knapsack: each item can be used multiple times.
    The only change is dp[i][w - wi] instead of dp[i-1][w - wi].
    """
    n = len(weights)

    # dp[i][w] = max value using items 0..i-1 with capacity w
    # Extra row/col of zeros serves as base cases
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        wi = weights[i - 1]   # weight of item i (0-indexed in input)
        vi = values[i - 1]    # value of item i

        for w in range(capacity + 1):
            # Option A: skip item i entirely — inherit previous row
            dp[i][w] = dp[i - 1][w]

            # Option B: take item i — only if it fits
            if wi <= w:
                with_item = dp[i - 1][w - wi] + vi
                if with_item > dp[i][w]:
                    dp[i][w] = with_item   # taking item i is better

    return dp[n][capacity]


def knapsack_01_with_items(
    weights: list[int], values: list[int], capacity: int
) -> tuple[int, list[int]]:
    """
    Same DP, but backtracks through the table to find WHICH items were taken.

    Backtracking: start at dp[n][capacity].
      If dp[i][w] == dp[i-1][w]: item i was NOT taken (move to row i-1, same w).
      Otherwise: item i WAS taken (move to row i-1, w reduced by wi).
    """
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        wi, vi = weights[i - 1], values[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]
            if wi <= w:
                dp[i][w] = max(dp[i][w], dp[i - 1][w - wi] + vi)

    # Backtrack to find which items were selected
    chosen = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            # Item i was taken — it contributed to the optimal
            chosen.append(i - 1)   # return 0-indexed
            w -= weights[i - 1]

    chosen.reverse()
    return dp[n][capacity], chosen


def print_knapsack_table(
    weights: list[int], values: list[int], capacity: int
) -> None:
    """Print the full DP table so you can see exactly how it's built."""
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        wi, vi = weights[i - 1], values[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]
            if wi <= w:
                dp[i][w] = max(dp[i][w], dp[i - 1][w - wi] + vi)

    # Header
    header = "         " + "".join(f" w={w:2d}" for w in range(capacity + 1))
    print(header)
    print("         " + "-" * (5 * (capacity + 1)))

    # Rows
    for i in range(n + 1):
        if i == 0:
            label = " no items"
        else:
            label = f" item {i-1} (w={weights[i-1]},v={values[i-1]})"
        row = "".join(f"   {dp[i][w]:2d}" for w in range(capacity + 1))
        print(f"{label:<20} {row}")


def demo_knapsack() -> None:
    print("\n" + "=" * 60)
    print("0/1 KNAPSACK")
    print("=" * 60)

    weights  = [2, 3, 4, 5]
    values   = [3, 4, 5, 6]
    capacity = 8

    print(f"\nItems:")
    for i, (w, v) in enumerate(zip(weights, values)):
        print(f"  Item {i}: weight={w}, value={v}")
    print(f"Capacity: {capacity}\n")

    print("DP table (dp[i][w] = max value using first i items, capacity w):")
    print_knapsack_table(weights, values, capacity)

    max_val, chosen = knapsack_01_with_items(weights, values, capacity)
    print(f"\nMaximum value: {max_val}")
    print(f"Items chosen: {chosen}")
    total_w = sum(weights[i] for i in chosen)
    total_v = sum(values[i]  for i in chosen)
    print(f"  Total weight: {total_w} / {capacity}")
    print(f"  Total value:  {total_v}")

    # Additional tests
    print("\nMore tests:")
    cases = [
        ([1, 2, 3],       [1, 6, 10], 5),
        ([10, 20, 30],    [60, 100, 120], 50),
        ([5],             [10], 4),   # item doesn't fit
    ]
    for w, v, cap in cases:
        result = knapsack_01(w, v, cap)
        print(f"  knapsack(weights={w}, values={v}, cap={cap}) = {result}")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    demo_fibonacci()
    demo_coin_change()
    demo_knapsack()

    print("\n" + "=" * 60)
    print("Done.")
    print("=" * 60)


# =============================================================================
# Exercise:
# 1. FIBONACCI VARIANTS
#    Implement ways_to_climb(n): count the number of distinct ways to climb
#    n stairs if you can take 1, 2, or 3 steps at a time.
#    What changes in the recurrence?  (Answer: dp[i] = dp[i-1] + dp[i-2] + dp[i-3])
#
# 2. COIN CHANGE — COUNT WAYS
#    Instead of minimising coins, count the NUMBER OF WAYS to make the amount.
#    coin_change_ways([1, 2, 5], 5) should return 4:
#      5=5, 5=2+2+1, 5=2+1+1+1, 5=1+1+1+1+1
#    Hint: change dp initialisation and the update to dp[a] += dp[a - coin].
#
# 3. UNBOUNDED KNAPSACK
#    Modify knapsack_01 so each item can be used an unlimited number of times.
#    The only change: use dp[i][w - wi] instead of dp[i-1][w - wi].
#    Why does this simple change allow repeated use?
#
# 4. LONGEST COMMON SUBSEQUENCE (LCS)
#    Given two strings s1 and s2, find the length of their LCS.
#    State: dp[i][j] = LCS length of s1[:i] and s2[:j]
#    Recurrence:
#      if s1[i-1] == s2[j-1]: dp[i][j] = dp[i-1][j-1] + 1
#      else:                   dp[i][j] = max(dp[i-1][j], dp[i][j-1])
#    Test: lcs("ABCBDAB", "BDCABA") should return 4 ("BCBA" or "BDAB")
# =============================================================================
