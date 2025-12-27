"""Supplier service: business logic for suppliers and offers."""
from typing import List, Optional

from app.models import Supplier, SupplierOffer, SupplierProgress
from app.domain.enums import SupplierOfferStatus, SupplierProductionState
from app.repositories.supplier_repository import (
    SupplierOfferRepository,
    SupplierProgressRepository,
    SupplierRepository,
)


class SupplierService:
    """Service for supplier business logic."""

    def __init__(
        self,
        supplier_repo: Optional[SupplierRepository] = None,
        offer_repo: Optional[SupplierOfferRepository] = None,
        progress_repo: Optional[SupplierProgressRepository] = None,
    ):
        self.supplier_repo = supplier_repo or SupplierRepository()
        self.offer_repo = offer_repo or SupplierOfferRepository()
        self.progress_repo = progress_repo or SupplierProgressRepository()

    def get_supplier(self, supplier_id: int) -> Optional[Supplier]:
        """Get a supplier by ID."""
        return self.supplier_repo.get_by_id(supplier_id)

    def list_suppliers(self, page: int = 1, page_size: int = 100) -> tuple[List[Supplier], int]:
        """List suppliers with pagination."""
        return self.supplier_repo.get_all(page, page_size)

    def create_supplier(
        self,
        name: str,
        contact_email: Optional[str] = None,
        contact_phone: Optional[str] = None,
    ) -> Supplier:
        """Create a new supplier."""
        supplier = Supplier(name=name, contact_email=contact_email, contact_phone=contact_phone)
        return self.supplier_repo.create(supplier)

    def update_supplier(
        self,
        supplier_id: int,
        name: Optional[str] = None,
        contact_email: Optional[str] = None,
        contact_phone: Optional[str] = None,
    ) -> Optional[Supplier]:
        """Update a supplier."""
        supplier = self.supplier_repo.get_by_id(supplier_id)
        if not supplier:
            return None

        if name is not None:
            supplier.name = name
        if contact_email is not None:
            supplier.contact_email = contact_email
        if contact_phone is not None:
            supplier.contact_phone = contact_phone

        return self.supplier_repo.update(supplier)

    def delete_supplier(self, supplier_id: int) -> bool:
        """Delete a supplier."""
        supplier = self.supplier_repo.get_by_id(supplier_id)
        if not supplier:
            return False
        self.supplier_repo.delete(supplier)
        return True

    def get_offers_for_garment(self, garment_id: int) -> List[SupplierOffer]:
        """Get all offers for a garment."""
        return self.offer_repo.get_by_garment(garment_id)

    def create_offer(
        self,
        garment_id: int,
        supplier_id: int,
        price: float,
        currency: str = "USD",
        lead_time_days: Optional[int] = None,
        moq: Optional[int] = None,
        status: SupplierOfferStatus = SupplierOfferStatus.DRAFT,
    ) -> SupplierOffer:
        """Create a new supplier offer."""
        offer = SupplierOffer(
            garment_id=garment_id,
            supplier_id=supplier_id,
            price=price,
            currency=currency,
            lead_time_days=lead_time_days,
            moq=moq,
            status=status,
        )
        return self.offer_repo.create(offer)

    def update_offer(
        self,
        offer_id: int,
        price: Optional[float] = None,
        currency: Optional[str] = None,
        lead_time_days: Optional[int] = None,
        moq: Optional[int] = None,
        status: Optional[SupplierOfferStatus] = None,
    ) -> Optional[SupplierOffer]:
        """Update a supplier offer."""
        offer = self.offer_repo.get_by_id(offer_id)
        if not offer:
            return None

        if price is not None:
            offer.price = price
        if currency is not None:
            offer.currency = currency
        if lead_time_days is not None:
            offer.lead_time_days = lead_time_days
        if moq is not None:
            offer.moq = moq
        if status is not None:
            offer.status = status

        return self.offer_repo.update(offer)

    def delete_offer(self, offer_id: int) -> bool:
        """Delete a supplier offer."""
        offer = self.offer_repo.get_by_id(offer_id)
        if not offer:
            return False
        self.offer_repo.delete(offer)
        return True

    def get_progress_for_garment(self, garment_id: int) -> List[SupplierProgress]:
        """Get all supplier progress records for a garment."""
        return self.progress_repo.get_by_garment(garment_id)

    def create_or_update_progress(
        self,
        garment_id: int,
        supplier_id: int,
        state: SupplierProductionState,
        reason: Optional[str] = None,
    ) -> SupplierProgress:
        """Create or update supplier progress."""
        progress = self.progress_repo.get_by_garment_and_supplier(garment_id, supplier_id)
        if progress:
            progress.state = state
            if reason is not None:
                progress.reason = reason
            return self.progress_repo.update(progress)
        else:
            progress = SupplierProgress(
                garment_id=garment_id,
                supplier_id=supplier_id,
                state=state,
                reason=reason,
            )
            return self.progress_repo.create(progress)

    def transition_progress_state(
        self, progress_id: int, to_state: SupplierProductionState, reason: Optional[str] = None
    ) -> tuple[bool, Optional[str], Optional[SupplierProgress]]:
        """
        Transition supplier progress state.
        Returns (success, error_message, progress).
        """
        progress = self.progress_repo.get_by_id(progress_id)
        if not progress:
            return False, "Progress record not found", None

        if not SupplierProductionState.can_transition(progress.state, to_state):
            return (
                False,
                f"Invalid transition from {progress.state.value} to {to_state.value}",
                None,
            )

        progress.state = to_state
        if reason is not None:
            progress.reason = reason
        progress = self.progress_repo.update(progress)
        return True, None, progress

