#!/bin/bash

# Ensure we are in the script's directory
cd "$(dirname "$0")"

# Set PYTHONPATH to include the current directory so imports like 'from synthai.backend...' work
export PYTHONPATH=$PYTHONPATH:$(pwd)/..

echo "Starting HypoAI Dashboard..."
echo "Access at http://localhost:8501"

streamlit run frontend/dashboard.py
