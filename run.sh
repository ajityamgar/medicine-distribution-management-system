#!/bin/bash

echo "================================================"
echo "Medicine Distributor Management System"
echo "================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo "Python version: $(python3 --version)"
echo ""

# Check if dependencies are installed
echo "Checking dependencies..."
python3 -c "import flask" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Installing dependencies..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "Error: Failed to install dependencies"
        echo "Please install manually: pip3 install -r requirements.txt"
        exit 1
    fi
    echo "Dependencies installed successfully!"
else
    echo "Dependencies already installed!"
fi

echo ""
echo "================================================"
echo "Starting server..."
echo "================================================"
echo ""
echo "Access the application at: http://localhost:5000"
echo ""
echo "Default Admin Login:"
echo "  Email: admin@medidist.com"
echo "  Password: admin123"
echo ""
echo "Press Ctrl+C to stop the server"
echo "================================================"
echo ""

# Run the application
python3 app.py
