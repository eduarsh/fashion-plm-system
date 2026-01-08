"""Supplier repository."""
from typing import List, Optional

from app import db
from app.db.models import Supplier, SupplierOffer, SupplierProgress


class SupplierRepository:
    """Repository for supplier data access."""

    def __init__(self, session=None):
        self.session = session or db.session

    def get_by_id(self, supplier_id: int) -> Optional[Supplier]:
        """Get supplier by ID."""
        return self.session.query(Supplier).filter_by(id=supplier_id).first()

    def get_all(self, page: int = 1, page_size: int = 100) -> tuple[List[Supplier], int]:
        """Get all suppliers with pagination."""
        query = self.session.query(Supplier)
        total = query.count()
        items = query.offset((page - 1) * page_size).limit(page_size).all()
        return items, total

    def create(self, supplier: Supplier) -> Supplier:
        """Create a new supplier."""
        self.session.add(supplier)
        self.session.commit()
        self.session.refresh(supplier)
        return supplier

    def update(self, supplier: Supplier) -> Supplier:
        """Update an existing supplier."""
        self.session.commit()
        self.session.refresh(supplier)
        return supplier

    def delete(self, supplier: Supplier) -> None:
        """Delete a supplier."""
        self.session.delete(supplier)
        self.session.commit()


class SupplierOfferRepository:
    """Repository for supplier offer data access."""

    def __init__(self, session=None):
        self.session = session or db.session

    def get_by_id(self, offer_id: int) -> Optional[SupplierOffer]:
        """Get offer by ID."""
        return self.session.query(SupplierOffer).filter_by(id=offer_id).first()

    def get_by_garment(self, garment_id: int) -> List[SupplierOffer]:
        """Get all offers for a garment."""
        return self.session.query(SupplierOffer).filter_by(garment_id=garment_id).all()

    def create(self, offer: SupplierOffer) -> SupplierOffer:
        """Create a new offer."""
        self.session.add(offer)
        self.session.commit()
        self.session.refresh(offer)
        return offer

    def update(self, offer: SupplierOffer) -> SupplierOffer:
        """Update an existing offer."""
        self.session.commit()
        self.session.refresh(offer)
        return offer

    def delete(self, offer: SupplierOffer) -> None:
        """Delete an offer."""
        self.session.delete(offer)
        self.session.commit()


class SupplierProgressRepository:
    """Repository for supplier progress data access."""

    def __init__(self, session=None):
        self.session = session or db.session

    def get_by_id(self, progress_id: int) -> Optional[SupplierProgress]:
        """Get progress by ID."""
        return self.session.query(SupplierProgress).filter_by(id=progress_id).first()

    def get_by_garment(self, garment_id: int) -> List[SupplierProgress]:
        """Get all progress records for a garment."""
        return self.session.query(SupplierProgress).filter_by(garment_id=garment_id).all()

    def get_by_garment_and_supplier(
        self, garment_id: int, supplier_id: int
    ) -> Optional[SupplierProgress]:
        """Get progress for a specific garment-supplier pair."""
        return self.session.query(SupplierProgress).filter_by(
            garment_id=garment_id, supplier_id=supplier_id
        ).first()

    def create(self, progress: SupplierProgress) -> SupplierProgress:
        """Create a new progress record."""
        self.session.add(progress)
        self.session.commit()
        self.session.refresh(progress)
        return progress

    def update(self, progress: SupplierProgress) -> SupplierProgress:
        """Update an existing progress record."""
        self.session.commit()
        self.session.refresh(progress)
        return progress

