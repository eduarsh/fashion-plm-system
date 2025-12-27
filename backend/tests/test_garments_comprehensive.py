"""Comprehensive tests for Garments API endpoints."""
import json
import pytest

from app import create_app, db
from app.models import Garment, Material, Attribute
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


@pytest.fixture
def sample_materials(client):
    """Create sample materials for testing."""
    materials = []
    for name in ['Cotton', 'Denim', 'Wool']:
        response = client.post(
            '/api/materials',
            json={'name': name},
            content_type='application/json'
        )
        materials.append(json.loads(response.data)['data'])
    return materials


@pytest.fixture
def sample_attributes(client):
    """Create sample attributes for testing."""
    attributes = []
    for name in ['Long Sleeve', 'Crew Neck', 'Casual']:
        response = client.post(
            '/api/attributes',
            json={'name': name},
            content_type='application/json'
        )
        attributes.append(json.loads(response.data)['data'])
    return attributes


def test_create_garment_with_properties(client):
    """Test creating a garment with all new properties."""
    response = client.post(
        '/api/garments',
        json={
            'name': 'Ski Pants',
            'description': 'Waterproof ski pants',
            'category': 'Bottom',
            'gender': 'Unisex',
            'size': 'M',
            'color': 'Black',
            'fit': 'Regular',
            'length': 'Long'
        },
        content_type='application/json'
    )
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['data']['name'] == 'Ski Pants'
    assert data['data']['category'] == 'Bottom'
    assert data['data']['gender'] == 'Unisex'
    assert data['data']['size'] == 'M'
    assert data['data']['color'] == 'Black'
    assert data['data']['fit'] == 'Regular'
    assert data['data']['length'] == 'Long'


def test_update_garment_properties(client):
    """Test updating garment properties."""
    # Create garment
    create_response = client.post(
        '/api/garments',
        json={'name': 'Test Garment'},
        content_type='application/json'
    )
    garment_id = json.loads(create_response.data)['data']['id']
    
    # Update properties
    response = client.put(
        f'/api/garments/{garment_id}',
        json={
            'name': 'Updated Garment',
            'category': 'Top',
            'gender': 'Women',
            'size': 'S',
            'color': 'Red'
        },
        content_type='application/json'
    )
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['name'] == 'Updated Garment'
    assert data['data']['category'] == 'Top'
    assert data['data']['gender'] == 'Women'
    assert data['data']['size'] == 'S'
    assert data['data']['color'] == 'Red'


def test_list_garments_with_filtering(client):
    """Test listing garments with filters."""
    # Create garments in different states
    client.post('/api/garments', json={'name': 'Garment 1', 'lifecycle_state': 'CONCEPT'})
    client.post('/api/garments', json={'name': 'Garment 2', 'lifecycle_state': 'DESIGN'})
    client.post('/api/garments', json={'name': 'Garment 3', 'lifecycle_state': 'CONCEPT'})
    
    # Filter by state
    response = client.get('/api/garments?lifecycle_state=CONCEPT')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['total'] == 2
    assert all(item['lifecycle_state'] == 'CONCEPT' for item in data['data']['items'])
    
    # Search by name
    response = client.get('/api/garments?search=Garment 1')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['total'] == 1
    assert data['data']['items'][0]['name'] == 'Garment 1'


def test_list_garments_pagination(client):
    """Test garments list pagination."""
    # Create multiple garments
    for i in range(25):
        client.post(
            '/api/garments',
            json={'name': f'Garment {i}'},
            content_type='application/json'
        )
    
    # Test pagination
    response = client.get('/api/garments?page=1&page_size=10')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data['data']['items']) == 10
    assert data['data']['total'] == 25
    assert data['data']['page'] == 1
    assert data['data']['page_size'] == 10


def test_garment_materials_relationship(client, sample_materials):
    """Test garment-materials relationship."""
    # Create garment
    create_response = client.post(
        '/api/garments',
        json={'name': 'Test Garment'},
        content_type='application/json'
    )
    garment_id = json.loads(create_response.data)['data']['id']
    
    # Add materials
    material_ids = [m['id'] for m in sample_materials[:2]]
    response = client.put(
        f'/api/garments/{garment_id}/materials',
        json={'material_ids': material_ids},
        content_type='application/json'
    )
    assert response.status_code == 200
    
    # Verify materials are attached
    get_response = client.get(f'/api/garments/{garment_id}')
    data = json.loads(get_response.data)
    assert len(data['data']['materials']) == 2


def test_garment_attributes_relationship(client, sample_attributes):
    """Test garment-attributes relationship."""
    # Create garment
    create_response = client.post(
        '/api/garments',
        json={'name': 'Test Garment'},
        content_type='application/json'
    )
    garment_id = json.loads(create_response.data)['data']['id']
    
    # Add attributes
    attribute_ids = [a['id'] for a in sample_attributes[:2]]
    response = client.put(
        f'/api/garments/{garment_id}/attributes',
        json={'attribute_ids': attribute_ids},
        content_type='application/json'
    )
    assert response.status_code == 200
    
    # Verify attributes are attached
    get_response = client.get(f'/api/garments/{garment_id}')
    data = json.loads(get_response.data)
    assert len(data['data']['attributes']) == 2


def test_create_variation(client):
    """Test creating a garment variation."""
    # Create base garment
    base_response = client.post(
        '/api/garments',
        json={'name': 'Base Garment'},
        content_type='application/json'
    )
    base_id = json.loads(base_response.data)['data']['id']
    
    # Create variation
    response = client.post(
        f'/api/garments/{base_id}/variations',
        json={
            'name': 'Variation 1',
            'description': 'First variation'
        },
        content_type='application/json'
    )
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['data']['name'] == 'Variation 1'
    assert data['data']['base_garment_id'] == base_id


def test_rebranding_state_transition(client):
    """Test REBRANDING state transition."""
    # Create garment and transition to IN_STORES
    create_response = client.post(
        '/api/garments',
        json={'name': 'Test Garment', 'lifecycle_state': 'CONCEPT'},
        content_type='application/json'
    )
    garment_id = json.loads(create_response.data)['data']['id']
    
    # Transition through states to IN_STORES
    transitions = ['DESIGN', 'SAMPLE', 'APPROVED', 'MASS_PRODUCTION', 'IN_STORES']
    for state in transitions:
        response = client.post(
            f'/api/garments/{garment_id}/transition',
            json={'to_state': state},
            content_type='application/json'
        )
        assert response.status_code == 200
    
    # Transition to REBRANDING
    response = client.post(
        f'/api/garments/{garment_id}/transition',
        json={'to_state': 'REBRANDING'},
        content_type='application/json'
    )
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['lifecycle_state'] == 'REBRANDING'
    
    # Transition from REBRANDING to DESIGN
    response = client.post(
        f'/api/garments/{garment_id}/transition',
        json={'to_state': 'DESIGN'},
        content_type='application/json'
    )
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['lifecycle_state'] == 'DESIGN'


def test_garment_offer_status(client):
    """Test garment offer status in list response."""
    # Create garment
    create_response = client.post(
        '/api/garments',
        json={'name': 'Test Garment'},
        content_type='application/json'
    )
    garment_id = json.loads(create_response.data)['data']['id']
    
    # List garments and check offer_status field
    response = client.get('/api/garments')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'offer_status' in data['data']['items'][0]
    # No offers yet, so should be None
    assert data['data']['items'][0]['offer_status'] is None


def test_delete_garment_rebranding_restriction(client):
    """Test that garments in REBRANDING cannot be deleted."""
    # Create and transition to REBRANDING
    with client.application.app_context():
        garment = Garment(
            name='Rebranding Garment',
            lifecycle_state=GarmentLifecycleState.REBRANDING
        )
        db.session.add(garment)
        db.session.commit()
        garment_id = garment.id
    
    # Try to delete
    response = client.delete(f'/api/garments/{garment_id}')
    assert response.status_code == 409
    data = json.loads(response.data)
    assert data['error']['code'] == 'CONFLICT'
    assert 'REBRANDING' in data['error']['message']

