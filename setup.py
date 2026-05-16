#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FileFlow-Sync Setup Configuration
"""

from setuptools import setup, find_packages
from pathlib import Path

# 读取 README
this_directory = Path(__file__).parent
long_description = ""
readme_file = this_directory / "README.md"
if readme_file.exists():
    long_description = readme_file.read_text(encoding="utf-8")

# 读取版本
version = "1.0.0"
init_file = this_directory / "fileflow_sync" / "__init__.py"
if init_file.exists():
    for line in init_file.read_text(encoding="utf-8").split("\n"):
        if line.startswith("__version__"):
            version = line.split('"')[1]
            break

setup(
    name="fileflow-sync",
    version=version,
    author="FileFlow-Sync Team",
    author_email="fileflow-sync@example.com",
    description="🔄 Lightweight Intelligent File Synchronization & Version Management CLI Engine",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/fileflow-sync",
    license="MIT",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: System :: Filesystems",
        "Topic :: Utilities",
        "Typing :: Typed",
    ],
    keywords="file sync synchronization backup cli tool",
    python_requires=">=3.8",
    install_requires=[],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "isort>=5.12.0",
            "mypy>=1.0.0",
            "flake8>=6.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "fileflow-sync=fileflow_sync.cli:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
