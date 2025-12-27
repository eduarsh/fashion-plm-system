"""Garment service: business logic for garments."""
from typing import List, Optional

from app.models import Attribute, Garment, Material
from app.domain.business_rules import DeletionRule, IncompatibleAttributesRule
from app.domain.enums import GarmentLifecycleState
from app.repositories.attribute_repository import AttributeRepository
from app.repositories.garment_repository import GarmentRepository
from app.repositories.material_repository import MaterialRepository


class GarmentService:
    """Service for garment business logic."""

    def __init__(
        self,
        garment_repo: Optional[GarmentRepository] = None,
        material_repo: Optional[MaterialRepository] = None,
        attribute_repo: Optional[AttributeRepository] = None,
    ):
        self.garment_repo = garment_repo or GarmentRepository()
        self.material_repo = material_repo or MaterialRepository()
        self.attribute_repo = attribute_repo or AttributeRepository()

    def get_garment(self, garment_id: int) -> Optional[Garment]:
        """Get a garment by ID."""
        return self.garment_repo.get_by_id(garment_id)

    def list_garments(
        self,
        lifecycle_state: Optional[GarmentLifecycleState] = None,
        search: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[List[Garment], int]:
        """List garments with filtering and pagination."""
        return self.garment_repo.get_all(lifecycle_state, search, page, page_size)

    def create_garment(
        self,
        name: str,
        description: Optional[str] = None,
        lifecycle_state: GarmentLifecycleState = GarmentLifecycleState.CONCEPT,
        base_garment_id: Optional[int] = None,
        category: Optional[str] = None,
        gender: Optional[str] = None,
        size: Optional[str] = None,
        color: Optional[str] = None,
        fit: Optional[str] = None,
        length: Optional[str] = None,
    ) -> Garment:
        """Create a new garment."""
        garment = Garment(
            name=name,
            description=description,
            lifecycle_state=lifecycle_state,
            base_garment_id=base_garment_id,
            category=category,
            gender=gender,
            size=size,
            color=color,
            fit=fit,
            length=length,
        )

        # If this is a variation, inherit materials and attributes from base
        if base_garment_id:
            base_garment = self.garment_repo.get_by_id(base_garment_id)
            if base_garment:
                garment.materials = list(base_garment.materials)
                garment.attributes = list(base_garment.attributes)

        return self.garment_repo.create(garment)

    def update_garment(
        self,
        garment_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
        lifecycle_state: Optional[GarmentLifecycleState] = None,
        category: Optional[str] = None,
        gender: Optional[str] = None,
        size: Optional[str] = None,
        color: Optional[str] = None,
        fit: Optional[str] = None,
        length: Optional[str] = None,
    ) -> Optional[Garment]:
        """Update a garment."""
        garment = self.garment_repo.get_by_id(garment_id)
        if not garment:
            return None

        if name is not None:
            garment.name = name
        if description is not None:
            garment.description = description
        if lifecycle_state is not None:
            garment.lifecycle_state = lifecycle_state
        if category is not None:
            garment.category = category
        if gender is not None:
            garment.gender = gender
        if size is not None:
            garment.size = size
        if color is not None:
            garment.color = color
        if fit is not None:
            garment.fit = fit
        if length is not None:
            garment.length = length

        return self.garment_repo.update(garment)

    def delete_garment(self, garment_id: int) -> tuple[bool, Optional[str]]:
        """
        Delete a garment.
        Returns (success, error_message).
        """
        garment = self.garment_repo.get_by_id(garment_id)
        if not garment:
            return False, "Garment not found"

        if not DeletionRule.can_delete(garment.lifecycle_state):
            return False, f"Cannot delete garment in {garment.lifecycle_state.value} state"

        self.garment_repo.delete(garment)
        return True, None

    def transition_lifecycle_state(
        self, garment_id: int, to_state: GarmentLifecycleState
    ) -> tuple[bool, Optional[str], Optional[Garment]]:
        """
        Transition garment lifecycle state.
        Returns (success, error_message, garment).
        """
        garment = self.garment_repo.get_by_id(garment_id)
        if not garment:
            return False, "Garment not found", None

        if not GarmentLifecycleState.can_transition(garment.lifecycle_state, to_state):
            return (
                False,
                f"Invalid transition from {garment.lifecycle_state.value} to {to_state.value}",
                None,
            )

        garment.lifecycle_state = to_state
        garment = self.garment_repo.update(garment)
        return True, None, garment

    def set_materials(
        self, garment_id: int, material_ids: List[int]
    ) -> tuple[bool, Optional[str], Optional[Garment]]:
        """
        Set materials for a garment (replaces existing).
        Returns (success, error_message, garment).
        """
        garment = self.garment_repo.get_by_id(garment_id)
        if not garment:
            return False, "Garment not found", None

        materials = []
        for material_id in material_ids:
            material = self.material_repo.get_by_id(material_id)
            if not material:
                return False, f"Material {material_id} not found", None
            materials.append(material)

        garment.materials = materials
        garment = self.garment_repo.update(garment)
        return True, None, garment

    def set_attributes(
        self, garment_id: int, attribute_ids: List[int]
    ) -> tuple[bool, Optional[str], Optional[Garment]]:
        """
        Set attributes for a garment (replaces existing).
        Validates incompatible attribute combinations.
        Returns (success, error_message, garment).
        """
        garment = self.garment_repo.get_by_id(garment_id)
        if not garment:
            return False, "Garment not found", None

        attributes = self.attribute_repo.get_by_ids(attribute_ids)
        if len(attributes) != len(attribute_ids):
            return False, "One or more attributes not found", None

        # Validate incompatible attributes
        attribute_names = [attr.name for attr in attributes]
        is_valid, violations = IncompatibleAttributesRule.validate_attributes(attribute_names)
        if not is_valid:
            return False, f"Incompatible attributes: {', '.join(violations)}", None

        garment.attributes = attributes
        garment = self.garment_repo.update(garment)
        return True, None, garment

    def create_variation(
        self, base_garment_id: int, name: str, description: Optional[str] = None
    ) -> tuple[bool, Optional[str], Optional[Garment]]:
        """
        Create a variation of a base garment.
        Returns (success, error_message, garment).
        """
        base_garment = self.garment_repo.get_by_id(base_garment_id)
        if not base_garment:
            return False, "Base garment not found", None

        garment = self.create_garment(
            name=name,
            description=description,
            base_garment_id=base_garment_id,
        )
        return True, None, garment

