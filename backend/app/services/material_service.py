"""Material service."""
from typing import List, Optional

from app.models import Attribute, Material
from app.repositories.attribute_repository import AttributeRepository
from app.repositories.material_repository import MaterialRepository


class MaterialService:
    """Service for material business logic."""

    def __init__(self, material_repo: Optional[MaterialRepository] = None):
        self.material_repo = material_repo or MaterialRepository()

    def get_material(self, material_id: int) -> Optional[Material]:
        """Get a material by ID."""
        return self.material_repo.get_by_id(material_id)

    def list_materials(self, page: int = 1, page_size: int = 100) -> tuple[List[Material], int]:
        """List materials with pagination."""
        return self.material_repo.get_all(page, page_size)

    def create_material(self, name: str) -> Material:
        """Create a new material."""
        material = Material(name=name)
        return self.material_repo.create(material)

    def update_material(self, material_id: int, name: str) -> Optional[Material]:
        """Update a material."""
        material = self.material_repo.get_by_id(material_id)
        if not material:
            return None
        material.name = name
        return self.material_repo.update(material)

    def delete_material(self, material_id: int) -> bool:
        """Delete a material."""
        material = self.material_repo.get_by_id(material_id)
        if not material:
            return False
        self.material_repo.delete(material)
        return True


class AttributeService:
    """Service for attribute business logic."""

    def __init__(self, attribute_repo: Optional[AttributeRepository] = None):
        self.attribute_repo = attribute_repo or AttributeRepository()

    def get_attribute(self, attribute_id: int) -> Optional[Attribute]:
        """Get an attribute by ID."""
        return self.attribute_repo.get_by_id(attribute_id)

    def list_attributes(self, page: int = 1, page_size: int = 100) -> tuple[List[Attribute], int]:
        """List attributes with pagination."""
        return self.attribute_repo.get_all(page, page_size)

    def create_attribute(self, name: str) -> Attribute:
        """Create a new attribute."""
        attribute = Attribute(name=name)
        return self.attribute_repo.create(attribute)

    def update_attribute(self, attribute_id: int, name: str) -> Optional[Attribute]:
        """Update an attribute."""
        attribute = self.attribute_repo.get_by_id(attribute_id)
        if not attribute:
            return None
        attribute.name = name
        return self.attribute_repo.update(attribute)

    def delete_attribute(self, attribute_id: int) -> bool:
        """Delete an attribute."""
        attribute = self.attribute_repo.get_by_id(attribute_id)
        if not attribute:
            return False
        self.attribute_repo.delete(attribute)
        return True

