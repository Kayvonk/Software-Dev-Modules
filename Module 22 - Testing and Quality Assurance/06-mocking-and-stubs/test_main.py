from unittest.mock import Mock, patch, MagicMock
from main import User, UserRepository, EmailService, NotificationService, fetch_weather


# ── Mocking a Database Connection ────────────────────────────────────────────

def test_database_get_user():
    mock_db = Mock()
    mock_db.execute.return_value.fetchone.return_value = (1, "Alice", "alice@example.com")

    repo = UserRepository(mock_db)
    user = repo.get_by_id(1)

    assert user.name == "Alice"
    assert user.email == "alice@example.com"
    mock_db.execute.assert_called_once_with(
        "SELECT id, name, email FROM users WHERE id = ?", (1,)
    )


def test_database_user_not_found():
    mock_db = Mock()
    mock_db.execute.return_value.fetchone.return_value = None

    repo = UserRepository(mock_db)
    user = repo.get_by_id(999)

    assert user is None


# ── Mocking the Email Service ─────────────────────────────────────────────────

def test_send_email_called_with_correct_args():
    mock_repo = Mock()
    mock_repo.get_by_id.return_value = User(id=1, name="Alice", email="alice@example.com")

    mock_email = Mock()
    mock_email.send.return_value = True

    service = NotificationService(user_repo=mock_repo, email_service=mock_email)
    result = service.notify_user(1, "Hello!")

    assert result is True
    mock_email.send.assert_called_once_with(
        to="alice@example.com",
        subject="Notification",
        body="Hello!",
    )


def test_email_service_not_called_for_invalid_user():
    mock_repo = Mock()
    mock_repo.get_by_id.return_value = None  # user doesn't exist

    mock_email = Mock()
    service = NotificationService(user_repo=mock_repo, email_service=mock_email)

    result = service.notify_user(999, "Hello!")

    assert result is False
    mock_email.send.assert_not_called()


# ── Patching a Network Call ───────────────────────────────────────────────────

def test_weather_api_mocked():
    fake_response = b'{"city": "Denver", "temp_f": 72, "condition": "sunny"}'

    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_context = MagicMock()
        mock_context.__enter__.return_value.read.return_value = fake_response
        mock_urlopen.return_value = mock_context

        result = fetch_weather("Denver")

    assert result["temp_f"] == 72
    assert result["condition"] == "sunny"


# ── Mocking the File System ───────────────────────────────────────────────────

def test_file_write_mocked():
    from unittest.mock import mock_open

    fake_content = "line 1\nline 2\n"
    with patch("builtins.open", mock_open(read_data=fake_content)) as mock_file:
        with open("any_file.txt") as f:
            content = f.read()

    assert content == fake_content
    mock_file.assert_called_once_with("any_file.txt")
