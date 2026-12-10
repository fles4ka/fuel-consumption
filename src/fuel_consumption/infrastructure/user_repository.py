from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from fuel_consumption.infrastructure.models import User


class PostgresUserRepository:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def add_user(self, username: str, hashed_password: str) -> bool:
        statement = (
            insert(User)
            .values(username=username, hashed_password=hashed_password)
            .on_conflict_do_nothing(index_elements=[User.username])
            .returning(User.id)
        )

        with Session(self.engine) as session, session.begin():
            user_id = session.scalar(statement)
            return user_id is not None

    def find_credentials(self, username: str) -> tuple[int, str] | None:
        statement = select(User.id, User.hashed_password).where(
            User.username == username
        )

        with Session(self.engine) as session:
            row = session.execute(statement).one_or_none()
            if row is None:
                return None
            return row[0], row[1]