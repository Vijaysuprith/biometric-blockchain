from main import BiometricBlockchainSystem
import os

def test_blockchain_system():
    """Test the biometric blockchain system"""
    print("Initializing Biometric Blockchain System...")
    system = BiometricBlockchainSystem()
    
    # Test fingerprint processing
    print("\n1. Processing fingerprint...")
    fingerprint_id, block_hash = system.process_fingerprint("../test_data/fingerprint.jpg")
    print(f"Fingerprint processed:")
    print(f"- ID: {fingerprint_id}")
    print(f"- Block hash: {block_hash}")
    
    # Test message embedding
    print("\n2. Embedding secret message...")
    print("Enter your secret message to store in the blockchain:")
    message = input("> ")
    
    print("\nProcessing your message...")
    fp_id_with_message, output_path = system.embed_secret_message(
        "../test_data/fingerprint.jpg",
        message,
        fingerprint_id
    )
    print(f"\nMessage embedded successfully:")
    print(f"- Fingerprint ID: {fp_id_with_message}")
    print(f"- Output saved to: {output_path}")
    
    # Test fingerprint verification
    print("\n3. Verifying fingerprint...")
    is_verified, metadata = system.verify_fingerprint(output_path, fingerprint_id)
    print(f"Verification result: {'Success' if is_verified else 'Failed'}")
    if metadata:
        print("Metadata found in blockchain")
    
    # Test message extraction
    print("\n4. Extracting message...")
    try:
        extracted_message = system.extract_secret_message(
            output_path, "../test_data/fingerprint.jpg", fingerprint_id
        )
        print(f"Extracted message: {extracted_message}")
        print(f"Original message matches: {message == extracted_message}")
    except Exception as e:
        print(f"Error extracting message: {str(e)}")
    
    # Verify blockchain integrity
    print("\n5. Verifying blockchain integrity...")
    if system.blockchain.verify_chain():
        print("Blockchain integrity verified!")
        print(f"Current chain length: {len(system.blockchain.chain)} blocks")
        print("\nEach block represents:")
        print("- Block 1: Genesis Block")
        print("- Block 2: Original Fingerprint Storage")
        print("- Block 3: Fingerprint with Embedded Message")
    else:
        print("Warning: Blockchain integrity check failed!")

if __name__ == "__main__":
    # Create output directory if it doesn't exist
    os.makedirs("output", exist_ok=True)
    
    # Run the test
    test_blockchain_system() 