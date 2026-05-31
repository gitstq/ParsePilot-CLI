"""Setup script for ParsePilot-CLI."""

from setuptools import setup, find_packages

setup(
    name="parsepilot-cli",
    version="1.0.0",
    description="Lightweight Terminal File Intelligent Parsing Engine",
    long_description=open("README.md", encoding="utf-8").read() if __import__("os").path.isfile("README.md") else "",
    long_description_content_type="text/markdown",
    author="ParsePilot Team",
    license="MIT",
    python_requires=">=3.8",
    packages=find_packages(include=["parsepilot_cli*"]),
    entry_points={
        "console_scripts": [
            "parsepilot=parsepilot_cli.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Utilities",
        "Topic :: Text Processing",
    ],
)
