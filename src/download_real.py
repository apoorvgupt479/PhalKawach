import os
import shutil
import zipfile
import json
import urllib.request
from tqdm import tqdm
from dataset import DownloadProgressBar, generate_metadata, PlantVillageDataset

def download_and_setup_real_dataset():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_dir = os.path.join(base_dir, "data", "raw")
    processed_dir = os.path.join(base_dir, "data", "processed")
    zip_path = os.path.join(raw_dir, "master.zip")
    
    url = "https://github.com/spMohanty/PlantVillage-Dataset/archive/refs/heads/master.zip"
    
    print("=== STARTING REAL DATASET DOWNLOAD & SETUP ===")
    
    # 1. Download
    try:
        download_dataset(url, zip_path)
    except Exception as e:
        print(f"Error downloading: {e}")
        return
        
    # 2. Extract
    extract_to = os.path.join(raw_dir, "extracted_temp")
    print(f"Extracting zip to {extract_to}...")
    try:
        os.makedirs(extract_to, exist_ok=True)
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        print("Extraction complete.")
    except Exception as e:
        print(f"Error extracting: {e}")
        return
        
    # 3. Restructure: move color folders to data/raw/
    temp_color_dir = os.path.join(extract_to, "PlantVillage-Dataset-master", "raw", "color")
    if not os.path.exists(temp_color_dir):
        print(f"Could not find color directory in extracted files: {temp_color_dir}")
        return
        
    print(f"Moving directories from {temp_color_dir} to {raw_dir}...")
    for folder in os.listdir(temp_color_dir):
        src_folder = os.path.join(temp_color_dir, folder)
        dest_folder = os.path.join(raw_dir, folder)
        if os.path.isdir(src_folder):
            if os.path.exists(dest_folder):
                shutil.rmtree(dest_folder)
            shutil.move(src_folder, dest_folder)
            
    # 4. Clean up temporary files
    print("Cleaning up temporary directories...")
    try:
        shutil.rmtree(extract_to)
        os.remove(zip_path)
        print("Cleanup complete.")
    except Exception as e:
        print(f"Cleanup warning: {e}")
        
    # 5. Re-run metadata mapping on real dataset
    print("Re-generating class mapping and metadata...")
    mapping_path = generate_metadata(raw_dir, processed_dir)
    
    # Verify dataset load
    try:
        from torchvision import transforms
        transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
        ])
        dataset = PlantVillageDataset(mapping_path, raw_dir, transform=transform)
        print(f"SUCCESS: Real PlantVillage dataset ingestion verified.")
        print(f"Total real images loaded: {len(dataset)}")
    except Exception as e:
        print(f"Dataset verification warning: {e}")

def download_dataset(url: str, output_path: str):
    """Downloads the dataset zip file from a URL with a progress bar."""
    print(f"Downloading dataset from {url}...")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with DownloadProgressBar(unit='B', unit_scale=True, miniters=1, desc=url.split('/')[-1]) as t:
        urllib.request.urlretrieve(url, filename=output_path, reporthook=t.update_to)
    print(f"Download complete: {output_path}")

if __name__ == "__main__":
    download_and_setup_real_dataset()
