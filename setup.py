#!/usr/bin/env python3
"""
CLM Restart Redistribution Tool
Setup script for installation

Original Fortran implementation by Chen Yang (https://github.com/aureliayang)
Python implementation by ParFlow Community
"""

from setuptools import setup, find_packages
import os

# Read the long description from README
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# Read requirements
with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="clm-restart-redistribution",
    version="1.0.0",
    author="ParFlow Community",
    author_email="parflow@parflow.org",
    description="Redistribute CLM restart files between different processor topologies",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/reedmaxwell/clm-restart-redistribution",
    project_urls={
        "Bug Tracker": "https://github.com/reedmaxwell/clm-restart-redistribution/issues",
        "Documentation": "https://github.com/reedmaxwell/clm-restart-redistribution/tree/main/docs",
        "Source Code": "https://github.com/reedmaxwell/clm-restart-redistribution",
        "ParFlow": "https://github.com/parflow/parflow",
    },
    packages=find_packages(where=".", include=["src", "src.*"]),
    package_dir={"": "."},
    py_modules=["src.clm_restart", "src.visualize_restart"],
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Hydrology",
        "Topic :: Scientific/Engineering :: Atmospheric Science",
        "License :: OSI Approved :: GNU Lesser General Public License v2 or later (LGPLv2+)",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.6",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=6.0.0",
            "pytest-cov>=2.10.0",
        ],
        "viz": [
            "matplotlib>=3.3.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "clm-restart-redist=src.clm_restart:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["examples/*.txt", "examples/sample_data/old_restart/*"],
    },
    keywords="parflow clm restart redistribution hydrology land-model",
    license="LGPL-2.1-or-later",
    platforms=["any"],
)
