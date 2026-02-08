"""
Terminal Web Browser - Setup Configuration
A pure terminal-based web browser with JSON-RPC protocol support
"""

from setuptools import setup, find_packages
import os

# Read the README file for long description
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return ''

# Read requirements
def read_requirements():
    requirements_path = os.path.join(os.path.dirname(__file__), 'requirements.txt')
    if os.path.exists(requirements_path):
        with open(requirements_path, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f if line.strip() and not line.startswith('#')]
    return []

setup(
    name="terminal-browser",
    version="0.1.0",
    description="A pure terminal-based web browser with JSON-RPC protocol support",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    author="Terminal Browser Team",
    author_email="dev@terminalbrowser.io",
    url="https://github.com/terminal-browser/terminal-browser",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.10",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
        ],
        "test": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "pytest-cov>=4.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "terminal-browser=src.main:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Internet :: WWW/HTTP :: Browsers",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    keywords=["terminal", "browser", "web", "cli", "json-rpc", "http", "html"],
    project_urls={
        "Bug Reports": "https://github.com/terminal-browser/terminal-browser/issues",
        "Source": "https://github.com/terminal-browser/terminal-browser",
        "Documentation": "https://docs.terminalbrowser.io",
    },
)
