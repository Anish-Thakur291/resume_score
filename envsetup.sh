#!/bin/bash

set -e

echo "Setting up Python environment..."

python3 -m venv venv

source venv/bin/activate

python -m pip install --upgrade pip

if [ -f requirements.txt ]; then
    pip install -r requirements.txt
fi

echo "Environment setup completed."