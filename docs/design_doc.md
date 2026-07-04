# FasalDacsaab - Initial Design Document

## 1. Objectives & Scenario
FasalDacsaab is an end-to-end computer vision platform designed to assist growers by performing instant diagnostics on crop leaf pathology. It classifies uploaded images into one of 38 categories representing combinations of crop species and specific diseases, outputting both class predictions (with confidence scores) and visual explainability mappings (Grad-CAM heatmaps).

## 2. ML System Metrics
- **Target Accuracy:** >92% overall accuracy on the validation and test sets.
- **Explainability:** Highlight lesions and spots using Grad-CAM with an alpha overlay of 0.5.
- **Latency Requirement:** CPU inference latency <100ms per image under ONNX optimization.

## 3. High-Level System Architecture
```mermaid
graph TD
    User([Farmer/User]) -->|Upload Image| Streamlit[Streamlit UI]
    Streamlit -->|Image Tensor| Preprocessing[Preprocessing & Data Loader]
    Preprocessing -->|Normalized Tensor| ONNX[ONNX Inference Engine]
    ONNX -->|Logits & Softmax| Postprocessing[Confidence Calibration]
    ONNX -->|Feature Map Activation & Gradients| GradCAM[Grad-CAM Heatmap Generator]
    Postprocessing -->|Calibrated Predictions| Streamlit
    GradCAM -->|Jet Overlay| Streamlit
```

## 4. Key Constraints & Assumptions
- **Input Constraints:** RGB leaf images resized to 224x224 pixels.
- **Deployment Platform:** Streamlit Community Cloud (CPU-only edge execution).
- **Serialization Target:** ONNX Runtime executing fine-tuned PyTorch model.
