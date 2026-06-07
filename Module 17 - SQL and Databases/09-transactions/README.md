# Lesson 09 — Transactions

## What You'll Learn
How to group multiple SQL operations into a single atomic unit using transactions, and why this is critical for data integrity.

---

## 1. What Is a Transaction?

A **transaction** is a sequence of SQL operations that are treated as a single unit of work. Either ALL operations succeed (commit), or NONE of them happen (rollback).

The classic example is a bank transfer:
1. Subtract $100 from Account A
2. Add $100 to Account B

If step 2 fails, step 1 must be undone — otherwise money disappears.

---

## 2. ACID Properties

Every database transaction must satisfy:

| Property | Meaning |
|----------|---------|
| **A**tomicity | All or nothing — partial transactions never persist |
| **C**onsistency | Database moves from one valid state to another |
| **I**solation | Concurrent transactions don't interfere with each other |
| **D**urability | Once committed, data survives crashes |

---

## 3. Basic Transaction Syntax

```sql
BEGIN;

-- operation 1
UPDATE accounts SET balance = balance - 100 WHERE id = 1;

-- operation 2
UPDATE accounts SET balance = balance + 100 WHERE id = 2;

COMMIT;
```

If something goes wrong:

```sql
BEGIN;

UPDATE accounts SET balance = balance - 100 WHERE id = 1;
-- error occurs here

ROLLBACK;  -- undo the first UPDATE too
```

---

## 4. Savepoints

Savepoints let you rollback to a specific point within a transaction without aborting the whole thing:

```sql
BEGIN;

INSERT INTO orders (user_id, total) VALUES (1, 99.99);

SAVEPOINT after_order;

INSERT INTO order_items (order_id, product_id) VALUES (1, 999);  -- maybe fails

ROLLBACK TO after_order;  -- undo last insert, keep the order row

INSERT INTO order_items (order_id, product_id) VALUES (1, 1);    -- correct product

COMMIT;
```

---

## 5. Isolation Levels

PostgreSQL supports four isolation levels controlling how transactions see each other's work:

```sql
BEGIN TRANSACTION ISOLATION LEVEL READ COMMITTED;   -- default in postgres
BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ;
BEGIN TRANSACTION ISOLATION LEVEL SERIALIZABLE;     -- strictest
```

| Level | Dirty Read | Non-repeatable Read | Phantom Read |
|-------|-----------|--------------------|----|
| Read Committed | No | Yes | Yes |
| Repeatable Read | No | No | Yes |
| Serializable | No | No | No |

- **Dirty Read** — reading data another uncommitted transaction wrote
- **Non-repeatable Read** — re-reading a row and getting different values
- **Phantom Read** — re-running a query and getting different rows

---

## 6. Locking

PostgreSQL uses locks to enforce isolation:

```sql
-- Lock specific rows (prevent others from modifying while you read)
SELECT * FROM accounts WHERE id = 1 FOR UPDATE;

-- Lock a table
LOCK TABLE accounts IN EXCLUSIVE MODE;
```

---

## 7. Run the Example Queries

```bash
# Load the schema first
psql -U postgres -f queries.sql
```

---

## Expected Output

```
BEGIN
UPDATE 1
UPDATE 1
COMMIT
-- Transfer complete: $100 moved from account 1 to account 2

BEGIN
UPDATE 1
SAVEPOINT
ROLLBACK
UPDATE 1
COMMIT
-- Order placed with correct product
```

---

## Key Takeaways

- Always wrap multi-step data changes in transactions
- `BEGIN` starts, `COMMIT` saves, `ROLLBACK` undoes
- Use `SAVEPOINT` to create intermediate restore points
- Choose isolation level based on your consistency needs — higher isolation = more locking overhead
- PostgreSQL defaults to `READ COMMITTED`, which is safe for most applications
