"""Supplier service: business logic for suppliers and offers."""
from typing import List, Optional

from app import db
from app.models import Supplier, SupplierOffer, SupplierProgress
from app.domain.enums import SupplierOfferStatus, SupplierProductionState


class SupplierService:
    """Service for supplier business logic."""

    @staticmethod
    def get_supplier(supplier_id: int) -> Optional[Supplier]:
        """Get a supplier by ID."""
        return db.session.query(Supplier).filter_by(id=supplier_id).first()

    @staticmethod
    def list_suppliers(page: int = 1, page_size: int = 100) -> tuple[List[Supplier], int]:
        """List suppliers with pagination."""
        query = db.session.query(Supplier)
        total = query.count()
        items = query.offset((page - 1) * page_size).limit(page_size).all()
        return items, total

    @staticmethod
    def create_supplier(
        name: str,
        contact_email: Optional[str] = None,
        contact_phone: Optional[str] = None,
    ) -> Supplier:
        """Create a new supplier."""
        supplier = Supplier(name=name, contact_email=contact_email, contact_phone=contact_phone)
        db.session.add(supplier)
        db.session.commit()
        return supplier

    @staticmethod
    def update_supplier(
        supplier_id: int,
        name: Optional[str] = None,
        contact_email: Optional[str] = None,
        contact_phone: Optional[str] = None,
    ) -> Optional[Supplier]:
        """Update a supplier."""
        supplier = db.session.query(Supplier).filter_by(id=supplier_id).first()
        if not supplier:
            return None

        if name is not None:
            supplier.name = name
        if contact_email is not None:
            supplier.contact_email = contact_email
        if contact_phone is not None:
            supplier.contact_phone = contact_phone

        db.session.commit()
        return supplier

    @staticmethod
    def delete_supplier(supplier_id: int) -> bool:
        """Delete a supplier."""
        supplier = db.session.query(Supplier).filter_by(id=supplier_id).first()
        if not supplier:
            return False
        db.session.delete(supplier)
        db.session.commit()
        return True

    @staticmethod
    def get_offers_for_garment(garment_id: int) -> List[SupplierOffer]:
        """Get all offers for a garment."""
        return db.session.query(SupplierOffer).filter_by(garment_id=garment_id).all()

    @staticmethod
    def create_offer(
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
        db.session.add(offer)
        db.session.commit()
        return offer

    @staticmethod
    def update_offer(
        offer_id: int,
        supplier_id: Optional[int] = None,
        price: Optional[float] = None,
        currency: Optional[str] = None,
        lead_time_days: Optional[int] = None,
        moq: Optional[int] = None,
        status: Optional[SupplierOfferStatus] = None,
    ) -> Optional[SupplierOffer]:
        """Update a supplier offer."""
        offer = db.session.query(SupplierOffer).filter_by(id=offer_id).first()
        if not offer:
            return None

        if supplier_id is not None:
            offer.supplier_id = supplier_id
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

        db.session.commit()
        return offer

    @staticmethod
    def delete_offer(offer_id: int) -> bool:
        """Delete a supplier offer."""
        offer = db.session.query(SupplierOffer).filter_by(id=offer_id).first()
        if not offer:
            return False
        db.session.delete(offer)
        db.session.commit()
        return True

    @staticmethod
    def get_progress_for_garment(garment_id: int) -> List[SupplierProgress]:
        """Get all progress records for a garment."""
        return db.session.query(SupplierProgress).filter_by(garment_id=garment_id).all()

    @staticmethod
    def create_or_update_progress(
        garment_id: int,
        supplier_id: int,
        state: SupplierProductionState,
        reason: Optional[str] = None,
    ) -> SupplierProgress:
        """Create or update supplier progress."""
        progress = db.session.query(SupplierProgress).filter_by(
            garment_id=garment_id, supplier_id=supplier_id
        ).first()

        if progress:
            progress.state = state
            if reason is not None:
                progress.reason = reason
        else:
            progress = SupplierProgress(
                garment_id=garment_id,
                supplier_id=supplier_id,
                state=state,
                reason=reason,
            )
            db.session.add(progress)

        db.session.commit()
        return progress

    @staticmethod
    def transition_progress_state(
        progress_id: int, to_state: SupplierProductionState, reason: Optional[str] = None
    ) -> tuple[bool, Optional[str], Optional[SupplierProgress]]:
        """
        Transition supplier progress state.
        Returns (success, error_message, progress).
        """
        progress = db.session.query(SupplierProgress).filter_by(id=progress_id).first()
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

        db.session.commit()
        return True, None, progress
