import cv2
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

class GradCAM:
    """Gradient-weighted Class Activation Mapping (Grad-CAM) generator."""
    
    def __init__(self, model, target_layer):
        """
        Args:
            model: PyTorch model in eval mode.
            target_layer: The target convolutional layer to compute Grad-CAM for.
        """
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        
        # Register hooks
        self.forward_hook = self.target_layer.register_forward_hook(self.save_activation)
        self.backward_hook = self.target_layer.register_full_backward_hook(self.save_gradient)
        
    def save_activation(self, module, input, output):
        self.activations = output.detach()
        
    def save_gradient(self, module, grad_input, grad_output):
        self.gradients = grad_output[0].detach()
        
    def __call__(self, input_tensor, target_class=None):
        """
        Generates a 2D class activation map.
        
        Args:
            input_tensor: Normalized input image tensor [1, 3, 224, 224].
            target_class: Target class index. If None, uses the model's top prediction.
            
        Returns:
            heatmap: 2D numpy array [224, 224] normalized between 0 and 1.
        """
        self.model.eval()
        self.gradients = None
        self.activations = None
        
        # Ensure gradient propagation is active even if called from a no_grad context
        with torch.enable_grad():
            # Force gradient calculation on input to propagate through frozen layers
            input_tensor = input_tensor.clone().detach().requires_grad_(True)
            
            # Forward pass
            output = self.model(input_tensor)
            
            if target_class is None:
                target_class = output.argmax(dim=1).item()
                
            # Backward pass
            self.model.zero_grad()
            loss = output[0, target_class]
            loss.backward()
        
        # Check hooks fired
        if self.gradients is None or self.activations is None:
            raise RuntimeError("Grad-CAM hooks failed to capture gradients or activations. Ensure backpropagation happened on the target layer.")
            
        # Global average pooling of gradients
        guided_gradients = self.gradients[0] # Shape: [C, H, W]
        weights = torch.mean(guided_gradients, dim=(1, 2), keepdim=True) # Shape: [C, 1, 1]
        
        # Weighted combination of forward activation maps
        target_activations = self.activations[0] # Shape: [C, H, W]
        cam = torch.sum(weights * target_activations, dim=0) # Shape: [H, W]
        
        # ReLU activation (only positive influence is kept)
        cam = torch.clamp(cam, min=0)
        
        # Normalize between 0 and 1
        cam_min, cam_max = cam.min(), cam.max()
        if cam_max > cam_min:
            cam = (cam - cam_min) / (cam_max - cam_min)
        else:
            cam = torch.zeros_like(cam)
            
        return cam.cpu().numpy()
        
    def release(self):
        """Removes the registered hooks."""
        self.forward_hook.remove()
        self.backward_hook.remove()

def get_target_layer(model, backbone_name):
    """Utility to locate the target final convolutional layer for Grad-CAM."""
    name = backbone_name.lower().replace("-", "_")
    if "resnet" in name:
        return model.layer4[-1]
    elif "mobilenet" in name:
        return model.features[-1]
    elif "efficientnet" in name:
        return model.features[-1]
    else:
        # Fallback to last child module with conv layers if possible
        conv_modules = [m for m in model.modules() if isinstance(m, torch.nn.Conv2d)]
        if conv_modules:
            return conv_modules[-1]
        raise ValueError(f"Could not automatically determine target layer for backbone {backbone_name}")

def overlay_heatmap(original_img: Image.Image, heatmap: np.ndarray, alpha: float = 0.5) -> Image.Image:
    """
    Overlays a Grad-CAM heatmap onto the original image.
    
    Args:
        original_img: PIL Image in RGB format.
        heatmap: 2D numpy array [H, W] normalized between 0 and 1.
        alpha: Blending weight for the overlay (0.0 = only original image, 1.0 = only heatmap).
        
    Returns:
        overlaid_img: PIL Image with color heatmap overlay.
    """
    # Resize heatmap to match original image size
    img_width, img_height = original_img.size
    heatmap_resized = cv2.resize(heatmap, (img_width, img_height))
    
    # Convert heatmap to 8-bit image and apply JET colormap
    heatmap_u8 = (heatmap_resized * 255).astype(np.uint8)
    heatmap_color = cv2.applyColorMap(heatmap_u8, cv2.COLORMAP_JET)
    
    # Convert to RGB (OpenCV uses BGR by default)
    heatmap_rgb = cv2.cvtColor(heatmap_color, cv2.COLOR_BGR2RGB)
    
    # Convert original PIL image to numpy array
    original_arr = np.array(original_img)
    
    # Blend images
    blended = cv2.addWeighted(original_arr, 1.0 - alpha, heatmap_rgb, alpha, 0)
    
    return Image.fromarray(blended)

if __name__ == "__main__":
    # Test script with dummy model and dummy tensor
    from models import get_model
    
    model = get_model("mobilenet_v3_large", num_classes=5, pretrained=False)
    target_layer = get_target_layer(model, "mobilenet_v3_large")
    
    cam = GradCAM(model, target_layer)
    
    dummy_input = torch.randn(1, 3, 224, 224, requires_grad=True)
    heatmap = cam(dummy_input, target_class=2)
    
    print(f"Heatmap shape: {heatmap.shape} | Min: {heatmap.min():.4f} | Max: {heatmap.max():.4f}")
    cam.release()
    
    # Generate dummy image and test overlay
    dummy_pil = Image.fromarray(np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8))
    overlaid = overlay_heatmap(dummy_pil, heatmap)
    print(f"Overlaid image size: {overlaid.size}")
