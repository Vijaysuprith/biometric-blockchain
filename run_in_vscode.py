#!/usr/bin/env python3
"""
VS Code Runner for Biometric Blockchain Web Application
This script can be run directly in VS Code
"""

import os
import sys
import subprocess
import webbrowser
from pathlib import Path

def check_python():
    """Check if Python is available"""
    try:
        import sys
        print(f"✓ Python {sys.version} found")
        return True
    except ImportError:
        print("✗ Python not found")
        return False

def install_requirements():
    """Install required packages"""
    print("Installing requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install requirements: {e}")
        return False

def setup_fingerprints():
    """Setup fingerprint database"""
    print("Setting up fingerprint database...")
    try:
        # Create directories
        Path("fingerprints").mkdir(exist_ok=True)
        Path("output").mkdir(exist_ok=True)
        Path("src/templates").mkdir(parents=True, exist_ok=True)
        
        # Copy test images if they exist
        test_data = Path("test_data")
        if test_data.exists():
            fingerprint_dir = Path("fingerprints")
            copied = 0
            for img in test_data.glob("*.jpg"):
                dest = fingerprint_dir / f"test_{img.name}"
                if not dest.exists():
                    import shutil
                    shutil.copy2(img, dest)
                    print(f"✓ Copied: {img.name}")
                    copied += 1
            
            if copied > 0:
                print(f"✓ Setup complete! Added {copied} test images")
            else:
                print("✓ Fingerprint directory ready")
        else:
            print("✓ Fingerprint directory ready")
        
        return True
    except Exception as e:
        print(f"✗ Setup failed: {e}")
        return False

def start_web_app():
    """Start the web application"""
    print("Starting Biometric Blockchain Web Application...")
    print("=" * 60)
    
    try:
        # Import and run the Flask app
        sys.path.insert(0, 'src')
        from app import app
        
        print("✓ Flask app imported successfully")
        print("✓ Starting web server...")
        print("✓ Server will be available at: http://localhost:5000")
        print("✓ Press Ctrl+C to stop the server")
        print("=" * 60)
        
        # Start the app
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except ImportError as e:
        print(f"✗ Import error: {e}")
        print("Make sure all dependencies are installed")
        return False
    except Exception as e:
        print(f"✗ Error starting app: {e}")
        return False

def main():
    """Main function"""
    print("BIOMETRIC BLOCKCHAIN WEB APPLICATION - VS CODE RUNNER")
    print("=" * 60)
    
    # Check Python
    if not check_python():
        print("\nPlease install Python 3.7+ and try again")
        return 1
    
    # Install requirements
    print("\n1. Installing requirements...")
    if not install_requirements():
        print("Failed to install requirements")
        return 1
    
    # Setup fingerprints
    print("\n2. Setting up fingerprint database...")
    if not setup_fingerprints():
        print("Failed to setup fingerprints")
        return 1
    
    # Start web app
    print("\n3. Starting web application...")
    try:
        start_web_app()
    except KeyboardInterrupt:
        print("\n\n✓ Server stopped by user")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
