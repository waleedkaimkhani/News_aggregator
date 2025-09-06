from abc import ABC
from typing import Generic, List, Optional, TypeVar

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

T = TypeVar("T")


class BaseRepository(ABC, Generic[T]):
    def __init__(self, db_session: Session, model):
        self.db = db_session
        self.model = model

    def get_by_id(self, id) -> Optional[T]:
        try:
            return self.db.query(self.model).filter(self.model.id == id).first()
        except SQLAlchemyError as e:
            # Log the error or raise a custom exception if needed
            raise e

    def get_all(self) -> List[T]:
        try:
            return self.db.query(self.model).all()
        except SQLAlchemyError as e:
            raise e

    def add(self, entity: T) -> T:
        try:
            self.db.add(entity)
            self.db.flush()
            return entity
        except SQLAlchemyError as e:
            raise e

    def update(self, entity: T) -> T:
        try:
            self.db.merge(entity)
            self.db.flush()
            return entity
        except SQLAlchemyError as e:
            raise e

    def delete(self, id):
        try:
            entity = self.db.query(self.model).filter(self.model.id == id).first()
            if entity:
                self.db.delete(entity)
                self.db.flush()
        except SQLAlchemyError as e:
            raise e
