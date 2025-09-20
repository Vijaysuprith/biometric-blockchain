import cv2
import numpy as np
from .fingerprint import FingerprintProcessor
import os
import zlib
import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
import json

class SecretSharingFingerprint(FingerprintProcessor):
    def __init__(self):
        super().__init__()
        self.quadrant_colors = [
            (255, 0, 0),    # Red for Q1 (top-right)
            (0, 255, 0),    # Green for Q2 (bottom-right)
            (0, 0, 255),    # Blue for Q3 (bottom-left)
            (255, 255, 0)   # Yellow for Q4 (top-left)
        ]
        self.marker_value = 42  # Special value to mark embedded points
        # Generate random keys for triple AES
        self.keys = [os.urandom(32) for _ in range(3)]  # 256-bit keys
        self.ivs = [os.urandom(16) for _ in range(3)]   # 128-bit IVs

    def detect_minutiae_points(self, image):
        """Detect minutiae points in the fingerprint image"""
        # Process the image and extract minutiae
        skeleton, minutiae, _ = self.process_fingerprint(image)
        return minutiae

    def triple_encrypt(self, message):
        """Apply triple AES encryption"""
        ciphertext = message.encode('utf-8')
        
        print("\nTriple AES Encryption Process:")
        print(f"Original message: {message}")
        
        for i in range(3):
            padder = padding.PKCS7(128).padder()
            padded_data = padder.update(ciphertext) + padder.finalize()
            
            cipher = Cipher(algorithms.AES(self.keys[i]), modes.CBC(self.ivs[i]), backend=default_backend())
            encryptor = cipher.encryptor()
            ciphertext = encryptor.update(padded_data) + encryptor.finalize()
            
            print(f"Stage {i+1} encryption:")
            print(f"- Using key {i+1}: {base64.b64encode(self.keys[i]).decode('utf-8')}")
            print(f"- Using IV {i+1}: {base64.b64encode(self.ivs[i]).decode('utf-8')}")
            print(f"- Encrypted data: {base64.b64encode(ciphertext).decode('utf-8')}")
        
        # Combine keys, IVs and ciphertext for storage
        metadata = {
            'keys': [base64.b64encode(key).decode('utf-8') for key in self.keys],
            'ivs': [base64.b64encode(iv).decode('utf-8') for iv in self.ivs],
            'data': base64.b64encode(ciphertext).decode('utf-8')
        }
        return metadata

    def triple_decrypt(self, metadata):
        """Apply triple AES decryption"""
        # Extract keys, IVs and ciphertext
        keys = [base64.b64decode(key) for key in metadata['keys']]
        ivs = [base64.b64decode(iv) for iv in metadata['ivs']]
        ciphertext = base64.b64decode(metadata['data'])
        
        print("\nTriple AES Decryption Process:")
        
        # Apply decryption in reverse order
        plaintext = ciphertext
        for i in range(2, -1, -1):
            cipher = Cipher(algorithms.AES(keys[i]), modes.CBC(ivs[i]), backend=default_backend())
            decryptor = cipher.decryptor()
            padded_data = decryptor.update(plaintext) + decryptor.finalize()
            
            unpadder = padding.PKCS7(128).unpadder()
            plaintext = unpadder.update(padded_data) + unpadder.finalize()
            
            print(f"Stage {3-i} decryption:")
            print(f"- Using key {i+1}: {metadata['keys'][i]}")
            print(f"- Using IV {i+1}: {metadata['ivs'][i]}")
            print(f"- Decrypted data: {base64.b64encode(plaintext).decode('utf-8') if i > 0 else plaintext.decode('utf-8')}")
        
        return plaintext.decode('utf-8')

    def divide_into_quadrants(self, minutiae, image_shape):
        """Divide minutiae points into quadrants"""
        h, w = image_shape[:2]
        center_x, center_y = w // 2, h // 2
        
        quadrants = {
            0: {'points': [], 'color': self.quadrant_colors[0]},  # Top-right
            1: {'points': [], 'color': self.quadrant_colors[1]},  # Bottom-right
            2: {'points': [], 'color': self.quadrant_colors[2]},  # Bottom-left
            3: {'points': [], 'color': self.quadrant_colors[3]}   # Top-left
        }
        
        # Combine all minutiae points
        all_points = []
        for points in minutiae.values():
            all_points.extend(points)
        
        # Sort points by distance from center for consistent ordering
        center = np.array([center_x, center_y])
        all_points.sort(key=lambda p: np.linalg.norm(np.array(p) - center))
        
        # Distribute points to quadrants
        for x, y in all_points:
            if x >= center_x and y < center_y:
                quadrants[0]['points'].append((x, y))
            elif x >= center_x and y >= center_y:
                quadrants[1]['points'].append((x, y))
            elif x < center_x and y >= center_y:
                quadrants[2]['points'].append((x, y))
            else:
                quadrants[3]['points'].append((x, y))
        
        return quadrants, (center_x, center_y)

    def visualize_quadrants(self, image, quadrants, center):
        """Visualize quadrants and their points with detailed information"""
        # Convert to color if grayscale
        if len(image.shape) == 2:
            marked = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        else:
            marked = image.copy()
        
        center_x, center_y = center
        h, w = image.shape[:2]
        
        # Draw quadrant lines with thicker width
        cv2.line(marked, (center_x, 0), (center_x, h), (255, 255, 255), 2)
        cv2.line(marked, (0, center_y), (w, center_y), (255, 255, 255), 2)
        
        # Add quadrant labels with better positioning and larger font
        quadrant_info = [
            {"id": "Q1", "pos": (center_x + 50, center_y - 50), "desc": "Top-Right"},
            {"id": "Q2", "pos": (center_x + 50, center_y + 70), "desc": "Bottom-Right"},
            {"id": "Q3", "pos": (center_x - 120, center_y + 70), "desc": "Bottom-Left"},
            {"id": "Q4", "pos": (center_x - 120, center_y - 50), "desc": "Top-Left"}
        ]
        
        # Draw points and information for each quadrant
        total_points = 0
        for q_id, quad in quadrants.items():
            color = quad['color']
            points = quad['points']
            total_points += len(points)
            
            # Draw quadrant label and info
            label_pos = quadrant_info[q_id]["pos"]
            cv2.putText(marked, f"{quadrant_info[q_id]['id']}", 
                       (label_pos[0], label_pos[1]), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 2)
            
            # Draw points with numbers
            for idx, (x, y) in enumerate(points):
                # Draw point with larger radius
                cv2.circle(marked, (x, y), 3, color, -1)
                
                # Draw point index for first few points
                if idx < 5:  # Show first 5 point numbers in each quadrant
                    cv2.putText(marked, str(idx), (x+5, y+5),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
            
            # Add point count for each quadrant
            count_pos = (label_pos[0], label_pos[1] + 20)
            cv2.putText(marked, f"Points: {len(points)}", 
                       count_pos, cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, color, 1)
        
        # Add total points count at the top
        cv2.putText(marked, f"Total Points: {total_points}", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.7, (255, 255, 255), 2)
        
        # Add legend at the bottom
        legend_y = h - 60
        cv2.putText(marked, "Legend:", (10, legend_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        cv2.putText(marked, "- White lines: Quadrant divisions", 
                   (10, legend_y + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(marked, "- Colored dots: Minutiae points", 
                   (10, legend_y + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Save debug image with timestamp
        debug_path = os.path.join("output", "quadrants_detailed.png")
        cv2.imwrite(debug_path, marked)
        
        return marked

    def embed_message(self, image, message):
        """Embed a secret message into the fingerprint image"""
        # Process fingerprint and get minutiae
        skeleton, minutiae, _ = self.process_fingerprint(image)
        
        # Divide into quadrants
        quadrants, center = self.divide_into_quadrants(minutiae, image.shape)
        
        # Create visualization before embedding
        marked_original = self.visualize_quadrants(skeleton, quadrants, center)
        cv2.imwrite("output/1_original_quadrants.png", marked_original)
        
        # Triple encrypt the message
        encrypted_metadata = self.triple_encrypt(message)
        
        # Convert encrypted data to string for embedding
        metadata_str = json.dumps(encrypted_metadata)
        
        # Add checksum
        checksum = zlib.crc32(metadata_str.encode()) & 0xFFFFFFFF
        message_with_metadata = f"{metadata_str}|{checksum}"
        
        # Debug print
        print(f"\nQuadrant Statistics:")
        for q_id, quad in quadrants.items():
            print(f"Quadrant {q_id+1}: {len(quad['points'])} points")
        
        # Convert message to bytes
        message_bytes = message_with_metadata.encode('utf-8')
        msg_len = len(message_bytes)
        len_bytes = msg_len.to_bytes(4, byteorder='big')
        data_to_embed = len_bytes + message_bytes
        
        # Calculate points needed
        total_bytes = len(data_to_embed)
        total_points_needed = (total_bytes + 2) // 3
        
        print(f"\nEmbedding Statistics:")
        print(f"- Total bytes to embed: {total_bytes}")
        print(f"- Points needed: {total_points_needed}")
        
        # Collect all points
        all_points = []
        for q_id in range(4):
            points = quadrants[q_id]['points']
            all_points.extend(points)
            print(f"- Quadrant {q_id+1} contribution: {len(points)} points")
        
        if len(all_points) < total_points_needed:
            raise ValueError(f"Not enough points to embed data (need {total_points_needed}, have {len(all_points)})")
        
        # Create output image
        embedded = np.zeros((image.shape[0], image.shape[1], 3), dtype=np.uint8)
        embedded[:,:] = skeleton[:,:,np.newaxis] if len(skeleton.shape) == 2 else skeleton
        
        # Add marker channel for embedded points
        markers = np.zeros((image.shape[0], image.shape[1]), dtype=np.uint8)
        
        # Embed data
        byte_idx = 0
        used_points = []
        for i in range(total_points_needed):
            x, y = all_points[i]
            markers[y, x] = self.marker_value
            used_points.append((x, y))
            
            for c in range(3):
                if byte_idx < total_bytes:
                    embedded[y, x, c] = data_to_embed[byte_idx]
                    byte_idx += 1
                else:
                    embedded[y, x, c] = 0
        
        # Create visualization of used points
        marked_embedded = marked_original.copy()
        for x, y in used_points:
            cv2.circle(marked_embedded, (x, y), 5, (0, 255, 255), -1)  # Yellow highlight
        cv2.imwrite("output/2_embedded_points.png", marked_embedded)
        
        print(f"\nEmbedding Complete:")
        print(f"- Total points used: {len(used_points)}")
        print(f"- Bytes embedded: {byte_idx}")
        print(f"- Visualizations saved to:")
        print("  * output/1_original_quadrants.png")
        print("  * output/2_embedded_points.png")
        
        return embedded, quadrants, center, markers

    def extract_message(self, image, quadrants, center, markers=None):
        """Extract the secret message from the fingerprint image"""
        # Collect all points while preserving quadrant order
        all_points = []
        for q_id in range(4):
            all_points.extend(quadrants[q_id]['points'])
        
        # Extract bytes from marked points
        extracted_bytes = bytearray()
        for x, y in all_points:
            if markers is not None and markers[y, x] != self.marker_value:
                continue
                
            # Extract one byte from each color channel
            for c in range(3):
                extracted_bytes.append(image[y, x, c])
        
        try:
            # Extract length (first 4 bytes)
            msg_len = int.from_bytes(extracted_bytes[:4], byteorder='big')
            print(f"Debug - Expected message length: {msg_len}")
            
            # Extract message bytes
            message_bytes = extracted_bytes[4:4 + msg_len]
            if len(message_bytes) < msg_len:
                return f"Error: Not enough bytes extracted. Need {msg_len}, got {len(message_bytes)}"
            
            # Convert to string
            message_with_metadata = message_bytes.decode('utf-8')
            print(f"Debug - Extracted message with metadata: {message_with_metadata}")
            
            # Split encoded message and checksum
            if '|' not in message_with_metadata:
                return "Error: No checksum separator found in extracted message"
                
            metadata_str, checksum_str = message_with_metadata.rsplit('|', 1)
            try:
                checksum = int(checksum_str)
            except ValueError:
                return f"Error: Invalid checksum format: {checksum_str}"
            
            # Verify checksum
            calculated_checksum = zlib.crc32(metadata_str.encode()) & 0xFFFFFFFF
            if calculated_checksum != checksum:
                return f"Error: Checksum verification failed (expected {checksum}, got {calculated_checksum})"
            
            # Parse the metadata
            try:
                metadata = json.loads(metadata_str)
            except json.JSONDecodeError as e:
                return f"Error: Invalid JSON format: {str(e)}"
            
            # Decrypt the message
            decrypted_message = self.triple_decrypt(metadata)
            return decrypted_message
                
        except Exception as e:
            return f"Error extracting message: {str(e)}" 