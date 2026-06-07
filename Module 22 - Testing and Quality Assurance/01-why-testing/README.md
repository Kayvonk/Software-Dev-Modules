# Why Testing?

## What You'll Learn
- The economics of finding bugs at different stages
- The test pyramid and what each layer costs
- Test-Driven Development (TDD) and the Red-Green-Refactor cycle
- Regression testing as a safety net for refactoring
- What test coverage means and what it does not mean
- Testing anti-patterns to avoid

---

## Explanation

New developers often view testing as extra work that slows them down. Experienced developers know the opposite is true: tests are what allow you to move *fast* with confidence. Without tests, every change is a gamble.

---

## Key Concepts

### The Cost Curve

The cost of fixing a bug grows dramatically the later it is discovered.

```
                        COST TO FIX A BUG
                        ─────────────────

  $$$$$
  $$$$  ▲
        │                                              1000x ████
  $$$   │                                                    ████
        │                                         100x ████  ████
  $$    │                                              ████  ████
        │                              10x ████        ████  ████
  $     │          1x ████                 ████        ████  ████
        │              ████                ████        ████  ████
        └──────────────────────────────────────────────────────────
                  Requirements   Development  Testing  Production
```

| Stage | Relative cost | Why |
|-------|--------------|-----|
| Requirements | 1x | Fix a misunderstanding in a document — change a sentence |
| Development | 10x | Fix it while writing — the context is fresh |
| Testing (QA) | 100x | Reproduce, root-cause, fix, retest, re-release |
| Production | 1000x | User impact, incident response, hotfix, rollback, reputation damage |

**The takeaway:** finding a bug in development costs 10x less than finding it in production. Writing tests is not extra work — it is cheaper work.

Source: The original data comes from Barry Boehm's research on software economics (1980s). The exact multipliers vary by study, but the trend is consistent: bugs found later cost far more to fix.

---

### The Test Pyramid

Not all tests are equal. The pyramid shows the ideal distribution: many fast, cheap, isolated tests at the base; fewer slow, expensive, realistic tests at the top.

```
                          ┌───────────────┐
                          │               │  E2E Tests
                          │  Selenium /   │  (few — slow, fragile,
                          │  Playwright   │   test real browser)
                          └───────┬───────┘
                    ┌─────────────┴─────────────┐
                    │                           │  Integration Tests
                    │  TestClient / test DB      │  (some — test that
                    │  Real HTTP calls           │   components work together)
                    └─────────────┬─────────────┘
        ┌──────────────────────────┴──────────────────────┐
        │                                                 │  Unit Tests
        │  pytest / xUnit / gtest                         │  (many — fast,
        │  Mock dependencies, test one function at a time │   cheap, isolated)
        └─────────────────────────────────────────────────┘
```

**Approximate distribution:**
- Unit tests: ~70% of your test suite
- Integration tests: ~20%
- End-to-end tests: ~10%

**Unit tests** (Module 22-02 to 22-04):
- Test a single function or class in isolation
- All dependencies are mocked
- Run in milliseconds
- Run on every save / every commit

**Integration tests** (Module 22-07):
- Test that multiple components work together correctly
- May use a real test database, a real HTTP server
- Run in seconds
- Run on every pull request

**End-to-end tests:**
- Test the full system from the user's perspective (browser automation)
- Use a staging environment with real services
- Run in minutes
- Run before every production deployment

---

### What Tests Do NOT Test

Tests verify that the software does what you specified. They cannot verify that you specified the right thing.

```
Tests catch:
  ✓ Regressions (you changed A and broke B)
  ✓ Edge cases you thought of (empty input, negative numbers, None)
  ✓ Contracts (function returns the right type, raises the right exception)

Tests cannot catch:
  ✗ Wrong requirements ("we built exactly what was asked for, but it's the wrong thing")
  ✗ Edge cases you did not think of
  ✗ Performance characteristics
  ✗ Security vulnerabilities (unless you write tests for them)
  ✗ Usability problems
```

This is why testing does not replace code review, design review, user research, or security audits.

---

### TDD — Test-Driven Development

TDD inverts the usual process. Instead of writing code then tests, you write tests *first*.

**The Red-Green-Refactor cycle:**

```
        ┌──────────────────────────────────────────────┐
        │                                              │
        │   RED: Write a failing test                  │
        │   The test describes desired behaviour.      │
        │   Run it. Watch it fail.                     │
        │   (The code doesn't exist yet — this is      │
        │    expected and correct.)                    │
        │                   │                          │
        │                   ▼                          │
        │   GREEN: Write the minimum code to pass      │
        │   Do not write more than needed.             │
        │   Run the tests. They should pass.           │
        │                   │                          │
        │                   ▼                          │
        │   REFACTOR: Clean up the code                │
        │   The tests are your safety net.             │
        │   Make the code readable and maintainable.   │
        │   Run the tests again. They must still pass. │
        │                   │                          │
        │                   └─────────────── (repeat)  │
        └──────────────────────────────────────────────┘
```

**Why TDD produces better design:**

When you write a test before the code, you use the API *before* you design it. This forces you to design the API from the consumer's perspective. APIs designed test-first are almost always more ergonomic than APIs designed implementation-first.

**Why the "Red" phase matters:**

The first step is to *watch the test fail*. This confirms:
1. The test is actually testing what you think it is
2. The test would catch a bug (a test that always passes is useless)
3. You understand the requirement before you implement it

**TDD objections and responses:**

| Objection | Response |
|-----------|----------|
| "It slows me down" | It slows down the first pass. It eliminates debugging time, which is far slower. |
| "I don't know what to test until I write the code" | That is analysis paralysis. Start with the happy path test, then edge cases. |
| "Requirements change, tests have to change too" | Tests that test *behaviour* (not implementation) rarely need changing when you refactor. |
| "We have a deadline" | Skipping tests creates debt. You will pay it back — with interest — in production bugs. |

TDD is a skill. It feels slow at first and fast once it is a habit.

---

### Regression Testing

A regression is when a change breaks something that was working. Regression tests are your safety net against this.

```
                Before tests:              After tests:

  Feature A ───▶ works                Feature A ───▶ works
  Feature B ───▶ works                Feature B ───▶ works
  Feature C ───▶ works                Feature C ───▶ works

  [you change feature A]              [you change feature A]

  Feature A ───▶ works                Feature A ───▶ works
  Feature B ───▶ 💥 broken           Feature B ───▶ 🔴 TEST FAILS (caught!)
  Feature C ───▶ still works          Feature C ───▶ still works

  [you find out in production]        [you find out immediately]
```

The value of a test suite grows over time. Every bug you fix should be accompanied by a test that would have caught it. Over months, the suite builds up a comprehensive regression net.

---

### Test Coverage

**Coverage** is the percentage of your code that is executed during tests.

```bash
pytest --cov=myapp tests/
# or
coverage run -m pytest && coverage report
```

**80% is a reasonable target.** 100% is usually counterproductive:
- The last 20% typically covers error handling paths, defensive code, and edge cases that are hard to reproduce
- Chasing 100% often leads to testing implementation details rather than behaviour
- A test that achieves coverage without testing anything meaningful is worse than no test

**High coverage does not mean the tests are good.** A test can execute every line without verifying any output:
```python
# This test achieves 100% coverage of process_order()
# but tests absolutely nothing
def test_process_order():
    process_order("order-123")  # no assert!
```

Coverage is a floor, not a ceiling. Use it to find untested areas, not as a quality metric.

---

### Testing Anti-Patterns

**Testing implementation details (brittle tests):**
```python
# Bad — this test breaks every time you rename a variable
def test_register():
    service = UserService()
    service.register("alice", "alice@example.com")
    assert service._internal_user_dict["alice"]["email"] == "alice@example.com"
    # Testing a private implementation detail — breaks on refactor

# Good — test the observable behaviour
def test_register():
    service = UserService()
    user = service.register("alice", "alice@example.com")
    assert user.username == "alice"
    assert user.email == "alice@example.com"
    # Tests what the function does, not how it does it
```

**Testing private methods:**
```python
# Bad — private methods are implementation details
def test_hash_password():
    service = AuthService()
    result = service._hash_password("mysecret")  # private method!
    assert len(result) == 64

# Good — test the public behaviour that uses the private method
def test_login_with_correct_password():
    service = AuthService()
    service.register("alice", "secret123")
    assert service.login("alice", "secret123") == True
```

**Slow unit tests (hitting real databases):**
```python
# Bad — unit test that creates a real database connection
def test_save_user():
    db = PostgresDatabase("postgresql://localhost/test")  # real DB!
    repo = UserRepository(db)
    repo.save(User("alice", "alice@example.com"))
    # This takes seconds; breaks if Postgres is not running

# Good — mock the database in unit tests
def test_save_user():
    mock_db = Mock()
    repo = UserRepository(mock_db)
    user = User("alice", "alice@example.com")
    repo.save(user)
    mock_db.execute.assert_called_once()
    # Fast, no external dependencies
```

**Tests that test the framework:**
```python
# Bad — testing that FastAPI's routing works (it does, trust the framework)
def test_route_exists():
    response = client.get("/nonexistent")
    assert response.status_code == 404

# Good — test YOUR code's behaviour
def test_get_user_not_found_returns_404():
    response = client.get("/users/nonexistent-id")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
```

**Non-deterministic tests (flaky tests):**
```python
# Bad — depends on current time, can fail near midnight
def test_daily_report():
    report = generate_daily_report()
    assert report.date == datetime.today().date()  # can fail if midnight passes

# Good — inject the time
def test_daily_report():
    fixed_date = date(2024, 1, 15)
    report = generate_daily_report(date=fixed_date)
    assert report.date == fixed_date
```

---

## Try It

1. Find a bug in any code you wrote previously. Write a failing test that demonstrates the bug. Then fix the bug. Now run the test again — it should pass. You have just done TDD retrospectively.
2. Run `pytest --cov=. tests/` on a project you have written. What is the coverage percentage? Find an untested path and write a test for it.
3. Write a test that tests an implementation detail (a private method or internal variable). Then refactor it to test the public behaviour instead. Notice how the second version survives refactoring better.
4. Set up a GitHub Actions workflow that runs `pytest --cov` on every push. The build should fail if coverage drops below 80%.

---

## Summary

| Concept | Key takeaway |
|---------|-------------|
| **Cost curve** | Bugs found later cost exponentially more to fix |
| **Test pyramid** | Many unit tests, fewer integration, few E2E |
| **TDD** | Write test first → watch it fail → write code → watch it pass → refactor |
| **Regression** | Tests are the safety net that makes refactoring safe |
| **Coverage** | 80% is a good target; 100% is counterproductive |
| **Anti-patterns** | Test behaviour not implementation; mock external deps in unit tests |

Testing is not about proving your code is correct. It is about creating a safety net that catches mistakes *before they reach users*.
