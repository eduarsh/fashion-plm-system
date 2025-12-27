"""SQLAlchemy database models."""
from datetime import datetime
from typing import Optional

from sqlalchemy import Column, ForeignKey, Integer, Float, String, DateTime, Table

# Import db from app module
from app import db
from app.domain.enums import GarmentLifecycleState, SupplierOfferStatus, SupplierProductionState

# Association tables
garment_material = Table(
    'garment_material',
    db.metadata,
    Column('garment_id', Integer, ForeignKey('garment.id'), primary_key=True),
    Column('material_id', Integer, ForeignKey('material.id'), primary_key=True),
    Column('percentage', Float, nullable=True),
    Column('notes', String(500), nullable=True),
    Column('created_at', DateTime, default=datetime.utcnow),
)

garment_attribute = Table(
    'garment_attribute',
    db.metadata,
    Column('garment_id', Integer, ForeignKey('garment.id'), primary_key=True),
    Column('attribute_id', Integer, ForeignKey('attribute.id'), primary_key=True),
    Column('created_at', DateTime, default=datetime.utcnow),
)


class Garment(db.Model):
    """Garment model."""
    __tablename__ = 'garment'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    lifecycle_state = db.Column(
        db.Enum(GarmentLifecycleState),
        default=GarmentLifecycleState.CONCEPT,
        nullable=False
    )
    base_garment_id = db.Column(db.Integer, db.ForeignKey('garment.id'), nullable=True)
    # New fields
    category = db.Column(db.String(50), nullable=True)  # Top, Bottom, Outerwear, etc.
    gender = db.Column(db.String(20), nullable=True)  # Men, Women, Unisex
    size = db.Column(db.String(20), nullable=True)  # XS, S, M, L, XL, or numeric
    color = db.Column(db.String(50), nullable=True)
    fit = db.Column(db.String(20), nullable=True)  # Slim, Regular, Oversized
    length = db.Column(db.String(20), nullable=True)  # Short, Regular, Long
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    base_garment = db.relationship('Garment', remote_side=[id], backref='variations')
    materials = db.relationship('Material', secondary=garment_material, lazy='subquery', backref='garments')
    attributes = db.relationship('Attribute', secondary=garment_attribute, lazy='subquery', backref='garments')
    offers = db.relationship('SupplierOffer', backref='garment', lazy=True, cascade='all, delete-orphan')
    supplier_progress = db.relationship('SupplierProgress', backref='garment', lazy=True, cascade='all, delete-orphan')

    def get_offer_status(self) -> Optional[str]:
        """Calculate offer status indicator.
        Returns:
            'in_progress' if any offer is DRAFT, PENDING, or SUBMITTED
            'all_accepted' if all offers (ignoring REJECTED) are ACCEPTED
            None if no offers exist or if offers are not loaded
        """
        try:
            # Check if offers relationship exists
            if not hasattr(self, 'offers'):
                return None
            
            # Try to access offers - this might trigger lazy loading
            # Use getattr with default to avoid AttributeError
            offers = getattr(self, 'offers', None)
            if offers is None:
                return None
            
            # Convert to list if it's a query result or relationship proxy
            # This will trigger lazy loading if needed, but we catch exceptions
            try:
                offers_list = list(offers) if offers else []
            except Exception:
                # If lazy loading fails (e.g., session closed), return None
                return None
            
            if not offers_list:
                return None
            
            # Filter out rejected offers
            active_offers = [o for o in offers_list if o.status != SupplierOfferStatus.REJECTED]
            
            if not active_offers:
                return None
            
            # Check if any offer is in progress
            in_progress_statuses = {
                SupplierOfferStatus.DRAFT,
                SupplierOfferStatus.PENDING,
                SupplierOfferStatus.SUBMITTED
            }
            
            has_in_progress = any(o.status in in_progress_statuses for o in active_offers)
            if has_in_progress:
                return 'in_progress'
            
            # Check if all active offers are accepted
            all_accepted = all(o.status == SupplierOfferStatus.ACCEPTED for o in active_offers)
            if all_accepted:
                return 'all_accepted'
            
            return None
        except Exception:
            # If there's any error accessing offers, return None
            # This prevents 500 errors if offers relationship isn't properly loaded
            return None

    def to_dict(self, include_offer_status: bool = False):
        """Convert to dictionary."""
        result = {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'lifecycle_state': self.lifecycle_state.value if self.lifecycle_state else None,
            'base_garment_id': self.base_garment_id,
            'category': self.category,
            'gender': self.gender,
            'size': self.size,
            'color': self.color,
            'fit': self.fit,
            'length': self.length,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        
        if include_offer_status:
            result['offer_status'] = self.get_offer_status()
        
        return result


class Material(db.Model):
    """Material model."""
    __tablename__ = 'material'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class Attribute(db.Model):
    """Attribute model."""
    __tablename__ = 'attribute'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class Supplier(db.Model):
    """Supplier model."""
    __tablename__ = 'supplier'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    contact_email = db.Column(db.String(200), nullable=True)
    contact_phone = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    offers = db.relationship('SupplierOffer', backref='supplier', lazy=True)
    progress = db.relationship('SupplierProgress', backref='supplier', lazy=True)

    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'contact_email': self.contact_email,
            'contact_phone': self.contact_phone,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class SupplierOffer(db.Model):
    """Supplier offer model."""
    __tablename__ = 'supplier_offer'

    id = db.Column(db.Integer, primary_key=True)
    garment_id = db.Column(db.Integer, db.ForeignKey('garment.id'), nullable=False)
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(10), default='USD', nullable=False)
    lead_time_days = db.Column(db.Integer, nullable=True)
    moq = db.Column(db.Integer, nullable=True)  # Minimum Order Quantity
    status = db.Column(
        db.Enum(SupplierOfferStatus),
        default=SupplierOfferStatus.DRAFT,
        nullable=False
    )
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'garment_id': self.garment_id,
            'supplier_id': self.supplier_id,
            'supplier_name': self.supplier.name if self.supplier else None,
            'price': float(self.price) if self.price else None,
            'currency': self.currency,
            'lead_time_days': self.lead_time_days,
            'moq': self.moq,
            'status': self.status.value if self.status else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


class SupplierProgress(db.Model):
    """Supplier production progress model."""
    __tablename__ = 'supplier_progress'

    id = db.Column(db.Integer, primary_key=True)
    garment_id = db.Column(db.Integer, db.ForeignKey('garment.id'), nullable=False)
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'), nullable=False)
    state = db.Column(
        db.Enum(SupplierProductionState),
        default=SupplierProductionState.OFFERED,
        nullable=False
    )
    reason = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'garment_id': self.garment_id,
            'supplier_id': self.supplier_id,
            'supplier_name': self.supplier.name if self.supplier else None,
            'state': self.state.value if self.state else None,
            'reason': self.reason,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
