from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="agentsentry",
    version="0.1.0",
    author="AgentSentry Contributors",
    author_email="contact@agentsentry.dev",
    description="Production Infrastructure for AI Agents",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/nitindme/agentsentry",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Application Frameworks",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.9",
    install_requires=[
        "click>=8.1.0",
        "sqlalchemy>=2.0.0",
        "pyyaml>=6.0",
        "opentelemetry-api>=1.20.0",
        "opentelemetry-sdk>=1.20.0",
        "opentelemetry-instrumentation>=0.41b0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
            "black>=23.0",
            "mypy>=1.0",
            "ruff>=0.1.0",
        ],
        "crewai": ["crewai>=0.1.0"],
        "autogen": ["pyautogen>=0.2.0"],
        "langchain": ["langchain>=0.1.0"],
    },
    entry_points={
        "console_scripts": [
            "agentsentry=agentsentry.cli.main:cli",
        ],
    },
)
