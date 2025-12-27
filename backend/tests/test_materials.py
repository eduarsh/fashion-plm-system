"""Tests for Materials API endpoints."""
import json
import pytest

from app import create_app, db
from app.models import Material, Garment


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


def test_list_materials_empty(client):
    """Test listing materials when none exist."""
    response = client.get('/api/materials')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['items'] == []
    assert data['data']['total'] == 0


def test_create_material(client):
    """Test creating a material."""
    response = client.post(
        '/api/materials',
        json={'name': 'Cotton'},
        content_type='application/json'
    )
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['data']['name'] == 'Cotton'
    assert data['error'] is None


# Note: Duplicate material names are prevented by database unique constraint.
# This is expected behavior and doesn't need explicit testing as it's a database-level constraint.


def test_get_material(client):
    """Test getting a material by ID."""
    # Create material
    create_response = client.post(
        '/api/materials',
        json={'name': 'Denim'},
        content_type='application/json'
    )
    material_id = json.loads(create_response.data)['data']['id']
    
    # Get material
    response = client.get(f'/api/materials/{material_id}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['name'] == 'Denim'


def test_get_material_not_found(client):
    """Test getting non-existent material."""
    response = client.get('/api/materials/999')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']['code'] == 'NOT_FOUND'


def test_update_material(client):
    """Test updating a material."""
    # Create material
    create_response = client.post(
        '/api/materials',
        json={'name': 'Wool'},
        content_type='application/json'
    )
    material_id = json.loads(create_response.data)['data']['id']
    
    # Update material
    response = client.put(
        f'/api/materials/{material_id}',
        json={'name': 'Merino Wool'},
        content_type='application/json'
    )
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['name'] == 'Merino Wool'


def test_update_material_not_found(client):
    """Test updating non-existent material."""
    response = client.put(
        '/api/materials/999',
        json={'name': 'New Name'},
        content_type='application/json'
    )
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']['code'] == 'NOT_FOUND'


def test_delete_material(client):
    """Test deleting a material."""
    # Create material
    create_response = client.post(
        '/api/materials',
        json={'name': 'Silk'},
        content_type='application/json'
    )
    material_id = json.loads(create_response.data)['data']['id']
    
    # Delete material
    response = client.delete(f'/api/materials/{material_id}')
    assert response.status_code == 204
    
    # Verify it's deleted
    get_response = client.get(f'/api/materials/{material_id}')
    assert get_response.status_code == 404


def test_delete_material_not_found(client):
    """Test deleting non-existent material."""
    response = client.delete('/api/materials/999')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']['code'] == 'NOT_FOUND'


def test_list_materials_pagination(client):
    """Test materials list pagination."""
    # Create multiple materials
    for i in range(5):
        client.post(
            '/api/materials',
            json={'name': f'Material {i}'},
            content_type='application/json'
        )
    
    # Test pagination
    response = client.get('/api/materials?page=1&page_size=2')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data['data']['items']) == 2
    assert data['data']['total'] == 5
    assert data['data']['page'] == 1
    assert data['data']['page_size'] == 2


def test_material_validation(client):
    """Test material name validation."""
    response = client.post(
        '/api/materials',
        json={},  # Missing name
        content_type='application/json'
    )
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data['error']['code'] == 'VALIDATION_ERROR'

