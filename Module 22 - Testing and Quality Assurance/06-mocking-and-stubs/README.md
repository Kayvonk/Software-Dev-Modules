# Lesson 06 — Mocking and Stubs

## What You'll Learn
How to use mocks and stubs to isolate the code you're testing from external dependencies like APIs, databases, and email services.

---

## 1. The Problem: External Dependencies

Unit tests should be **fast** and **deterministic**. But real code talks to:

- APIs (slow, requires network, may fail)
- Databases (requires setup, changes state)
- Email services (sends real emails in tests!)
- The file system (leaves files behind)
- The clock (`datetime.now()` returns different values each run)

**Mocking** replaces these dependencies with controlled fake versions during tests.

---

## 2. Vocabulary

| Term | Meaning |
|------|---------|
| **Stub** | A fake object that returns a fixed value (no behavior) |
| **Mock** | A stub that also records calls — lets you assert things were called |
| **Patch** | Temporarily replace a name in a module with a mock |
| **Spy** | Like a mock, but wraps the real implementation and records calls |

In Python's `unittest.mock`, `Mock` handles all of these.

---

## 3. Basic Mock Usage

```python
from unittest.mock import Mock

# Create a mock object
db = Mock()

# Configure what it returns
db.get_user.return_value = {"id": 1, "name": "Alice"}

# Use it
user = db.get_user(1)
print(user)  # {"id": 1, "name": "Alice"}

# Assert it was called correctly
db.get_user.assert_called_once_with(1)
```

---

## 4. Patching with `patch`

The most common pattern — replace a real function/class with a mock for the duration of a test:

```python
from unittest.mock import patch

def get_current_temperature():
    import requests
    response = requests.get("https://api.weather.com/temp")
    return response.json()["temperature"]

# Test without hitting the network
def test_get_temperature():
    with patch("requests.get") as mock_get:
        mock_get.return_value.json.return_value = {"temperature": 72}

        temp = get_current_temperature()

        assert temp == 72
        mock_get.assert_called_once()
```

---

## 5. Mocking the File System

```python
from unittest.mock import mock_open, patch

def read_config(path):
    with open(path) as f:
        return f.read()

def test_read_config():
    fake_content = "host=localhost\nport=5432"
    with patch("builtins.open", mock_open(read_data=fake_content)):
        result = read_config("/etc/config")
        assert result == fake_content
```

---

## 6. Mocking `datetime.now()`

```python
from datetime import datetime
from unittest.mock import patch

def get_greeting():
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning"
    elif hour < 18:
        return "Good afternoon"
    return "Good evening"

def test_morning_greeting():
    fake_now = datetime(2024, 1, 1, 9, 0, 0)  # 9 AM
    with patch("__main__.datetime") as mock_dt:
        mock_dt.now.return_value = fake_now
        assert get_greeting() == "Good morning"
```

---

## 7. Run the Examples

```bash
python -m pytest test_main.py -v
```

Expected output:
```
test_main.py::test_send_email_called_with_correct_args PASSED
test_main.py::test_email_service_not_called_for_invalid_user PASSED
test_main.py::test_weather_api_mocked PASSED
test_main.py::test_database_get_user PASSED
test_main.py::test_file_write_mocked PASSED
```

---

## 8. When NOT to Mock

Mocking has costs:
- Mocks can drift from the real interface — tests pass but real code breaks
- Over-mocking hides integration bugs

**Don't mock:**
- Pure functions (no side effects — just test them directly)
- Things you own (test internal components with real implementations when possible)
- Databases in integration tests (use a real test database instead)

**Mock:**
- External APIs and services
- Email, SMS, payment gateways
- The clock
- File system in unit tests (but test real file behavior in integration tests)

---

## Key Takeaways

- Mocks replace external dependencies so unit tests are fast and deterministic
- `unittest.mock.Mock` creates mock objects with configurable return values
- `patch` temporarily replaces a name in a module — clean up is automatic
- Assert that mocks were called with the right arguments using `assert_called_*` methods
- Don't over-mock — too many mocks means you're testing the mock, not the code
