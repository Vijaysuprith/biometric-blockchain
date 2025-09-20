import cv2
import numpy as np
from biometric.secret_sharing import SecretSharingFingerprint
import os

def main():
    # Create output directory if it doesn't exist
    os.makedirs("output", exist_ok=True)
    
    # Initialize processor
    print("1. Processing fingerprint image...")
    processor = SecretSharingFingerprint()
    
    # Load and process image
    image = cv2.imread("../test_data/fingerprint.jpg")
    if image is None:
        print("Error: Could not load fingerprint image")
        return
    
    # Process fingerprint and detect minutiae
    minutiae = processor.detect_minutiae_points(image)
    
    # Print minutiae statistics
    total_minutiae = sum(len(points) for points in minutiae.values()) if isinstance(minutiae, dict) else len(minutiae)
    print(f"\nTotal minutiae points detected: {total_minutiae}")
    
    # Get message from user
    print("\n2. Enter your secret message:")
    message = input("> ")
    print(f"\nOriginal message: {message}")
    
    try:
        print("\n3. Dividing image into quadrants and embedding message...")
        # Embed the message
        embedded_image, quadrants, center, markers = processor.embed_message(image.copy(), message)
        
        # Save the embedded image
        cv2.imwrite("output/embedded_data.png", embedded_image)
        
        print("\n4. Extracting message for verification...")
        # Extract the message
        extracted = processor.extract_message(embedded_image, quadrants, center, markers)
        print(f"\nExtracted message: {extracted}")
        
        if extracted == message:
            print("\nSuccess! The message was correctly embedded and extracted.")
        else:
            print("\nWarning: The extracted message doesn't match the original.")
        
        print("\nOutput files generated:")
        print("- output/6_quadrants.png (shows the quadrant division)")
        print("- output/7_embedded.png (contains the embedded message)")
        
    except Exception as e:
        print(f"\nError during processing: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 