#!/usr/bin/env python3
"""
Quick Start Script for Biometric Blockchain Web Application
One-click solution to run the project in VS Code
"""

import os
import sys
import subprocess
import webbrowser
import time
from pathlib import Path

def print_banner():
    """Print application banner"""
    print("=" * 70)
    print("🔐 BIOMETRIC BLOCKCHAIN WEB APPLICATION - QUICK START")
    print("=" * 70)
    print()

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("❌ Python 3.7+ required. Current version:", sys.version)
        return False
    print(f"✅ Python {sys.version.split()[0]} found")
    
    # Check if we're in the right directory
    if not Path("src/app.py").exists():
        print("❌ Please run this script from the project root directory")
        return False
    print("✅ Project structure found")
    
    return True

def install_dependencies():
    """Install required dependencies"""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def setup_environment():
    """Setup the environment"""
    print("\n🛠️ Setting up environment...")
    
    # Create necessary directories
    directories = ["fingerprints", "output", "src/templates"]
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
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
                copied += 1
        
        if copied > 0:
            print(f"✅ Copied {copied} test images to fingerprints directory")
        else:
            print("✅ Fingerprint directory ready")
    else:
        print("⚠️ No test images found - add fingerprint images to 'fingerprints/' directory")
    
    return True

def start_application():
    """Start the web application"""
    print("\n🚀 Starting web application...")
    print("=" * 50)
    print("🌐 Server will be available at: http://localhost:5000")
    print("🔄 Press Ctrl+C to stop the server")
    print("=" * 50)
    print()
    
    try:
        # Add src to path
        sys.path.insert(0, 'src')
        
        # Import and run Flask app
        from app import app
        
        print("✅ Flask application loaded successfully")
        print("✅ Starting web server...")
        print()
        
        # Start the application
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("💡 Try running: pip install -r requirements.txt")
        return False
    except KeyboardInterrupt:
        print("\n\n✅ Server stopped by user")
        return True
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        return False

def show_usage_instructions():
    """Show usage instructions"""
    print("\n" + "=" * 70)
    print("📖 HOW TO USE THE WEB APPLICATION")
    print("=" * 70)
    print()
    print("1. 🌐 Open your browser and go to: http://localhost:5000")
    print()
    print("2. 👤 Register a new account:")
    print("   - Click 'Register' on the homepage")
    print("   - Fill in username, email, and password")
    print("   - Click 'Create Account'")
    print()
    print("3. 🔐 Login to your account:")
    print("   - Use your credentials to login")
    print("   - You'll be redirected to the dashboard")
    print()
    print("4. 🔍 Process a fingerprint:")
    print("   - Select a fingerprint image from the dropdown")
    print("   - Add a description (optional)")
    print("   - Click 'Process Fingerprint'")
    print()
    print("5. 🔒 Encode secret data:")
    print("   - Select a processed fingerprint")
    print("   - Enter a title for your data")
    print("   - Type your secret message")
    print("   - Click 'Encode Data'")
    print()
    print("6. 🔓 Decode secret data:")
    print("   - Select the same fingerprint used for encoding")
    print("   - Enter the embedded image path")
    print("   - Click 'Decode Data'")
    print()
    print("🎉 That's it! Your data is now securely stored using blockchain technology!")
    print()

def main():
    """Main function"""
    print_banner()
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Requirements not met. Please fix the issues above and try again.")
        return 1
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Failed to install dependencies. Please check your Python installation.")
        return 1
    
    # Setup environment
    if not setup_environment():
        print("\n❌ Failed to setup environment.")
        return 1
    
    # Show usage instructions
    show_usage_instructions()
    
    # Start application
    try:
        start_application()
    except KeyboardInterrupt:
        print("\n\n✅ Application stopped by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
        sys.exit(0)
