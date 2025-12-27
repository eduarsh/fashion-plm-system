"""Tests for Supplier Offers API endpoints."""
import json
import pytest

from app import create_app, db
from app.models import Garment, Supplier, SupplierOffer
from app.domain.enums import SupplierOfferStatus


@pytest.fixture
def client():
    """Create test client."""
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


@pytest.fixture
def sample_garment(client):
    """Create a sample garment."""
    response = client.post(
        '/api/garments',
        json={'name': 'Test Garment'},
        content_type='application/json'
    )
    return json.loads(response.data)['data']


@pytest.fixture
def sample_supplier(client):
    """Create a sample supplier."""
    response = client.post(
        '/api/suppliers',
        json={'name': 'Test Supplier'},
        content_type='application/json'
    )
    return json.loads(response.data)['data']


def test_list_offers_empty(client, sample_garment):
    """Test listing offers when none exist."""
    response = client.get(f'/api/garments/{sample_garment["id"]}/offers')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data'] == []


def test_create_offer(client, sample_garment, sample_supplier):
    """Test creating a supplier offer."""
    response = client.post(
        f'/api/garments/{sample_garment["id"]}/offers',
        json={
            'supplier_id': sample_supplier['id'],
            'price': 29.99,
            'currency': 'USD',
            'lead_time_days': 30,
            'moq': 100,
            'status': 'PENDING'
        },
        content_type='application/json'
    )
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['data']['price'] == 29.99
    assert data['data']['status'] == 'PENDING'
    assert data['data']['supplier_id'] == sample_supplier['id']


def test_create_offer_all_statuses(client, sample_garment, sample_supplier):
    """Test creating offers with all valid statuses."""
    statuses = ['DRAFT', 'PENDING', 'SUBMITTED', 'ACCEPTED', 'REJECTED']
    for status in statuses:
        response = client.post(
            f'/api/garments/{sample_garment["id"]}/offers',
            json={
                'supplier_id': sample_supplier['id'],
                'price': 29.99,
                'currency': 'USD',
                'status': status
            },
            content_type='application/json'
        )
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['data']['status'] == status


def test_update_offer(client, sample_garment, sample_supplier):
    """Test updating a supplier offer."""
    # Create offer
    create_response = client.post(
        f'/api/garments/{sample_garment["id"]}/offers',
        json={
            'supplier_id': sample_supplier['id'],
            'price': 29.99,
            'currency': 'USD',
            'status': 'PENDING'
        },
        content_type='application/json'
    )
    offer_id = json.loads(create_response.data)['data']['id']
    
    # Update offer
    response = client.put(
        f'/api/offers/{offer_id}',
        json={
            'price': 34.99,
            'status': 'ACCEPTED',
            'lead_time_days': 25
        },
        content_type='application/json'
    )
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['price'] == 34.99
    assert data['data']['status'] == 'ACCEPTED'
    assert data['data']['lead_time_days'] == 25


def test_update_offer_not_found(client):
    """Test updating non-existent offer."""
    response = client.put(
        '/api/offers/999',
        json={'price': 29.99},
        content_type='application/json'
    )
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']['code'] == 'NOT_FOUND'


def test_delete_offer(client, sample_garment, sample_supplier):
    """Test deleting a supplier offer."""
    # Create offer
    create_response = client.post(
        f'/api/garments/{sample_garment["id"]}/offers',
        json={
            'supplier_id': sample_supplier['id'],
            'price': 29.99,
            'currency': 'USD'
        },
        content_type='application/json'
    )
    offer_id = json.loads(create_response.data)['data']['id']
    
    # Delete offer
    response = client.delete(f'/api/offers/{offer_id}')
    assert response.status_code == 204
    
    # Verify it's deleted (try to update)
    update_response = client.put(
        f'/api/offers/{offer_id}',
        json={'price': 30.00},
        content_type='application/json'
    )
    assert update_response.status_code == 404


def test_delete_offer_not_found(client):
    """Test deleting non-existent offer."""
    response = client.delete('/api/offers/999')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']['code'] == 'NOT_FOUND'


def test_offer_validation(client, sample_garment, sample_supplier):
    """Test offer validation."""
    # Missing required fields
    response = client.post(
        f'/api/garments/{sample_garment["id"]}/offers',
        json={},
        content_type='application/json'
    )
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data['error']['code'] == 'VALIDATION_ERROR'


def test_offer_invalid_status(client, sample_garment, sample_supplier):
    """Test offer with invalid status."""
    response = client.post(
        f'/api/garments/{sample_garment["id"]}/offers',
        json={
            'supplier_id': sample_supplier['id'],
            'price': 29.99,
            'currency': 'USD',
            'status': 'INVALID_STATUS'
        },
        content_type='application/json'
    )
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data['error']['code'] == 'VALIDATION_ERROR'


def test_list_offers_for_garment(client, sample_garment, sample_supplier):
    """Test listing offers for a specific garment."""
    # Create multiple offers
    for i in range(3):
        client.post(
            f'/api/garments/{sample_garment["id"]}/offers',
            json={
                'supplier_id': sample_supplier['id'],
                'price': 29.99 + i,
                'currency': 'USD'
            },
            content_type='application/json'
        )
    
    # List offers
    response = client.get(f'/api/garments/{sample_garment["id"]}/offers')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data['data']) == 3

