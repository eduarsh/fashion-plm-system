"""API routes."""
from datetime import datetime
from typing import Optional

from flask import jsonify, request, current_app
from pydantic import ValidationError

from app.api import api_bp
from app.api.errors import APIError
from app.api.schemas import (
    AttributeCreate,
    AttributeListUpdate,
    AttributeUpdate,
    GarmentCreate,
    GarmentTransition,
    GarmentUpdate,
    GarmentVariationCreate,
    MaterialCreate,
    MaterialListUpdate,
    MaterialUpdate,
    SupplierCreate,
    SupplierOfferCreate,
    SupplierOfferUpdate,
    SupplierProgressCreate,
    SupplierProgressTransition,
    SupplierUpdate,
)
from app.domain.enums import (
    GarmentLifecycleState,
    SupplierOfferStatus,
    SupplierProductionState,
)
from app.services.garment_service import GarmentService
from app.services.material_service import AttributeService, MaterialService
from app.services.supplier_service import SupplierService


def success_response(data, status_code: int = 200):
    """Create success response."""
    return jsonify({"data": data, "error": None}), status_code


def error_response(message: str, code: str = "API_ERROR", status_code: int = 400, details: dict = None):
    """Create error response."""
    return jsonify({
        "data": None,
        "error": {
            "code": code,
            "message": message,
            "details": details or {}
        }
    }), status_code


def validate_json(schema_class):
    """Decorator to validate JSON request body."""
    def decorator(func):
        def wrapper(*args, **kwargs):
            try:
                data = schema_class(**request.json)
                return func(data, *args, **kwargs)
            except ValidationError as e:
                return error_response(
                    "Validation error",
                    "VALIDATION_ERROR",
                    400,
                    {"errors": e.errors()}
                )
        wrapper.__name__ = func.__name__
        return wrapper
    return decorator


# Garment routes
@api_bp.route('/garments', methods=['GET'])
def list_garments():
    """List garments with filtering and pagination."""
    lifecycle_state_str = request.args.get('lifecycle_state')
    search = request.args.get('search')
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 20))

    lifecycle_state = None
    if lifecycle_state_str:
        try:
            lifecycle_state = GarmentLifecycleState(lifecycle_state_str)
        except ValueError:
            return error_response(f"Invalid lifecycle_state: {lifecycle_state_str}", "VALIDATION_ERROR", 400)

    service = GarmentService()
    garments, total = service.list_garments(lifecycle_state, search, page, page_size)

    # Safely convert garments to dict with error handling
    items = []
    for garment in garments:
        try:
            garment_dict = garment.to_dict(include_offer_status=True)
            items.append(garment_dict)
        except Exception as e:
            # If there's an error getting offer status, fall back to basic dict
            try:
                garment_dict = garment.to_dict(include_offer_status=False)
                garment_dict['offer_status'] = None  # Set to None if calculation fails
                items.append(garment_dict)
            except Exception as e2:
                # If even basic dict fails, log and skip this garment
                try:
                    current_app.logger.error(f"Error serializing garment {garment.id}: {str(e2)}")
                except:
                    pass  # If logging fails, just continue
                continue

    result = {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
    }
    return success_response(result)


@api_bp.route('/garments', methods=['POST'])
@validate_json(GarmentCreate)
def create_garment(data: GarmentCreate):
    """Create a new garment."""
    service = GarmentService()

    lifecycle_state = GarmentLifecycleState.CONCEPT
    if data.lifecycle_state:
        try:
            lifecycle_state = GarmentLifecycleState(data.lifecycle_state)
        except ValueError:
            return error_response(f"Invalid lifecycle_state: {data.lifecycle_state}", "VALIDATION_ERROR", 400)

    garment = service.create_garment(
        name=data.name,
        description=data.description,
        lifecycle_state=lifecycle_state,
        base_garment_id=data.base_garment_id,
        category=data.category,
        gender=data.gender,
        size=data.size,
        color=data.color,
        fit=data.fit,
        length=data.length,
    )
    return success_response(garment.to_dict(), 201)


@api_bp.route('/garments/<int:garment_id>', methods=['GET'])
def get_garment(garment_id: int):
    """Get a garment by ID."""
    service = GarmentService()
    garment = service.get_garment(garment_id)
    if not garment:
        return error_response("Garment not found", "NOT_FOUND", 404)

    result = garment.to_dict()
    result['materials'] = [m.to_dict() for m in garment.materials]
    result['attributes'] = [a.to_dict() for a in garment.attributes]
    return success_response(result)


@api_bp.route('/garments/<int:garment_id>', methods=['PUT'])
@validate_json(GarmentUpdate)
def update_garment(data: GarmentUpdate, garment_id: int):
    """Update a garment."""
    service = GarmentService()

    lifecycle_state = None
    if data.lifecycle_state:
        try:
            lifecycle_state = GarmentLifecycleState(data.lifecycle_state)
        except ValueError:
            return error_response(f"Invalid lifecycle_state: {data.lifecycle_state}", "VALIDATION_ERROR", 400)

    garment = service.update_garment(
        garment_id,
        name=data.name,
        description=data.description,
        lifecycle_state=lifecycle_state,
        category=data.category,
        gender=data.gender,
        size=data.size,
        color=data.color,
        fit=data.fit,
        length=data.length,
    )
    if not garment:
        return error_response("Garment not found", "NOT_FOUND", 404)

    return success_response(garment.to_dict())


@api_bp.route('/garments/<int:garment_id>', methods=['DELETE'])
def delete_garment(garment_id: int):
    """Delete a garment."""
    service = GarmentService()
    success, error_msg = service.delete_garment(garment_id)
    if not success:
        if error_msg == "Garment not found":
            return error_response(error_msg, "NOT_FOUND", 404)
        return error_response(error_msg, "CONFLICT", 409)
    return success_response(None, 204)


@api_bp.route('/garments/<int:garment_id>/transition', methods=['POST'])
@validate_json(GarmentTransition)
def transition_garment(data: GarmentTransition, garment_id: int):
    """Transition garment lifecycle state."""
    service = GarmentService()

    try:
        to_state = GarmentLifecycleState(data.to_state)
    except ValueError:
        return error_response(f"Invalid state: {data.to_state}", "VALIDATION_ERROR", 400)

    success, error_msg, garment = service.transition_lifecycle_state(garment_id, to_state)
    if not success:
        if error_msg == "Garment not found":
            return error_response(error_msg, "NOT_FOUND", 404)
        return error_response(error_msg, "CONFLICT", 409)

    return success_response(garment.to_dict())


@api_bp.route('/garments/<int:garment_id>/variations', methods=['POST'])
@validate_json(GarmentVariationCreate)
def create_variation(data: GarmentVariationCreate, garment_id: int):
    """Create a variation of a garment."""
    service = GarmentService()
    success, error_msg, garment = service.create_variation(garment_id, data.name, data.description)
    if not success:
        return error_response(error_msg, "NOT_FOUND", 404)
    return success_response(garment.to_dict(), 201)


@api_bp.route('/garments/<int:garment_id>/materials', methods=['PUT'])
@validate_json(MaterialListUpdate)
def update_garment_materials(data: MaterialListUpdate, garment_id: int):
    """Update garment materials."""
    service = GarmentService()
    success, error_msg, garment = service.set_materials(garment_id, data.material_ids)
    if not success:
        if error_msg == "Garment not found":
            return error_response(error_msg, "NOT_FOUND", 404)
        return error_response(error_msg, "VALIDATION_ERROR", 400)
    return success_response(garment.to_dict())


@api_bp.route('/garments/<int:garment_id>/attributes', methods=['PUT'])
@validate_json(AttributeListUpdate)
def update_garment_attributes(data: AttributeListUpdate, garment_id: int):
    """Update garment attributes."""
    service = GarmentService()
    success, error_msg, garment = service.set_attributes(garment_id, data.attribute_ids)
    if not success:
        if error_msg == "Garment not found":
            return error_response(error_msg, "NOT_FOUND", 404)
        return error_response(error_msg, "CONFLICT", 409)
    return success_response(garment.to_dict())


# Material routes
@api_bp.route('/materials', methods=['GET'])
def list_materials():
    """List materials."""
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 100))
    service = MaterialService()
    materials, total = service.list_materials(page, page_size)
    result = {
        "items": [m.to_dict() for m in materials],
        "total": total,
        "page": page,
        "page_size": page_size,
    }
    return success_response(result)


@api_bp.route('/materials', methods=['POST'])
@validate_json(MaterialCreate)
def create_material(data: MaterialCreate):
    """Create a new material."""
    service = MaterialService()
    material = service.create_material(data.name)
    return success_response(material.to_dict(), 201)


@api_bp.route('/materials/<int:material_id>', methods=['GET'])
def get_material(material_id: int):
    """Get a material by ID."""
    service = MaterialService()
    material = service.get_material(material_id)
    if not material:
        return error_response("Material not found", "NOT_FOUND", 404)
    return success_response(material.to_dict())


@api_bp.route('/materials/<int:material_id>', methods=['PUT'])
@validate_json(MaterialUpdate)
def update_material(data: MaterialUpdate, material_id: int):
    """Update a material."""
    service = MaterialService()
    material = service.update_material(material_id, data.name)
    if not material:
        return error_response("Material not found", "NOT_FOUND", 404)
    return success_response(material.to_dict())


@api_bp.route('/materials/<int:material_id>', methods=['DELETE'])
def delete_material(material_id: int):
    """Delete a material."""
    service = MaterialService()
    success = service.delete_material(material_id)
    if not success:
        return error_response("Material not found", "NOT_FOUND", 404)
    return success_response(None, 204)


# Attribute routes
@api_bp.route('/attributes', methods=['GET'])
def list_attributes():
    """List attributes."""
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 100))
    service = AttributeService()
    attributes, total = service.list_attributes(page, page_size)
    result = {
        "items": [a.to_dict() for a in attributes],
        "total": total,
        "page": page,
        "page_size": page_size,
    }
    return success_response(result)


@api_bp.route('/attributes', methods=['POST'])
@validate_json(AttributeCreate)
def create_attribute(data: AttributeCreate):
    """Create a new attribute."""
    service = AttributeService()
    attribute = service.create_attribute(data.name)
    return success_response(attribute.to_dict(), 201)


@api_bp.route('/attributes/<int:attribute_id>', methods=['GET'])
def get_attribute(attribute_id: int):
    """Get an attribute by ID."""
    service = AttributeService()
    attribute = service.get_attribute(attribute_id)
    if not attribute:
        return error_response("Attribute not found", "NOT_FOUND", 404)
    return success_response(attribute.to_dict())


@api_bp.route('/attributes/<int:attribute_id>', methods=['PUT'])
@validate_json(AttributeUpdate)
def update_attribute(data: AttributeUpdate, attribute_id: int):
    """Update an attribute."""
    service = AttributeService()
    attribute = service.update_attribute(attribute_id, data.name)
    if not attribute:
        return error_response("Attribute not found", "NOT_FOUND", 404)
    return success_response(attribute.to_dict())


@api_bp.route('/attributes/<int:attribute_id>', methods=['DELETE'])
def delete_attribute(attribute_id: int):
    """Delete an attribute."""
    service = AttributeService()
    success = service.delete_attribute(attribute_id)
    if not success:
        return error_response("Attribute not found", "NOT_FOUND", 404)
    return success_response(None, 204)


# Supplier routes
@api_bp.route('/suppliers', methods=['GET'])
def list_suppliers():
    """List suppliers."""
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 100))
    service = SupplierService()
    suppliers, total = service.list_suppliers(page, page_size)
    result = {
        "items": [s.to_dict() for s in suppliers],
        "total": total,
        "page": page,
        "page_size": page_size,
    }
    return success_response(result)


@api_bp.route('/suppliers', methods=['POST'])
@validate_json(SupplierCreate)
def create_supplier(data: SupplierCreate):
    """Create a new supplier."""
    service = SupplierService()
    supplier = service.create_supplier(data.name, data.contact_email, data.contact_phone)
    return success_response(supplier.to_dict(), 201)


@api_bp.route('/suppliers/<int:supplier_id>', methods=['GET'])
def get_supplier(supplier_id: int):
    """Get a supplier by ID."""
    service = SupplierService()
    supplier = service.get_supplier(supplier_id)
    if not supplier:
        return error_response("Supplier not found", "NOT_FOUND", 404)
    return success_response(supplier.to_dict())


@api_bp.route('/suppliers/<int:supplier_id>', methods=['PUT'])
@validate_json(SupplierUpdate)
def update_supplier(data: SupplierUpdate, supplier_id: int):
    """Update a supplier."""
    service = SupplierService()
    supplier = service.update_supplier(
        supplier_id, data.name, data.contact_email, data.contact_phone
    )
    if not supplier:
        return error_response("Supplier not found", "NOT_FOUND", 404)
    return success_response(supplier.to_dict())


@api_bp.route('/suppliers/<int:supplier_id>', methods=['DELETE'])
def delete_supplier(supplier_id: int):
    """Delete a supplier."""
    service = SupplierService()
    success = service.delete_supplier(supplier_id)
    if not success:
        return error_response("Supplier not found", "NOT_FOUND", 404)
    return success_response(None, 204)


# Offer routes
@api_bp.route('/garments/<int:garment_id>/offers', methods=['GET'])
def list_offers(garment_id: int):
    """List offers for a garment."""
    service = SupplierService()
    offers = service.get_offers_for_garment(garment_id)
    return success_response([o.to_dict() for o in offers])


@api_bp.route('/garments/<int:garment_id>/offers', methods=['POST'])
@validate_json(SupplierOfferCreate)
def create_offer(data: SupplierOfferCreate, garment_id: int):
    """Create a new offer."""
    service = SupplierService()

    status = SupplierOfferStatus.DRAFT
    if data.status:
        try:
            status = SupplierOfferStatus(data.status)
        except ValueError:
            return error_response(f"Invalid status: {data.status}", "VALIDATION_ERROR", 400)

    offer = service.create_offer(
        garment_id=garment_id,
        supplier_id=data.supplier_id,
        price=data.price,
        currency=data.currency,
        lead_time_days=data.lead_time_days,
        moq=data.moq,
        status=status,
    )
    return success_response(offer.to_dict(), 201)


@api_bp.route('/offers/<int:offer_id>', methods=['PUT'])
@validate_json(SupplierOfferUpdate)
def update_offer(data: SupplierOfferUpdate, offer_id: int):
    """Update an offer."""
    service = SupplierService()

    status = None
    if data.status:
        try:
            status = SupplierOfferStatus(data.status)
        except ValueError:
            return error_response(f"Invalid status: {data.status}", "VALIDATION_ERROR", 400)

    offer = service.update_offer(
        offer_id,
        price=data.price,
        currency=data.currency,
        lead_time_days=data.lead_time_days,
        moq=data.moq,
        status=status,
    )
    if not offer:
        return error_response("Offer not found", "NOT_FOUND", 404)
    return success_response(offer.to_dict())


@api_bp.route('/offers/<int:offer_id>', methods=['DELETE'])
def delete_offer(offer_id: int):
    """Delete an offer."""
    service = SupplierService()
    success = service.delete_offer(offer_id)
    if not success:
        return error_response("Offer not found", "NOT_FOUND", 404)
    return success_response(None, 204)


# Progress routes
@api_bp.route('/garments/<int:garment_id>/supplier-progress', methods=['GET'])
def list_progress(garment_id: int):
    """List supplier progress for a garment."""
    service = SupplierService()
    progress_list = service.get_progress_for_garment(garment_id)
    return success_response([p.to_dict() for p in progress_list])


@api_bp.route('/garments/<int:garment_id>/supplier-progress', methods=['POST'])
@validate_json(SupplierProgressCreate)
def create_progress(data: SupplierProgressCreate, garment_id: int):
    """Create or update supplier progress."""
    service = SupplierService()

    try:
        state = SupplierProductionState(data.state)
    except ValueError:
        return error_response(f"Invalid state: {data.state}", "VALIDATION_ERROR", 400)

    progress = service.create_or_update_progress(
        garment_id=garment_id,
        supplier_id=data.supplier_id,
        state=state,
        reason=data.reason,
    )
    return success_response(progress.to_dict(), 201)


@api_bp.route('/supplier-progress/<int:progress_id>/transition', methods=['POST'])
@validate_json(SupplierProgressTransition)
def transition_progress(data: SupplierProgressTransition, progress_id: int):
    """Transition supplier progress state."""
    service = SupplierService()

    try:
        to_state = SupplierProductionState(data.to_state)
    except ValueError:
        return error_response(f"Invalid state: {data.to_state}", "VALIDATION_ERROR", 400)

    success, error_msg, progress = service.transition_progress_state(
        progress_id, to_state, data.reason
    )
    if not success:
        if error_msg == "Progress record not found":
            return error_response(error_msg, "NOT_FOUND", 404)
        return error_response(error_msg, "CONFLICT", 409)

    return success_response(progress.to_dict())


# Health check
@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint with database status."""
    from app import db
    from sqlalchemy import text
    
    db_status = "unknown"
    try:
        # Test database connection
        db.session.execute(text("SELECT 1"))
        db.session.commit()
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    return success_response({
        "status": "ok",
        "backend": "online",
        "database": db_status,
        "timestamp": datetime.utcnow().isoformat()
    })

