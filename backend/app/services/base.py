"""
COMPASS Services Package
Business logic and service layer
"""

from typing import TypeVar, Generic, Type, List, Optional
from sqlalchemy.orm import Session
from ..core.exceptions import ResourceNotFoundException

ModelType = TypeVar("ModelType")


class BaseService(Generic[ModelType]):
    """
    Base service class with common CRUD operations.
    Provides a foundation for service classes.
    """

    def __init__(self, model: Type[ModelType], db: Session):
        """
        Initialize service with model class and database session.

        Args:
            model: SQLAlchemy model class
            db: Database session
        """
        self.model = model
        self.db = db

    def get(self, id: str) -> Optional[ModelType]:
        """
        Get a single record by ID.

        Args:
            id: Record ID

        Returns:
            Model instance or None
        """
        return self.db.query(self.model).filter(self.model.id == id).first()

    def get_by_field(self, field_name: str, value: Any) -> Optional[ModelType]:
        """
        Get a single record by a specific field value.

        Args:
            field_name: Name of the field to filter on
            value: Value to filter by

        Returns:
            Model instance or None
        """
        return self.db.query(self.model).filter(getattr(self.model, field_name) == value).first()

    def get_multi(
        self,
        skip: int = 0,
        limit: int = 100,
        filters: Optional[dict] = None
    ) -> List[ModelType]:
        """
        Get multiple records with optional filtering and pagination.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            filters: Dictionary of field-value pairs to filter by

        Returns:
            List of model instances
        """
        query = self.db.query(self.model)

        if filters:
            for field, value in filters.items():
                if value is not None and hasattr(self.model, field):
                    query = query.filter(getattr(self.model, field) == value)

        return query.offset(skip).limit(limit).all()

    def count(self, filters: Optional[dict] = None) -> int:
        """
        Count records with optional filtering.

        Args:
            filters: Dictionary of field-value pairs to filter by

        Returns:
            Count of matching records
        """
        query = self.db.query(self.model)

        if filters:
            for field, value in filters.items():
                if value is not None and hasattr(self.model, field):
                    query = query.filter(getattr(self.model, field) == value)

        return query.count()

    def create(self, obj_in: dict) -> ModelType:
        """
        Create a new record.

        Args:
            obj_in: Dictionary of field values for the new record

        Returns:
            Created model instance
        """
        db_obj = self.model(**obj_in)
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return db_obj

    def update(self, id: str, obj_in: dict) -> ModelType:
        """
        Update an existing record.

        Args:
            id: Record ID
            obj_in: Dictionary of field values to update

        Returns:
            Updated model instance

        Raises:
            ResourceNotFoundException: If record not found
        """
        db_obj = self.get(id)
        if not db_obj:
            raise ResourceNotFoundException(self.model.__name__, id)

        for field, value in obj_in.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)

        self.db.commit()
        self.db.refresh(db_obj)
        return db_obj

    def delete(self, id: str) -> bool:
        """
        Delete a record.

        Args:
            id: Record ID

        Returns:
            True if deleted successfully

        Raises:
            ResourceNotFoundException: If record not found
        """
        db_obj = self.get(id)
        if not db_obj:
            raise ResourceNotFoundException(self.model.__name__, id)

        self.db.delete(db_obj)
        self.db.commit()
        return True
