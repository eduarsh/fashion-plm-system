"""Garment service: business logic for garments."""
from typing import List, Optional

from sqlalchemy.orm import joinedload

from app import db
from app.models import Attribute, Garment, Material
from app.domain.business_rules import DeletionRule, IncompatibleAttributesRule
from app.domain.enums import GarmentLifecycleState


class GarmentService:
    """Service for garment business logic."""

    @staticmethod
    def get_garment(garment_id: int) -> Optional[Garment]:
        """Get a garment by ID."""
        return db.session.query(Garment).filter_by(id=garment_id).first()

    @staticmethod
    def list_garments(
        lifecycle_state: Optional[GarmentLifecycleState] = None,
        search: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[List[Garment], int]:
        """List garments with filtering and pagination."""
        # Base query for counting (without joinedload to avoid duplicates)
        count_query = db.session.query(Garment)
        
        # Query with joinedload for fetching items
        query = db.session.query(Garment).options(joinedload(Garment.offers))

        if lifecycle_state:
            count_query = count_query.filter_by(lifecycle_state=lifecycle_state)
            query = query.filter_by(lifecycle_state=lifecycle_state)

        if search:
            count_query = count_query.filter(Garment.name.ilike(f'%{search}%'))
            query = query.filter(Garment.name.ilike(f'%{search}%'))

        # Count without joinedload to get accurate count
        total = count_query.count()
        # Fetch items with joinedload for offer status calculation
        items = query.offset((page - 1) * page_size).limit(page_size).all()

        return items, total

    @staticmethod
    def create_garment(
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
            base_garment = db.session.query(Garment).filter_by(id=base_garment_id).first()
            if base_garment:
                garment.materials = list(base_garment.materials)
                garment.attributes = list(base_garment.attributes)

        db.session.add(garment)
        db.session.commit()
        return garment

    @staticmethod
    def update_garment(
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
        garment = db.session.query(Garment).filter_by(id=garment_id).first()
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

        db.session.commit()
        return garment

    @staticmethod
    def delete_garment(garment_id: int) -> tuple[bool, Optional[str]]:
        """
        Delete a garment.
        Returns (success, error_message).
        """
        garment = db.session.query(Garment).filter_by(id=garment_id).first()
        if not garment:
            return False, "Garment not found"

        if not DeletionRule.can_delete(garment.lifecycle_state):
            return False, f"Cannot delete garment in {garment.lifecycle_state.value} state"

        db.session.delete(garment)
        db.session.commit()
        return True, None

    @staticmethod
    def transition_lifecycle_state(
        garment_id: int, to_state: GarmentLifecycleState
    ) -> tuple[bool, Optional[str], Optional[Garment]]:
        """
        Transition garment lifecycle state.
        Returns (success, error_message, garment).
        """
        garment = db.session.query(Garment).filter_by(id=garment_id).first()
        if not garment:
            return False, "Garment not found", None

        if not GarmentLifecycleState.can_transition(garment.lifecycle_state, to_state):
            return (
                False,
                f"Invalid transition from {garment.lifecycle_state.value} to {to_state.value}",
                None,
            )

        garment.lifecycle_state = to_state
        db.session.commit()
        return True, None, garment

    @staticmethod
    def set_materials(
        garment_id: int, material_ids: List[int]
    ) -> tuple[bool, Optional[str], Optional[Garment]]:
        """
        Set materials for a garment (replaces existing).
        Returns (success, error_message, garment).
        """
        garment = db.session.query(Garment).filter_by(id=garment_id).first()
        if not garment:
            return False, "Garment not found", None

        materials = []
        for material_id in material_ids:
            material = db.session.query(Material).filter_by(id=material_id).first()
            if not material:
                return False, f"Material {material_id} not found", None
            materials.append(material)

        garment.materials = materials
        db.session.commit()
        return True, None, garment

    @staticmethod
    def set_attributes(
        garment_id: int, attribute_ids: List[int]
    ) -> tuple[bool, Optional[str], Optional[Garment]]:
        """
        Set attributes for a garment (replaces existing).
        Validates incompatible attribute combinations.
        Returns (success, error_message, garment).
        """
        garment = db.session.query(Garment).filter_by(id=garment_id).first()
        if not garment:
            return False, "Garment not found", None

        attributes = db.session.query(Attribute).filter(Attribute.id.in_(attribute_ids)).all()
        if len(attributes) != len(attribute_ids):
            return False, "One or more attributes not found", None

        # Validate incompatible attributes
        attribute_names = [attr.name for attr in attributes]
        is_valid, violations = IncompatibleAttributesRule.validate_attributes(attribute_names)
        if not is_valid:
            return False, f"Incompatible attributes: {', '.join(violations)}", None

        garment.attributes = attributes
        db.session.commit()
        return True, None, garment

    @staticmethod
    def create_variation(
        base_garment_id: int, name: str, description: Optional[str] = None
    ) -> tuple[bool, Optional[str], Optional[Garment]]:
        """
        Create a variation of a base garment.
        Returns (success, error_message, garment).
        """
        base_garment = db.session.query(Garment).filter_by(id=base_garment_id).first()
        if not base_garment:
            return False, "Base garment not found", None

        garment = GarmentService.create_garment(
            name=name,
            description=description,
            base_garment_id=base_garment_id,
        )
        return True, None, garment

