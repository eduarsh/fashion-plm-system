# Quick Start Guide

## Prerequisites
- Python 3.9+
- Node.js 18+
- npm or yarn

## Backend Setup (5 minutes)

```bash
cd backend

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database (first time only)
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

# Seed database with demo data
python scripts/seed.py

# Run the server
python run.py
```

Backend will be running at `http://localhost:5000`

## Frontend Setup (2 minutes)

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend will be running at `http://localhost:3000`

## Verify Installation

1. Open `http://localhost:3000` in your browser
2. You should see the Garments list page
3. Click on a garment to view details
4. Try creating a new garment, updating attributes, etc.

## Test the API

```bash
# Health check
curl http://localhost:5000/api/health

# List garments
curl http://localhost:5000/api/garments

# Get OpenAPI spec
curl http://localhost:5000/api/openapi.json
```

## Run Tests

```bash
cd backend
source venv/bin/activate  # If not already activated
pytest
```

Expected output: **74 tests passed**

For verbose output:
```bash
pytest -v
```

## Key Features to Try

### Garment Management
1. **Create a garment** with properties (Category, Gender, Size, Color, Fit, Length)
2. **Transition states** - Try the full lifecycle including REBRANDING
3. **Create variations** - Base garments can have variations
4. **Manage materials and attributes** - Create, edit, delete inline

### Supplier Management
1. **Create suppliers** - Add new suppliers from the offer form
2. **Create offers** - Add supplier offers with different statuses (PENDING, ACCEPTED, etc.)
3. **Edit/Delete offers** - Hover over offers to see edit/delete options
4. **Track progress** - Monitor supplier production progress

### UI Features
1. **Auto-refresh** - Configure refresh interval (30s, 1m, 5m, 10m, 1h)
2. **Real-time updates** - Watch "Last updated" timestamp update in real-time
3. **Status indicators** - See supplier offer status at a glance (red/green indicators)
4. **REBRANDING confirmation** - Try transitioning to REBRANDING to see confirmation modal

## Common Issues

### Database migration errors
If you get migration errors, you can reset the database:
```bash
rm instance/fashion_plm.db
flask db upgrade
python scripts/seed.py
```

### Port already in use
Change the port in `run.py` (backend) or `vite.config.ts` (frontend)

### CORS errors
Make sure the backend is running and Flask-CORS is installed

