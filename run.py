#!/usr/bin/env python
"""
Entry point script for running the Fixed Income Risk System.

Usage:
    python run.py app              # Start Streamlit UI
    python run.py test             # Run tests
    python run.py lint             # Run linters
"""

import sys
import subprocess
from pathlib import Path


def run_app():
    """Start the Streamlit application."""
    print("Starting Fixed Income Risk System...")
    subprocess.run([
        "streamlit", "run", "src/ui/app.py",
        "--server.port=8501",
        "--server.address=0.0.0.0"
    ])


def run_tests():
    """Run the test suite."""
    print("Running tests...")
    result = subprocess.run([
        "pytest", "tests/", "-v",
        "--cov=src",
        "--cov-report=term-missing",
        "--cov-report=html"
    ])
    return result.returncode


def run_linting():
    """Run code quality checks."""
    print("Running linters...")
    
    # Black
    print("\n=== Running Black ===")
    subprocess.run(["black", "src", "tests", "--check"])
    
    # isort
    print("\n=== Running isort ===")
    subprocess.run(["isort", "src", "tests", "--check-only"])
    
    # Ruff
    print("\n=== Running Ruff ===")
    subprocess.run(["ruff", "check", "src", "tests"])
    
    # mypy
    print("\n=== Running mypy ===")
    subprocess.run(["mypy", "src"])


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "app":
        run_app()
    elif command == "test":
        sys.exit(run_tests())
    elif command == "lint":
        run_linting()
    else:
        print(f"Unknown command: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
