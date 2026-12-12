from werkzeug.security import check_password_hash, generate_password_hash

from fuel_consumption.services import LoginService, RegistrationService


class MemoryUserRepository:
    def __init__(self) -> None:
        self.users: dict[str, tuple[int, str]] = {}

    def add_user(self, username: str, hashed_password: str) -> bool:
        if username in self.users:
            return False

        user_id = len(self.users) + 1
        self.users[username] = (user_id, hashed_password)
        return True

    def find_credentials(self, username: str) -> tuple[int, str] | None:
        return self.users.get(username)


def test_registration_stores_password_hash() -> None:
    users = MemoryUserRepository()
    registration = RegistrationService(users, generate_password_hash)

    assert registration.register("  driver  ", "example123")

    _, stored_hash = users.users["driver"]
    assert stored_hash != "example123"
    assert check_password_hash(stored_hash, "example123")


def test_registration_rejects_duplicate_username() -> None:
    users = MemoryUserRepository()
    registration = RegistrationService(users, generate_password_hash)

    assert registration.register("driver", "first-password")
    original_record = users.users["driver"]

    assert not registration.register("driver", "second-password")
    assert users.users["driver"] == original_record


def test_login_returns_user_id_for_correct_password() -> None:
    users = MemoryUserRepository()
    users.add_user("driver", generate_password_hash("example123"))
    login = LoginService(users, check_password_hash)

    assert login.authenticate("  driver  ", "example123") == 1


def test_login_rejects_wrong_password() -> None:
    users = MemoryUserRepository()
    users.add_user("driver", generate_password_hash("example123"))
    login = LoginService(users, check_password_hash)

    assert login.authenticate("driver", "wrong-password") is None


def test_login_rejects_unknown_username() -> None:
    users = MemoryUserRepository()
    login = LoginService(users, check_password_hash)

    assert login.authenticate("unknown", "example123") is None
