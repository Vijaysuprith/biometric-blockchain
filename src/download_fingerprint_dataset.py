import os
import requests
import zipfile
import io
import cv2
import numpy as np
from tqdm import tqdm

def download_and_extract_dataset():
    # Create directories
    os.makedirs('fingerprints', exist_ok=True)
    os.makedirs('temp', exist_ok=True)
    
    # FVC2002 dataset URLs (DB1 - 4 sets)
    urls = [
        'http://bias.csr.unibo.it/fvc2002/downloads/DB1_B.zip',
        'http://bias.csr.unibo.it/fvc2002/downloads/DB2_B.zip',
        'http://bias.csr.unibo.it/fvc2002/downloads/DB3_B.zip',
        'http://bias.csr.unibo.it/fvc2002/downloads/DB4_B.zip'
    ]
    
    print("Downloading FVC2002 fingerprint dataset...")
    
    for url in urls:
        try:
            # Download the zip file
            response = requests.get(url, stream=True)
            response.raise_for_status()
            
            # Get the total file size
            total_size = int(response.headers.get('content-length', 0))
            
            # Create a progress bar
            progress_bar = tqdm(total=total_size, unit='iB', unit_scale=True)
            
            # Save the zip file
            zip_data = io.BytesIO()
            for data in response.iter_content(chunk_size=1024):
                progress_bar.update(len(data))
                zip_data.write(data)
            progress_bar.close()
            
            # Extract the zip file
            with zipfile.ZipFile(zip_data) as zip_ref:
                zip_ref.extractall('temp')
            
            print(f"Successfully downloaded and extracted {url}")
            
        except Exception as e:
            print(f"Error downloading {url}: {str(e)}")
    
    # Process and save fingerprint images
    print("\nProcessing fingerprint images...")
    image_count = 0
    
    for root, dirs, files in os.walk('temp'):
        for file in files:
            if file.lower().endswith(('.bmp', '.tif')):
                try:
                    # Read the image
                    img_path = os.path.join(root, file)
                    img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                    
                    if img is not None:
                        # Save as PNG
                        output_path = os.path.join('fingerprints', f'fingerprint_{image_count:04d}.png')
                        cv2.imwrite(output_path, img)
                        image_count += 1
                        
                        if image_count % 10 == 0:
                            print(f"Processed {image_count} images...")
                except Exception as e:
                    print(f"Error processing {file}: {str(e)}")
    
    # Clean up temporary directory
    import shutil
    shutil.rmtree('temp')
    
    print(f"\nDataset processing complete! {image_count} fingerprint images saved to 'fingerprints' directory.")

if __name__ == "__main__":
    download_and_extract_dataset() 