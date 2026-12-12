from collections.abc import Callable
from typing import Protocol

from fuel_consumption.domain import VehicleFeatures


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


class FuelPredictor(Protocol):
    def predict(
        self,
        cylinders: int,
        horsepower: float,
        weight_kg: float,
        model_year: int,
    ) -> float: ...


class PredictionSaveError(Exception):
    def __init__(self, prediction: float) -> None:
        super().__init__("Ошибка сохранения прогноза")
        self.prediction = prediction


class PredictionWriter(Protocol):
    def save(
        self,
        user_id: int,
        input_data: dict[str, int | float],
        prediction: float,
    ) -> None: ...


class PredictionService:
    def __init__(self, predictor: FuelPredictor, writer: PredictionWriter) -> None:
        self.predictor = predictor
        self.writer = writer

    def calculate_and_save(self, user_id: int, vehicle: VehicleFeatures) -> float:
        prediction = self.predictor.predict(
            cylinders=vehicle.cylinders,
            horsepower=vehicle.horsepower,
            weight_kg=vehicle.weight_kg,
            model_year=vehicle.model_year,
        )
        self.writer.save(user_id, vehicle.as_dict(), prediction)
        return prediction
