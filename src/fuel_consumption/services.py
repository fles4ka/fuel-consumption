from collections.abc import Callable
from typing import Protocol


class UserRepository(Protocol):
    def add_user(self, username: str, hashed_password: str) -> bool: ...


class RegistrationService:
    def __init__(
        self,
        users: UserRepository,
        hash_password: Callable[[str], str],
    ) -> None:
        self.users = users
        self.hash_password = hash_password

    def register(self, username: str, password: str) -> bool:
        return self.users.add_user(username.strip(), self.hash_password(password))


class CredentialsRepository(Protocol):
    def find_credentials(self, username: str) -> tuple[int, str] | None: ...


class LoginService:
    def __init__(
        self,
        users: CredentialsRepository,
        verify_password: Callable[[str, str], bool],
    ) -> None:
        self.users = users
        self.verify_password = verify_password

    def authenticate(self, username: str, password: str) -> int | None:
        credentials = self.users.find_credentials(username.strip())
        if credentials is None:
            return None

        user_id, stored_hash = credentials
        if self.verify_password(stored_hash, password):
            return user_id
        return None
