import smtplib
from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    id: int
    name: str
    email: str


class UserRepository:
    def __init__(self, db_connection):
        self._db = db_connection

    def get_by_id(self, user_id: int) -> Optional[User]:
        row = self._db.execute(
            "SELECT id, name, email FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if row:
            return User(id=row[0], name=row[1], email=row[2])
        return None


class EmailService:
    def send(self, to: str, subject: str, body: str) -> bool:
        with smtplib.SMTP("smtp.example.com", 587) as smtp:
            smtp.sendmail("noreply@example.com", to, f"Subject: {subject}\n\n{body}")
        return True


class NotificationService:
    def __init__(self, user_repo: UserRepository, email_service: EmailService):
        self._users = user_repo
        self._email = email_service

    def notify_user(self, user_id: int, message: str) -> bool:
        user = self._users.get_by_id(user_id)
        if user is None:
            return False
        return self._email.send(
            to=user.email,
            subject="Notification",
            body=message,
        )


def fetch_weather(city: str) -> dict:
    import urllib.request
    import json
    url = f"https://api.weather.com/v1/city/{city}"
    with urllib.request.urlopen(url) as response:
        return json.loads(response.read())
