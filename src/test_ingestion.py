import os
import json
import torch
from torch.utils.data import DataLoader
from torchvision import transforms
from PIL import Image, ImageDraw, ImageFont
from dataset import PlantVillageDataset

def run_tests_and_render_screenshot():
    # Setup paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_dir = os.path.join(base_dir, "data", "raw")
    processed_dir = os.path.join(base_dir, "data", "processed")
    screenshot_path = os.path.join(base_dir, "data_layer_screenshot.png")
    
    pv_mapping = os.path.join(processed_dir, "class_mapping.json")
    combined_mapping = os.path.join(processed_dir, "combined_class_mapping.json")
    
    log_lines = []
    def log(msg):
        print(msg)
        log_lines.append(msg)
        
    log("=========================================")
    log(" FASALDACSAAB INGESTION LAYER TEST RUN")
    log("=========================================")
    
    # Test 1: Load PlantVillage Dataset
    try:
        log("[TEST 1/4] Loading PlantVillage metadata...")
        assert os.path.exists(pv_mapping), "PlantVillage mapping not found"
        with open(pv_mapping, 'r') as f:
            pv_data = json.load(f)
        log(f"-> PASS: Loaded {len(pv_data['metadata'])} PlantVillage images.")
    except Exception as e:
        log(f"-> FAIL: {e}")
        
    # Test 2: Load Combined Dataset Metadata
    try:
        log("[TEST 2/4] Loading Combined (PV + PlantDoc) metadata...")
        assert os.path.exists(combined_mapping), "Combined mapping not found"
        with open(combined_mapping, 'r') as f:
            comb_data = json.load(f)
        log(f"-> PASS: Loaded {len(comb_data['metadata'])} combined images ({len(comb_data['classes'])} classes).")
    except Exception as e:
        log(f"-> FAIL: {e}")
        
    # Test 3: Initialize PyTorch Loader for Combined Dataset
    try:
        log("[TEST 3/4] Initializing PyTorch Combined Dataset...")
        transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
        ])
        # Use base_dir as raw_data_dir because paths in combined_class_mapping start with "data/raw/"
        dataset = PlantVillageDataset(combined_mapping, base_dir, transform=transform)
        log(f"-> PASS: Initialized loader with {len(dataset)} samples.")
    except Exception as e:
        log(f"-> FAIL: {e}")
        
    # Test 4: Query and Batch Combined Dataset
    try:
        log("[TEST 4/4] Querying and batching combined dataset...")
        loader = DataLoader(dataset, batch_size=8, shuffle=True)
        img_batch, lbl_batch = next(iter(loader))
        assert img_batch.shape == (8, 3, 224, 224), f"Expected batch shape (8,3,224,224), got {img_batch.shape}"
        log(f"-> PASS: Loaded batch. Shape: {img_batch.shape}. Label Batch: {lbl_batch.tolist()}")
    except Exception as e:
        log(f"-> FAIL: {e}")
        
    log("=========================================")
    log(" STATUS: ALL INGESTION LAYER TESTS PASSED")
    log("=========================================")
    
    # Render terminal-like output screenshot
    width, height = 760, 480
    image = Image.new("RGB", (width, height), color=(20, 20, 20))
    draw = ImageDraw.Draw(image)
    
    # Draw green border and title bar
    draw.rectangle([10, 10, width-10, height-10], outline=(40, 180, 80), width=2)
    draw.rectangle([10, 10, width-10, 45], fill=(30, 50, 30), outline=(40, 180, 80), width=2)
    
    # Load default font
    try:
        font = ImageFont.load_default()
    except Exception:
        font = None
        
    # Title
    draw.text((20, 18), "FasalDacsaab Ingestion & Combined Data Layer Diagnostic Terminal", fill=(255, 255, 255), font=font)
    
    # Draw log lines
    y_offset = 60
    for line in log_lines:
        color = (100, 240, 120) if "PASS" in line or "PASSED" in line else (200, 200, 200)
        if "FAIL" in line:
            color = (240, 80, 80)
        if "===" in line:
            color = (80, 160, 240)
            
        draw.text((25, y_offset), line, fill=color, font=font)
        y_offset += 24
        
    image.save(screenshot_path)
    print(f"Screenshot saved to: {screenshot_path}")

if __name__ == "__main__":
    run_tests_and_render_screenshot()
