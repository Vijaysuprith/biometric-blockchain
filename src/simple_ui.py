import os
import cv2
import json
from main import BiometricBlockchainSystem

class SimpleFingerprintUI:
    def __init__(self):
        self.system = BiometricBlockchainSystem()
        self.fingerprint_db = "fingerprint_database.json"
        self.load_database()
        
    def load_database(self):
        """Load or create fingerprint database"""
        if os.path.exists(self.fingerprint_db):
            with open(self.fingerprint_db, 'r') as f:
                self.db = json.load(f)
        else:
            # Initialize with test data
            self.db = {
                "user1": {
                    "name": "John Smith",
                    "image_path": "./test_data/fingerprint.jpg",
                    "description": "Right thumb - High quality scan"
                }
            }
            self.save_database()
    
    def save_database(self):
        """Save fingerprint database"""
        with open(self.fingerprint_db, 'w') as f:
            json.dump(self.db, f, indent=2)
    
    def show_available_fingerprints(self):
        """Display all available fingerprints with numbers"""
        print("\n=== Available Fingerprints ===")
        fingerprints = list(self.db.items())
        for i, (user_id, info) in enumerate(fingerprints, 1):
            print(f"{i}. {user_id}: {info['name']} - {info['description']}")
        print()
        return fingerprints
    
    def select_fingerprint(self, prompt="Select fingerprint"):
        """Let user select a fingerprint from database using numbers"""
        fingerprints = self.show_available_fingerprints()
        while True:
            try:
                choice = input(f"{prompt} (1-{len(fingerprints)}): ").strip()
                if choice.lower() == 'q':
                    return None
                
                choice_num = int(choice)
                if 1 <= choice_num <= len(fingerprints):
                    user_id = fingerprints[choice_num - 1][0]
                    print(f"Selected: {self.db[user_id]['name']}")
                    return user_id
                else:
                    print(f"Please enter a number between 1 and {len(fingerprints)}")
            except ValueError:
                print("Please enter a valid number or 'q' to quit")
            except KeyboardInterrupt:
                print("\nOperation cancelled")
                return None
    
    def add_fingerprint(self):
        """Add a new fingerprint to database"""
        print("\n=== Add New Fingerprint ===")
        user_id = input("Enter user ID: ").strip()
        if user_id in self.db:
            print(f"Error: User ID '{user_id}' already exists")
            return
        
        name = input("Enter user name: ").strip()
        image_path = input("Enter image path: ").strip()
        description = input("Enter description: ").strip()
        
        if not os.path.exists(image_path):
            print(f"Error: Image file not found: {image_path}")
            return
        
        # Add to database
        self.db[user_id] = {
            "name": name,
            "image_path": image_path,
            "description": description
        }
        self.save_database()
        
        # Process fingerprint
        try:
            fingerprint_id, block_hash = self.system.process_fingerprint(image_path, user_id)
            print(f"✓ Fingerprint added successfully! ID: {fingerprint_id}")
        except Exception as e:
            print(f"Error processing fingerprint: {e}")
    
    def embed_message(self):
        """Embed a secret message using selected fingerprint"""
        print("\n=== Embed Secret Message ===")
        user_id = self.select_fingerprint("Select fingerprint to embed message")
        
        if user_id is None:
            return
        
        image_path = self.db[user_id]["image_path"]
        message = input("Enter secret message: ").strip()
        
        try:
            fingerprint_id, output_path = self.system.embed_secret_message(
                image_path, message, user_id
            )
            print(f"✓ Message embedded successfully!")
            print(f"  User ID: {fingerprint_id}")
            print(f"  Output: {output_path}")
        except Exception as e:
            print(f"Error embedding message: {e}")
    
    def extract_message(self):
        """Extract secret message using selected fingerprint"""
        print("\n=== Extract Secret Message ===")
        user_id = self.select_fingerprint("Select fingerprint to verify and extract")
        
        if user_id is None:
            return
        
        # Check if embedded data exists
        embedded_path = "src/output/embedded_data.png"
        if not os.path.exists(embedded_path):
            print("Error: No embedded data found. Please embed a message first.")
            return
        
        image_path = self.db[user_id]["image_path"]
        
        try:
            message = self.system.extract_secret_message(
                embedded_path, image_path, user_id
            )
            print(f"✓ Message extracted successfully!")
            print(f"  Secret: {message}")
        except Exception as e:
            print(f"Error extracting message: {e}")
    
    def verify_fingerprint(self):
        """Verify a fingerprint against stored template"""
        print("\n=== Verify Fingerprint ===")
        user_id = self.select_fingerprint("Select fingerprint to verify")
        
        if user_id is None:
            return
        
        image_path = self.db[user_id]["image_path"]
        
        try:
            is_verified, metadata = self.system.verify_fingerprint(image_path, user_id)
            if is_verified:
                print(f"✓ Fingerprint verified successfully!")
                if metadata and metadata.get('has_embedded_data'):
                    print("  Has embedded secret data")
                else:
                    print("  No embedded data found")
            else:
                print("✗ Fingerprint verification failed")
        except Exception as e:
            print(f"Error verifying fingerprint: {e}")
    
    def run(self):
        """Main UI loop"""
        while True:
            print("\n" + "="*50)
            print("BIOMETRIC BLOCKCHAIN - SIMPLE UI")
            print("="*50)
            print("1. Show available fingerprints")
            print("2. Add new fingerprint")
            print("3. Embed secret message")
            print("4. Extract secret message")
            print("5. Verify fingerprint")
            print("6. Exit")
            
            choice = input("\nSelect option (1-6): ").strip()
            
            if choice == "1":
                self.show_available_fingerprints()
            elif choice == "2":
                self.add_fingerprint()
            elif choice == "3":
                self.embed_message()
            elif choice == "4":
                self.extract_message()
            elif choice == "5":
                self.verify_fingerprint()
            elif choice == "6":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please select 1-6.")

if __name__ == "__main__":
    ui = SimpleFingerprintUI()
    ui.run()
