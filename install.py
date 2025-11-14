#!/usr/bin/env python3
"""
PaperPal Installation Script

This script helps set up the PaperPal environment from scratch.
"""

import os
import sys
import subprocess
import venv
from pathlib import Path

def run_command(command, description):
    """Run a shell command and handle errors"""
    print(f"📦 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error during {description}:")
        print(f"   Command: {command}")
        print(f"   Exit code: {e.returncode}")
        print(f"   Error: {e.stderr}")
        return False

def main():
    print("=" * 60)
    print("🔬 PaperPal Installation Script")
    print("=" * 60)
    
    # Check Python version
    python_version = sys.version_info
    if python_version < (3, 11):
        print(f"❌ Python {python_version.major}.{python_version.minor} is too old!")
        print("   PaperPal requires Python 3.11 or newer")
        return 1
    
    print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro} is compatible")
    
    # Create virtual environment
    venv_path = Path("venv")
    if venv_path.exists():
        print("⚠️  Virtual environment already exists, skipping creation...")
    else:
        print("🔧 Creating virtual environment...")
        try:
            venv.create("venv", with_pip=True)
            print("✅ Virtual environment created successfully")
        except Exception as e:
            print(f"❌ Failed to create virtual environment: {e}")
            return 1
    
    # Determine the correct python executable
    if os.name == 'nt':  # Windows
        python_exe = str(venv_path / "Scripts" / "python.exe")
        pip_exe = str(venv_path / "Scripts" / "pip.exe")
    else:  # Linux/Mac
        python_exe = str(venv_path / "bin" / "python")
        pip_exe = str(venv_path / "bin" / "pip")
    
    # Upgrade pip
    if not run_command(f'"{python_exe}" -m pip install --upgrade pip', "Upgrading pip"):
        return 1
    
    # Install requirements
    requirements_file = "requirements.txt"
    if not Path(requirements_file).exists():
        print(f"❌ {requirements_file} not found!")
        print("   Make sure you're running this script from the PaperPal directory")
        return 1
    
    if not run_command(f'"{python_exe}" -m pip install -r {requirements_file}', 
                      "Installing Python dependencies"):
        return 1
    
    # Install spaCy language model
    if not run_command(f'"{python_exe}" -m spacy download en_core_web_sm', 
                      "Installing spaCy English language model"):
        print("⚠️  spaCy model installation failed, but continuing...")
        print("   You can install it later with: python -m spacy download en_core_web_sm")
    
    print("\n" + "=" * 60)
    print("🎉 Installation completed successfully!")
    print("=" * 60)
    
    print("\nNext steps:")
    print("1. Set up your MySQL database (see QUICK_SETUP_GUIDE.md)")
    print("2. Test database connection: python test_mysql.py")
    print("3. Run the application: python run.py")
    print("\nThe application will be available at: http://localhost:5000")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())