#!/usr/bin/env python3
"""
Pre-Publication Validation Script
==================================
Run this script before publishing to PyPI to catch common issues.
"""

import os
import sys
from pathlib import Path


def check_file_exists(filepath: str, required: bool = True) -> bool:
    """Check if a file exists."""
    path = Path(filepath)
    exists = path.exists()
    status = "✅" if exists else ("❌" if required else "⚠️")
    print(f"{status} {filepath}: {'Found' if exists else 'Missing'}")
    return exists


def check_version_in_file(filepath: str, version: str) -> bool:
    """Check if version appears in file."""
    try:
        with open(filepath, 'r') as f:
            content = f.read()
            found = version in content
            status = "✅" if found else "❌"
            print(f"{status} Version {version} in {filepath}: {'Found' if found else 'Missing'}")
            return found
    except FileNotFoundError:
        print(f"❌ Could not read {filepath}")
        return False


def main():
    """Run all validation checks."""
    print("=" * 60)
    print("AgentSentry - Pre-Publication Validation")
    print("=" * 60)
    print()
    
    all_passed = True
    
    # Check required files
    print("📋 Checking Required Files...")
    print("-" * 60)
    required_files = [
        'pyproject.toml',
        'README.md',
        'LICENSE',
        'MANIFEST.in',
        'agentsentry/__init__.py',
    ]
    
    for filepath in required_files:
        if not check_file_exists(filepath, required=True):
            all_passed = False
    
    print()
    
    # Check optional but recommended files
    print("📄 Checking Recommended Files...")
    print("-" * 60)
    recommended_files = [
        'CHANGELOG.md',
        'CONTRIBUTING.md',
        '.gitignore',
        'agentsentry.yaml',
        'examples/crewai_example.py',
    ]
    
    for filepath in recommended_files:
        check_file_exists(filepath, required=False)
    
    print()
    
    # Check for build artifacts (should not exist)
    print("🧹 Checking for Build Artifacts (should be clean)...")
    print("-" * 60)
    artifact_dirs = ['dist/', 'build/', 'agentsentry.egg-info/']
    
    for dirname in artifact_dirs:
        path = Path(dirname)
        exists = path.exists()
        if exists:
            print(f"⚠️  {dirname}: Found (run: rm -rf {dirname})")
            all_passed = False
        else:
            print(f"✅ {dirname}: Clean")
    
    print()
    
    # Check version consistency
    print("🔢 Checking Version Consistency...")
    print("-" * 60)
    
    # Extract version from pyproject.toml
    try:
        import tomli
        with open('pyproject.toml', 'rb') as f:
            data = tomli.load(f)
            version = data['project']['version']
            print(f"📌 Version in pyproject.toml: {version}")
    except ImportError:
        print("⚠️  tomli not installed, trying manual parsing...")
        with open('pyproject.toml', 'r') as f:
            for line in f:
                if line.strip().startswith('version ='):
                    version = line.split('=')[1].strip().strip('"')
                    print(f"📌 Version in pyproject.toml: {version}")
                    break
    
    # Check version in __init__.py
    check_version_in_file('agentsentry/__init__.py', version)
    
    print()
    
    # Check for common issues
    print("🔍 Checking for Common Issues...")
    print("-" * 60)
    
    # Check for __pycache__
    pycache_dirs = list(Path('.').rglob('__pycache__'))
    if pycache_dirs:
        print(f"⚠️  Found {len(pycache_dirs)} __pycache__ directories (clean with: find . -type d -name __pycache__ -exec rm -rf {{}} +)")
    else:
        print("✅ No __pycache__ directories")
    
    # Check for .pyc files
    pyc_files = list(Path('.').rglob('*.pyc'))
    if pyc_files:
        print(f"⚠️  Found {len(pyc_files)} .pyc files (clean with: find . -name '*.pyc' -delete)")
    else:
        print("✅ No .pyc files")
    
    # Check for .env file (should not be committed)
    if Path('.env').exists():
        print("⚠️  .env file exists (ensure it's in .gitignore)")
    else:
        print("✅ No .env file (good for security)")
    
    print()
    
    # Summary
    print("=" * 60)
    if all_passed:
        print("✅ ALL CHECKS PASSED - Ready to build!")
        print()
        print("Next steps:")
        print("  1. Clean build artifacts: rm -rf dist/ build/ *.egg-info/")
        print("  2. Build package: python -m build")
        print("  3. Test locally: pip install dist/*.whl")
        print("  4. Upload to TestPyPI: python -m twine upload --repository testpypi dist/*")
        print("  5. Upload to PyPI: python -m twine upload dist/*")
        return 0
    else:
        print("❌ SOME CHECKS FAILED - Please fix issues before publishing")
        print()
        print("See PUBLISHING.md for detailed instructions.")
        return 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nValidation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Validation failed with error: {e}")
        sys.exit(1)
