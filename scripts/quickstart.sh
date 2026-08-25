#!/bin/bash
# Quick Start Script for ICU/PyICU Integration
# Runs complete setup and validation

set -e

echo "=================================="
echo "ICU/PyICU Integration Quick Start"
echo "=================================="
echo ""

# Check prerequisites
echo "Checking prerequisites..."
if ! command -v docker &> /dev/null; then
    echo "✗ Docker not found. Please install Docker Desktop."
    exit 1
fi
echo "✓ Docker found"

if ! command -v docker-compose &> /dev/null; then
    echo "✗ docker-compose not found. Please install Docker Desktop."
    exit 1
fi
echo "✓ docker-compose found"

echo ""
echo "Building Docker image..."
docker build -f Dockerfile.backend -t transliteration:icu-backend . || exit 1
echo "✓ Image built successfully"

echo ""
echo "Starting services..."
docker-compose up -d || exit 1
echo "✓ Services started"

echo ""
echo "Waiting for backend to be ready..."
sleep 5

echo ""
echo "Verifying PyICU installation..."
if docker-compose exec backend python -c "import icu; print(f'✓ PyICU {icu.VERSION}, ICU {icu.ICU_VERSION}')"; then
    echo "✓ PyICU is working"
else
    echo "✗ PyICU installation failed"
    exit 1
fi

echo ""
echo "Discovering available transliterators..."
docker-compose exec backend python discover_icu_transliterators.py | head -20

echo ""
echo "Running validation tests..."
docker-compose exec backend python validate_icu_transliteration.py | tail -20

echo ""
echo "Testing API endpoints..."
docker-compose exec backend python test_api_endpoints.py | tail -15

echo ""
echo "✓ Setup Complete!"
echo ""
echo "Next steps:"
echo "  1. Open http://localhost:3000 in your browser"
echo "  2. Select 'ICU / PyICU' from the provider dropdown"
echo "  3. Choose a language (e.g., Japanese)"
echo "  4. Click 'Apply' to transliterate the page"
echo ""
echo "To stop services: docker-compose down"
echo "To view logs: docker-compose logs -f backend"
echo ""
