"""Tests for Attributes API endpoints."""
import json
import pytest

from app import create_app, db
from app.models import Attribute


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


def test_list_attributes_empty(client):
    """Test listing attributes when none exist."""
    response = client.get('/api/attributes')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['items'] == []
    assert data['data']['total'] == 0


def test_create_attribute(client):
    """Test creating an attribute."""
    response = client.post(
        '/api/attributes',
        json={'name': 'Long Sleeve'},
        content_type='application/json'
    )
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['data']['name'] == 'Long Sleeve'
    assert data['error'] is None


def test_get_attribute(client):
    """Test getting an attribute by ID."""
    # Create attribute
    create_response = client.post(
        '/api/attributes',
        json={'name': 'Crew Neck'},
        content_type='application/json'
    )
    attribute_id = json.loads(create_response.data)['data']['id']
    
    # Get attribute
    response = client.get(f'/api/attributes/{attribute_id}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['name'] == 'Crew Neck'


def test_get_attribute_not_found(client):
    """Test getting non-existent attribute."""
    response = client.get('/api/attributes/999')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']['code'] == 'NOT_FOUND'


def test_update_attribute(client):
    """Test updating an attribute."""
    # Create attribute
    create_response = client.post(
        '/api/attributes',
        json={'name': 'V-Neck'},
        content_type='application/json'
    )
    attribute_id = json.loads(create_response.data)['data']['id']
    
    # Update attribute
    response = client.put(
        f'/api/attributes/{attribute_id}',
        json={'name': 'Deep V-Neck'},
        content_type='application/json'
    )
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['name'] == 'Deep V-Neck'


def test_update_attribute_not_found(client):
    """Test updating non-existent attribute."""
    response = client.put(
        '/api/attributes/999',
        json={'name': 'New Name'},
        content_type='application/json'
    )
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']['code'] == 'NOT_FOUND'


def test_delete_attribute(client):
    """Test deleting an attribute."""
    # Create attribute
    create_response = client.post(
        '/api/attributes',
        json={'name': 'Casual'},
        content_type='application/json'
    )
    attribute_id = json.loads(create_response.data)['data']['id']
    
    # Delete attribute
    response = client.delete(f'/api/attributes/{attribute_id}')
    assert response.status_code == 204
    
    # Verify it's deleted
    get_response = client.get(f'/api/attributes/{attribute_id}')
    assert get_response.status_code == 404


def test_delete_attribute_not_found(client):
    """Test deleting non-existent attribute."""
    response = client.delete('/api/attributes/999')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']['code'] == 'NOT_FOUND'


def test_list_attributes_pagination(client):
    """Test attributes list pagination."""
    # Create multiple attributes
    for i in range(5):
        client.post(
            '/api/attributes',
            json={'name': f'Attribute {i}'},
            content_type='application/json'
        )
    
    # Test pagination
    response = client.get('/api/attributes?page=1&page_size=2')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data['data']['items']) == 2
    assert data['data']['total'] == 5


def test_attribute_validation(client):
    """Test attribute name validation."""
    response = client.post(
        '/api/attributes',
        json={},  # Missing name
        content_type='application/json'
    )
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data['error']['code'] == 'VALIDATION_ERROR'

