import cv2
import numpy as np
import matplotlib.pyplot as plt
import time
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import hashes, padding
from cryptography.hazmat.backends import default_backend
import os
import random
import string

class EncryptionAnalyzer:
    def __init__(self):
        self.backend = default_backend()
        self.key = os.urandom(32)  # 256-bit key
        self.iv = os.urandom(16)   # 128-bit IV
        
    def load_fingerprint_data(self, image_path):
        # Load fingerprint image
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        # Convert image to bytes
        return img.tobytes()
    
    def pad_data(self, data):
        padder = padding.PKCS7(128).padder()
        padded_data = padder.update(data)
        padded_data += padder.finalize()
        return padded_data
    
    def unpad_data(self, data):
        unpadder = padding.PKCS7(128).unpadder()
        unpadded_data = unpadder.update(data)
        unpadded_data += unpadder.finalize()
        return unpadded_data
    
    def triple_aes_encrypt(self, data):
        start_time = time.time()
        
        # Pad the data
        padded_data = self.pad_data(data)
        
        # First AES encryption
        cipher1 = Cipher(algorithms.AES(self.key), modes.CBC(self.iv), backend=self.backend)
        encryptor1 = cipher1.encryptor()
        encrypted1 = encryptor1.update(padded_data) + encryptor1.finalize()
        
        # Second AES encryption
        cipher2 = Cipher(algorithms.AES(self.key), modes.CBC(self.iv), backend=self.backend)
        encryptor2 = cipher2.encryptor()
        encrypted2 = encryptor2.update(encrypted1) + encryptor2.finalize()
        
        # Third AES encryption
        cipher3 = Cipher(algorithms.AES(self.key), modes.CBC(self.iv), backend=self.backend)
        encryptor3 = cipher3.encryptor()
        encrypted3 = encryptor3.update(encrypted2) + encryptor3.finalize()
        
        encryption_time = time.time() - start_time
        return encrypted3, encryption_time
    
    def triple_aes_decrypt(self, encrypted_data):
        start_time = time.time()
        
        # First AES decryption
        cipher3 = Cipher(algorithms.AES(self.key), modes.CBC(self.iv), backend=self.backend)
        decryptor3 = cipher3.decryptor()
        decrypted3 = decryptor3.update(encrypted_data) + decryptor3.finalize()
        
        # Second AES decryption
        cipher2 = Cipher(algorithms.AES(self.key), modes.CBC(self.iv), backend=self.backend)
        decryptor2 = cipher2.decryptor()
        decrypted2 = decryptor2.update(decrypted3) + decryptor2.finalize()
        
        # Third AES decryption
        cipher1 = Cipher(algorithms.AES(self.key), modes.CBC(self.iv), backend=self.backend)
        decryptor1 = cipher1.decryptor()
        decrypted1 = decryptor1.update(decrypted2) + decryptor1.finalize()
        
        # Unpad the decrypted data
        unpadded_data = self.unpad_data(decrypted1)
        
        decryption_time = time.time() - start_time
        return unpadded_data, decryption_time
    
    def aes_sha_encrypt(self, data):
        start_time = time.time()
        
        # SHA-256 hash
        digest = hashes.Hash(hashes.SHA256(), backend=self.backend)
        digest.update(data)
        hash_value = digest.finalize()
        
        # Pad and encrypt with AES
        padded_data = self.pad_data(data)
        cipher = Cipher(algorithms.AES(self.key), modes.CBC(self.iv), backend=self.backend)
        encryptor = cipher.encryptor()
        encrypted = encryptor.update(padded_data) + encryptor.finalize()
        
        encryption_time = time.time() - start_time
        return encrypted + hash_value, encryption_time
    
    def aes_sha_decrypt(self, encrypted_data):
        start_time = time.time()
        
        # Separate hash and encrypted data
        hash_value = encrypted_data[-32:]
        encrypted = encrypted_data[:-32]
        
        # AES decryption
        cipher = Cipher(algorithms.AES(self.key), modes.CBC(self.iv), backend=self.backend)
        decryptor = cipher.decryptor()
        decrypted = decryptor.update(encrypted) + decryptor.finalize()
        
        # Unpad the decrypted data
        unpadded_data = self.unpad_data(decrypted)
        
        # Verify hash
        digest = hashes.Hash(hashes.SHA256(), backend=self.backend)
        digest.update(unpadded_data)
        computed_hash = digest.finalize()
        
        if computed_hash != hash_value:
            raise ValueError("Hash verification failed")
        
        decryption_time = time.time() - start_time
        return unpadded_data, decryption_time
    
    def double_aes_sha_encrypt(self, data):
        start_time = time.time()
        
        # Pad the data
        padded_data = self.pad_data(data)
        
        # First AES encryption
        cipher1 = Cipher(algorithms.AES(self.key), modes.CBC(self.iv), backend=self.backend)
        encryptor1 = cipher1.encryptor()
        encrypted1 = encryptor1.update(padded_data) + encryptor1.finalize()
        
        # Second AES encryption
        cipher2 = Cipher(algorithms.AES(self.key), modes.CBC(self.iv), backend=self.backend)
        encryptor2 = cipher2.encryptor()
        encrypted2 = encryptor2.update(encrypted1) + encryptor2.finalize()
        
        # SHA-256 hash
        digest = hashes.Hash(hashes.SHA256(), backend=self.backend)
        digest.update(encrypted2)
        hash_value = digest.finalize()
        
        encryption_time = time.time() - start_time
        return encrypted2 + hash_value, encryption_time
    
    def double_aes_sha_decrypt(self, encrypted_data):
        start_time = time.time()
        
        # Separate hash and encrypted data
        hash_value = encrypted_data[-32:]
        encrypted = encrypted_data[:-32]
        
        # Verify hash
        digest = hashes.Hash(hashes.SHA256(), backend=self.backend)
        digest.update(encrypted)
        computed_hash = digest.finalize()
        
        if computed_hash != hash_value:
            raise ValueError("Hash verification failed")
        
        # First AES decryption
        cipher2 = Cipher(algorithms.AES(self.key), modes.CBC(self.iv), backend=self.backend)
        decryptor2 = cipher2.decryptor()
        decrypted2 = decryptor2.update(encrypted) + decryptor2.finalize()
        
        # Second AES decryption
        cipher1 = Cipher(algorithms.AES(self.key), modes.CBC(self.iv), backend=self.backend)
        decryptor1 = cipher1.decryptor()
        decrypted1 = decryptor1.update(decrypted2) + decryptor1.finalize()
        
        # Unpad the decrypted data
        unpadded_data = self.unpad_data(decrypted1)
        
        decryption_time = time.time() - start_time
        return unpadded_data, decryption_time
    
    def sha_encrypt(self, data):
        start_time = time.time()
        
        # SHA-256 hash
        digest = hashes.Hash(hashes.SHA256(), backend=self.backend)
        digest.update(data)
        hash_value = digest.finalize()
        
        encryption_time = time.time() - start_time
        return hash_value, encryption_time
    
    def sha_decrypt(self, hash_value):
        # SHA is one-way, so we just return the time
        return None, 0
    
    def aes_encrypt(self, data):
        start_time = time.time()
        
        # Pad and encrypt with AES
        padded_data = self.pad_data(data)
        cipher = Cipher(algorithms.AES(self.key), modes.CBC(self.iv), backend=self.backend)
        encryptor = cipher.encryptor()
        encrypted = encryptor.update(padded_data) + encryptor.finalize()
        
        encryption_time = time.time() - start_time
        return encrypted, encryption_time
    
    def aes_decrypt(self, encrypted_data):
        start_time = time.time()
        
        # AES decryption
        cipher = Cipher(algorithms.AES(self.key), modes.CBC(self.iv), backend=self.backend)
        decryptor = cipher.decryptor()
        decrypted = decryptor.update(encrypted_data) + decryptor.finalize()
        
        # Unpad the decrypted data
        unpadded_data = self.unpad_data(decrypted)
        
        decryption_time = time.time() - start_time
        return unpadded_data, decryption_time

def analyze_encryption_methods():
    analyzer = EncryptionAnalyzer()
    
    # Load fingerprint images
    fingerprint_dir = "fingerprints"
    if not os.path.exists(fingerprint_dir):
        print(f"Error: Directory {fingerprint_dir} not found")
        return
    
    fingerprint_files = [f for f in os.listdir(fingerprint_dir) if f.endswith(('.png', '.jpg', '.bmp'))]
    if not fingerprint_files:
        print(f"Error: No fingerprint images found in {fingerprint_dir}")
        return
    
    methods = {
        '3-AES': (analyzer.triple_aes_encrypt, analyzer.triple_aes_decrypt),
        'AES-SHA': (analyzer.aes_sha_encrypt, analyzer.aes_sha_decrypt),
        '2AES-SHA': (analyzer.double_aes_sha_encrypt, analyzer.double_aes_sha_decrypt),
        'SHA': (analyzer.sha_encrypt, analyzer.sha_decrypt),
        'AES': (analyzer.aes_encrypt, analyzer.aes_decrypt)
    }
    
    results = {method: {
        'encryption_times': [],
        'decryption_times': [],
        'throughput': [],
        'latency': [],
        'file_sizes': []
    } for method in methods}
    
    for method, (encrypt_func, decrypt_func) in methods.items():
        print(f"\nAnalyzing {method}...")
        for fingerprint_file in fingerprint_files:
            try:
                # Load fingerprint data
                data = analyzer.load_fingerprint_data(os.path.join(fingerprint_dir, fingerprint_file))
                file_size = len(data)
                results[method]['file_sizes'].append(file_size)
                
                # Measure encryption
                encrypted, enc_time = encrypt_func(data)
                results[method]['encryption_times'].append(enc_time)
                
                # Measure decryption
                if method != 'SHA':  # SHA is one-way
                    decrypted, dec_time = decrypt_func(encrypted)
                    results[method]['decryption_times'].append(dec_time)
                else:
                    results[method]['decryption_times'].append(0)
                
                # Calculate throughput (bytes per second)
                throughput = file_size / enc_time if enc_time > 0 else 0
                results[method]['throughput'].append(throughput)
                
                # Calculate latency (total time for encryption + decryption)
                latency = enc_time + (dec_time if method != 'SHA' else 0)
                results[method]['latency'].append(latency)
                
                print(f"File: {fingerprint_file}, Size: {file_size} bytes")
                print(f"Encryption time: {enc_time:.4f}s, Decryption time: {dec_time:.4f}s, "
                      f"Throughput: {throughput:.2f} bytes/s")
                
            except Exception as e:
                print(f"Error processing {fingerprint_file}: {str(e)}")
    
    # Create graphs
    plt.figure(figsize=(20, 15))
    
    # Calculate average values for each method
    method_names = list(methods.keys())
    avg_encryption_times = [np.mean(results[method]['encryption_times']) for method in method_names]
    avg_decryption_times = [np.mean(results[method]['decryption_times']) for method in method_names]
    avg_throughput = [np.mean(results[method]['throughput']) for method in method_names]
    avg_latency = [np.mean(results[method]['latency']) for method in method_names]
    avg_file_sizes = [np.mean(results[method]['file_sizes']) for method in method_names]
    
    # Encryption Time Efficiency
    plt.subplot(2, 2, 1)
    encryption_efficiency = [1/t if t > 0 else 0 for t in avg_encryption_times]
    plt.bar(method_names, encryption_efficiency)
    plt.xlabel('Encryption Method')
    plt.ylabel('Encryption Efficiency (1/seconds)')
    plt.title('Encryption Time Efficiency Comparison')
    plt.xticks(rotation=45)
    plt.grid(True)
    
    # Decryption Time Efficiency
    plt.subplot(2, 2, 2)
    decryption_efficiency = [1/t if t > 0 else 0 for t in avg_decryption_times]
    plt.bar(method_names, decryption_efficiency)
    plt.xlabel('Encryption Method')
    plt.ylabel('Decryption Efficiency (1/seconds)')
    plt.title('Decryption Time Efficiency Comparison')
    plt.xticks(rotation=45)
    plt.grid(True)
    
    # Throughput
    plt.subplot(2, 2, 3)
    plt.bar(method_names, avg_throughput)
    plt.xlabel('Encryption Method')
    plt.ylabel('Throughput (bytes/second)')
    plt.title('Throughput Comparison')
    plt.xticks(rotation=45)
    plt.grid(True)
    
    # Latency Efficiency
    plt.subplot(2, 2, 4)
    latency_efficiency = [1/t if t > 0 else 0 for t in avg_latency]
    plt.bar(method_names, latency_efficiency)
    plt.xlabel('Encryption Method')
    plt.ylabel('Latency Efficiency (1/seconds)')
    plt.title('Latency Efficiency Comparison')
    plt.xticks(rotation=45)
    plt.grid(True)
    
    plt.tight_layout()
    plt.savefig('output/encryption_analysis_fingerprints.png')
    plt.close()
    
    # Save results to CSV
    with open('output/encryption_results_fingerprints.csv', 'w') as f:
        f.write("Method,Average File Size,Encryption Efficiency,Decryption Efficiency,Throughput,Latency Efficiency\n")
        for i, method in enumerate(method_names):
            f.write(f"{method},{avg_file_sizes[i]:.0f},{encryption_efficiency[i]:.4f},"
                    f"{decryption_efficiency[i]:.4f},{avg_throughput[i]:.2f},"
                    f"{latency_efficiency[i]:.4f}\n")
    
    print("\nAnalysis complete!")
    print("Results saved to:")
    print("- output/encryption_analysis_fingerprints.png (graphs)")
    print("- output/encryption_results_fingerprints.csv (detailed metrics)")

if __name__ == "__main__":
    analyze_encryption_methods() 