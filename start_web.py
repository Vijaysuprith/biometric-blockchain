#!/usr/bin/env python3
"""
Biometric Blockchain Web Application Startup Script
"""

import os
import sys
import subprocess
import webbrowser
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import flask
        import flask_sqlalchemy
        import cv2
        import numpy
        print("✓ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        return False

def install_dependencies():
    """Install required dependencies"""
    print("Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install dependencies: {e}")
        return False

def setup_directories():
    """Create necessary directories"""
    directories = [
        "src/templates",
        "output",
        "fingerprints",
        "test_data"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Directory created/verified: {directory}")

def main():
    print("=" * 60)
    print("BIOMETRIC BLOCKCHAIN WEB APPLICATION")
    print("=" * 60)
    
    # Change to script directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Setup directories
    print("\n1. Setting up directories...")
    setup_directories()
    
    # Check dependencies
    print("\n2. Checking dependencies...")
    if not check_dependencies():
        print("\nInstalling missing dependencies...")
        if not install_dependencies():
            print("Failed to install dependencies. Please install manually:")
            print("pip install -r requirements.txt")
            return 1
    
    # Check if fingerprint images exist
    print("\n3. Checking fingerprint database...")
    fingerprint_dir = Path("fingerprints")
    if not fingerprint_dir.exists() or not any(fingerprint_dir.glob("*.png")):
        print("⚠ Warning: No fingerprint images found in 'fingerprints' directory")
        print("   Please add some fingerprint images (.png, .jpg) to the 'fingerprints' folder")
        print("   You can use the existing test images by copying them:")
        print("   cp test_data/*.jpg fingerprints/")
    else:
        fingerprint_count = len(list(fingerprint_dir.glob("*.png"))) + len(list(fingerprint_dir.glob("*.jpg")))
        print(f"✓ Found {fingerprint_count} fingerprint images")
    
    # Start the web application
    print("\n4. Starting web application...")
    print("   Server will be available at: http://localhost:5000")
    print("   Press Ctrl+C to stop the server")
    print("\n" + "=" * 60)
    
    try:
        # Import and run the Flask app
        sys.path.insert(0, 'src')
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n\nServer stopped by user")
    except Exception as e:
        print(f"\n✗ Error starting server: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
