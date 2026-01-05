#!/bin/bash

# Check if .venv exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate venv
source .venv/bin/activate

# Install requirements if not already installed
if ! pip list | grep -q hyperliquid; then
    echo "Installing requirements..."
    pip install -r requirements.txt
fi

# Run the main script
python main.py

# Deactivate (optional, since script ends)
deactivate