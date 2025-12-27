"""Tests for Suppliers API endpoints."""
import json
import pytest

from app import create_app, db
from app.models import Supplier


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


def test_list_suppliers_empty(client):
    """Test listing suppliers when none exist."""
    response = client.get('/api/suppliers')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['items'] == []
    assert data['data']['total'] == 0


def test_create_supplier(client):
    """Test creating a supplier."""
    response = client.post(
        '/api/suppliers',
        json={
            'name': 'Supplier A',
            'contact_email': 'contact@suppliera.com',
            'contact_phone': '+1234567890'
        },
        content_type='application/json'
    )
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['data']['name'] == 'Supplier A'
    assert data['data']['contact_email'] == 'contact@suppliera.com'
    assert data['error'] is None


def test_create_supplier_minimal(client):
    """Test creating a supplier with only name."""
    response = client.post(
        '/api/suppliers',
        json={'name': 'Supplier B'},
        content_type='application/json'
    )
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['data']['name'] == 'Supplier B'
    assert data['data']['contact_email'] is None


def test_get_supplier(client):
    """Test getting a supplier by ID."""
    # Create supplier
    create_response = client.post(
        '/api/suppliers',
        json={'name': 'Supplier C'},
        content_type='application/json'
    )
    supplier_id = json.loads(create_response.data)['data']['id']
    
    # Get supplier
    response = client.get(f'/api/suppliers/{supplier_id}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['name'] == 'Supplier C'


def test_get_supplier_not_found(client):
    """Test getting non-existent supplier."""
    response = client.get('/api/suppliers/999')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']['code'] == 'NOT_FOUND'


def test_update_supplier(client):
    """Test updating a supplier."""
    # Create supplier
    create_response = client.post(
        '/api/suppliers',
        json={'name': 'Supplier D'},
        content_type='application/json'
    )
    supplier_id = json.loads(create_response.data)['data']['id']
    
    # Update supplier
    response = client.put(
        f'/api/suppliers/{supplier_id}',
        json={
            'name': 'Supplier D Updated',
            'contact_email': 'new@supplierd.com'
        },
        content_type='application/json'
    )
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['name'] == 'Supplier D Updated'
    assert data['data']['contact_email'] == 'new@supplierd.com'


def test_update_supplier_not_found(client):
    """Test updating non-existent supplier."""
    response = client.put(
        '/api/suppliers/999',
        json={'name': 'New Name'},
        content_type='application/json'
    )
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']['code'] == 'NOT_FOUND'


def test_delete_supplier(client):
    """Test deleting a supplier."""
    # Create supplier
    create_response = client.post(
        '/api/suppliers',
        json={'name': 'Supplier E'},
        content_type='application/json'
    )
    supplier_id = json.loads(create_response.data)['data']['id']
    
    # Delete supplier
    response = client.delete(f'/api/suppliers/{supplier_id}')
    assert response.status_code == 204
    
    # Verify it's deleted
    get_response = client.get(f'/api/suppliers/{supplier_id}')
    assert get_response.status_code == 404


def test_delete_supplier_not_found(client):
    """Test deleting non-existent supplier."""
    response = client.delete('/api/suppliers/999')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']['code'] == 'NOT_FOUND'


def test_list_suppliers_pagination(client):
    """Test suppliers list pagination."""
    # Create multiple suppliers
    for i in range(5):
        client.post(
            '/api/suppliers',
            json={'name': f'Supplier {i}'},
            content_type='application/json'
        )
    
    # Test pagination
    response = client.get('/api/suppliers?page=1&page_size=2')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data['data']['items']) == 2
    assert data['data']['total'] == 5


def test_supplier_validation(client):
    """Test supplier name validation."""
    response = client.post(
        '/api/suppliers',
        json={},  # Missing name
        content_type='application/json'
    )
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data['error']['code'] == 'VALIDATION_ERROR'

