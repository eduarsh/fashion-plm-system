"""Material and Attribute services - simple CRUD operations."""
from typing import List, Optional

from app import db
from app.models import Attribute, Material


class MaterialService:
    """Service for material operations."""

    @staticmethod
    def get_material(material_id: int) -> Optional[Material]:
        """Get a material by ID."""
        return db.session.query(Material).filter_by(id=material_id).first()

    @staticmethod
    def list_materials(page: int = 1, page_size: int = 100) -> tuple[List[Material], int]:
        """List materials with pagination."""
        query = db.session.query(Material)
        total = query.count()
        items = query.offset((page - 1) * page_size).limit(page_size).all()
        return items, total

    @staticmethod
    def create_material(name: str) -> Material:
        """Create a new material."""
        material = Material(name=name)
        db.session.add(material)
        db.session.commit()
        return material

    @staticmethod
    def update_material(material_id: int, name: str) -> Optional[Material]:
        """Update a material."""
        material = db.session.query(Material).filter_by(id=material_id).first()
        if not material:
            return None
        material.name = name
        db.session.commit()
        return material

    @staticmethod
    def delete_material(material_id: int) -> bool:
        """Delete a material."""
        material = db.session.query(Material).filter_by(id=material_id).first()
        if not material:
            return False
        db.session.delete(material)
        db.session.commit()
        return True


class AttributeService:
    """Service for attribute operations."""

    @staticmethod
    def get_attribute(attribute_id: int) -> Optional[Attribute]:
        """Get an attribute by ID."""
        return db.session.query(Attribute).filter_by(id=attribute_id).first()

    @staticmethod
    def list_attributes(page: int = 1, page_size: int = 100) -> tuple[List[Attribute], int]:
        """List attributes with pagination."""
        query = db.session.query(Attribute)
        total = query.count()
        items = query.offset((page - 1) * page_size).limit(page_size).all()
        return items, total

    @staticmethod
    def create_attribute(name: str) -> Attribute:
        """Create a new attribute."""
        attribute = Attribute(name=name)
        db.session.add(attribute)
        db.session.commit()
        return attribute

    @staticmethod
    def update_attribute(attribute_id: int, name: str) -> Optional[Attribute]:
        """Update an attribute."""
        attribute = db.session.query(Attribute).filter_by(id=attribute_id).first()
        if not attribute:
            return None
        attribute.name = name
        db.session.commit()
        return attribute

    @staticmethod
    def delete_attribute(attribute_id: int) -> bool:
        """Delete an attribute."""
        attribute = db.session.query(Attribute).filter_by(id=attribute_id).first()
        if not attribute:
            return False
        db.session.delete(attribute)
        db.session.commit()
        return True

