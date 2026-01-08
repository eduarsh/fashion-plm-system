"""Attribute repository."""
from typing import List, Optional

from app import db
from app.db.models import Attribute


class AttributeRepository:
    """Repository for attribute data access."""

    def __init__(self, session=None):
        self.session = session or db.session

    def get_by_id(self, attribute_id: int) -> Optional[Attribute]:
        """Get attribute by ID."""
        return self.session.query(Attribute).filter_by(id=attribute_id).first()

    def get_by_name(self, name: str) -> Optional[Attribute]:
        """Get attribute by name."""
        return self.session.query(Attribute).filter_by(name=name).first()

    def get_all(self, page: int = 1, page_size: int = 100) -> tuple[List[Attribute], int]:
        """Get all attributes with pagination."""
        query = self.session.query(Attribute)
        total = query.count()
        items = query.offset((page - 1) * page_size).limit(page_size).all()
        return items, total

    def get_by_ids(self, attribute_ids: List[int]) -> List[Attribute]:
        """Get attributes by IDs."""
        return self.session.query(Attribute).filter(Attribute.id.in_(attribute_ids)).all()

    def create(self, attribute: Attribute) -> Attribute:
        """Create a new attribute."""
        self.session.add(attribute)
        self.session.commit()
        self.session.refresh(attribute)
        return attribute

    def update(self, attribute: Attribute) -> Attribute:
        """Update an existing attribute."""
        self.session.commit()
        self.session.refresh(attribute)
        return attribute

    def delete(self, attribute: Attribute) -> None:
        """Delete an attribute."""
        self.session.delete(attribute)
        self.session.commit()

