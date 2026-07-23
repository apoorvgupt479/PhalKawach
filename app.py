import os
import json
import random
import pandas as pd
import numpy as np
import torch
import torch.nn.functional as F
import onnxruntime as ort
import streamlit as st
from PIL import Image
from torchvision import transforms

from src.treatment import TREATMENT_DICT

# Set page configuration with agritech theme
st.set_page_config(
    page_title="FasalDacsaab - Crop Disease Diagnostics",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for rich agritech styling
st.markdown("""
<style>
    /* Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
    
    /* Body & Fonts */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    h1, h2, h3 {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        color: #1e4620;
    }
    
    /* Custom Card container styling */
    .metric-card {
        background-color: #f4fbf4;
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #d0ebd0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.02);
    }
    .metric-card h4 {
        color: #2e7d32;
        margin-top: 0;
    }
    
    /* Custom diagnostic prediction box */
    .diagnostic-box {
        background: linear-gradient(135deg, #1b5e20 0%, #33691e 100%);
        color: white;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 8px 16px rgba(0,0,0,0.08);
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to load PyTorch & ONNX models
@st.cache_resource
def load_inference_artifacts(base_dir):
    pytorch_path = os.path.join(base_dir, "models", "FasalDacsaab_best.pth")
    onnx_path = os.path.join(base_dir, "models", "FasalDacsaab_best.onnx")
    
    if not os.path.exists(pytorch_path) or not os.path.exists(onnx_path):
        return None, None, None, None
        
    # Load PyTorch checkpoint for metadata & Grad-CAM back-calculation
    checkpoint = torch.load(pytorch_path, map_location=torch.device('cpu'))
    classes = checkpoint["classes"]
    backbone = checkpoint["backbone"]
    num_classes = checkpoint["num_classes"]
    
    # Instantiate PyTorch model
    from src.models import get_model
    py_model = get_model(backbone, num_classes=num_classes, pretrained=False)
    py_model.load_state_dict(checkpoint["model_state_dict"])
    py_model.eval()
    
    # Load ONNX Inference Session
    ort_session = ort.InferenceSession(onnx_path)
    
    return py_model, ort_session, classes, backbone

# Paths
base_dir = os.path.dirname(os.path.abspath(__file__))
mapping_path = os.path.join(base_dir, "data", "processed", "combined_class_mapping.json")

# App Header
st.markdown("<h1 style='text-align: center; color: #2e7d32; margin-bottom: 5px;'>🌾 FasalDacsaab</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-size: 1.2rem; color: #555; margin-top: 0; margin-bottom: 30px;'>Intelligent Agricultural Crop Monitoring & Explainable Leaf Pathology Diagnosis</p>", unsafe_allow_html=True)

# Tabs Navigation
tab_diag, tab_batch, tab_expl = st.tabs(["🩺 Diagnosis Engine", "📦 Batch Inference", "📊 Dataset Explorer"])

# Load models
py_model, ort_session, classes, backbone = load_inference_artifacts(base_dir)

# --- TAB 1: DIAGNOSIS ENGINE ---
with tab_diag:
    if ort_session is None or py_model is None:
        st.warning("⚠️ ML Model Checkpoints not found. Please run the training pipeline and ONNX exporter first:")
        st.code("""
# 1. Run quick training
python src/train.py --quick-run --epochs 2

# 2. Export checkpoint to ONNX
python src/export_onnx.py
        """, language="bash")
    else:
        st.markdown("### 🩺 Upload Leaf Image for Diagnostic Inference")
        st.write("Supported crops: Apple, Blueberry, Cherry, Corn, Grape, Orange, Peach, Pepper, Potato, Raspberry, Soybean, Squash, Strawberry, Tomato.")
        
        col_upload, col_result = st.columns([1, 1])
        
        with col_upload:
            uploaded_file = st.file_uploader("Choose a leaf photo...", type=["jpg", "jpeg", "png"])
            if uploaded_file is not None:
                original_image = Image.open(uploaded_file).convert("RGB")
                st.image(original_image, caption="Uploaded Leaf Image", width="stretch")
                
        with col_result:
            if uploaded_file is not None:
                st.markdown("#### Diagnostic Results")
                
                # Image Preprocessing matching ImageNet stats
                transform = transforms.Compose([
                    transforms.Resize((224, 224)),
                    transforms.ToTensor(),
                    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
                ])
                
                input_tensor = transform(original_image).unsqueeze(0)
                input_numpy = input_tensor.numpy()
                
                # 1. ONNX Runtime Inference
                input_name = ort_session.get_inputs()[0].name
                
                import time
                t0 = time.perf_counter()
                onnx_outputs = ort_session.run(None, {input_name: input_numpy})
                t1 = time.perf_counter()
                latency_ms = (t1 - t0) * 1000
                
                logits = torch.from_numpy(onnx_outputs[0])
                probabilities = F.softmax(logits, dim=1)[0].numpy()
                
                # Get Top Predictions
                top_indices = np.argsort(probabilities)[::-1][:5]
                top_class_idx = top_indices[0]
                top_confidence = probabilities[top_class_idx]
                top_class_name = classes[top_class_idx]
                
                # Visual output box
                health_status = "Healthy" if "healthy" in top_class_name.lower() else "Infected"
                status_color = "#e8f5e9" if health_status == "Healthy" else "#ffebee"
                text_color = "#2e7d32" if health_status == "Healthy" else "#c62828"
                border_color = "#a5d6a7" if health_status == "Healthy" else "#ef9a9a"
                
                st.markdown(f"""
                <div style="background-color: {status_color}; border: 2px solid {border_color}; border-radius: 12px; padding: 20px; margin-bottom: 20px;">
                    <h3 style="color: {text_color}; margin: 0 0 10px 0;">{top_class_name.replace('___', ' - ')}</h3>
                    <p style="margin: 0; font-size: 1.1rem; color: #333;">
                        Health Status: <strong>{health_status}</strong><br>
                        Confidence Score: <strong>{top_confidence*100:.2f}%</strong><br>
                        Inference Latency: <strong>{latency_ms:.2f} ms</strong> (ONNX CPU Engine)
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                # Show treatment instructions in the left column (under the image)
                with col_upload:
                    st.markdown("### 📋 Treatment Instructions")
                    treatment_advice = TREATMENT_DICT.get(top_class_name, "Consult a local agricultural expert for specific treatment options.")
                    st.info(treatment_advice)
                
                # Display top 5 confidences
                st.markdown("**Top 5 Matching Categories:**")
                for idx in top_indices:
                    cls_name = classes[idx].replace("___", " - ")
                    conf = probabilities[idx]
                    st.write(f"{cls_name} ({conf*100:.1f}%)")
                    st.progress(float(conf))
                    
                # 2. Grad-CAM Explainability Overlay
                st.markdown("#### 🔍 Explainability Map (Show Me Why)")
                st.write("Generating Grad-CAM visualization using PyTorch gradients on final convolutional layer...")
                
                with st.spinner("Calculating class activation maps..."):
                    from src.explain import GradCAM, get_target_layer, overlay_heatmap
                    target_layer = get_target_layer(py_model, backbone)
                    cam = GradCAM(py_model, target_layer)
                    
                    # Generate Grad-CAM heatmap
                    heatmap = cam(input_tensor, target_class=top_class_idx)
                    cam.release()
                    
                    # Create overlay image
                    original_resized = original_image.resize((224, 224))
                    overlaid_image = overlay_heatmap(original_resized, heatmap, alpha=0.5)
                    
                    # Display Side-by-Side
                    col_cam1, col_cam2 = st.columns(2)
                    with col_cam1:
                        st.image(original_resized, caption="Resized Input Leaf (224x224)", width="stretch")
                    with col_cam2:
                        st.image(overlaid_image, caption="Grad-CAM Saliency Overlay (Spot Focus)", width="stretch")
                    
                    st.markdown("""
                    > [!NOTE]
                    > The heat map highlights the visual regions (spots, blights, lesions) the model focused on when formulating its class prediction. Red/yellow regions have the highest activation influence.
                    """)
            else:
                st.info("Please upload a leaf image to run classification and explainability.")

# --- TAB 2: BATCH INFERENCE ---
with tab_batch:
    if ort_session is None or py_model is None:
        st.warning("⚠️ ML Model Checkpoints not found. Please run the training pipeline and ONNX exporter first.")
    else:
        st.markdown("### 📦 Upload Multiple Leaf Images for Batch Inference")
        uploaded_files = st.file_uploader("Choose leaf photos...", type=["jpg", "jpeg", "png"], accept_multiple_files=True)
        if uploaded_files:
            st.write(f"Processing {len(uploaded_files)} images...")
            results = []
            transform = transforms.Compose([
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
            ])
            for f in uploaded_files:
                img = Image.open(f).convert("RGB")
                input_tensor = transform(img).unsqueeze(0)
                input_name = ort_session.get_inputs()[0].name
                onnx_outputs = ort_session.run(None, {input_name: input_tensor.numpy()})
                logits = torch.from_numpy(onnx_outputs[0])
                probs = F.softmax(logits, dim=1)[0].numpy()
                top_class_idx = np.argmax(probs)
                results.append({
                    "Filename": f.name,
                    "Prediction": classes[top_class_idx].replace('___', ' - '),
                    "Confidence": f"{probs[top_class_idx]*100:.1f}%"
                })
            st.table(pd.DataFrame(results))

# --- TAB 2: DATASET EXPLORER ---
with tab_expl:
    if not os.path.exists(mapping_path):
        st.error("Combined metadata file not found. Please run the ingestion scripts first.")
    else:
        # Load metadata
        with open(mapping_path, 'r') as f:
            data = json.load(f)
            
        explorer_classes = data["classes"]
        metadata = data["metadata"]
        
        df = pd.DataFrame(metadata)
        
        # 1. Summary Metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Images", len(df))
        with col2:
            st.metric("Unique Classes", len(explorer_classes))
        with col3:
            st.metric("Datasets Combined", "PlantVillage + PlantDoc")
            
        # 2. Dataset Split Breakdown
        # st.subheader("📊 Dataset Distribution")
        # split_counts = df["dataset"].value_counts().reset_index()
        # split_counts.columns = ["Dataset Source", "Count"]
        # st.bar_chart(data=split_counts, x="Dataset Source", y="Count", color="#3b9e4a")
        
        # 3. Class Explorer
        st.subheader("🔍 Class-specific Leaf Browser")
        selected_class = st.selectbox("Select a Crop/Disease category:", sorted(explorer_classes))
        
        # Filter images for selected class
        class_df = df[df["class_name"] == selected_class]
        st.write(f"Found {len(class_df)} images for **{selected_class}**.")
        
        if len(class_df) > 0:
            # --- Cloud-aware image loading ---
            # Try full raw dataset first; fall back to curated samples
            samples_dir = os.path.join(base_dir, "data", "samples", selected_class)
            
            # Probe: check if the first raw image for this class exists
            first_raw_path = os.path.join(
                base_dir,
                class_df.iloc[0]["image_path"].replace("\\", os.sep).replace("/", os.sep),
            )
            use_raw = os.path.exists(first_raw_path)
            
            if use_raw:
                # Full dataset available (local dev) — show up to 6 random images
                num_samples = min(6, len(class_df))
                samples = class_df.sample(num_samples, random_state=42)
                
                cols = st.columns(3)
                for idx, (_, row) in enumerate(samples.iterrows()):
                    col = cols[idx % 3]
                    img_path = os.path.join(
                        base_dir,
                        row["image_path"].replace("\\", os.sep).replace("/", os.sep),
                    )
                    if os.path.exists(img_path):
                        img = Image.open(img_path)
                        col.image(img, caption=f"Source: {row['dataset']} | Index: {row['class_idx']}", width="stretch")
                    else:
                        col.warning(f"Image not found: {row['image_path']}")
            elif os.path.isdir(samples_dir):
                # Cloud deployment — use curated sample images
                sample_files = sorted([
                    f for f in os.listdir(samples_dir)
                    if f.lower().endswith((".jpg", ".jpeg", ".png"))
                ])[:3]
                
                if sample_files:
                    cols = st.columns(min(3, len(sample_files)))
                    for idx, fname in enumerate(sample_files):
                        img = Image.open(os.path.join(samples_dir, fname))
                        cols[idx].image(img, caption=fname, width="stretch")
                    
                    st.info(
                        f"☁️ Showing {len(sample_files)} sample image(s) out of "
                        f"{len(class_df)} total. Full dataset browsing is available "
                        f"in the local version."
                    )
                else:
                    st.warning("No sample images available for this class.")
            else:
                st.warning(
                    "Dataset images are not available in the cloud deployment. "
                    "Run locally with the full dataset for the image browser."
                )
        else:
            st.info("No images available for this class.")

