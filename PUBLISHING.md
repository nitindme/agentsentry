# Publishing AgentSentry to PyPI

This guide walks you through publishing AgentSentry to the Python Package Index (PyPI).

## Prerequisites

- Python 3.9 or higher
- A PyPI account (register at https://pypi.org)
- An API token from PyPI

## Step 1: Prepare Your Environment

Install the build tools:

```bash
pip install --upgrade build twine
```

## Step 2: Verify Package Structure

Ensure your project structure is correct:

```
agentsentry/
├── pyproject.toml       # ✅ Build configuration
├── LICENSE              # ✅ MIT License
├── README.md            # ✅ Package documentation
├── MANIFEST.in          # ✅ Specifies included files
├── agentsentry/         # ✅ Source code
│   ├── __init__.py
│   ├── core/
│   ├── adapters/
│   ├── middleware/
│   ├── observability/
│   ├── persistence/
│   └── cli/
└── examples/            # ✅ Example scripts
```

## Step 3: Update Version Number

Before each release, update the version in `pyproject.toml`:

```toml
[project]
name = "agentsentry"
version = "0.1.0"  # Change this for each release
```

**Version Numbering Guide:**
- `0.1.0` - Initial alpha release
- `0.2.0` - Minor updates, new features
- `1.0.0` - First stable release
- `1.0.1` - Patch/bugfix release

## Step 4: Clean Previous Builds

Remove old build artifacts:

```bash
rm -rf dist/ build/ *.egg-info/
```

## Step 5: Build the Package

Build both source distribution (.tar.gz) and wheel (.whl):

```bash
python -m build
```

This creates two files in `dist/`:
- `agentsentry-0.1.0.tar.gz` (source distribution)
- `agentsentry-0.1.0-py3-none-any.whl` (wheel)

**Verify the build**:
```bash
ls -lh dist/
```

## Step 6: Test Locally (Optional but Recommended)

Test the package in a clean virtual environment:

```bash
# Create a test environment
python -m venv test_env
source test_env/bin/activate  # On Windows: test_env\Scripts\activate

# Install from local wheel
pip install dist/agentsentry-0.1.0-py3-none-any.whl

# Test import
python -c "from agentsentry import AgentRunner, Config; print('Success!')"

# Test CLI
agentsentry --version

# Cleanup
deactivate
rm -rf test_env
```

## Step 7: Create a PyPI API Token

1. Go to https://pypi.org and log in
2. Navigate to **Account Settings** → **API tokens**
3. Click **Add API token**
4. Set token name: `agentsentry-upload`
5. Set scope: **Entire account** (or specific to agentsentry if re-uploading)
6. Click **Create token**
7. **IMPORTANT**: Copy the token immediately (starts with `pypi-`)

**Store the token securely**:
```bash
# Option 1: In a .pypirc file (recommended)
cat > ~/.pypirc << EOF
[pypi]
username = __token__
password = pypi-YOUR-TOKEN-HERE
EOF
chmod 600 ~/.pypirc

# Option 2: Use environment variable
export TWINE_USERNAME=__token__
export TWINE_PASSWORD=pypi-YOUR-TOKEN-HERE
```

## Step 8: Upload to TestPyPI (Practice Run)

**Recommended**: Test on TestPyPI first to avoid mistakes:

1. Register at https://test.pypi.org
2. Create a separate API token
3. Upload to TestPyPI:

```bash
python -m twine upload --repository testpypi dist/*
```

4. Test installation from TestPyPI:

```bash
pip install --index-url https://test.pypi.org/simple/ agentsentry
```

## Step 9: Upload to PyPI (Production)

Once you've verified everything works on TestPyPI:

```bash
python -m twine upload dist/*
```

When prompted:
- **Username**: `__token__` (literally this string)
- **Password**: Your PyPI API token (including the `pypi-` prefix)

**If using `.pypirc`**, the credentials will be used automatically.

## Step 10: Verify Publication

1. Wait 1-2 minutes for PyPI to process
2. Check the package page: https://pypi.org/project/agentsentry/
3. Test installation in a fresh environment:

```bash
# Create clean environment
python -m venv verify_env
source verify_env/bin/activate

# Install from PyPI
pip install agentsentry

# Verify it works
python -c "from agentsentry import AgentRunner; print('Success!')"
agentsentry --version

# Cleanup
deactivate
rm -rf verify_env
```

## Step 11: Announce the Release

1. Create a GitHub release with the version tag (e.g., `v0.1.0`)
2. Update CHANGELOG.md with the release notes
3. Announce on social media, Discord, etc.

---

## Troubleshooting

### Error: "File already exists"

You're trying to upload a version that already exists on PyPI. Solutions:
- Bump the version number in `pyproject.toml`
- Rebuild with `python -m build`
- Upload again

### Error: "Invalid credentials"

Check:
- Username is exactly `__token__` (with two underscores)
- Password includes the full token with `pypi-` prefix
- Token hasn't expired or been revoked

### Error: "Package name already taken"

The name `agentsentry` might be taken. Options:
- Choose a different name in `pyproject.toml`
- Contact PyPI support if you believe you have rights to the name

### Files missing from package

Check your `MANIFEST.in` and ensure all necessary files are included.

Verify with:
```bash
tar -tzf dist/agentsentry-0.1.0.tar.gz
```

---

## Continuous Deployment (Advanced)

For automated publishing on GitHub releases:

1. Add PyPI token as GitHub secret: `PYPI_API_TOKEN`
2. Create `.github/workflows/publish.yml`:

```yaml
name: Publish to PyPI

on:
  release:
    types: [published]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install build twine
    - name: Build package
      run: python -m build
    - name: Publish to PyPI
      env:
        TWINE_USERNAME: __token__
        TWINE_PASSWORD: ${{ secrets.PYPI_API_TOKEN }}
      run: twine upload dist/*
```

---

## Release Checklist

Before each release:

- [ ] Update version in `pyproject.toml`
- [ ] Update CHANGELOG.md with changes
- [ ] Run tests: `pytest`
- [ ] Run linting: `ruff check .` and `black --check .`
- [ ] Build package: `python -m build`
- [ ] Test locally from wheel
- [ ] Upload to TestPyPI and verify
- [ ] Upload to PyPI
- [ ] Create GitHub release
- [ ] Test installation: `pip install agentsentry`
- [ ] Update documentation if needed

---

## Post-Release

1. **Monitor PyPI downloads**: https://pypistats.org/packages/agentsentry
2. **Watch for issues**: Check GitHub issues and PyPI comments
3. **Plan next version**: Track feature requests and bugs

---

## Security Best Practices

- **Never commit** `.pypirc` or API tokens to git
- Add to `.gitignore`:
  ```
  .pypirc
  *.token
  dist/
  build/
  *.egg-info/
  ```
- Rotate API tokens periodically
- Use scoped tokens (per-project) when possible

---

**Need help?** Check:
- PyPI documentation: https://packaging.python.org/
- Twine docs: https://twine.readthedocs.io/
- GitHub Issues: Report problems or ask questions

Happy publishing! 🚀
