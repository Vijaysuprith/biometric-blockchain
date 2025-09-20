import cv2
import numpy as np
from skimage.morphology import skeletonize
from skimage.util import img_as_ubyte
import matplotlib.pyplot as plt
import os

class FingerprintProcessor:
    def __init__(self):
        self.debug = True
        self.minutiae_colors = {
            'termination': (0, 0, 255),    # Red for terminations
            'bifurcation': (0, 255, 0),    # Green for bifurcations
            'crossing': (255, 0, 0)        # Blue for crossings
        }
    
    def save_debug_image(self, image, filename, title=None):
        """Save debug image with optional title"""
        os.makedirs("output", exist_ok=True)
        if title and len(image.shape) == 2:  # If grayscale, convert to RGB for text
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            cv2.putText(image, title, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                       1, (0, 255, 0), 2)
        cv2.imwrite(f"output/{filename}", image)

    def to_grayscale(self, image):
        """Convert image to grayscale if it isn't already"""
        if len(image.shape) == 3:
            return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return image

    def preprocess(self, image):
        """Preprocess the fingerprint image"""
        # Convert to grayscale
        gray = self.to_grayscale(image)
        self.save_debug_image(gray, "1_grayscale.png", "Grayscale")

        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                     cv2.THRESH_BINARY_INV, 11, 2)
        self.save_debug_image(thresh, "2_threshold.png", "Threshold")

        # Remove noise
        kernel = np.ones((3,3), np.uint8)
        clean = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        self.save_debug_image(clean, "3_clean.png", "Cleaned")

        return clean

    def get_skeleton(self, image):
        """Get the skeleton of the fingerprint"""
        # Ensure binary image
        binary = image > 0
        
        # Apply skeletonization
        skeleton = skeletonize(binary)
        
        # Convert back to uint8
        skeleton = img_as_ubyte(skeleton)
        
        self.save_debug_image(skeleton, "4_skeleton.png", "Skeleton")
        return skeleton

    def detect_minutiae(self, skeleton):
        """Detect minutiae points in the skeleton image"""
        minutiae = {
            'termination': [],
            'bifurcation': [],
            'crossing': []
        }
        
        # Pad the image to handle border pixels
        padded = np.pad(skeleton, ((1,1), (1,1)), mode='constant')
        
        # Iterate through pixels (excluding borders)
        for i in range(1, padded.shape[0]-1):
            for j in range(1, padded.shape[1]-1):
                if padded[i,j] == 0:  # Skip background pixels
                    continue
                    
                # Get 8-neighborhood
                neighbors = padded[i-1:i+2, j-1:j+2].flatten()
                center = neighbors[4]  # Center pixel
                neighbors = np.delete(neighbors, 4)  # Remove center
                
                # Count white pixels in neighborhood
                white_count = np.sum(neighbors > 0)
                
                if white_count == 1:
                    minutiae['termination'].append((j-1, i-1))
                elif white_count == 3:
                    minutiae['bifurcation'].append((j-1, i-1))
                elif white_count > 3:
                    minutiae['crossing'].append((j-1, i-1))
        
        return minutiae

    def visualize_minutiae(self, image, minutiae):
        """Draw detected minutiae points on the image"""
        # Convert to color if grayscale
        if len(image.shape) == 2:
            marked = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        else:
            marked = image.copy()
        
        # Draw each type of minutiae with different colors and shapes
        for mtype, points in minutiae.items():
            color = self.minutiae_colors[mtype]
            for x, y in points:
                if mtype == 'termination':
                    cv2.circle(marked, (x, y), 3, color, -1)
                elif mtype == 'bifurcation':
                    cv2.drawMarker(marked, (x, y), color, 
                                 markerType=cv2.MARKER_TRIANGLE_UP, 
                                 markerSize=5)
                else:  # crossing
                    cv2.drawMarker(marked, (x, y), color, 
                                 markerType=cv2.MARKER_STAR, 
                                 markerSize=5)
        
        self.save_debug_image(marked, "5_minutiae_marked.png", "Minutiae Points")
        return marked

    def process_fingerprint(self, image):
        """Process fingerprint image and detect minutiae"""
        # Preprocess
        preprocessed = self.preprocess(image)
        
        # Get skeleton
        skeleton = self.get_skeleton(preprocessed)
        
        # Detect minutiae
        minutiae = self.detect_minutiae(skeleton)
        
        # Visualize results
        marked = self.visualize_minutiae(skeleton, minutiae)
        
        return skeleton, minutiae, marked 