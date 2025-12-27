"""Seed script to populate database with demo data."""
from app import create_app, db
from app.models import (
    Attribute,
    Garment,
    Material,
    Supplier,
    SupplierOffer,
    SupplierProgress,
)
from app.domain.enums import (
    GarmentLifecycleState,
    SupplierOfferStatus,
    SupplierProductionState,
)


def seed_database():
    """Seed the database with demo data."""
    app = create_app()
    with app.app_context():
        # Clear existing data (optional - comment out if you want to keep existing data)
        db.drop_all()
        db.create_all()

        # Create materials
        materials = [
            Material(name="Cotton"),
            Material(name="Denim"),
            Material(name="Lycra"),
            Material(name="Polyester"),
            Material(name="Silk"),
        ]
        for material in materials:
            db.session.add(material)
        db.session.flush()

        # Create attributes
        attributes = [
            Attribute(name="Long Sleeve"),
            Attribute(name="Short Sleeve"),
            Attribute(name="Crew Neck"),
            Attribute(name="V-Neck"),
            Attribute(name="Nightwear"),
            Attribute(name="Running"),
            Attribute(name="Activewear"),
            Attribute(name="Casual"),
        ]
        for attribute in attributes:
            db.session.add(attribute)
        db.session.flush()

        # Create suppliers
        suppliers = [
            Supplier(
                name="Global Textiles Inc.",
                contact_email="contact@globaltextiles.com",
                contact_phone="+1-555-0101",
            ),
            Supplier(
                name="Fast Fashion Co.",
                contact_email="info@fastfashion.com",
                contact_phone="+1-555-0102",
            ),
        ]
        for supplier in suppliers:
            db.session.add(supplier)
        db.session.flush()

        # Create garments
        garment1 = Garment(
            name="Classic Cotton T-Shirt",
            description="A comfortable everyday t-shirt",
            lifecycle_state=GarmentLifecycleState.APPROVED,
        )
        garment1.materials = [materials[0]]  # Cotton
        garment1.attributes = [attributes[1], attributes[2], attributes[7]]  # Short Sleeve, Crew Neck, Casual
        db.session.add(garment1)

        garment2 = Garment(
            name="Running Shorts",
            description="Lightweight running shorts for active wear",
            lifecycle_state=GarmentLifecycleState.MASS_PRODUCTION,
        )
        garment2.materials = [materials[2], materials[3]]  # Lycra, Polyester
        garment2.attributes = [attributes[6]]  # Activewear
        db.session.add(garment2)

        garment3 = Garment(
            name="Silk Nightgown",
            description="Elegant silk nightgown",
            lifecycle_state=GarmentLifecycleState.SAMPLE,
        )
        garment3.materials = [materials[4]]  # Silk
        garment3.attributes = [attributes[4]]  # Nightwear
        db.session.add(garment3)

        db.session.flush()

        # Create a variation
        variation = Garment(
            name="Classic Cotton T-Shirt - V-Neck",
            description="V-neck variation of the classic t-shirt",
            lifecycle_state=GarmentLifecycleState.DESIGN,
            base_garment_id=garment1.id,
        )
        variation.materials = list(garment1.materials)  # Inherit materials
        variation.attributes = [attributes[1], attributes[3], attributes[7]]  # Short Sleeve, V-Neck, Casual
        db.session.add(variation)

        db.session.flush()

        # Create supplier offers
        offer1 = SupplierOffer(
            garment_id=garment1.id,
            supplier_id=suppliers[0].id,
            price=12.50,
            currency="USD",
            lead_time_days=30,
            moq=100,
            status=SupplierOfferStatus.ACCEPTED,
        )
        db.session.add(offer1)

        offer2 = SupplierOffer(
            garment_id=garment1.id,
            supplier_id=suppliers[1].id,
            price=11.00,
            currency="USD",
            lead_time_days=25,
            moq=200,
            status=SupplierOfferStatus.SUBMITTED,
        )
        db.session.add(offer2)

        offer3 = SupplierOffer(
            garment_id=garment2.id,
            supplier_id=suppliers[0].id,
            price=18.75,
            currency="USD",
            lead_time_days=20,
            moq=150,
            status=SupplierOfferStatus.ACCEPTED,
        )
        db.session.add(offer3)

        db.session.flush()

        # Create supplier progress
        progress1 = SupplierProgress(
            garment_id=garment1.id,
            supplier_id=suppliers[0].id,
            state=SupplierProductionState.IN_STORES,
            reason=None,
        )
        db.session.add(progress1)

        progress2 = SupplierProgress(
            garment_id=garment1.id,
            supplier_id=suppliers[1].id,
            state=SupplierProductionState.DROPPED,
            reason="Price too high compared to competitor",
        )
        db.session.add(progress2)

        progress3 = SupplierProgress(
            garment_id=garment2.id,
            supplier_id=suppliers[0].id,
            state=SupplierProductionState.MASS_PRODUCTION,
            reason=None,
        )
        db.session.add(progress3)

        progress4 = SupplierProgress(
            garment_id=garment3.id,
            supplier_id=suppliers[1].id,
            state=SupplierProductionState.SAMPLING,
            reason=None,
        )
        db.session.add(progress4)

        db.session.commit()

        print("Database seeded successfully!")
        print(f"Created {len(materials)} materials")
        print(f"Created {len(attributes)} attributes")
        print(f"Created {len(suppliers)} suppliers")
        print(f"Created 4 garments (including 1 variation)")
        print(f"Created 3 supplier offers")
        print(f"Created 4 supplier progress records")


if __name__ == '__main__':
    seed_database()

