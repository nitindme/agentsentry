# 🚀 Quick Start: Publishing AgentSentry to PyPI

This is the TL;DR version. For detailed instructions, see [PUBLISHING.md](PUBLISHING.md).

## Prerequisites

```bash
pip install --upgrade build twine
```

## Publishing Steps

### 1. Update Version

Edit `pyproject.toml`:
```toml
version = "0.1.0"  # Bump this for each release
```

Also update `agentsentry/__init__.py`:
```python
__version__ = '0.1.0'
```

### 2. Run Validation

```bash
python validate_package.py
```

Fix any issues it reports.

### 3. Clean Previous Builds

```bash
rm -rf dist/ build/ *.egg-info/
```

### 4. Build Package

```bash
python -m build
```

Verify output:
```bash
ls -lh dist/
# Should show:
#   agentsentry-0.1.0.tar.gz
#   agentsentry-0.1.0-py3-none-any.whl
```

### 5. Test Locally (Recommended)

```bash
# Create test environment
python -m venv test_env
source test_env/bin/activate

# Install from local wheel
pip install dist/agentsentry-0.1.0-py3-none-any.whl

# Test it works
python -c "from agentsentry import AgentRunner; print('✅ Success!')"
agentsentry --version

# Cleanup
deactivate
rm -rf test_env
```

### 6. Get PyPI Token

1. Go to https://pypi.org → Account Settings → API tokens
2. Create token with scope "Entire account"
3. Copy the token (starts with `pypi-`)

### 7. Configure Credentials

**Option A**: Create `~/.pypirc` (recommended)
```bash
cat > ~/.pypirc << 'EOF'
[pypi]
username = __token__
password = pypi-YOUR-TOKEN-HERE
EOF
chmod 600 ~/.pypirc
```

**Option B**: Use environment variables
```bash
export TWINE_USERNAME=__token__
export TWINE_PASSWORD=pypi-YOUR-TOKEN-HERE
```

### 8. Upload to TestPyPI (Practice)

Register at https://test.pypi.org, get a token, then:

```bash
python -m twine upload --repository testpypi dist/*
```

Test installation:
```bash
pip install --index-url https://test.pypi.org/simple/ agentsentry
```

### 9. Upload to PyPI (Production)

```bash
python -m twine upload dist/*
```

### 10. Verify

Wait 1-2 minutes, then:

```bash
pip install agentsentry
python -c "from agentsentry import AgentRunner; print('✅ Published!')"
```

---

## Common Issues

**"File already exists"**
- Bump version in `pyproject.toml`
- Rebuild and upload again

**"Invalid credentials"**
- Username must be exactly `__token__`
- Password must include full token with `pypi-` prefix

**"Package name taken"**
- Choose a different name in `pyproject.toml`

---

## One-Command Publishing (After First Setup)

Create `publish.sh`:

```bash
#!/bin/bash
set -e

echo "🧹 Cleaning..."
rm -rf dist/ build/ *.egg-info/

echo "🔍 Validating..."
python validate_package.py

echo "📦 Building..."
python -m build

echo "🚀 Uploading to PyPI..."
python -m twine upload dist/*

echo "✅ Done! Check: https://pypi.org/project/agentsentry/"
```

Then run:
```bash
chmod +x publish.sh
./publish.sh
```

---

**For full details and troubleshooting, see [PUBLISHING.md](PUBLISHING.md)**
