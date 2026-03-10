#!/bin/bash

# MiniDrive Quick Setup Script for Linux/macOS

echo "============================================"
echo "    MiniDrive Quick Setup Script"
echo "============================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "[1/6] Checking Python installation..."
python3 --version
echo ""

echo "[2/6] Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Virtual environment created successfully"
else
    echo "Virtual environment already exists"
fi
echo ""

echo "[3/6] Activating virtual environment..."
source venv/bin/activate
echo ""

echo "[4/6] Installing dependencies..."
pip install -r requirements.txt
echo ""

echo "[5/6] Checking for .env file..."
if [ ! -f ".env" ]; then
    echo "Creating .env from template..."
    cp .env.example .env
    echo ""
    echo "============================================"
    echo "IMPORTANT: Please edit .env file and add your AWS credentials!"
    echo "============================================"
    echo ""
    read -p "Press enter to continue after editing .env..."
else
    echo ".env file already exists"
fi
echo ""

echo "[6/6] Testing AWS connectivity..."
python test_aws.py
echo ""

echo "============================================"
echo "Setup complete!"
echo "============================================"
echo ""
echo "To run the application:"
echo "  1. Ensure .env is configured with AWS credentials"
echo "  2. Activate venv: source venv/bin/activate"
echo "  3. Run: python app.py"
echo "  4. Open browser: http://localhost:5000"
echo ""
