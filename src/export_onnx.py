import os
import torch
from models import get_model

def export_to_onnx():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    models_dir = os.path.join(base_dir, "models")
    pytorch_model_path = os.path.join(models_dir, "FasalDacsaab_best.pth")
    onnx_model_path = os.path.join(models_dir, "FasalDacsaab_best.onnx")
    
    assert os.path.exists(pytorch_model_path), f"PyTorch best model weight checkpoint not found at {pytorch_model_path}. Run training first."
    
    print(f"Loading PyTorch checkpoint from: {pytorch_model_path}...")
    checkpoint = torch.load(pytorch_model_path, map_location=torch.device('cpu'))
    
    backbone = checkpoint.get("backbone", "mobilenet_v3_large")
    num_classes = checkpoint.get("num_classes", len(checkpoint.get("classes", [])))
    
    print(f"Instantiating model architecture: backbone={backbone}, classes={num_classes}...")
    model = get_model(backbone, num_classes=num_classes, pretrained=False)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()
    
    # Create dummy input tensor matching standard preprocessing shape
    dummy_input = torch.randn(1, 3, 224, 224)
    
    print(f"Exporting model to ONNX format: {onnx_model_path}...")
    torch.onnx.export(
        model,
        dummy_input,
        onnx_model_path,
        export_params=True,
        opset_version=13,
        do_constant_folding=True,
        input_names=["input"],
        output_names=["output"],
        dynamic_axes={
            "input": {0: "batch_size"},
            "output": {0: "batch_size"}
        }
    )
    print("ONNX serialization complete.")

if __name__ == "__main__":
    export_to_onnx()
