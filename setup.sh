#!/bin/bash

# Face Tracker Setup Script
# This script automates the setup process

echo "=========================================="
echo "Face Tracking System - Setup Script"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Check if Python 3.8+
required_version="3.8"
if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" = "$required_version" ]; then 
    echo "✓ Python version is compatible"
else
    echo "✗ Python 3.8+ is required"
    exit 1
fi

echo ""
echo "Creating virtual environment..."
python3 -m venv venv

echo ""
echo "Activating virtual environment..."
source venv/bin/activate

echo ""
echo "Upgrading pip..."
pip install --upgrade pip

echo ""
echo "Installing dependencies with NumPy constraint..."
echo "numpy==1.24.3" > constraints.txt
pip install -r requirements.txt -c constraints.txt

echo ""
echo "Creating directory structure..."
mkdir -p logs/entries
mkdir -p output

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Download the test video and save as 'video.mp4'"
echo "2. Activate the virtual environment: source venv/bin/activate"
echo "3. Run the system: python main.py"
echo ""
echo "For RTSP stream: python main.py --video rtsp://your-stream-url"
echo ""