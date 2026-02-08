#!/bin/bash
# Install playwright-stealth to bypass Cloudflare

echo "Installing Cloudflare bypass tools..."
pip install playwright-stealth

echo ""
echo "Installation complete!"
echo ""
echo "Next step: Run the updated debug script:"
echo "  python debug_1337x_stealth.py"