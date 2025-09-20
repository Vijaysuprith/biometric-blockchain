# Biometric Blockchain with Fingerprint-based Secret Sharing

A secure system that combines biometric authentication with blockchain technology and implements a novel fingerprint-based secret sharing mechanism.

## Features

### 1. Fingerprint Processing
- Advanced minutiae extraction from fingerprint images
- Quadrant-based minutiae point detection and classification
- Robust fingerprint feature vector generation
- Support for various fingerprint image formats

### 2. Secret Sharing Mechanism
- Divides fingerprint into quadrants for distributed message embedding
- Triple AES encryption for enhanced security:
  - Three layers of 256-bit AES encryption
  - CBC (Cipher Block Chaining) mode
  - Unique IV (Initialization Vector) for each encryption layer
- Efficient byte-level data storage in minutiae points
- CRC32 checksum verification for data integrity
- Visual debugging output for embedded data

### 3. Blockchain Integration
- Secure storage of fingerprint features
- Immutable transaction history
- Cryptographic verification of fingerprint authenticity

## Technical Details

### Secret Sharing Process
1. **Minutiae Detection**
   - Processes fingerprint image to extract minutiae points
   - Typically detects 800+ minutiae points in a standard fingerprint
   - Points are classified by position and orientation

2. **Quadrant Division**
   - Divides fingerprint into four quadrants
   - Maintains spatial distribution of embedded data
   - Provides visual markers for each quadrant

3. **Message Embedding**
   - Triple AES encryption of message:
     - Each stage uses a unique 256-bit key and 128-bit IV
     - CBC mode ensures encryption chain security
     - Proper padding for block alignment
   - Efficient byte-level storage:
     - Each minutiae point stores 3 bytes (one per color channel)
     - Supports large messages with minimal point usage
     - Typically uses only 15-20% of available points

4. **Data Verification**
   - CRC32 checksum for message integrity
   - Visual confirmation through debug images
   - Automatic validation during extraction

### Security Features
- Triple-layer AES encryption (256-bit keys)
- Unique initialization vectors for each encryption layer
- Checksum verification for data integrity
- Distributed storage across fingerprint quadrants
- Blockchain-based immutable record keeping

## Project Structure
```
biometric-blockchain/
├── src/
│   ├── biometric/
│   │   ├── fingerprint.py      # Core fingerprint processing
│   │   └── secret_sharing.py   # Secret sharing implementation
│   ├── main.py                 # Main application logic
│   └── test_secret_sharing.py  # Test script
├── data/
│   └── test_data/             # Test fingerprint images
└── output/                    # Generated output files
```

## Usage Example

```python
# Initialize the system
processor = SecretSharingFingerprint()

# Load and process fingerprint
image = cv2.imread("fingerprint.jpg")
minutiae = processor.detect_minutiae_points(image)

# Embed secret message
message = "Your secret message"
embedded_image, quadrants, center, markers = processor.embed_message(image, message)

# Extract message
extracted_message = processor.extract_message(embedded_image, quadrants, center, markers)
```

## Output Files
1. `output/6_quadrants.png`: Visualization of fingerprint quadrants
2. `output/7_embedded.png`: Fingerprint with embedded data

## Dependencies
- OpenCV (cv2)
- NumPy
- PyCrypto
- Python 3.7+

## Installation
1. Clone the repository:
```bash
git clone https://github.com/yourusername/biometric-blockchain.git
cd biometric-blockchain
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Testing
Run the test script to verify functionality:
```bash
cd src
python test_secret_sharing.py
```

## Security Considerations
- Keep encryption keys secure
- Use strong passwords for blockchain access
- Regularly backup fingerprint templates
- Monitor system logs for unauthorized access attempts
- Update dependencies regularly for security patches

## Future Enhancements
1. Multi-fingerprint secret sharing
2. Advanced error correction
3. Support for additional biometric modalities
4. Enhanced blockchain integration
5. Real-time processing optimization

## License
[Your chosen license]

## Contributors
[Your name and other contributors]

## Contact
[Your contact information] 