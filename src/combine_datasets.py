import os
import shutil
import zipfile
import json
import urllib.request
from tqdm import tqdm
from dataset import DownloadProgressBar

# Mapping dictionary to unify PlantDoc classes with PlantVillage standard
PLANTDOC_TO_PLANT_VILLAGE = {
    "Apple Leaf": "Apple___healthy",
    "Apple Rust Leaf": "Apple___Cedar_apple_rust",
    "Apple Scab Leaf": "Apple___Apple_scab",
    "Blueberry Leaf": "Blueberry___healthy",
    "Cherry Leaf": "Cherry_(including_sour)___healthy",
    "Corn Rust Leaf": "Corn_(maize)___Common_rust_",
    "Corn Leaf Blight": "Corn_(maize)___Northern_Leaf_Blight",
    "Corn Gray Leaf Spot": "Corn_(maize)___Cercospora_leaf_spot_Gray_leaf_spot",
    "Grape Leaf": "Grape___healthy",
    "Grape Black Rot": "Grape___Black_rot",
    "Peach Leaf": "Peach___healthy",
    "Potato Leaf": "Potato___healthy",
    "Potato Early Blight Leaf": "Potato___Early_blight",
    "Potato Late Blight Leaf": "Potato___Late_blight",
    "Soybean Leaf": "Soybean___healthy",
    "Squash Powdery Mildew Leaf": "Squash___Powdery_mildew",
    "Strawberry Leaf": "Strawberry___healthy",
    "Tomato Leaf": "Tomato___healthy",
    "Tomato Early Blight Leaf": "Tomato___Early_blight",
    "Tomato Late Blight Leaf": "Tomato___Late_blight",
    "Tomato Septoria Leaf Spot": "Tomato___Septoria_leaf_spot",
    "Tomato Mold Leaf": "Tomato___Leaf_Mold",
    "Tomato Yellow Leaf Curl Virus Leaf": "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato Mosaic Virus Leaf": "Tomato___Tomato_mosaic_virus",
}

def download_plantdoc():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_dir = os.path.join(base_dir, "data", "raw")
    zip_path = os.path.join(raw_dir, "plantdoc.zip")
    extract_to = os.path.join(raw_dir, "PlantDoc")
    
    url = "https://github.com/pratikkayal/PlantDoc-Dataset/archive/refs/heads/master.zip"
    
    if os.path.exists(extract_to):
        print("PlantDoc dataset already exists locally. Skipping download.")
        return extract_to
        
    print("=== DOWNLOADING PLANTDOC DATASET ===")
    try:
        os.makedirs(raw_dir, exist_ok=True)
        with DownloadProgressBar(unit='B', unit_scale=True, miniters=1, desc="PlantDoc") as t:
            urllib.request.urlretrieve(url, filename=zip_path, reporthook=t.update_to)
        print("Download complete. Extracting...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(raw_dir)
        # Rename default github folder to "PlantDoc"
        shutil.move(os.path.join(raw_dir, "PlantDoc-Dataset-master"), extract_to)
        os.remove(zip_path)
        print("PlantDoc extraction and setup complete.")
        return extract_to
    except Exception as e:
        print(f"Error setting up PlantDoc: {e}")
        return None

def combine_all_datasets():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_dir = os.path.join(base_dir, "data", "raw")
    processed_dir = os.path.join(base_dir, "data", "processed")
    
    # 1. Ensure PlantVillage is present (already scanned in class_mapping.json)
    pv_mapping_path = os.path.join(processed_dir, "class_mapping.json")
    if not os.path.exists(pv_mapping_path):
        print("PlantVillage class mapping not found. Please run download_real.py first.")
        return
        
    with open(pv_mapping_path, 'r') as f:
        pv_data = json.load(f)
        
    pv_classes = pv_data["classes"]
    pv_metadata = pv_data["metadata"]
    class_to_idx = pv_data["class_to_idx"]
    
    combined_metadata = []
    
    # Add PlantVillage images
    for sample in pv_metadata:
        combined_metadata.append({
            "dataset": "PlantVillage",
            "image_path": os.path.join("data", "raw", sample["image_path"]),
            "class_name": sample["class_name"],
            "class_idx": sample["class_idx"]
        })
        
    print(f"Loaded {len(combined_metadata)} images from PlantVillage.")
    
    # 2. Download and process PlantDoc
    plantdoc_dir = download_plantdoc()
    if plantdoc_dir:
        plantdoc_images_count = 0
        # Scan train and test folders in PlantDoc
        for split in ["train", "test"]:
            split_dir = os.path.join(plantdoc_dir, split)
            if os.path.exists(split_dir):
                for cls_name in os.listdir(split_dir):
                    cls_dir = os.path.join(split_dir, cls_name)
                    if os.path.isdir(cls_dir):
                        # Map class name to unified Class
                        unified_class = PLANTDOC_TO_PLANT_VILLAGE.get(cls_name, cls_name)
                        
                        # Add to class index map if new
                        if unified_class not in class_to_idx:
                            class_to_idx[unified_class] = len(pv_classes)
                            pv_classes.append(unified_class)
                            
                        idx = class_to_idx[unified_class]
                        
                        for img_name in os.listdir(cls_dir):
                            if img_name.lower().endswith(('.png', '.jpg', '.jpeg')):
                                rel_path = os.path.join("data", "raw", "PlantDoc", split, cls_name, img_name)
                                combined_metadata.append({
                                    "dataset": "PlantDoc",
                                    "image_path": rel_path,
                                    "class_name": unified_class,
                                    "class_idx": idx
                                })
                                plantdoc_images_count += 1
                                
        print(f"Added {plantdoc_images_count} images from PlantDoc (Unified classes: {len(pv_classes)} total).")
        
    # 3. Save combined metadata
    combined_mapping_path = os.path.join(processed_dir, "combined_class_mapping.json")
    with open(combined_mapping_path, 'w') as f:
        json.dump({
            "class_to_idx": class_to_idx,
            "classes": pv_classes,
            "metadata": combined_metadata
        }, f, indent=4)
        
    print(f"Combined metadata saved to: {combined_mapping_path}")
    print(f"Total Combined Images: {len(combined_metadata)}")

if __name__ == "__main__":
    combine_all_datasets()
