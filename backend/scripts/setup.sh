#!/bin/bash
# Setup script for Fashion PLM backend

set -e

echo "Setting up Fashion PLM Backend..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Initialize database
echo "Initializing database..."
flask db init || echo "Migrations already initialized"

# Create migrations
echo "Creating migrations..."
flask db migrate -m "Initial migration" || echo "Migrations may already exist"

# Apply migrations
echo "Applying migrations..."
flask db upgrade

# Seed database
echo "Seeding database..."
python scripts/seed.py

echo "Setup complete!"
echo "To run the server: python run.py"

