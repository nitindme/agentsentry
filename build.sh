#!/bin/bash
# Build Script for AgentSentry
# This script sets up a clean environment and builds the package

set -e  # Exit on error

echo "🛡️  AgentSentry - Build Script"
echo "================================"
echo

# Clean old build artifacts
echo "🧹 Cleaning old build artifacts..."
rm -rf dist/ build/ *.egg-info/ .eggs/
find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
find . -name '*.pyc' -delete 2>/dev/null || true
echo "   ✅ Cleaned"
echo

# Create virtual environment if it doesn't exist
if [ ! -d "build_env" ]; then
    echo "🐍 Creating virtual environment..."
    python3 -m venv build_env
    echo "   ✅ Created build_env/"
else
    echo "✅ Using existing build_env/"
fi
echo

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source build_env/bin/activate
echo "   ✅ Activated"
echo

# Upgrade pip
echo "📦 Upgrading pip..."
python -m pip install --upgrade pip --quiet
echo "   ✅ Upgraded"
echo

# Install build tools
echo "🔧 Installing build tools..."
pip install --upgrade build twine --quiet
echo "   ✅ Installed build and twine"
echo

# Run validation (if script exists)
if [ -f "validate_package.py" ]; then
    echo "🔍 Running pre-build validation..."
    python validate_package.py || {
        echo "❌ Validation failed. Fix issues before building."
        deactivate
        exit 1
    }
    echo
fi

# Build the package
echo "📦 Building package..."
python -m build
echo "   ✅ Built"
echo

# Check what was created
echo "📊 Build artifacts:"
ls -lh dist/
echo

# Verify the package
echo "🔍 Verifying package contents..."
echo
echo "Source distribution contents:"
tar -tzf dist/*.tar.gz | head -20
echo "   ... (showing first 20 files)"
echo

# Check the wheel
echo "Wheel file info:"
unzip -l dist/*.whl | head -20
echo "   ... (showing first 20 files)"
echo

echo "================================"
echo "✅ BUILD COMPLETE!"
echo
echo "Next steps:"
echo "  1. Test locally:"
echo "     pip install dist/*.whl"
echo
echo "  2. Upload to TestPyPI:"
echo "     python -m twine upload --repository testpypi dist/*"
echo
echo "  3. Upload to PyPI:"
echo "     python -m twine upload dist/*"
echo
echo "Environment:"
echo "  To activate: source build_env/bin/activate"
echo "  To deactivate: deactivate"
echo "  To clean: rm -rf build_env/"
echo

# Keep environment activated
echo "📌 Build environment is still active."
echo "   Run 'deactivate' when done."
