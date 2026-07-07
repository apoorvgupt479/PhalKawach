import os
import json
import random
import argparse
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Subset
from torchvision import transforms

from dataset import PlantVillageDataset
from models import get_model

def set_seed(seed=42):
    """Sets random seeds for reproducibility."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

def get_splits(dataset_size, train_ratio=0.7, val_ratio=0.15, test_ratio=0.15, seed=42):
    """
    Computes deterministic split indices.
    
    Args:
        dataset_size: Total number of samples.
        train_ratio: Ratio for training set.
        val_ratio: Ratio for validation set.
        test_ratio: Ratio for test set.
        seed: Random seed.
        
    Returns:
        train_idx, val_idx, test_idx: Lists of indices.
    """
    assert abs((train_ratio + val_ratio + test_ratio) - 1.0) < 1e-9, "Split ratios must sum to 1.0"
    
    indices = list(range(dataset_size))
    # Shuffle deterministically
    rng = random.Random(seed)
    rng.shuffle(indices)
    
    train_end = int(train_ratio * dataset_size)
    val_end = train_end + int(val_ratio * dataset_size)
    
    train_idx = indices[:train_end]
    val_idx = indices[train_end:val_end]
    test_idx = indices[val_end:]
    
    return train_idx, val_idx, test_idx

class EarlyStopping:
    """Early stops the training if validation loss doesn't improve after a given patience."""
    def __init__(self, patience=3, min_delta=0.0):
        self.patience = patience
        self.min_delta = min_delta
        self.counter = 0
        self.best_loss = None
        self.early_stop = False

    def __call__(self, val_loss):
        if self.best_loss is None:
            self.best_loss = val_loss
        elif val_loss > self.best_loss - self.min_delta:
            self.counter += 1
            print(f"EarlyStopping counter: {self.counter} out of {self.patience}")
            if self.counter >= self.patience:
                self.early_stop = True
        else:
            self.best_loss = val_loss
            self.counter = 0

def train_model(args):
    set_seed(args.seed)
    
    # 1. Setup paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    processed_dir = os.path.join(base_dir, "data", "processed")
    models_dir = os.path.join(base_dir, "models")
    checkpoints_dir = os.path.join(models_dir, "checkpoints")
    os.makedirs(checkpoints_dir, exist_ok=True)
    
    mapping_path = os.path.join(processed_dir, args.metadata_filename)
    if not os.path.exists(mapping_path):
        # Fallback to class_mapping.json
        mapping_path = os.path.join(processed_dir, "class_mapping.json")
        print(f"Metadata file not found, falling back to: {mapping_path}")
        
    assert os.path.exists(mapping_path), f"Mapping file not found at {mapping_path}"
    
    # 2. Define transforms
    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    # 3. Load Datasets
    # Use base_dir as raw_data_dir for combined dataset, or base_dir/data/raw for standard PlantVillage
    raw_data_dir = base_dir if "combined" in args.metadata_filename else os.path.join(base_dir, "data", "raw")
    
    train_dataset = PlantVillageDataset(mapping_path, raw_data_dir, transform=train_transform)
    val_dataset = PlantVillageDataset(mapping_path, raw_data_dir, transform=val_transform)
    
    num_classes = len(train_dataset.classes)
    total_samples = len(train_dataset)
    print(f"Loaded dataset with {total_samples} samples across {num_classes} classes.")
    
    # 4. Partition splits
    train_idx, val_idx, test_idx = get_splits(total_samples, seed=args.seed)
    
    # Quick run subsets
    if args.quick_run:
        print("Running in QUICK-RUN mode (using a micro-subset of data for testing/debugging).")
        # limit to 100 training samples and 20 validation samples
        train_idx = train_idx[:100]
        val_idx = val_idx[:20]
        args.epochs = min(args.epochs, 2)
    elif args.subset_fraction < 1.0:
        subset_size = int(total_samples * args.subset_fraction)
        print(f"Subsetting data to fraction: {args.subset_fraction:.2f} (Total subset: {subset_size} images)")
        train_idx = train_idx[:int(len(train_idx) * args.subset_fraction)]
        val_idx = val_idx[:int(len(val_idx) * args.subset_fraction)]
        
    train_subset = Subset(train_dataset, train_idx)
    val_subset = Subset(val_dataset, val_idx)
    
    train_loader = DataLoader(train_subset, batch_size=args.batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_subset, batch_size=args.batch_size, shuffle=False, num_workers=0)
    
    print(f"Split sizes: Train={len(train_subset)} | Val={len(val_subset)} | Test={len(test_idx)}")
    
    # 5. Initialize Model
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    model = get_model(args.backbone, num_classes=num_classes, pretrained=True)
    model.to(device)
    
    # 6. Loss & Optimizer & Scheduler
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(filter(lambda p: p.requires_grad, model.parameters()), lr=args.lr)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.1, patience=2, verbose=True)
    early_stopper = EarlyStopping(patience=args.patience)
    
    # 7. Training Loop
    best_val_loss = float('inf')
    
    for epoch in range(args.epochs):
        model.train()
        train_loss = 0.0
        train_correct = 0
        train_total = 0
        
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item() * images.size(0)
            _, predicted = outputs.max(1)
            train_total += labels.size(0)
            train_correct += predicted.eq(labels).sum().item()
            
        epoch_train_loss = train_loss / len(train_subset)
        epoch_train_acc = train_correct / train_total
        
        # Validation Pass
        model.eval()
        val_loss = 0.0
        val_correct = 0
        val_total = 0
        
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)
                
                val_loss += loss.item() * images.size(0)
                _, predicted = outputs.max(1)
                val_total += labels.size(0)
                val_correct += predicted.eq(labels).sum().item()
                
        epoch_val_loss = val_loss / len(val_subset)
        epoch_val_acc = val_correct / val_total
        
        print(f"Epoch {epoch+1:02d}/{args.epochs:02d} | "
              f"Train Loss: {epoch_train_loss:.4f} Acc: {epoch_train_acc:.4f} | "
              f"Val Loss: {epoch_val_loss:.4f} Acc: {epoch_val_acc:.4f}")
              
        # Scheduler Step
        scheduler.step(epoch_val_loss)
        
        # Checkpoint Saving
        checkpoint_path = os.path.join(checkpoints_dir, f"checkpoint_epoch_{epoch+1}.pth")
        torch.save({
            'epoch': epoch + 1,
            'model_state_dict': model.state_dict(),
            'optimizer_state_dict': optimizer.state_dict(),
            'val_loss': epoch_val_loss,
            'val_acc': epoch_val_acc,
        }, checkpoint_path)
        
        # Save Best Model
        if epoch_val_loss < best_val_loss:
            best_val_loss = epoch_val_loss
            best_model_path = os.path.join(models_dir, "FasalDacsaab_best.pth")
            torch.save({
                'model_state_dict': model.state_dict(),
                'classes': train_dataset.classes,
                'class_to_idx': train_dataset.class_to_idx,
                'backbone': args.backbone,
                'num_classes': num_classes,
                'epoch': epoch + 1,
                'val_loss': epoch_val_loss,
                'val_acc': epoch_val_acc
            }, best_model_path)
            print(f"-> Saved new best model to {best_model_path} with Val Loss: {epoch_val_loss:.4f}")
            
        # Early Stopping
        early_stopper(epoch_val_loss)
        if early_stopper.early_stop:
            print("Early stopping triggered. Training stopped.")
            break
            
    print("Training Complete.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Training Pipeline for FasalDacsaab")
    parser.add_argument("--backbone", type=str, default="mobilenet_v3_large", help="Model backbone name.")
    parser.add_argument("--metadata-filename", type=str, default="combined_class_mapping.json", help="Class mapping JSON metadata filename.")
    parser.add_argument("--epochs", type=int, default=10, help="Number of training epochs.")
    parser.add_argument("--batch-size", type=int, default=16, help="Batch size for training loaders.")
    parser.add_argument("--lr", type=float, default=1e-3, help="Initial learning rate.")
    parser.add_argument("--patience", type=int, default=3, help="Early stopping patience.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for deterministic runs.")
    parser.add_argument("--quick-run", action="store_true", help="Run a quick dry-run on a tiny subset.")
    parser.add_argument("--subset-fraction", type=float, default=1.0, help="Fraction of the dataset to use.")
    
    args = parser.parse_args()
    train_model(args)
