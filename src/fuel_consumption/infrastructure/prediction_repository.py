from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from fuel_consumption.infrastructure.models import Prediction
from fuel_consumption.services import PredictionSaveError


class PostgresPredictionRepository:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def save(
        self,
        user_id: int,
        input_data: dict[str, int | float],
        prediction: float,
    ) -> None:
        record = Prediction(
            user_id=user_id,
            input_data=input_data,
            prediction=prediction,
        )

        try:
            with Session(self.engine) as session, session.begin():
                session.add(record)
        except SQLAlchemyError as error:
            raise PredictionSaveError(prediction) from error

    def list_for_user(self, user_id: int) -> list[Prediction]:
        statement = (
            select(Prediction)
            .where(Prediction.user_id == user_id)
            .order_by(Prediction.created_at.desc(), Prediction.id.desc())
        )

        with Session(self.engine) as session:
            return list(session.scalars(statement))
