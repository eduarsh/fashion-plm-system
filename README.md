# Fashion Product Lifecycle Management (PLM) System

A full-stack application for managing garment development from concept through production stages, with supplier management and business rule enforcement.

## Architecture

The application follows a clean architecture pattern with clear separation of concerns:

### Backend Structure

```
backend/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── config.py            # Configuration
│   ├── domain/              # Domain layer
│   │   ├── enums.py         # State enums
│   │   └── business_rules.py # Business logic rules
│   ├── db/                  # Database layer
│   │   └── models.py        # SQLAlchemy models
│   ├── repositories/        # Data access layer
│   │   ├── garment_repository.py
│   │   ├── material_repository.py
│   │   ├── attribute_repository.py
│   │   └── supplier_repository.py
│   ├── services/            # Business logic layer
│   │   ├── garment_service.py
│   │   ├── material_service.py
│   │   └── supplier_service.py
│   └── api/                 # API layer
│       ├── routes.py        # Route handlers
│       ├── schemas.py       # Pydantic schemas
│       ├── errors.py        # Error handlers
│       └── openapi.py       # OpenAPI documentation
├── migrations/              # Alembic migrations
├── scripts/
│   └── seed.py             # Database seeding script
├── tests/                   # Test suite
├── requirements.txt
└── run.py                   # Application entry point
```

### Frontend Structure

```
frontend/
├── src/
│   ├── api/                 # API client
│   │   └── client.ts
│   ├── pages/               # React pages
│   │   ├── GarmentList.tsx
│   │   └── GarmentDetail.tsx
│   ├── App.tsx
│   └── main.tsx
├── package.json
└── vite.config.ts
```

## Features

### Domain Model

- **Garments**: Core entity with lifecycle states (CONCEPT → DESIGN → SAMPLE → APPROVED → MASS_PRODUCTION → IN_STORES → REBRANDING → DESIGN)
  - Properties: Category, Gender, Size, Color, Fit, Length
  - Can have variations that inherit materials/attributes from base garment
  - Supplier offer status indicators (in_progress, all_accepted)
- **Materials**: Fabric types (cotton, denim, lycra, etc.) - CRUD operations
- **Attributes**: Garment characteristics (sleeve type, neck type, category) - CRUD operations
- **Suppliers**: Manufacturing partners - CRUD operations
- **Supplier Offers**: Pricing and terms from suppliers with status (DRAFT, PENDING, SUBMITTED, ACCEPTED, REJECTED)
- **Supplier Progress**: Tracking supplier journey through production states (OFFERED → SAMPLING → APPROVED → MASS_PRODUCTION → IN_STORES)

### Business Rules

1. **Incompatible Attributes**: Prevents conflicting attribute combinations (e.g., NIGHTWEAR cannot be combined with RUNNING/ACTIVEWEAR)
2. **Deletion Restrictions**: Garments in MASS_PRODUCTION, IN_STORES, or REBRANDING cannot be deleted
3. **State Transitions**: Enforces valid lifecycle state transitions
   - Forward progression: CONCEPT → DESIGN → SAMPLE → APPROVED → MASS_PRODUCTION → IN_STORES
   - Rebranding cycle: IN_STORES → REBRANDING → DESIGN (allows restarting design process)
4. **Variations**: Garments can have variations that inherit materials/attributes from base garment
5. **Supplier Offer Status**: Tracks offer lifecycle (DRAFT → PENDING → SUBMITTED → ACCEPTED/REJECTED)
6. **Supplier Progress States**: Enforces valid production state transitions with DROPPED option

## Setup Instructions

### Prerequisites

- Python 3.9+
- Node.js 18+
- npm or yarn

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Initialize the database:
```bash
# Create migrations directory if needed
flask db init  # Only needed first time

# Create initial migration
flask db migrate -m "Initial migration"

# Apply migrations
flask db upgrade
```

5. Seed the database with demo data:
```bash
python scripts/seed.py
```

6. Run the development server:
```bash
python run.py
```

The API will be available at `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## API Endpoints

### Garments

- `GET /api/garments` - List garments (with filtering and pagination)
- `POST /api/garments` - Create a new garment
- `GET /api/garments/{id}` - Get garment details
- `PUT /api/garments/{id}` - Update garment
- `DELETE /api/garments/{id}` - Delete garment (restricted by lifecycle state)
- `POST /api/garments/{id}/transition` - Transition lifecycle state
- `POST /api/garments/{id}/variations` - Create a variation
- `PUT /api/garments/{id}/materials` - Update garment materials
- `PUT /api/garments/{id}/attributes` - Update garment attributes

### Materials

- `GET /api/materials` - List materials
- `POST /api/materials` - Create material
- `GET /api/materials/{id}` - Get material
- `PUT /api/materials/{id}` - Update material
- `DELETE /api/materials/{id}` - Delete material

### Attributes

- `GET /api/attributes` - List attributes
- `POST /api/attributes` - Create attribute
- `GET /api/attributes/{id}` - Get attribute
- `PUT /api/attributes/{id}` - Update attribute
- `DELETE /api/attributes/{id}` - Delete attribute

### Suppliers

- `GET /api/suppliers` - List suppliers
- `POST /api/suppliers` - Create supplier
- `GET /api/suppliers/{id}` - Get supplier
- `PUT /api/suppliers/{id}` - Update supplier
- `DELETE /api/suppliers/{id}` - Delete supplier

### Offers

- `GET /api/garments/{id}/offers` - List offers for a garment
- `POST /api/garments/{id}/offers` - Create an offer
- `PUT /api/offers/{id}` - Update an offer
- `DELETE /api/offers/{id}` - Delete an offer

### Supplier Progress

- `GET /api/garments/{id}/supplier-progress` - List progress records
- `POST /api/garments/{id}/supplier-progress` - Create/update progress
- `POST /api/supplier-progress/{id}/transition` - Transition progress state

### Documentation

- `GET /api/docs` - OpenAPI specification
- `GET /api/openapi.json` - OpenAPI JSON

## Example API Calls

### Create a garment

```bash
curl -X POST http://localhost:5000/api/garments \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Summer T-Shirt",
    "description": "Lightweight cotton t-shirt",
    "lifecycle_state": "CONCEPT"
  }'
```

### Transition garment state

```bash
curl -X POST http://localhost:5000/api/garments/1/transition \
  -H "Content-Type: application/json" \
  -d '{
    "to_state": "DESIGN"
  }'
```

### Create a variation

```bash
curl -X POST http://localhost:5000/api/garments/1/variations \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Summer T-Shirt - V-Neck",
    "description": "V-neck variation"
  }'
```

### Update garment attributes

```bash
curl -X PUT http://localhost:5000/api/garments/1/attributes \
  -H "Content-Type: application/json" \
  -d '{
    "attribute_ids": [1, 2, 3]
  }'
```

## Testing

Run the test suite:

```bash
cd backend
pytest
```

Or with verbose output:

```bash
pytest -v
```

### Test Coverage

The test suite includes **74 comprehensive tests** covering:

#### Business Rules (9 tests)
- Incompatible attributes validation
- Deletion restrictions for all protected states (MASS_PRODUCTION, IN_STORES, REBRANDING)
- Case-insensitive attribute validation

#### Garments API (15+ tests)
- CRUD operations
- State transitions (including REBRANDING cycle)
- Garment properties (category, gender, size, color, fit, length)
- Materials and attributes relationships
- Variations creation
- Filtering and pagination
- Offer status indicators

#### Materials API (10 tests)
- List, create, get, update, delete operations
- Pagination
- Validation

#### Attributes API (10 tests)
- List, create, get, update, delete operations
- Pagination
- Validation

#### Suppliers API (11 tests)
- List, create, get, update, delete operations
- Pagination
- Validation
- Optional contact information

#### Supplier Offers API (9 tests)
- Create offers with all statuses (DRAFT, PENDING, SUBMITTED, ACCEPTED, REJECTED)
- Update and delete offers
- List offers for garments
- Status validation

#### Supplier Progress API (6 tests)
- Create progress records
- State transitions
- Invalid transition prevention
- DROPPED state handling
- List progress for garments

#### Health & Error Handling
- Health check endpoint
- Error responses
- Not found handling

## Technology Stack

### Backend
- **Flask**: Web framework
- **SQLAlchemy**: ORM
- **Alembic**: Database migrations
- **Pydantic**: Request/response validation
- **SQLite**: Database (can be easily switched to PostgreSQL)
- **pytest**: Testing framework

### Frontend
- **React 18**: UI framework
- **TypeScript**: Type safety
- **Vite**: Build tool and dev server
- **React Router**: Routing
- **Axios**: HTTP client
- **CSS Gradients & Glassmorphism**: Edikted-style background with grain texture
- **Auto-refresh**: Configurable data refresh intervals (30s, 1m, 5m, 10m, 1h)
- **Real-time Updates**: Live "Last updated" timestamps

## Design Decisions

### Architecture
- **Clean Architecture**: Separation of domain, services, repositories, and API layers
- **Dependency Injection**: Services receive repositories via constructor (lightweight DI)
- **Repository Pattern**: Abstracts data access for testability

### Business Rules
- **Rule Engine**: Centralized business rules in `domain/business_rules.py`
- **State Machine**: Enforced state transitions via enum methods
- **Validation**: Pydantic schemas for request validation, business rules for domain validation

### API Design
- **RESTful**: Standard HTTP methods and status codes
- **Consistent Response Format**: `{data: ..., error: null}` or `{data: null, error: {...}}`
- **Pagination**: All list endpoints support pagination
- **Error Handling**: Global error handlers with appropriate status codes

### Database
- **SQLite**: Chosen for simplicity and zero-configuration
- **Migrations**: Alembic for version-controlled schema changes
- **Relationships**: Many-to-many for garment-materials and garment-attributes

## Assumptions and Trade-offs

### Assumptions
- No authentication required (as per requirements)
- Single-tenant application
- Business rules are relatively static (hardcoded incompatible pairs for MVP)
- State transitions are forward-only (no rollback)

### Trade-offs
- **SQLite vs PostgreSQL**: SQLite chosen for simplicity; easy to migrate if needed
- **No caching**: Simple in-memory operations; can add Redis if needed
- **Minimal UI**: Focus on functionality over aesthetics
- **Hardcoded rules**: Incompatible attributes are hardcoded; could be database-driven for production

## Recent Features

### Backend
- ✅ REBRANDING lifecycle state (allows restarting design process from IN_STORES)
- ✅ Garment properties: Category, Gender, Size, Color, Fit, Length
- ✅ Supplier offer status: PENDING added to status enum
- ✅ Supplier offer management: Edit and delete operations
- ✅ Offer status indicators in garment list (in_progress, all_accepted)
- ✅ Comprehensive test suite (74 tests)

### Frontend
- ✅ Materials and Attributes CRUD operations (create, edit, delete)
- ✅ Supplier creation from offer form
- ✅ Supplier offer management (edit, delete with hover tooltips)
- ✅ REBRANDING state transition with confirmation modal
- ✅ Configurable auto-refresh intervals (30s, 1m, 5m, 10m, 1h)
- ✅ Real-time "Last updated" timestamps
- ✅ Edikted-style background with gradients and grain texture
- ✅ Glassmorphism UI effects
- ✅ Supplier offer status indicators (red/green) in main list

## Future Enhancements

- Authentication and authorization
- Advanced search and filtering
- Export/import functionality
- Audit logging
- Real-time notifications (WebSocket)
- File uploads for garment images
- Advanced reporting and analytics
- Multi-tenant support
- Caching layer (Redis)
- Background job processing
- Material/Attribute duplicate name handling
- Bulk operations

## License

This project is provided as-is for demonstration purposes.

