"""Tests for business rules."""
import pytest

from app.domain.business_rules import DeletionRule, IncompatibleAttributesRule
from app.domain.enums import GarmentLifecycleState


class TestIncompatibleAttributesRule:
    """Test incompatible attributes validation."""

    def test_valid_attributes(self):
        """Test that compatible attributes pass validation."""
        is_valid, violations = IncompatibleAttributesRule.validate_attributes(
            ["Long Sleeve", "Crew Neck", "Casual"]
        )
        assert is_valid is True
        assert len(violations) == 0

    def test_incompatible_nightwear_running(self):
        """Test that nightwear and running are incompatible."""
        is_valid, violations = IncompatibleAttributesRule.validate_attributes(
            ["Nightwear", "Running"]
        )
        assert is_valid is False
        assert len(violations) > 0
        assert any("NIGHTWEAR" in v and "RUNNING" in v for v in violations)

    def test_incompatible_nightwear_activewear(self):
        """Test that nightwear and activewear are incompatible."""
        is_valid, violations = IncompatibleAttributesRule.validate_attributes(
            ["Nightwear", "Activewear"]
        )
        assert is_valid is False
        assert len(violations) > 0

    def test_case_insensitive(self):
        """Test that validation is case-insensitive."""
        is_valid, violations = IncompatibleAttributesRule.validate_attributes(
            ["nightwear", "running"]
        )
        assert is_valid is False


class TestDeletionRule:
    """Test deletion restrictions."""

    def test_can_delete_concept(self):
        """Test that garments in CONCEPT state can be deleted."""
        assert DeletionRule.can_delete(GarmentLifecycleState.CONCEPT) is True

    def test_can_delete_design(self):
        """Test that garments in DESIGN state can be deleted."""
        assert DeletionRule.can_delete(GarmentLifecycleState.DESIGN) is True

    def test_cannot_delete_mass_production(self):
        """Test that garments in MASS_PRODUCTION cannot be deleted."""
        assert DeletionRule.can_delete(GarmentLifecycleState.MASS_PRODUCTION) is False

    def test_cannot_delete_in_stores(self):
        """Test that garments in IN_STORES cannot be deleted."""
        assert DeletionRule.can_delete(GarmentLifecycleState.IN_STORES) is False

    def test_cannot_delete_rebranding(self):
        """Test that garments in REBRANDING state cannot be deleted."""
        assert DeletionRule.can_delete(GarmentLifecycleState.REBRANDING) is False

