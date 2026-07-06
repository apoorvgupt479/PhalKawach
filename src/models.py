import torch
import torch.nn as nn
import torchvision.models as models

def get_model(backbone_name: str = "mobilenet_v3_large", num_classes: int = 65, pretrained: bool = True):
    """
    Initializes a transfer learning model with a pretrained backbone.
    
    Args:
        backbone_name: Name of the backbone architecture ('mobilenet_v3_large', 'efficientnet_b0', 'resnet18', 'resnet50').
        num_classes: Number of output classification targets.
        pretrained: If True, uses pretrained weights.
        
    Returns:
        model: PyTorch Model.
    """
    model_name = backbone_name.lower().replace("-", "_")
    
    if model_name == "mobilenet_v3_large":
        # Load MobileNetV3-Large
        weights = models.MobileNet_V3_Large_Weights.DEFAULT if pretrained else None
        model = models.mobilenet_v3_large(weights=weights)
        
        # Feature extraction layer freezing
        for param in model.features.parameters():
            param.requires_grad = False
            
        # Replace classifier
        in_features = model.classifier[0].in_features
        model.classifier = nn.Sequential(
            nn.Linear(in_features, 512),
            nn.Hardswish(),
            nn.Dropout(p=0.2, inplace=True),
            nn.Linear(512, num_classes)
        )
        
    elif model_name == "efficientnet_b0":
        # Load EfficientNet-B0
        weights = models.EfficientNet_B0_Weights.DEFAULT if pretrained else None
        model = models.efficientnet_b0(weights=weights)
        
        # Feature extraction layer freezing
        for param in model.features.parameters():
            param.requires_grad = False
            
        # Replace classifier
        in_features = model.classifier[1].in_features
        model.classifier = nn.Sequential(
            nn.Dropout(p=0.2, inplace=True),
            nn.Linear(in_features, num_classes)
        )
        
    elif model_name == "resnet18":
        # Load ResNet18
        weights = models.ResNet18_Weights.DEFAULT if pretrained else None
        model = models.resnet18(weights=weights)
        
        # Freeze all layers except layer4 and fc
        for name, param in model.named_parameters():
            if "layer4" not in name and "fc" not in name:
                param.requires_grad = False
                
        # Replace FC layer
        in_features = model.fc.in_features
        model.fc = nn.Linear(in_features, num_classes)
        
    elif model_name == "resnet50":
        # Load ResNet50
        weights = models.ResNet50_Weights.DEFAULT if pretrained else None
        model = models.resnet50(weights=weights)
        
        # Freeze all layers except layer4 and fc
        for name, param in model.named_parameters():
            if "layer4" not in name and "fc" not in name:
                param.requires_grad = False
                
        # Replace FC layer
        in_features = model.fc.in_features
        model.fc = nn.Linear(in_features, num_classes)
        
    else:
        raise ValueError(f"Unsupported backbone: {backbone_name}. Choose from 'mobilenet_v3_large', 'efficientnet_b0', 'resnet18', 'resnet50'.")
        
    return model

if __name__ == "__main__":
    # Quick sanity check
    for net in ["mobilenet_v3_large", "efficientnet_b0", "resnet18"]:
        model = get_model(net, num_classes=65, pretrained=False)
        dummy_input = torch.randn(1, 3, 224, 224)
        output = model(dummy_input)
        print(f"Backbone: {net} | Output shape: {output.shape}")
        
        # Count trainable parameters
        trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
        total = sum(p.numel() for p in model.parameters())
        print(f"Trainable params: {trainable:,} / Total params: {total:,}")
