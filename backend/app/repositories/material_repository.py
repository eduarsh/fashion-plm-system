"""Material repository."""
from typing import List, Optional

from app import db
from app.db.models import Material


class MaterialRepository:
    """Repository for material data access."""

    def __init__(self, session=None):
        self.session = session or db.session

    def get_by_id(self, material_id: int) -> Optional[Material]:
        """Get material by ID."""
        return self.session.query(Material).filter_by(id=material_id).first()

    def get_by_name(self, name: str) -> Optional[Material]:
        """Get material by name."""
        return self.session.query(Material).filter_by(name=name).first()

    def get_all(self, page: int = 1, page_size: int = 100) -> tuple[List[Material], int]:
        """Get all materials with pagination."""
        query = self.session.query(Material)
        total = query.count()
        items = query.offset((page - 1) * page_size).limit(page_size).all()
        return items, total

    def create(self, material: Material) -> Material:
        """Create a new material."""
        self.session.add(material)
        self.session.commit()
        self.session.refresh(material)
        return material

    def update(self, material: Material) -> Material:
        """Update an existing material."""
        self.session.commit()
        self.session.refresh(material)
        return material

    def delete(self, material: Material) -> None:
        """Delete a material."""
        self.session.delete(material)
        self.session.commit()

