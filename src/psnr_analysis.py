import cv2
import numpy as np
import matplotlib.pyplot as plt
from main import BiometricBlockchainSystem
import time
import os
import random

def calculate_metrics(original, modified):
    """Calculate PSNR and MSE between two images"""
    mse = np.mean((original - modified) ** 2)
    if mse == 0:
        psnr = float('inf')
    else:
        max_pixel = 255.0
        psnr = 20 * np.log10(max_pixel / np.sqrt(mse))
    return psnr, mse

def analyze_psnr(message):
    system = BiometricBlockchainSystem()
    
    # Get a random fingerprint image
    fingerprint_dir = "fingerprints"
    fingerprint_files = [f for f in os.listdir(fingerprint_dir) if f.endswith('.png')]
    random_fingerprint = random.choice(fingerprint_files)
    fingerprint_path = os.path.join(fingerprint_dir, random_fingerprint)
    
    print(f"Starting PSNR analysis for fingerprint: {random_fingerprint}")
    print(f"Message to embed: {message}")
    print("=" * 50)
    
    start_time = time.time()
    
    # Embed message
    fingerprint_id, output_path = system.embed_secret_message(
        fingerprint_path,
        message
    )
    
    # Read embedded image
    original_image = cv2.imread(fingerprint_path)
    embedded_image = cv2.imread(output_path)
    
    # Calculate metrics
    psnr, mse = calculate_metrics(original_image, embedded_image)
    embedding_time = time.time() - start_time
    
    print(f"Message Length: {len(message)}")
    print(f"PSNR: {psnr:.2f} dB")
    print(f"MSE: {mse:.2f}")
    print(f"Embedding Time: {embedding_time:.2f} seconds")
    print("-" * 50)
    
    # Create graphs
    plt.figure(figsize=(15, 10))
    
    # Original and Embedded Images
    plt.subplot(2, 2, 1)
    plt.imshow(cv2.cvtColor(original_image, cv2.COLOR_BGR2RGB))
    plt.title('Original Fingerprint')
    plt.axis('off')
    
    plt.subplot(2, 2, 2)
    plt.imshow(cv2.cvtColor(embedded_image, cv2.COLOR_BGR2RGB))
    plt.title('Embedded Fingerprint')
    plt.axis('off')
    
    # Metrics
    plt.subplot(2, 2, 3)
    metrics = ['PSNR', 'MSE', 'Time']
    values = [psnr, mse, embedding_time]
    plt.bar(metrics, values, color=['blue', 'red', 'green'])
    plt.title('Performance Metrics')
    plt.ylabel('Value')
    plt.grid(True)
    
    # Message Info
    plt.subplot(2, 2, 4)
    plt.text(0.1, 0.5, f"Message Length: {len(message)} characters\n"
                      f"PSNR: {psnr:.2f} dB\n"
                      f"MSE: {mse:.2f}\n"
                      f"Time: {embedding_time:.2f} seconds",
             fontsize=12)
    plt.axis('off')
    plt.title('Analysis Results')
    
    plt.tight_layout()
    plt.savefig('output/psnr_analysis.png')
    plt.close()
    
    # Save results to CSV
    with open('output/psnr_results.csv', 'w') as f:
        f.write("Message Length,PSNR (dB),MSE,Time (s)\n")
        f.write(f"{len(message)},{psnr:.2f},{mse:.2f},{embedding_time:.2f}\n")
    
    return psnr, mse, embedding_time

if __name__ == "__main__":
    # Get message from user
    message = input("Enter the message to embed in the fingerprint: ")
    psnr, mse, embedding_time = analyze_psnr(message)
    print("\nAnalysis complete!")
    print("Results saved to:")
    print("- output/psnr_analysis.png (graphs)")
    print("- output/psnr_results.csv (detailed metrics)") 