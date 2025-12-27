"""Business rules and validation logic."""
from typing import List, Set

from app.domain.enums import GarmentLifecycleState


class IncompatibleAttributesRule:
    """Rule engine for incompatible attribute combinations."""

    # Hardcoded incompatible pairs for MVP
    INCOMPATIBLE_PAIRS: Set[tuple] = {
        ("NIGHTWEAR", "RUNNING"),
        ("NIGHTWEAR", "ACTIVEWEAR"),
        ("RUNNING", "NIGHTWEAR"),
        ("ACTIVEWEAR", "NIGHTWEAR"),
    }

    @classmethod
    def validate_attributes(cls, attribute_names: List[str]) -> tuple[bool, List[str]]:
        """
        Validate attribute combinations.
        Returns (is_valid, list_of_violations).
        """
        violations = []
        attribute_set = set(name.upper() for name in attribute_names)

        for attr1, attr2 in cls.INCOMPATIBLE_PAIRS:
            if attr1 in attribute_set and attr2 in attribute_set:
                violations.append(f"{attr1} is incompatible with {attr2}")

        return len(violations) == 0, violations

    @classmethod
    def check_incompatible(cls, attr1: str, attr2: str) -> bool:
        """Check if two attributes are incompatible."""
        pair = (attr1.upper(), attr2.upper())
        reverse_pair = (attr2.upper(), attr1.upper())
        return pair in cls.INCOMPATIBLE_PAIRS or reverse_pair in cls.INCOMPATIBLE_PAIRS


class DeletionRule:
    """Rules for garment deletion."""

    @staticmethod
    def can_delete(lifecycle_state: GarmentLifecycleState) -> bool:
        """Check if garment can be deleted based on lifecycle state."""
        return lifecycle_state not in [
            GarmentLifecycleState.MASS_PRODUCTION,
            GarmentLifecycleState.IN_STORES,
            GarmentLifecycleState.REBRANDING,
        ]

