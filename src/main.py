import cv2
import numpy as np
from biometric.secret_sharing import SecretSharingFingerprint
from blockchain.chain import Blockchain
import os
import uuid
import hashlib
import argparse

class BiometricBlockchainSystem:
    def __init__(self):
        """Initialize the biometric blockchain system"""
        self.fingerprint_processor = SecretSharingFingerprint()
        self.blockchain = Blockchain.load_chain()
        os.makedirs("output", exist_ok=True)
    
    def process_fingerprint(self, image_path, user_id=None, fast: bool = False):
        """Process a fingerprint image and add it to the blockchain"""
        # Load and process image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError("Could not load image")
        
        # Fast mode: downscale image for speed
        if fast:
            h, w = image.shape[:2]
            scale = 400.0 / max(h, w) if max(h, w) > 400 else 1.0
            if scale < 1.0:
                image = cv2.resize(image, (int(w*scale), int(h*scale)), interpolation=cv2.INTER_AREA)
        
        # Extract minutiae and generate feature vector
        minutiae = self.fingerprint_processor.detect_minutiae_points(image)
        feature_vector = self.create_feature_vector(minutiae)
        
        # Generate unique ID if not provided
        fingerprint_id = user_id or str(uuid.uuid4())
        
        # Add to blockchain
        block = self.blockchain.add_fingerprint(fingerprint_id, feature_vector)
        
        # Save blockchain
        self.blockchain.save_chain()
        
        return fingerprint_id, block.hash
    
    def verify_fingerprint(self, image_path, fingerprint_id):
        """Verify a fingerprint against the blockchain"""
        # Load and process image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError("Could not load image")
        
        # Extract minutiae and generate feature vector
        minutiae = self.fingerprint_processor.detect_minutiae_points(image)
        feature_vector = self.create_feature_vector(minutiae)
        
        # Verify against blockchain
        is_verified, encrypted_data = self.blockchain.verify_fingerprint(
            fingerprint_id, feature_vector
        )
        
        return is_verified, encrypted_data
    
    def _compute_image_hash(self, image_path):
        """Compute a SHA-256 hash of the image file bytes for exact match checks."""
        with open(image_path, 'rb') as f:
            data = f.read()
        return hashlib.sha256(data).hexdigest()

    def has_fingerprint(self, fingerprint_id):
        """Return True if the fingerprint_id exists in the blockchain."""
        for block in reversed(self.blockchain.chain):
            for tx in block.transactions:
                if tx.get('fingerprint_id') == fingerprint_id:
                    return True
        return False

    def embed_secret_message(self, image_path, message, fingerprint_id=None, fast: bool = False):
        """Embed a secret message in a fingerprint and store in blockchain"""
        # Load and process image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError("Could not load image")
        
        # Fast mode: downscale image for speed
        if fast:
            h, w = image.shape[:2]
            scale = 400.0 / max(h, w) if max(h, w) > 400 else 1.0
            if scale < 1.0:
                image = cv2.resize(image, (int(w*scale), int(h*scale)), interpolation=cv2.INTER_AREA)
        
        # Embed message
        embedded_image, quadrants, center, markers = self.fingerprint_processor.embed_message(
            image.copy(), message
        )
        
        # Save embedded image
        output_path = "output/embedded_data.png"
        cv2.imwrite(output_path, embedded_image)
        
        # IMPORTANT: Feature vector must come from the user's fingerprint (not the embedded image)
        minutiae = self.fingerprint_processor.detect_minutiae_points(image)
        feature_vector = self.create_feature_vector(minutiae)
        
        # Generate unique ID if not provided
        fingerprint_id = fingerprint_id or str(uuid.uuid4())
        
        # Create metadata for blockchain
        metadata = {
            'quadrants': self.serialize_quadrants(quadrants),
            'center': center,
            'has_embedded_data': True,
            'image_sha256': self._compute_image_hash(image_path)
        }
        
        # Add to blockchain
        block = self.blockchain.add_fingerprint(fingerprint_id, feature_vector, metadata)
        self.blockchain.save_chain()
        
        return fingerprint_id, output_path
    
    def get_block_hash_for_fingerprint(self, fingerprint_id):
        """Return the block hash that first recorded the fingerprint_id in the chain, or None."""
        for block in self.blockchain.chain:
            for tx in getattr(block, 'transactions', []) or []:
                if tx.get('fingerprint_id') == fingerprint_id:
                    return getattr(block, 'hash', None)
        return None

    def extract_secret_message(self, embedded_image_path, verify_image_path, fingerprint_id):
        """Extract a secret message only if the provided fingerprint matches the stored template.

        embedded_image_path: path to the image that contains the embedded data
        verify_image_path: path to a fresh fingerprint image used for verification
        fingerprint_id: the identifier used when embedding
        """
        # Load verification image (fresh scan)
        verify_image = cv2.imread(verify_image_path)
        if verify_image is None:
            raise ValueError("Could not load verification fingerprint image")

        # Verify fingerprint and get metadata
        is_verified, metadata = self.blockchain.verify_fingerprint(
            fingerprint_id,
            self.create_feature_vector(
                self.fingerprint_processor.detect_minutiae_points(verify_image)
            )
        )

        if not is_verified:
            raise ValueError("Fingerprint verification failed: mismatch with stored template")

        if not metadata or not metadata.get('has_embedded_data'):
            raise ValueError("No embedded data found for this fingerprint")

        # Database-mode strict check: the verification image must be byte-identical to the enrolled image
        enrolled_hash = metadata.get('image_sha256')
        if enrolled_hash:
            current_hash = self._compute_image_hash(verify_image_path)
            if current_hash != enrolled_hash:
                raise ValueError("Fingerprint image mismatch: not the same as the enrolled image")

        # Load embedded image
        embedded_image = cv2.imread(embedded_image_path)
        if embedded_image is None:
            raise ValueError("Could not load embedded image")

        # Extract message using metadata
        quadrants = self.deserialize_quadrants(metadata['quadrants'])
        message = self.fingerprint_processor.extract_message(
            embedded_image, quadrants, metadata['center']
        )

        return message
    
    def create_feature_vector(self, minutiae):
        """Create a feature vector from minutiae points"""
        if isinstance(minutiae, dict):
            # Create a more robust feature vector
            features = []
            
            # Count of each minutiae type
            termination_count = len(minutiae.get('termination', []))
            bifurcation_count = len(minutiae.get('bifurcation', []))
            crossing_count = len(minutiae.get('crossing', []))
            
            # Add counts as features
            features.extend([termination_count, bifurcation_count, crossing_count])
            
            # Add normalized positions of minutiae points
            all_points = []
            for points in minutiae.values():
                all_points.extend(points)
            
            if all_points:
                # Normalize coordinates to 0-1 range
                points_array = np.array(all_points)
                if len(points_array) > 0:
                    # Normalize by image dimensions (assuming standard size)
                    normalized_points = points_array / 400.0  # Adjust based on your image size
                    # Flatten and add to features
                    features.extend(normalized_points.flatten().tolist())
            
            # Add density features
            total_minutiae = termination_count + bifurcation_count + crossing_count
            features.append(total_minutiae)
            
            return features
        return minutiae
    
    def serialize_quadrants(self, quadrants):
        """Serialize quadrants for blockchain storage"""
        serialized = {}
        for q_id, quad in quadrants.items():
            serialized[str(q_id)] = {
                'points': quad['points'],
                'color': quad['color']
            }
        return serialized
    
    def deserialize_quadrants(self, serialized):
        """Deserialize quadrants from blockchain storage"""
        quadrants = {}
        for q_id, quad in serialized.items():
            quadrants[int(q_id)] = {
                'points': quad['points'],
                'color': quad['color']
            }
        return quadrants

def main():
    parser = argparse.ArgumentParser(description="Biometric Blockchain CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    # process
    p_process = sub.add_parser("process", help="Process a fingerprint and add to chain")
    p_process.add_argument("--image", required=True, help="Path to fingerprint image")
    p_process.add_argument("--id", required=False, help="User fingerprint id")

    # embed
    p_embed = sub.add_parser("embed", help="Embed a secret message into a fingerprint")
    p_embed.add_argument("--image", required=True, help="Path to fingerprint image (enrollment)")
    p_embed.add_argument("--message", required=True, help="Secret message to embed")
    p_embed.add_argument("--id", required=False, help="User fingerprint id (reuses if exists)")

    # extract
    p_extract = sub.add_parser("extract", help="Extract message using verification image")
    p_extract.add_argument("--embedded", required=True, help="Path to embedded image")
    p_extract.add_argument("--verify", required=True, help="Path to verification fingerprint image")
    p_extract.add_argument("--id", required=True, help="User fingerprint id")

    # verify
    p_verify = sub.add_parser("verify", help="Verify a fingerprint against stored template")
    p_verify.add_argument("--image", required=True, help="Path to fingerprint image")
    p_verify.add_argument("--id", required=True, help="User fingerprint id")

    args = parser.parse_args()

    system = BiometricBlockchainSystem()

    def require_file(path, label):
        if not os.path.exists(path):
            raise SystemExit(f"Error: {label} not found: {path}")

    if args.command == "process":
        require_file(args.image, "Image")
        try:
            fid, blk = system.process_fingerprint(args.image, user_id=args.id)
            print(f"Processed fingerprint. ID: {fid}, Block: {blk}")
        except Exception as e:
            raise SystemExit(f"Error processing fingerprint: {e}")

    elif args.command == "embed":
        require_file(args.image, "Enrollment image")
        try:
            fid, outp = system.embed_secret_message(args.image, args.message, fingerprint_id=args.id)
            print(f"Message embedded. ID: {fid}. Output saved to: {outp}")
        except Exception as e:
            raise SystemExit(f"Error embedding message: {e}")

    elif args.command == "extract":
        require_file(args.embedded, "Embedded image")
        require_file(args.verify, "Verification image")
        if not system.has_fingerprint(args.id):
            raise SystemExit(f"Error: Fingerprint ID not found in chain: {args.id}")
        try:
            msg = system.extract_secret_message(args.embedded, args.verify, args.id)
            print(f"Extracted message: {msg}")
        except Exception as e:
            raise SystemExit(f"Error extracting message: {e}")

    elif args.command == "verify":
        require_file(args.image, "Image")
        if not system.has_fingerprint(args.id):
            raise SystemExit(f"Error: Fingerprint ID not found in chain: {args.id}")
        try:
            ok, _ = system.verify_fingerprint(args.image, args.id)
            print("Verified" if ok else "Not verified")
        except Exception as e:
            raise SystemExit(f"Error verifying fingerprint: {e}")

if __name__ == "__main__":
    main() 