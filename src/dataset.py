import os
import zipfile
import json
import urllib.request
from tqdm import tqdm

PLANT_VILLAGE_CLASSES = [
    "Apple___Apple_scab", "Apple___Black_rot", "Apple___Cedar_apple_rust", "Apple___healthy",
    "Blueberry___healthy", "Cherry_(including_sour)___Powdery_mildew", "Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot_Gray_leaf_spot", "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight", "Corn_(maize)___healthy", "Grape___Black_rot",
    "Grape___Esca_(Black_Measles)", "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)", "Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)", "Peach___Bacterial_spot", "Peach___healthy",
    "Pepper,_bell___Bacterial_spot", "Pepper,_bell___healthy", "Potato___Early_blight",
    "Potato___Late_blight", "Potato___healthy", "Raspberry___healthy", "Soybean___healthy",
    "Squash___Powdery_mildew", "Strawberry___Leaf_scorch", "Strawberry___healthy",
    "Tomato___Bacterial_spot", "Tomato___Early_blight", "Tomato___Late_blight", "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot", "Tomato___Spider_mites_Two-spotted_spider_mite", "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus", "Tomato___Tomato_mosaic_virus", "Tomato___healthy"
]

class DownloadProgressBar(tqdm):
    def update_to(self, b=1, bsize=1, tsize=None):
        if tsize is not None:
            self.total = tsize
        self.update(b * bsize - self.n)

def download_dataset(url: str, output_path: str):
    """Downloads the dataset zip file from a URL with a progress bar."""
    print(f"Downloading dataset from {url}...")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with DownloadProgressBar(unit='B', unit_scale=True, miniters=1, desc=url.split('/')[-1]) as t:
        urllib.request.urlretrieve(url, filename=output_path, reporthook=t.update_to)
    print(f"Download complete: {output_path}")

def extract_dataset(zip_path: str, extract_to: str):
    """Extracts a zip file to the specified directory."""
    print(f"Extracting {zip_path} to {extract_to}...")
    os.makedirs(extract_to, exist_ok=True)
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    print("Extraction complete.")

def generate_metadata(data_dir: str, output_dir: str):
    """Scans raw data directory to find classes and creates a mapping.
    
    Saves metadata file mapping image paths to their target class indices.
    """
    print(f"Scanning directories in {data_dir}...")
    class_to_idx = {cls: idx for idx, cls in enumerate(PLANT_VILLAGE_CLASSES)}
    
    metadata = []
    for cls in PLANT_VILLAGE_CLASSES:
        cls_dir = os.path.join(data_dir, cls)
        if os.path.isdir(cls_dir):
            for img_name in os.listdir(cls_dir):
                if img_name.lower().endswith(('.png', '.jpg', '.jpeg')):
                    metadata.append({
                        "image_path": os.path.join(cls, img_name),
                        "class_name": cls,
                        "class_idx": class_to_idx[cls]
                    })
    
    os.makedirs(output_dir, exist_ok=True)
    mapping_path = os.path.join(output_dir, "class_mapping.json")
    with open(mapping_path, 'w') as f:
        json.dump({
            "class_to_idx": class_to_idx,
            "classes": PLANT_VILLAGE_CLASSES,
            "metadata": metadata
        }, f, indent=4)
    print(f"Metadata saved to {mapping_path} (Total images: {len(metadata)})")
    return mapping_path

if __name__ == "__main__":
    pass
