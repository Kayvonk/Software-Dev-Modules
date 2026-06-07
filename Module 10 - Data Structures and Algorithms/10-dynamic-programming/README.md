# Dynamic Programming

## What You'll Learn

- What dynamic programming (DP) is and the two problems it solves
- The difference between memoization (top-down) and tabulation (bottom-up)
- How to recognise when a problem has overlapping subproblems and optimal substructure
- Classic DP problems: Fibonacci, coin change, and longest common subsequence

---

## Explanation

Dynamic programming is an algorithm design technique for solving problems that can be broken into **smaller subproblems** where:

1. **Overlapping subproblems** — the same subproblem recurs many times (unlike divide-and-conquer where subproblems are independent)
2. **Optimal substructure** — the optimal solution to the whole problem contains the optimal solutions to its subproblems

The core idea: **solve each subproblem once and store the result**. When you need that result again, look it up instead of recomputing it.

### The Fibonacci Blunder (why naive recursion fails)

```python
def fib_naive(n):       # This is catastrophically slow
    if n <= 1: return n
    return fib_naive(n - 1) + fib_naive(n - 2)
```

`fib_naive(40)` makes ~300 million calls. `fib(30)` is computed over a million times. The same subproblems are recomputed exponentially. This is the overlapping subproblems property — and DP's reason for existing.

---

### Approach 1: Memoization (Top-Down DP)

Memoization keeps the recursive structure but caches results. "Have I solved this before? If yes, return the cached answer."

```python
from functools import lru_cache

@lru_cache(maxsize=None)       # Python caches for us automatically
def fib_memo(n):
    if n <= 1:
        return n
    return fib_memo(n - 1) + fib_memo(n - 2)
```

Or manually:

```python
def fib_memo_manual(n, cache={}):
    if n in cache:
        return cache[n]         # already computed — O(1) lookup
    if n <= 1:
        return n
    cache[n] = fib_memo_manual(n - 1, cache) + fib_memo_manual(n - 2, cache)
    return cache[n]
```

**Time:** O(n) — each unique n is computed exactly once.  
**Space:** O(n) for the cache + O(n) call stack depth.

**When to prefer memoization:**
- The problem is naturally recursive
- Not all subproblems need to be solved (sparse dependency graph)
- The recurrence relation is easy to see but the iteration order is hard to determine

---

### Approach 2: Tabulation (Bottom-Up DP)

Tabulation fills a table iteratively, starting from the smallest subproblems and building up to the answer. No recursion, no stack overflow risk.

```python
def fib_tabulated(n):
    if n <= 1:
        return n
    dp = [0] * (n + 1)
    dp[0] = 0
    dp[1] = 1
    for i in range(2, n + 1):
        dp[i] = dp[i - 1] + dp[i - 2]   # we already have both, so O(1)
    return dp[n]
```

**Space-optimised** (when you only need the last two values):

```python
def fib_optimised(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
```

**Time:** O(n). **Space:** O(1) — only two variables.

**When to prefer tabulation:**
- All subproblems must be solved (dense dependency)
- You want to avoid recursion limits
- Space optimisation matters

---

### Classic Problem: Coin Change

Given coins of certain denominations, find the minimum number of coins needed to make a target amount.

**State:** `dp[amount]` = minimum coins needed to make `amount`  
**Recurrence:** `dp[amount] = min(dp[amount - coin] + 1)` for each coin ≤ amount  
**Base case:** `dp[0] = 0` (zero coins needed for amount zero)

```python
def coin_change(coins, amount):
    dp = [float('inf')] * (amount + 1)
    dp[0] = 0                              # base case

    for a in range(1, amount + 1):         # fill table bottom-up
        for coin in coins:
            if coin <= a:
                # Could we do better by using this coin?
                dp[a] = min(dp[a], dp[a - coin] + 1)

    return dp[amount] if dp[amount] != float('inf') else -1
```

**Why DP?** The optimal solution for amount=11 with coins [1,5,6] reuses the optimal solution for amount=5 (one 5-coin). Optimal substructure applies.

---

### Classic Problem: 0/1 Knapsack

Given items with weights and values, maximise total value without exceeding a weight capacity. Each item can be used at most once (0/1 = take or leave).

**State:** `dp[i][w]` = max value using first i items with weight capacity w  
**Recurrence:**
- Don't take item i: `dp[i][w] = dp[i-1][w]`
- Take item i (if it fits): `dp[i][w] = dp[i-1][w - weight[i]] + value[i]`
- `dp[i][w] = max` of both options

```
         w=0  w=1  w=2  w=3  w=4  w=5
item 0:   0    0    0    0    0    0
item 1:   0    0    3    3    3    3     ← item 1 (w=2, v=3)
item 2:   0    0    3    4    4    7     ← item 2 (w=3, v=4)
item 3:   0    0    3    4    5    7     ← item 3 (w=2, v=2)
```

Reading the table: `dp[3][5] = 7` means with all 3 items and capacity 5, maximum value is 7.

---

### Classic Problem: Longest Common Subsequence (LCS)

Given two strings, find the length of their longest common subsequence (characters don't need to be contiguous).

LCS("ABCBDAB", "BDCABA") = "BCBA" → length 4

**State:** `dp[i][j]` = LCS length of `s1[:i]` and `s2[:j]`  
**Recurrence:**
- If `s1[i-1] == s2[j-1]`: `dp[i][j] = dp[i-1][j-1] + 1`
- Otherwise: `dp[i][j] = max(dp[i-1][j], dp[i][j-1])`

---

## Key Concepts

### Identifying a DP Problem

Ask these questions:
1. Can I express the answer in terms of answers to smaller versions of the same problem?
2. Do those smaller versions overlap (are they reused)?
3. Is the problem asking for an optimum (min/max) or a count?

If yes to all three: DP is likely the right tool.

### DP vs Greedy vs Divide-and-Conquer

| Technique            | Subproblems | Overlapping? | Picks locally optimal? |
|----------------------|-------------|--------------|------------------------|
| Divide and Conquer   | Independent | No           | No                     |
| Greedy               | Sequential  | No           | Yes (always)           |
| Dynamic Programming  | Dependent   | Yes          | No (considers all)     |

### Memoization vs Tabulation

| Aspect               | Memoization (top-down)         | Tabulation (bottom-up)      |
|----------------------|--------------------------------|-----------------------------|
| Code style           | Recursive                      | Iterative                   |
| Subproblems solved   | Only those needed              | All (in dependency order)   |
| Stack overflow risk  | Yes (deep recursion)           | No                          |
| Space optimisation   | Harder                         | Often straightforward       |
| Readability          | Closer to the recurrence       | Requires thinking about order|

---

## Try It

```bash
python main.py
```

Then try these exercises:

1. **Fibonacci variants** — Implement a function `ways_to_climb(n)` that counts how many ways you can climb n stairs if you can take 1 or 2 steps at a time. (Hint: it's the same recurrence as Fibonacci.)

2. **Coin change II** — Instead of the minimum number of coins, count the *number of ways* to make the amount. `coin_change_ways([1, 2, 5], 5)` should return 4.

3. **Longest Increasing Subsequence (LIS)** — Given an array of integers, find the length of the longest strictly increasing subsequence. O(n²) DP: `dp[i]` = LIS ending at index i.

4. **Reconstruct the solution** — The coin change function above returns a count. Modify it to also return which coins were used. (Track choices in a separate `choices[]` array as you fill the DP table.)

---

## Summary

- Dynamic programming solves problems with **overlapping subproblems** and **optimal substructure** by storing results instead of recomputing them.
- **Memoization** (top-down) keeps recursion but caches results. Python's `@lru_cache` makes this trivial.
- **Tabulation** (bottom-up) fills a table iteratively in dependency order. Avoids recursion limits and is often space-optimisable.
- The key skill is formulating the **state** (`dp[i]` means what?) and the **recurrence** (how does `dp[i]` depend on previous states?).
- Classic patterns: 1D DP (Fibonacci, coin change), 2D DP (knapsack, LCS), DP on strings, DP on intervals.
