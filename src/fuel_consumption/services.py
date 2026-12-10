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