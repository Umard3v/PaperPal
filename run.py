#!/usr/bin/env python3
"""
PaperPal Application Runner

This script helps run the PaperPal application with proper environment setup.
"""

import os
import sys
import subprocess

def main():
    print("=" * 60)
    print("🔬 PaperPal - Research Paper Analysis System")
    print("=" * 60)
    
    # Check if virtual environment is activated
    venv_python = os.path.join("venv", "Scripts", "python.exe")
    if not os.path.exists(venv_python):
        print(" Virtual environment not found!")
        print("Please run: python -m venv venv")
        return 1
    
    print("✓ Virtual environment found")
    
    # Check if MySQL connection test passes
    print("\n🔍 Testing MySQL connection...")
    try:
        result = subprocess.run([venv_python, "test_mysql.py"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ MySQL connection successful!")
            print(result.stdout)
        else:
            print("⚠️  MySQL connection failed, but continuing...")
            print("📖 See setup_mysql.md for configuration help")
            print(result.stdout)
    except Exception as e:
        print(f"⚠️  Could not test MySQL connection: {e}")
    
    # Start the application
    print(f"\n🚀 Starting PaperPal application...")
    print(" Application will be available at: http://localhost:5000")
    print(" Press Ctrl+C to stop the application")
    print("-" * 60)
    
    try:
        # Change to PaperPal directory and run main.py
        os.chdir("PaperPal")
        subprocess.run([os.path.join("..", venv_python), "main.py"])
    except KeyboardInterrupt:
        print("\n\n👋 Application stopped by user")
        return 0
    except Exception as e:
        print(f"\n Error starting application: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())