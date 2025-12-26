#!/bin/bash
# Quick run script for Embedded Dev TUI

cd "$(dirname "$0")"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
source venv/bin/activate

# Install/update dependencies
pip install -q -e .

# Run the app
python -m embeddeddev "$@"
