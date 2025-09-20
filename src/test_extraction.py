import cv2
import os
import json
from biometric.secret_sharing import SecretSharingFingerprint

def test_message_extraction():
    """Test extracting a message from an embedded fingerprint image"""
    print("\nMessage Extraction Test")
    print("-" * 50)
    
    # Initialize the fingerprint processor
    processor = SecretSharingFingerprint()
    
    # Load the embedded image
    embedded_path = "output/embedded_data.png"  # This is where the embedded image should be
    print(f"\nLoading embedded image from: {embedded_path}")
    
    embedded_image = cv2.imread(embedded_path)
    if embedded_image is None:
        print(f"Error: Could not load embedded image from {embedded_path}")
        return
        
    # Load quadrant information
    quadrant_info_path = "output/quadrant_info.json"
    print(f"Loading quadrant information from: {quadrant_info_path}")
    
    try:
        with open(quadrant_info_path, 'r') as f:
            saved_data = json.load(f)
            quadrants = saved_data['quadrants']
            center = tuple(saved_data['center'])
    except FileNotFoundError:
        print(f"Error: Could not find quadrant information file at {quadrant_info_path}")
        return
    except json.JSONDecodeError:
        print("Error: Invalid quadrant information file format")
        return
        
    print("\nAttempting to extract the message...")
    # Extract the message
    try:
        extracted_message = processor.extract_message(embedded_image, quadrants, center)
        print("\nExtraction successful!")
        print(f"Extracted message: {extracted_message}")
    except Exception as e:
        print(f"Error during extraction: {str(e)}")

if __name__ == "__main__":
    test_message_extraction() 