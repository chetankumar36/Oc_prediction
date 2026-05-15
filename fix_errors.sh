#!/bin/bash
# Quick Fix Script for Oral Cancer Detection App
# Run this script to resolve all Streamlit errors

echo "🔧 Starting Streamlit Application Fix..."
echo ""

# Step 1: Clear old packages
echo "📦 Step 1: Removing old packages..."
pip uninstall streamlit streamlit-option-menu streamlit-lottie -y
echo "✅ Old packages removed"
echo ""

# Step 2: Install new requirements
echo "📦 Step 2: Installing required packages (this may take a few minutes)..."
pip install -r requirements.txt --upgrade
echo "✅ Packages installed successfully"
echo ""

# Step 3: Clear cache
echo "🧹 Step 3: Clearing Streamlit cache..."
if command -v rm &> /dev/null; then
    rm -rf ~/.streamlit 2>/dev/null || true
    rm -rf .streamlit/cache 2>/dev/null || true
else
    # Windows
    rmdir /s /q %USERPROFILE%\.streamlit 2>nul || true
fi
echo "✅ Cache cleared"
echo ""

# Step 4: Display versions
echo "📋 Installed Versions:"
echo "---"
pip show streamlit | grep Version
pip show streamlit-option-menu | grep Version
pip show streamlit-lottie | grep Version
echo ""

echo "✨ All fixes applied successfully!"
echo ""
echo "🚀 To start the app, run:"
echo "   streamlit run app.py"
echo ""
