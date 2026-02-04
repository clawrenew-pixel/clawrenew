#!/bin/bash
set -e

echo "🐾 Installing ClawRenew..."

# Create necessary directories
mkdir -p ~/.clawnch/skills/clawrenew/logs
mkdir -p ~/.clawnch/skills/clawrenew/data

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Install dependencies
pip install -q numpy pandas scikit-learn aiohttp

# Register skill with Clawnch
clawnch skill register \
  --name=clawrenew \
  --entry-point=src/clawrenew_skill.py \
  --config=config/defaults.json

# Initialize database
clawnch skill exec clawrenew -- init_database

echo ""
echo "✅ ClawRenew installed successfully!"
echo ""
echo "Next steps:"
echo "  1. Configure: clawnch skill edit clawrenew"
echo "  2. Set treasury: Add your ZOID treasury address"
echo "  3. Enable: clawnch skill enable clawrenew"
echo ""
echo "Get ZOID: https://clawn.ch/zoid"
