#!/usr/bin/env python3
"""
Test script for the Biometric Blockchain Web Application
"""

import requests
import json
import time
import sys
from pathlib import Path

def test_web_application():
    """Test the web application endpoints"""
    base_url = "http://localhost:5000"
    
    print("Testing Biometric Blockchain Web Application")
    print("=" * 50)
    
    # Test 1: Check if server is running
    print("1. Testing server availability...")
    try:
        response = requests.get(base_url, timeout=5)
        if response.status_code == 200:
            print("✓ Server is running")
        else:
            print(f"✗ Server returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"✗ Server is not running: {e}")
        print("Please start the server with: python start_web.py")
        return False
    
    # Test 2: Test API endpoints (should require authentication)
    print("\n2. Testing API endpoints...")
    
    # Test fingerprints endpoint
    try:
        response = requests.get(f"{base_url}/api/fingerprints", timeout=5)
        if response.status_code == 401:
            print("✓ API requires authentication (expected)")
        else:
            print(f"⚠ API returned status {response.status_code} (expected 401)")
    except requests.exceptions.RequestException as e:
        print(f"✗ API test failed: {e}")
    
    # Test 3: Check if fingerprint images exist
    print("\n3. Checking fingerprint database...")
    fingerprint_dir = Path("fingerprints")
    if fingerprint_dir.exists():
        fingerprint_files = list(fingerprint_dir.glob("*.png")) + list(fingerprint_dir.glob("*.jpg"))
        if fingerprint_files:
            print(f"✓ Found {len(fingerprint_files)} fingerprint images")
        else:
            print("⚠ No fingerprint images found")
            print("Run: python setup_fingerprints.py")
    else:
        print("✗ Fingerprints directory not found")
        print("Run: python setup_fingerprints.py")
    
    # Test 4: Check if database exists
    print("\n4. Checking database...")
    db_file = Path("biometric_blockchain.db")
    if db_file.exists():
        print("✓ Database file exists")
    else:
        print("⚠ Database file not found (will be created on first use)")
    
    # Test 5: Check if blockchain exists
    print("\n5. Checking blockchain...")
    blockchain_file = Path("blockchain.json")
    if blockchain_file.exists():
        print("✓ Blockchain file exists")
    else:
        print("⚠ Blockchain file not found (will be created on first use)")
    
    print("\n" + "=" * 50)
    print("Test completed!")
    print("\nTo use the application:")
    print("1. Open browser: http://localhost:5000")
    print("2. Register a new account")
    print("3. Login and start using the system")
    
    return True

def check_dependencies():
    """Check if required dependencies are installed"""
    print("Checking dependencies...")
    
    required_modules = [
        'flask',
        'flask_sqlalchemy',
        'cv2',
        'numpy',
        'cryptography',
        'requests'
    ]
    
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"✓ {module}")
        except ImportError:
            print(f"✗ {module}")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\nMissing modules: {', '.join(missing_modules)}")
        print("Install with: pip install -r requirements.txt")
        return False
    
    print("✓ All dependencies are installed")
    return True

def main():
    print("Biometric Blockchain Web Application - Test Suite")
    print("=" * 60)
    
    # Check dependencies first
    if not check_dependencies():
        print("\nPlease install missing dependencies and try again.")
        return 1
    
    print("\n" + "=" * 60)
    
    # Test web application
    if not test_web_application():
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
