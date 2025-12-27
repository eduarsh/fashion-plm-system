"""Domain enums for state management."""
from enum import Enum


class GarmentLifecycleState(str, Enum):
    """Garment lifecycle states."""
    CONCEPT = "CONCEPT"
    DESIGN = "DESIGN"
    SAMPLE = "SAMPLE"
    APPROVED = "APPROVED"
    MASS_PRODUCTION = "MASS_PRODUCTION"
    IN_STORES = "IN_STORES"
    REBRANDING = "REBRANDING"

    @classmethod
    def get_transitions(cls):
        """Define valid state transitions."""
        return {
            cls.CONCEPT: [cls.DESIGN],
            cls.DESIGN: [cls.SAMPLE],
            cls.SAMPLE: [cls.APPROVED],
            cls.APPROVED: [cls.MASS_PRODUCTION],
            cls.MASS_PRODUCTION: [cls.IN_STORES],
            cls.IN_STORES: [cls.REBRANDING],
            cls.REBRANDING: [cls.DESIGN],
        }

    @classmethod
    def can_transition(cls, from_state, to_state):
        """Check if state transition is valid."""
        if from_state == to_state:
            return True
        transitions = cls.get_transitions()
        return to_state in transitions.get(from_state, [])


class SupplierOfferStatus(str, Enum):
    """Supplier offer status."""
    DRAFT = "DRAFT"
    PENDING = "PENDING"
    SUBMITTED = "SUBMITTED"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"


class SupplierProductionState(str, Enum):
    """Supplier production progress states."""
    OFFERED = "OFFERED"
    SAMPLING = "SAMPLING"
    APPROVED = "APPROVED"
    MASS_PRODUCTION = "MASS_PRODUCTION"
    IN_STORES = "IN_STORES"
    DROPPED = "DROPPED"

    @classmethod
    def get_transitions(cls):
        """Define valid state transitions."""
        return {
            cls.OFFERED: [cls.SAMPLING, cls.DROPPED],
            cls.SAMPLING: [cls.APPROVED, cls.DROPPED],
            cls.APPROVED: [cls.MASS_PRODUCTION, cls.DROPPED],
            cls.MASS_PRODUCTION: [cls.IN_STORES, cls.DROPPED],
            cls.IN_STORES: [],  # Terminal state
            cls.DROPPED: [],  # Terminal state
        }

    @classmethod
    def can_transition(cls, from_state, to_state):
        """Check if state transition is valid."""
        if from_state == to_state:
            return True
        if to_state == cls.DROPPED:
            # Can drop from any non-terminal state
            return from_state not in [cls.IN_STORES, cls.DROPPED]
        transitions = cls.get_transitions()
        return to_state in transitions.get(from_state, [])

