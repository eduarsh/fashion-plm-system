"""Tests for Supplier Progress API endpoints."""
import json
import pytest

from app import create_app, db
from app.models import Garment, Supplier, SupplierProgress
from app.domain.enums import SupplierProductionState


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


def test_list_progress_empty(client, sample_garment):
    """Test listing progress when none exists."""
    response = client.get(f'/api/garments/{sample_garment["id"]}/supplier-progress')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data'] == []


def test_create_progress(client, sample_garment, sample_supplier):
    """Test creating supplier progress."""
    response = client.post(
        f'/api/garments/{sample_garment["id"]}/supplier-progress',
        json={
            'supplier_id': sample_supplier['id'],
            'state': 'OFFERED',
            'reason': 'Initial offer submitted'
        },
        content_type='application/json'
    )
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['data']['state'] == 'OFFERED'
    assert data['data']['supplier_id'] == sample_supplier['id']
    assert data['data']['reason'] == 'Initial offer submitted'


def test_progress_transition(client, sample_garment, sample_supplier):
    """Test transitioning supplier progress state."""
    # Create progress
    create_response = client.post(
        f'/api/garments/{sample_garment["id"]}/supplier-progress',
        json={
            'supplier_id': sample_supplier['id'],
            'state': 'OFFERED'
        },
        content_type='application/json'
    )
    progress_id = json.loads(create_response.data)['data']['id']
    
    # Transition to SAMPLING
    response = client.post(
        f'/api/supplier-progress/{progress_id}/transition',
        json={
            'to_state': 'SAMPLING',
            'reason': 'Sample requested'
        },
        content_type='application/json'
    )
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['state'] == 'SAMPLING'
    assert data['data']['reason'] == 'Sample requested'


def test_progress_transition_invalid(client, sample_garment, sample_supplier):
    """Test invalid progress state transition."""
    # Create progress
    create_response = client.post(
        f'/api/garments/{sample_garment["id"]}/supplier-progress',
        json={
            'supplier_id': sample_supplier['id'],
            'state': 'OFFERED'
        },
        content_type='application/json'
    )
    progress_id = json.loads(create_response.data)['data']['id']
    
    # Try invalid transition (OFFERED -> MASS_PRODUCTION)
    response = client.post(
        f'/api/supplier-progress/{progress_id}/transition',
        json={
            'to_state': 'MASS_PRODUCTION',
            'reason': 'Invalid transition'
        },
        content_type='application/json'
    )
    assert response.status_code == 409
    data = json.loads(response.data)
    assert data['error']['code'] == 'CONFLICT'


def test_progress_transition_not_found(client):
    """Test transitioning non-existent progress."""
    response = client.post(
        '/api/supplier-progress/999/transition',
        json={'to_state': 'SAMPLING'},
        content_type='application/json'
    )
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']['code'] == 'NOT_FOUND'


def test_progress_dropped_state(client, sample_garment, sample_supplier):
    """Test dropping supplier progress."""
    # Create progress
    create_response = client.post(
        f'/api/garments/{sample_garment["id"]}/supplier-progress',
        json={
            'supplier_id': sample_supplier['id'],
            'state': 'SAMPLING'
        },
        content_type='application/json'
    )
    progress_id = json.loads(create_response.data)['data']['id']
    
    # Drop it
    response = client.post(
        f'/api/supplier-progress/{progress_id}/transition',
        json={
            'to_state': 'DROPPED',
            'reason': 'Quality issues'
        },
        content_type='application/json'
    )
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['state'] == 'DROPPED'


def test_list_progress_for_garment(client, sample_garment):
    """Test listing progress for a specific garment."""
    # Create multiple suppliers
    suppliers = []
    for i in range(2):
        supplier_response = client.post(
            '/api/suppliers',
            json={'name': f'Supplier {i}'},
            content_type='application/json'
        )
        suppliers.append(json.loads(supplier_response.data)['data'])
    
    # Create progress records for different suppliers
    for supplier in suppliers:
        client.post(
            f'/api/garments/{sample_garment["id"]}/supplier-progress',
            json={
                'supplier_id': supplier['id'],
                'state': 'OFFERED'
            },
            content_type='application/json'
        )
    
    # List progress
    response = client.get(f'/api/garments/{sample_garment["id"]}/supplier-progress')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data['data']) == 2

