# Fashion PLM System - Design Documentation

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend Layer                        │
│  React + TypeScript + Vite                                  │
│  - GarmentList, GarmentDetail, CreateGarment                │
│  - Auto-refresh, Real-time updates                          │
│  - Edikted-style UI with glassmorphism                      │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP/REST API
┌──────────────────────▼──────────────────────────────────────┐
│                        API Layer                             │
│  Flask Blueprint (api_bp)                                   │
│  - Routes, Request Validation (Pydantic)                    │
│  - Error Handling, Response Formatting                      │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                      Service Layer                           │
│  Business Logic & Orchestration                              │
│  - GarmentService, MaterialService, SupplierService         │
│  - Business Rules Enforcement                               │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                    Repository Layer                          │
│  Data Access Abstraction                                     │
│  - GarmentRepository, MaterialRepository, etc.             │
│  - SQLAlchemy ORM                                            │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                      Database Layer                          │
│  SQLite (SQLAlchemy ORM)                                     │
│  - Garments, Materials, Attributes, Suppliers              │
│  - Supplier Offers, Supplier Progress                       │
└─────────────────────────────────────────────────────────────┘
```

## Domain Model

### Entity Relationship Diagram

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│   Garment   │─────────│   Material   │         │  Attribute  │
│             │◄──┐     │              │         │             │
│ - id        │   │     │ - id         │         │ - id        │
│ - name      │   │     │ - name       │         │ - name      │
│ - state     │   │     └──────────────┘         └─────────────┘
│ - category  │   │
│ - gender    │   │     ┌──────────────┐
│ - size      │   │     │   Supplier   │
│ - color     │   │     │              │
│ - fit       │   │     │ - id         │
│ - length    │   │     │ - name       │
└──────┬──────┘   │     │ - email      │
       │          │     │ - phone      │
       │          │     └──────┬───────┘
       │          │            │
       │          │     ┌──────▼───────┐
       │          │     │SupplierOffer │
       │          │     │              │
       │          │     │ - id         │
       │          │     │ - price      │
       │          │     │ - status     │
       │          │     │ - currency   │
       │          │     └──────────────┘
       │          │
       │          │     ┌──────────────┐
       │          └─────│SupplierProgress│
       │                │              │
       │                │ - id        │
       │                │ - state     │
       │                │ - reason    │
       │                └──────────────┘
       │
       │ (self-reference)
       │
       └───────────────┘
```

### Lifecycle State Machine

```
CONCEPT
   │
   ▼
DESIGN ◄──────────┐
   │              │
   ▼              │
SAMPLE            │
   │              │
   ▼              │
APPROVED          │
   │              │
   ▼              │
MASS_PRODUCTION   │
   │              │
   ▼              │
IN_STORES         │
   │              │
   ▼              │
REBRANDING ───────┘
```

**State Transitions:**
- Forward progression: CONCEPT → DESIGN → SAMPLE → APPROVED → MASS_PRODUCTION → IN_STORES
- Rebranding cycle: IN_STORES → REBRANDING → DESIGN (allows restarting design process)
- No backward transitions except REBRANDING → DESIGN

### Supplier Offer Status Flow

```
DRAFT
  │
  ▼
PENDING
  │
  ▼
SUBMITTED
  │
  ├──► ACCEPTED
  │
  └──► REJECTED
```

### Supplier Production State Flow

```
OFFERED
  │
  ├──► SAMPLING
  │     │
  │     ├──► APPROVED
  │     │     │
  │     │     └──► MASS_PRODUCTION
  │     │           │
  │     │           └──► IN_STORES
  │     │
  │     └──► DROPPED
  │
  └──► DROPPED
```

## Data Flow Diagrams

### Create Garment Flow

```
User Input
    │
    ▼
Frontend (CreateGarment.tsx)
    │
    ▼
API Client (POST /api/garments)
    │
    ▼
API Route (routes.py:create_garment)
    │
    ▼
GarmentService.create_garment()
    │
    ├──► Validate Business Rules
    │
    ▼
GarmentRepository.create()
    │
    ▼
Database (SQLite)
    │
    ▼
Response (Garment JSON)
    │
    ▼
Frontend (Update UI)
```

### State Transition Flow

```
User Clicks "Transition to REBRANDING"
    │
    ▼
Frontend: Show Confirmation Modal
    │
    ├──► User Cancels → Do Nothing
    │
    └──► User Confirms
          │
          ▼
    API Client (POST /api/garments/{id}/transition)
          │
          ▼
    API Route (routes.py:transition_garment)
          │
          ▼
    GarmentService.transition_lifecycle_state()
          │
          ├──► Check Valid Transition (enum.can_transition)
          │
          ├──► Update State
          │
          ▼
    Database Update
          │
          ▼
    Response (Updated Garment)
          │
          ▼
    Frontend: Refresh Data
```

## Component Architecture

### Frontend Component Hierarchy

```
App
├── Header
│   ├── Navigation
│   └── HealthStatus
├── GrainOverlay (Background)
└── Routes
    ├── GarmentList
    │   ├── Search/Filter
    │   ├── Auto-refresh Controls
    │   └── GarmentTable
    │       └── OfferStatusIndicator
    ├── GarmentDetail
    │   ├── GarmentInfo (Editable)
    │   ├── MaterialsSection
    │   │   ├── MaterialTags
    │   │   └── CreateMaterialForm
    │   ├── AttributesSection
    │   │   ├── AttributeTags
    │   │   └── CreateAttributeForm
    │   ├── VariationsSection
    │   ├── SupplierOffersSection
    │   │   ├── OffersTable
    │   │   ├── CreateOfferForm
    │   │   └── CreateSupplierForm
    │   ├── SupplierProgressSection
    │   └── RebrandingModal
    └── CreateGarment
        └── GarmentForm
```

## API Design

### RESTful Endpoint Structure

```
/api
├── /health                          GET     Health check
├── /garments                        GET     List garments
│                                      POST   Create garment
├── /garments/{id}                   GET     Get garment
│                                      PUT    Update garment
│                                      DELETE Delete garment
├── /garments/{id}/transition        POST    Transition state
├── /garments/{id}/variations        POST    Create variation
├── /garments/{id}/materials         PUT     Update materials
├── /garments/{id}/attributes        PUT     Update attributes
├── /garments/{id}/offers            GET     List offers
│                                      POST   Create offer
├── /garments/{id}/supplier-progress GET     List progress
│                                      POST   Create/update progress
├── /materials                       GET     List materials
│                                      POST   Create material
├── /materials/{id}                  GET     Get material
│                                      PUT    Update material
│                                      DELETE Delete material
├── /attributes                      GET     List attributes
│                                      POST   Create attribute
├── /attributes/{id}                  GET     Get attribute
│                                      PUT    Update attribute
│                                      DELETE Delete attribute
├── /suppliers                       GET     List suppliers
│                                      POST   Create supplier
├── /suppliers/{id}                  GET     Get supplier
│                                      PUT    Update supplier
│                                      DELETE Delete supplier
├── /offers/{id}                     PUT     Update offer
│                                      DELETE Delete offer
└── /supplier-progress/{id}/transition POST  Transition progress
```

### Response Format

**Success Response:**
```json
{
  "data": { ... },
  "error": null
}
```

**Error Response:**
```json
{
  "data": null,
  "error": {
    "code": "ERROR_CODE",
    "message": "Error message",
    "details": {}
  }
}
```

## Business Rules Implementation

### Incompatible Attributes Rule

```python
INCOMPATIBLE_PAIRS = {
    ("NIGHTWEAR", "RUNNING"),
    ("NIGHTWEAR", "ACTIVEWEAR"),
    ...
}

def validate_attributes(attribute_names):
    # Check for incompatible pairs
    # Return (is_valid, violations)
```

### Deletion Rule

```python
PROTECTED_STATES = [
    MASS_PRODUCTION,
    IN_STORES,
    REBRANDING
]

def can_delete(lifecycle_state):
    return lifecycle_state not in PROTECTED_STATES
```

### State Transition Rule

```python
TRANSITIONS = {
    CONCEPT: [DESIGN],
    DESIGN: [SAMPLE],
    ...
    IN_STORES: [REBRANDING],
    REBRANDING: [DESIGN]
}

def can_transition(from_state, to_state):
    return to_state in TRANSITIONS.get(from_state, [])
```

## UI/UX Design

### Color Scheme

- **Background**: Warm beige/cream gradients with grain texture
- **Primary**: #3498db (Blue)
- **Success**: #27ae60 (Green)
- **Danger**: #e74c3c (Red)
- **Warning**: #f39c12 (Orange)
- **Neutral**: #95a5a6 (Gray)

### Typography

- **Font Family**: System fonts (-apple-system, Segoe UI, Roboto, etc.)
- **Headings**: 300-500 weight, letter-spacing: -0.02em
- **Body**: 400 weight, line-height: 1.6

### Glassmorphism Effects

- **Cards**: rgba(255, 255, 255, 0.85) with backdrop-filter: blur(10px)
- **Header**: rgba(44, 62, 80, 0.95) with backdrop-filter: blur(10px)
- **Borders**: Subtle rgba(255, 255, 255, 0.5) borders

### Status Indicators

- **Red Circle**: Offers in progress (DRAFT, PENDING, SUBMITTED)
- **Green Circle**: All offers accepted (ignoring REJECTED)
- **Dash**: No offers

## Performance Considerations

### Backend

- **Eager Loading**: Uses `joinedload` for offers in garment list
- **Pagination**: All list endpoints support pagination
- **Database**: SQLite for simplicity (easily migratable to PostgreSQL)

### Frontend

- **Auto-refresh**: Configurable intervals (30s to 1h)
- **Real-time Updates**: 1-second interval for timestamp updates
- **Optimistic Updates**: Immediate UI feedback
- **Lazy Loading**: Components loaded on demand

## Security Considerations

### Current Implementation

- No authentication (as per requirements)
- Input validation via Pydantic schemas
- SQL injection protection via SQLAlchemy ORM
- CORS enabled for development

### Future Enhancements

- JWT authentication
- Role-based access control
- Rate limiting
- Input sanitization
- HTTPS enforcement

## Testing Strategy

### Test Pyramid

```
        ┌─────────────┐
        │  E2E Tests  │  (Future)
        └─────────────┘
       ┌───────────────┐
       │ Integration   │  (API Tests)
       │    Tests      │  74 tests
       └───────────────┘
      ┌─────────────────┐
      │  Unit Tests     │  (Business Rules)
      │                 │  9 tests
      └─────────────────┘
```

### Test Coverage

- **Business Rules**: 100% coverage
- **API Endpoints**: All CRUD operations tested
- **State Transitions**: All valid/invalid transitions tested
- **Error Handling**: 404, 409, 400, 500 errors tested

## Deployment Architecture

### Development

```
┌─────────────┐         ┌─────────────┐
│   Frontend  │────────►│   Backend   │
│  (Vite Dev) │         │  (Flask)    │
│  :3000      │         │  :5000      │
└─────────────┘         └──────┬──────┘
                               │
                          ┌────▼────┐
                          │ SQLite  │
                          │   DB    │
                          └─────────┘
```

### Production (Future)

```
┌─────────────┐         ┌─────────────┐
│   Nginx     │────────►│   Gunicorn  │
│  (Static)  │         │  (Flask)    │
└─────────────┘         └──────┬──────┘
                               │
                          ┌────▼────┐
                          │PostgreSQL│
                          │   DB     │
                          └─────────┘
```

## Database Schema

### Tables

- `garment` - Main garment table
- `material` - Material types
- `attribute` - Attribute types
- `supplier` - Supplier information
- `supplier_offer` - Supplier offers
- `supplier_progress` - Production progress
- `garment_material` - Many-to-many relationship
- `garment_attribute` - Many-to-many relationship

### Key Constraints

- Unique: `material.name`, `attribute.name`
- Foreign Keys: All relationships properly defined
- Enums: Lifecycle states, offer statuses, production states

## Error Handling Strategy

### Error Types

1. **Validation Errors** (400): Invalid input data
2. **Not Found** (404): Resource doesn't exist
3. **Conflict** (409): Business rule violation
4. **Internal Error** (500): Server errors

### Error Response Format

All errors follow consistent format:
```json
{
  "data": null,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable message",
    "details": {}
  }
}
```

## Logging Strategy

### Structured Logging

- Request ID tracking
- Method and path logging
- Response status and duration
- Error logging with context

### Log Levels

- INFO: Request/response logging
- ERROR: Error conditions
- DEBUG: Detailed debugging (development only)

