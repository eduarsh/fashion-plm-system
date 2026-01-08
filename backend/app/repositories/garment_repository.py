"""Garment repository."""
from typing import List, Optional

from sqlalchemy.orm import joinedload

from app import db
from app.db.models import Garment
from app.domain.enums import GarmentLifecycleState


class GarmentRepository:
    """Repository for garment data access."""

    def __init__(self, session=None):
        self.session = session or db.session

    def get_by_id(self, garment_id: int) -> Optional[Garment]:
        """Get garment by ID."""
        return self.session.query(Garment).filter_by(id=garment_id).first()

    def get_all(
        self,
        lifecycle_state: Optional[GarmentLifecycleState] = None,
        search: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[List[Garment], int]:
        """Get all garments with optional filtering and pagination."""
        # Base query for counting (without joinedload to avoid duplicates)
        count_query = self.session.query(Garment)
        
        # Query with joinedload for fetching items
        query = self.session.query(Garment).options(joinedload(Garment.offers))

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

    def create(self, garment: Garment) -> Garment:
        """Create a new garment."""
        self.session.add(garment)
        self.session.commit()
        self.session.refresh(garment)
        return garment

    def update(self, garment: Garment) -> Garment:
        """Update an existing garment."""
        self.session.commit()
        self.session.refresh(garment)
        return garment

    def delete(self, garment: Garment) -> None:
        """Delete a garment."""
        self.session.delete(garment)
        self.session.commit()

    def get_variations(self, base_garment_id: int) -> List[Garment]:
        """Get all variations of a base garment."""
        return self.session.query(Garment).filter_by(base_garment_id=base_garment_id).all()

