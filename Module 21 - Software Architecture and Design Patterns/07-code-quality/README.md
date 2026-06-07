# Code Quality

## What You'll Learn
- Naming conventions that make code self-documenting
- Function design principles: single responsibility, size, and purity
- Identifying and fixing common code smells
- Systematic refactoring techniques
- Tooling: Black, isort, ruff, mypy, and pre-commit hooks

---

## Explanation

Code is written once and read many times. The primary audience for your code is not the computer — it is the next human who reads it (often your future self). Code quality is fundamentally about **reducing the cognitive load** of understanding, changing, and extending a codebase.

---

## Key Concepts

### Naming

Names are the most important thing you control in code. A good name eliminates the need for a comment.

**Variables — use nouns that describe what the value represents:**
```python
# Bad — what does 'd' mean? What is 'cnt'? What is 'tmp'?
d = get_data()
cnt = 0
for tmp in d:
    if tmp['active']:
        cnt += 1

# Good — reads like prose
users = get_users()
active_user_count = 0
for user in users:
    if user['is_active']:
        active_user_count += 1
```

**Functions — use verbs that describe what the function does:**
```python
# Bad — noun functions obscure what they do
def user(user_id: str): ...          # get? create? delete?
def data_processing(items): ...      # processes how?
def validation(form): ...            # returns bool? raises?

# Good — verb phrase makes the intent clear
def get_user(user_id: str) -> User: ...
def process_payment(order_id: str, amount: float) -> Receipt: ...
def validate_registration_form(form: RegistrationForm) -> None: ...
    # (raises ValidationError if invalid — documented in docstring)
```

**Booleans — use predicate names (is_, has_, can_, should_):**
```python
# Bad — ambiguous, requires reading the type
enabled   = True
admin     = user.role == "admin"
validated = len(errors) == 0

# Good — reads like a sentence: "if user is_admin"
is_enabled    = True
is_admin      = user.role == "admin"
is_valid      = len(errors) == 0
has_permission = user.can("send_messages", channel)
```

**Avoid abbreviations** (unless they are universally known domain terms):
```python
# Bad
msg   → message
usr   → user
cfg   → config   (acceptable as 'config', not 'cfg')
btn   → button
ctx   → context  (acceptable in framework code where 'ctx' is conventional)
db    → database (acceptable — 'db' is universally understood)
id    → id       (fine — 'identifier' is pedantic)

# Never abbreviate
usr_nm → username
pwd    → password
auth_tkn → auth_token
```

**Length guidelines:** names should be as long as they need to be to be unambiguous, and no longer.
- Loop variable: `i`, `j` are fine in short, mathematical loops
- One-liner lambda: `x` is fine (`map(lambda x: x * 2, numbers)`)
- Function parameter: 1–3 words
- Module-level variable: descriptive enough to be understood out of context

---

### Function Design

**Single Responsibility:** a function should do one thing. If you can describe what it does and the description contains "and", it probably does too much.

```python
# Bad — this function does three things
def create_user_and_send_email(username: str, email: str, plan: str) -> dict:
    # 1. Validates input
    if len(username) < 3:
        raise ValueError("Username too short")
    if "@" not in email:
        raise ValueError("Invalid email")

    # 2. Creates the user record
    user_id = generate_uuid()
    db.execute("INSERT INTO users ...", user_id, username, email, plan)

    # 3. Sends the email
    smtp_server = smtplib.SMTP("smtp.gmail.com", 587)
    smtp_server.sendmail("no-reply@app.com", email, f"Welcome {username}!")

    return {"id": user_id, "username": username}


# Good — three focused functions, composed by a coordinator
def validate_registration(username: str, email: str) -> None:
    """Raises ValueError if the registration data is invalid."""
    if len(username) < 3:
        raise ValueError("Username must be at least 3 characters")
    if "@" not in email:
        raise ValueError("Invalid email address")

def create_user_record(username: str, email: str, plan: str) -> str:
    """Persists a new user and returns the generated user_id."""
    user_id = generate_uuid()
    db.execute("INSERT INTO users ...", user_id, username, email, plan)
    return user_id

def send_welcome_email(email: str, username: str) -> None:
    """Sends the welcome email. May raise SMTPException."""
    email_service.send(
        to=email,
        subject="Welcome!",
        body=f"Hi {username}, welcome to the platform.",
    )

# Coordinator — orchestrates the steps, each step is testable independently
def register_user(username: str, email: str, plan: str) -> str:
    validate_registration(username, email)
    user_id = create_user_record(username, email, plan)
    send_welcome_email(email, username)
    return user_id
```

**Maximum ~20 lines per function:** if a function exceeds 20 lines, it is usually doing too much. Extract the sub-steps into named helper functions. The names become a form of documentation.

**Maximum ~3 parameters:** functions with many parameters are hard to call correctly and test exhaustively. Use a dataclass when you need more.

```python
# Bad — who can remember the order of 6 parameters?
def create_message(channel_id, content, author_id, tts, mention_everyone, nonce):
    ...

# Good — group related parameters into a dataclass
from dataclasses import dataclass, field

@dataclass
class CreateMessageRequest:
    channel_id:       str
    content:          str
    author_id:        str
    tts:              bool = False
    mention_everyone: bool = False
    nonce:            str | None = None

def create_message(request: CreateMessageRequest) -> Message:
    ...
```

**Prefer pure functions** (same input → same output, no side effects):
```python
# Impure — depends on current time, has side effects (prints)
def get_greeting(username: str) -> str:
    hour = datetime.now().hour
    if hour < 12:
        prefix = "Good morning"
    elif hour < 18:
        prefix = "Good afternoon"
    else:
        prefix = "Good evening"
    print(f"Greeting generated for {username}")  # side effect!
    return f"{prefix}, {username}!"

# Pure — easy to test, predictable
def get_greeting(username: str, hour: int) -> str:
    if hour < 12:
        prefix = "Good morning"
    elif hour < 18:
        prefix = "Good afternoon"
    else:
        prefix = "Good evening"
    return f"{prefix}, {username}!"

# The impure side (time-fetching + logging) is pushed to the boundary
def display_greeting(username: str) -> None:
    hour = datetime.now().hour          # side effect: reading system clock
    greeting = get_greeting(username, hour)  # pure function
    print(greeting)                     # side effect: printing
```

---

### Code Smells and Fixes

**Long Method → Extract Method**
```python
# Bad — one 60-line function with multiple concerns
def process_order(order_id: str) -> dict:
    # 15 lines: validate the order
    # 20 lines: calculate pricing with discounts
    # 10 lines: check inventory
    # 15 lines: create the transaction record
    ...

# Good — each concern extracted and named
def process_order(order_id: str) -> dict:
    order = get_order(order_id)
    validate_order(order)
    price = calculate_order_price(order)
    check_inventory(order)
    return create_transaction(order, price)
```

**Magic Numbers → Named Constants**
```python
# Bad — what are these numbers? Why 2000? Why 50?
if len(content) > 2000:
    raise ValueError("Too long")

if len(messages) > 50:
    messages = messages[:50]

time.sleep(0.5)  # why 0.5?

# Good — names give the numbers meaning
MAX_MESSAGE_LENGTH   = 2000   # Discord's message character limit
MAX_MESSAGES_PER_PAGE = 50    # matches our pagination default
RETRY_DELAY_SECONDS  = 0.5    # wait 500ms between retry attempts

if len(content) > MAX_MESSAGE_LENGTH:
    raise ValueError(f"Message exceeds {MAX_MESSAGE_LENGTH} characters")
```

**Deep Nesting → Early Return (Guard Clauses)**
```python
# Bad — "arrow code" from deep nesting
def process_payment(user, order, payment_method):
    if user is not None:
        if user.is_active:
            if order is not None:
                if order.total > 0:
                    if payment_method.is_valid():
                        # actual work buried 5 levels deep
                        return charge(payment_method, order.total)
                    else:
                        return {"error": "invalid payment method"}
                else:
                    return {"error": "order total must be positive"}
            else:
                return {"error": "order not found"}
        else:
            return {"error": "user account inactive"}
    else:
        return {"error": "user not found"}

# Good — guard clauses invert the conditions and return early
def process_payment(user, order, payment_method):
    if user is None:
        return {"error": "user not found"}
    if not user.is_active:
        return {"error": "user account inactive"}
    if order is None:
        return {"error": "order not found"}
    if order.total <= 0:
        return {"error": "order total must be positive"}
    if not payment_method.is_valid():
        return {"error": "invalid payment method"}

    # Happy path — no nesting
    return charge(payment_method, order.total)
```

**Feature Envy → Move Method**
```python
# Bad — PriceCalculator is obsessed with Order's internals
class PriceCalculator:
    def calculate(self, order) -> float:
        # uses order's data extensively — this belongs in Order
        subtotal = sum(item.price * item.quantity for item in order.items)
        discount = 0
        if order.coupon_code:
            discount = order.coupon_discount
        if order.is_premium_customer:
            discount += 0.10 * subtotal
        tax = (subtotal - discount) * order.tax_rate
        return subtotal - discount + tax

# Good — move the method to the class it uses most
class Order:
    def calculate_total(self) -> float:
        subtotal = sum(item.price * item.quantity for item in self.items)
        discount = self._calculate_discount(subtotal)
        tax = (subtotal - discount) * self.tax_rate
        return subtotal - discount + tax

    def _calculate_discount(self, subtotal: float) -> float:
        discount = self.coupon_discount if self.coupon_code else 0
        if self.is_premium_customer:
            discount += 0.10 * subtotal
        return discount
```

**Dead Code → Delete It**
```python
# Bad — commented-out code, unused variables, never-called functions

def send_notification(user, message):
    # Old approach:
    # smtp = smtplib.SMTP("smtp.gmail.com")
    # smtp.sendmail(...)

    result = new_email_service.send(user.email, message)

    # TODO: also send SMS (implemented this for a while, then removed)
    # if user.phone:
    #     sms_service.send(user.phone, message[:160])

    unused_result = log_notification(user.id)  # unused variable
    return result

# Good — delete dead code. Git has history if you ever need it.
def send_notification(user, message):
    return new_email_service.send(user.email, message)
```

**Replace Conditional with Polymorphism**
```python
# Bad — every new notification type requires editing this function
def send_notification(type_: str, user, message: str) -> None:
    if type_ == "email":
        smtp.send(user.email, message)
    elif type_ == "sms":
        twilio.send(user.phone, message)
    elif type_ == "push":
        firebase.push(user.device_token, message)
    # Adding Slack requires editing this function...

# Good — polymorphism (Factory + Strategy)
class NotificationStrategy(ABC):
    @abstractmethod
    def notify(self, user, message: str) -> None: ...

class EmailStrategy(NotificationStrategy):
    def notify(self, user, message: str) -> None:
        smtp.send(user.email, message)

class SMSStrategy(NotificationStrategy):
    def notify(self, user, message: str) -> None:
        twilio.send(user.phone, message)

# Adding Slack: one new class, zero changes to existing code
class SlackStrategy(NotificationStrategy):
    def notify(self, user, message: str) -> None:
        slack.post(user.slack_id, message)
```

---

### Refactoring Techniques

**Rename Variable:** select the variable, use IDE "Rename Symbol" (F2 in VS Code). Updates all usages simultaneously. This is the most common refactoring — do it constantly.

**Extract Method:** select a block of code, use IDE "Extract Method". Give it a name that describes *what* it does, not *how*.

**Introduce Parameter Object:** when a function takes 4+ related parameters, group them into a dataclass.

**Replace Magic Number with Named Constant:** extract the literal into a module-level constant with an ALL_CAPS name.

**Introduce Guard Clause:** find the deepest nesting. Invert the condition and return/raise early. Repeat until the happy path is at the outermost level.

---

### Tooling

**Black — automatic code formatter:**
```bash
pip install black
black .                          # format all Python files
black --check .                  # check without modifying (for CI)
black --diff .                   # show what would change
```
Black is opinionated and non-configurable by design. It eliminates all debates about formatting style. Configure your editor to run Black on save.

**isort — sort and group imports:**
```bash
pip install isort
isort .                          # sort all imports
isort --check .                  # check without modifying
```

Standard import order (PEP 8):
```python
# 1. Standard library
import os
import sys
from datetime import datetime

# 2. Third-party
import fastapi
from pydantic import BaseModel

# 3. Local
from myapp.models import User
from myapp.services import UserService
```

**ruff — fast linter (replaces flake8, pylint, many more):**
```bash
pip install ruff
ruff check .                     # lint all files
ruff check --fix .               # auto-fix safe issues
```

ruff catches: unused imports, undefined names, style violations, complexity, common bugs (e.g., mutable default arguments).

**mypy — static type checker:**
```bash
pip install mypy
mypy myapp/                      # type-check the myapp directory
```

Type checking catches bugs that tests often miss:
```python
def get_user(user_id: str) -> User:
    return db.find(user_id)  # returns User | None

# mypy catches: you're calling .email on a value that might be None
user = get_user("123")
print(user.email)   # Error: Item "None" of "User | None" has no attribute "email"
```

**pre-commit hooks — run checks before every commit:**
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.12.0
    hooks:
      - id: black

  - repo: https://github.com/pycqa/isort
    rev: 5.13.2
    hooks:
      - id: isort

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.9
    hooks:
      - id: ruff
        args: [--fix]

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.8.0
    hooks:
      - id: mypy
```

```bash
pip install pre-commit
pre-commit install               # installs the git hook
pre-commit run --all-files       # run on everything now
```

After installation, every `git commit` automatically runs Black, isort, ruff, and mypy. If any check fails, the commit is blocked until you fix it.

---

## Try It

1. Open any file you wrote in a previous module. Run `ruff check` on it. Fix every warning.
2. Find a function longer than 20 lines in your codebase. Extract the sub-steps into named helper functions.
3. Find any `if/elif` chain based on a type string. Refactor it using polymorphism (create a class for each type).
4. Set up pre-commit hooks with Black, isort, and ruff. Commit a deliberately poorly-formatted file and watch the hooks catch it.
5. Add type annotations to a module and run mypy on it. How many hidden type errors does it find?

---

## Summary

| Principle | Remember |
|-----------|----------|
| **Naming** | Variables=nouns, functions=verbs, booleans=predicates, no abbreviations |
| **Functions** | One thing, ≤20 lines, ≤3 params, prefer pure |
| **Code smells** | Long method → extract; magic numbers → constants; deep nesting → guard clauses |
| **Refactoring** | Small, safe, one step at a time; tests catch regressions |
| **Tooling** | Black (format), isort (imports), ruff (lint), mypy (types), pre-commit (automate) |

The goal is not perfect code — it is code that the next developer can confidently read, understand, and change. Write for humans first.
