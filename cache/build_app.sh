#!/bin/bash
# Build script for StimuliLauncher PyInstaller app
# This script cleans previous builds and creates a new one

set -e  # Exit on error

echo "=========================================="
echo "Building StimuliLauncher with PyInstaller"
echo "=========================================="

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Detect Python executable
# Try to use the same Python that would run the script
if [ -n "$CONDA_DEFAULT_ENV" ]; then
    # We're in a conda environment
    PYTHON_CMD="python"
    echo "Using conda environment: $CONDA_DEFAULT_ENV"
elif command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "Error: Python not found. Please ensure Python is installed and in your PATH."
    exit 1
fi

# Check if PyInstaller is available
if ! $PYTHON_CMD -m PyInstaller --version &> /dev/null; then
    echo ""
    echo "Error: PyInstaller not found."
    echo "Please install it with: $PYTHON_CMD -m pip install pyinstaller"
    echo "Or if using conda: conda install -c conda-forge pyinstaller"
    exit 1
fi

# Clean previous builds (as recommended to avoid confusion)
echo ""
echo "Cleaning previous builds..."
rm -rf build dist *.spec.bak

# Note: We keep StimuliLauncher.spec as it's our configuration file
# If you want to regenerate it, uncomment the line below and comment out the pyinstaller line
# $PYTHON_CMD -m PyInstaller --name=StimuliLauncher --windowed --onefile run_stim.py

echo ""
echo "Building with PyInstaller..."
echo "Using Python: $PYTHON_CMD"
$PYTHON_CMD -m PyInstaller StimuliLauncher.spec

echo ""
echo "=========================================="
echo "Build complete!"
echo "=========================================="
echo ""
echo "The app should be located at:"
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "  dist/StimuliLauncher.app"
else
    echo "  dist/StimuliLauncher"
fi
echo ""
echo "To test the app, run:"
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "  open dist/StimuliLauncher.app"
else
    echo "  ./dist/StimuliLauncher"
fi
echo ""

