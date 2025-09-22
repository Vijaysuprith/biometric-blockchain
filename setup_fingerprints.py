#!/usr/bin/env python3
"""
Setup script to copy test fingerprint images to the fingerprints directory
"""

import os
import shutil
from pathlib import Path

def setup_fingerprint_database():
    """Copy test images to fingerprints directory"""
    print("Setting up fingerprint database...")
    
    # Create fingerprints directory
    fingerprint_dir = Path("fingerprints")
    fingerprint_dir.mkdir(exist_ok=True)
    
    # Copy test images
    test_data_dir = Path("test_data")
    if test_data_dir.exists():
        copied_count = 0
        for image_file in test_data_dir.glob("*.jpg"):
            dest_path = fingerprint_dir / f"test_{image_file.name}"
            shutil.copy2(image_file, dest_path)
            print(f"✓ Copied: {image_file.name} -> {dest_path.name}")
            copied_count += 1
        
        for image_file in test_data_dir.glob("*.jpeg"):
            dest_path = fingerprint_dir / f"test_{image_file.name}"
            shutil.copy2(image_file, dest_path)
            print(f"✓ Copied: {image_file.name} -> {dest_path.name}")
            copied_count += 1
        
        print(f"\n✓ Setup complete! Copied {copied_count} test images to fingerprints directory")
    else:
        print("⚠ test_data directory not found. Please add some fingerprint images manually to the 'fingerprints' directory")
    
    # List current fingerprint images
    fingerprint_files = list(fingerprint_dir.glob("*.png")) + list(fingerprint_dir.glob("*.jpg")) + list(fingerprint_dir.glob("*.jpeg"))
    
    if fingerprint_files:
        print(f"\nCurrent fingerprint database contains {len(fingerprint_files)} images:")
        for img in sorted(fingerprint_files):
            print(f"  - {img.name}")
    else:
        print("\n⚠ No fingerprint images found. Please add some images to the 'fingerprints' directory")

if __name__ == "__main__":
    setup_fingerprint_database()
