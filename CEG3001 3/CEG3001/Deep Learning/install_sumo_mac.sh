#!/bin/bash
# Traffic Management System - SUMO Installation Script for macOS

echo "=================================================="
echo "Installing SUMO (Simulation of Urban Mobility)"
echo "=================================================="

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "❌ Homebrew not found. Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
else
    echo "✓ Homebrew found"
fi

# Install SUMO
echo ""
echo "Installing SUMO via Homebrew..."
brew install sumo

# Verify installation
echo ""
echo "Verifying SUMO installation..."
if command -v sumo &> /dev/null; then
    SUMO_VERSION=$(sumo --version 2>&1 | head -n 1)
    echo "✅ SUMO installed successfully!"
    echo "Version: $SUMO_VERSION"
else
    echo "❌ Installation failed. Please check Homebrew logs."
    exit 1
fi

echo ""
echo "=================================================="
echo "✅ Setup complete! You can now run:"
echo "   python run_model.py baseline --episodes 5"
echo "=================================================="
