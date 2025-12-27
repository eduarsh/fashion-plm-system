"""API endpoint tests."""
import json

import pytest

from app import create_app, db
from app.models import Garment
from app.domain.enums import GarmentLifecycleState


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


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get('/api/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['status'] == 'ok'
    assert data['error'] is None


def test_create_garment(client):
    """Test creating a garment."""
    response = client.post(
        '/api/garments',
        json={'name': 'Test Garment', 'description': 'Test description'},
        content_type='application/json'
    )
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['data']['name'] == 'Test Garment'
    assert data['error'] is None


def test_get_garment_not_found(client):
    """Test getting non-existent garment."""
    response = client.get('/api/garments/999')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']['code'] == 'NOT_FOUND'


def test_delete_garment_restriction(client):
    """Test that garments in MASS_PRODUCTION cannot be deleted."""
    # Create a garment in MASS_PRODUCTION state
    with client.application.app_context():
        garment = Garment(
            name='Production Garment',
            lifecycle_state=GarmentLifecycleState.MASS_PRODUCTION
        )
        db.session.add(garment)
        db.session.commit()
        garment_id = garment.id

    # Try to delete it
    response = client.delete(f'/api/garments/{garment_id}')
    assert response.status_code == 409
    data = json.loads(response.data)
    assert data['error']['code'] == 'CONFLICT'
    assert 'MASS_PRODUCTION' in data['error']['message']


def test_incompatible_attributes(client):
    """Test that incompatible attributes are rejected."""
    # Create attributes first
    with client.application.app_context():
        from app.models import Attribute
        nightwear = Attribute(name='Nightwear')
        running = Attribute(name='Running')
        db.session.add(nightwear)
        db.session.add(running)
        db.session.commit()

    # Create a garment
    response = client.post(
        '/api/garments',
        json={'name': 'Test Garment'},
        content_type='application/json'
    )
    garment_id = json.loads(response.data)['data']['id']

    # Try to set incompatible attributes
    response = client.put(
        f'/api/garments/{garment_id}/attributes',
        json={'attribute_ids': [1, 2]},  # Nightwear and Running
        content_type='application/json'
    )
    assert response.status_code == 409
    data = json.loads(response.data)
    assert data['error']['code'] == 'CONFLICT'
    assert 'incompatible' in data['error']['message'].lower()


def test_state_transition(client):
    """Test valid state transition."""
    # Create a garment in CONCEPT state
    response = client.post(
        '/api/garments',
        json={'name': 'Test Garment', 'lifecycle_state': 'CONCEPT'},
        content_type='application/json'
    )
    garment_id = json.loads(response.data)['data']['id']

    # Transition to DESIGN
    response = client.post(
        f'/api/garments/{garment_id}/transition',
        json={'to_state': 'DESIGN'},
        content_type='application/json'
    )
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['lifecycle_state'] == 'DESIGN'


def test_invalid_state_transition(client):
    """Test invalid state transition."""
    # Create a garment in CONCEPT state
    response = client.post(
        '/api/garments',
        json={'name': 'Test Garment', 'lifecycle_state': 'CONCEPT'},
        content_type='application/json'
    )
    garment_id = json.loads(response.data)['data']['id']

    # Try invalid transition (CONCEPT -> MASS_PRODUCTION)
    response = client.post(
        f'/api/garments/{garment_id}/transition',
        json={'to_state': 'MASS_PRODUCTION'},
        content_type='application/json'
    )
    assert response.status_code == 409
    data = json.loads(response.data)
    assert data['error']['code'] == 'CONFLICT'

