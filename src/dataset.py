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
    # If the directories don't exist yet, we only map whatever exists.
    # Otherwise, scan all subfolders matching the PlantVillage class names.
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

from torch.utils.data import Dataset
from PIL import Image
import numpy as np

class PlantVillageDataset(Dataset):
    """Custom PyTorch Dataset for loading PlantVillage leaf images."""
    
    def __init__(self, metadata_json_path: str, raw_data_dir: str, transform=None):
        """
        Args:
            metadata_json_path: Path to the class_mapping.json metadata file.
            raw_data_dir: Directory containing raw image subfolders.
            transform: Optional PyTorch transformations to apply.
        """
        self.raw_data_dir = raw_data_dir
        self.transform = transform
        
        with open(metadata_json_path, 'r') as f:
            data = json.load(f)
            
        self.class_to_idx = data["class_to_idx"]
        self.classes = data["classes"]
        self.samples = data["metadata"]
        
    def __len__(self) -> int:
        return len(self.samples)
        
    def __getitem__(self, idx: int):
        sample = self.samples[idx]
        img_path = os.path.join(self.raw_data_dir, sample["image_path"])
        
        # Load image as RGB PIL Image
        img = Image.open(img_path).convert("RGB")
        label = sample["class_idx"]
        
        if self.transform:
            img = self.transform(img)
            
        return img, label

def create_dummy_dataset(raw_data_dir: str, num_samples_per_class: int = 5):
    """Generates dummy leaf images to dry-run/test ingestion pipelines."""
    print(f"Generating dummy dataset at {raw_data_dir}...")
    for cls in PLANT_VILLAGE_CLASSES:
        cls_dir = os.path.join(raw_data_dir, cls)
        os.makedirs(cls_dir, exist_ok=True)
        for i in range(num_samples_per_class):
            # Create a dummy 224x224 RGB image with random green/brown hues
            arr = np.zeros((224, 224, 3), dtype=np.uint8)
            # Base color: green background (simulating leaves)
            arr[:, :, 1] = np.random.randint(120, 200) # G
            arr[:, :, 0] = np.random.randint(40, 100)   # R
            arr[:, :, 2] = np.random.randint(20, 80)    # B
            
            # Simulate spots/lesions on some images if not "healthy"
            if "healthy" not in cls.lower():
                # Add some brown/yellow spots
                for _ in range(np.random.randint(2, 6)):
                    cy, cx = np.random.randint(40, 180, size=2)
                    r = np.random.randint(5, 15)
                    arr[cy-r:cy+r, cx-r:cx+r, 0] = np.random.randint(100, 150) # brown spots
                    arr[cy-r:cy+r, cx-r:cx+r, 1] = np.random.randint(60, 100)
                    arr[cy-r:cy+r, cx-r:cx+r, 2] = np.random.randint(10, 40)
                    
            img = Image.fromarray(arr)
            img.save(os.path.join(cls_dir, f"leaf_{i:03d}.jpg"))
    print("Dummy dataset generation complete.")

if __name__ == "__main__":
    # Test script locally
    import argparse
    parser = argparse.ArgumentParser(description="Ingest and parse PlantVillage dataset.")
    parser.add_argument("--dummy", action="store_true", help="Generate a dummy dataset for verification.")
    args = parser.parse_args()
    
    raw_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../data/raw"))
    processed_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../data/processed"))
    
    if args.dummy or not os.path.exists(raw_dir) or len(os.listdir(raw_dir)) <= 1:
        create_dummy_dataset(raw_dir, num_samples_per_class=3)
        
    mapping_path = generate_metadata(raw_dir, processed_dir)
    
    # Try importing torchvision to verify custom dataset compatibility
    try:
        from torchvision import transforms
        transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
        ])
        dataset = PlantVillageDataset(mapping_path, raw_dir, transform=transform)
        print(f"Success! Initialized PlantVillageDataset with {len(dataset)} samples.")
        img, label = dataset[0]
        print(f"Sample 0 shape: {img.shape}, Label index: {label} (Class: {dataset.classes[label]})")
    except ImportError:
        dataset = PlantVillageDataset(mapping_path, raw_dir)
        print(f"Initialized Dataset without transforms (torchvision not available): {len(dataset)} samples.")


