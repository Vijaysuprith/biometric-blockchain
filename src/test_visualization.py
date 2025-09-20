import cv2
import os
import json
from biometric.secret_sharing import SecretSharingFingerprint

def test_quadrant_visualization():
    # Create output directory if it doesn't exist
    os.makedirs("output", exist_ok=True)
    
    # Initialize the fingerprint processor
    processor = SecretSharingFingerprint()
    
    # Load test fingerprint image
    image_path = "../test_data/fingerprint.jpg"
    print(f"\nLoading fingerprint image from: {image_path}")
    image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    
    if image is None:
        print(f"Error: Could not load image from {image_path}")
        return
    
    print("\nProcessing fingerprint and detecting minutiae points...")
    # Detect minutiae points
    minutiae = processor.detect_minutiae_points(image)
    
    # Process the fingerprint to get the skeleton
    skeleton, _, _ = processor.process_fingerprint(image)
    
    # Divide into quadrants
    print("\nDividing minutiae points into quadrants...")
    quadrants, center = processor.divide_into_quadrants(minutiae, image.shape)
    
    # Create visualization
    print("\nCreating quadrant visualization...")
    marked = processor.visualize_quadrants(skeleton, quadrants, center)
    
    # Demonstrate message embedding visualization
    print("\nDemonstrating message embedding visualization...")
    test_message = "This is a test message for quadrant visualization!"
    embedded, quadrants, center, markers = processor.embed_message(image, test_message)
    
    # Save the embedded image
    cv2.imwrite("output/embedded_data.png", embedded)
    
    # Save quadrant information for extraction
    quadrant_info = {
        'quadrants': quadrants,
        'center': center
    }
    
    with open("output/quadrant_info.json", 'w') as f:
        json.dump(quadrant_info, f, indent=2)
    
    print("\nVisualization files have been saved to the output directory:")
    print("1. quadrants_detailed.png - Shows the quadrant division and minutiae points")
    print("2. 1_original_quadrants.png - Shows the initial state before embedding")
    print("3. 2_embedded_points.png - Shows the points used for message embedding")
    print("4. embedded_data.png - The actual image with embedded message")
    print("5. quadrant_info.json - Required information for message extraction")
    
    print("\nTo extract the message on another computer:")
    print("1. Copy 'embedded_data.png' and 'quadrant_info.json' to the target computer")
    print("2. Place them in the 'output' directory")
    print("3. Run the extraction script (test_extraction.py)")

if __name__ == "__main__":
    test_quadrant_visualization() 