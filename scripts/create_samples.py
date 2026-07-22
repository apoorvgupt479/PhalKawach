"""
One-time script: Create data/samples/ with 3 images per class for Streamlit Cloud.

Reads combined_class_mapping.json, picks up to 3 images per class from data/raw/,
and copies them into data/samples/{class_name}/ with forward-slash normalized paths.

Run once locally before deploying:
    python scripts/create_samples.py
"""
import json
import os
import shutil
from collections import defaultdict

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    mapping_path = os.path.join(base_dir, "data", "processed", "combined_class_mapping.json")
    samples_dir = os.path.join(base_dir, "data", "samples")

    with open(mapping_path, "r") as f:
        data = json.load(f)

    metadata = data["metadata"]

    # Group image paths by class_name
    class_images = defaultdict(list)
    for entry in metadata:
        class_images[entry["class_name"]].append(entry["image_path"])

    total_copied = 0
    total_missing = 0

    for class_name, paths in sorted(class_images.items()):
        # Take first 3 images
        selected = paths[:3]
        class_out_dir = os.path.join(samples_dir, class_name)
        os.makedirs(class_out_dir, exist_ok=True)

        for img_rel_path in selected:
            # Normalize Windows backslashes to OS-native separators
            normalized = img_rel_path.replace("\\", os.sep).replace("/", os.sep)
            src = os.path.join(base_dir, normalized)

            if os.path.exists(src):
                dst = os.path.join(class_out_dir, os.path.basename(src))
                shutil.copy2(src, dst)
                total_copied += 1
            else:
                print(f"  [MISSING] {src}")
                total_missing += 1

    print(f"\nDone! Copied {total_copied} images across {len(class_images)} classes.")
    if total_missing > 0:
        print(f"  ({total_missing} source images were missing)")
    print(f"Samples directory: {samples_dir}")

if __name__ == "__main__":
    main()
