# FasalDacsaab — Smart Agritech Crop Disease Diagnostic Platform

> **Instant, explainable leaf pathology diagnosis powered by deep learning and Grad-CAM visual transparency.**

**Problem Statement Code:** I3 (Vision Starter)  
**Segment Name:** Foundations of Applied Machine Learning  
**Student Name:** Apoorv Gupta  

---

## 🎬 Demo

<!-- TODO: Replace with your actual Loom link and deployment URL -->
- **🎥 Demo Video (Loom):** [Watch the 3-5 minute walkthrough](https://loom.com)
- **🌐 Live Deployment:** [Launch FasalDacsaab](https://fasaldacsaab.streamlit.app)

---

## 📖 Problem Statement

India's agricultural economy depends on the health of its crops. Crop diseases cause an estimated 10-30% of annual yield losses, and early detection remains difficult for smallholder farmers who lack access to expert pathologists. Traditional disease identification relies on manual visual inspection, which is slow, subjective, and inaccessible in remote growing regions.

**FasalDacsaab** addresses this problem by building an end-to-end computer vision platform that classifies crop leaf diseases from uploaded photographs. The system provides two outputs: (1) a class prediction with confidence scoring across 38 crop-disease categories, and (2) a Grad-CAM visual overlay showing exactly which parts of the leaf (lesions, spots, blight patterns) triggered the diagnosis. This transparency builds farmer trust and helps agronomists verify the model's reasoning.

---

## 🏗️ Architecture

![System Architecture Diagram](docs/architecture.png)

The system follows a modular architecture with five functional layers:

```mermaid
graph TD
    User([Farmer/User]) -->|Upload Image| UI[Streamlit Web App]
    UI -->|Image Tensor| Pre[Preprocessing & Normalization]
    Pre -->|Normalized Input| ONNX[ONNX Runtime Inference]
    Pre -->|Normalized Input| GradCAM[PyTorch Grad-CAM Engine]
    ONNX -->|Confidence Scores| UI
    GradCAM -->|Heatmap Overlay| UI
    
    subgraph Data [Data Layer]
        PV[PlantVillage Dataset] --> Combine[Dataset Combiner]
        PD[PlantDoc Dataset] --> Combine
    end
    
    Combine -->|Unified Dataset| Train[Training Pipeline]
    Train -->|Checkpoint .pth| Export[ONNX Exporter]
    Export -->|Optimized .onnx| ONNX
```

For the full system overview, see [system_overview.md](docs/system_overview.md).

---

## 🛠️ Tech Stack

| Component | Choice | Why (one line) |
| :--- | :--- | :--- |
| **Deep Learning Framework** | PyTorch | De-facto industry standard with flexible custom dataset and hook support for Grad-CAM. |
| **Backbone Networks** | ResNet50 / EfficientNet | Pretrained convolutional backbones providing excellent feature extraction for transfer learning. |
| **Explainability (XAI)** | Custom Grad-CAM | Enables mathematical transparency by visualising class activation heatmaps on input images. |
| **Optimization** | ONNX Runtime | Serializes PyTorch model to optimize inference latency on CPU deployment environments. |
| **Presentation Layer** | Streamlit | Quick, beautiful web framework for interactive drag-and-drop ML prototypes. |
| **Testing** | pytest | Lightweight Python testing framework for verifying pipeline integrity. |
| **Data Sources** | PlantVillage + PlantDoc | Combined laboratory + field datasets for robust generalization. |

---

## 🚀 Quickstart

### Prerequisites

- **Python 3.10+** (tested on 3.13)
- **pip** package manager
- **Git** installed
- ~500 MB disk space for model weights and datasets

### Install

```bash
# Clone the repository
git clone https://github.com/apoorvgupt479/FasalDacsaab.git
cd FasalDacsaab

# (Recommended) Create a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Run

```bash
# 1. Train a quick baseline model (2 epochs on a 100-image subset)
python src/train.py --quick-run --epochs 2

# 2. Export the trained model to ONNX format
python src/export_onnx.py

# 3. (Optional) Run CPU latency benchmark
python src/benchmark.py

# 4. Launch the Streamlit web dashboard
streamlit run app.py
```

### Test

```bash
# Run the full test suite
pytest tests/ -v
```

---

## 📊 Data Sources

| Dataset | Images | Source | Type |
|---------|--------|-------|------|
| **PlantVillage** | ~54,303 | [Hughes & Salathé, 2015](https://arxiv.org/abs/1511.08060) | Laboratory-controlled leaf images, 38 classes |
| **PlantDoc** | ~2,598 | [Singh et al., 2020](https://arxiv.org/abs/1911.10317) | Real-world field photographs with complex backgrounds |

The datasets are combined and mapped to a unified class structure using `src/combine_datasets.py`. The combined metadata is stored in `data/processed/combined_class_mapping.json`.

---

## 📝 Architecture Decision Records (ADRs)

All ADRs are documented in [`docs/adr/`](docs/adr/):

| ADR | Title | Summary |
|-----|-------|---------|
| [ADR-001](docs/adr/ADR-001.md) | Combined Dataset Selection & Split | PlantVillage + PlantDoc with 70/15/15 deterministic split |
| [ADR-002](docs/adr/ADR-002.md) | Model Architecture Selection | ResNet50 backbone with transfer learning for feature extraction |
| [ADR-003](docs/adr/ADR-003.md) | Explainability Engine (Grad-CAM) | Gradient-based activation mapping for visual transparency |

---

## 🧩 Mini-Extension: Batch Inference

**What:** Added a "Batch Inference" tab to the Streamlit app that allows users to upload multiple leaf images at once and receive a consolidated prediction table.

**Why:** Real agricultural workflows involve checking multiple plants in a single field visit. A batch processing capability transforms FasalDacsaab from a single-image diagnostic tool into a practical field survey assistant. Farmers can photograph multiple leaves, upload them together, and get a summary table showing which plants need attention — reducing the time to assess an entire crop row from minutes to seconds.

![Batch Inference Demo](docs/batch_inference.png)

---

## ⚠️ Known Limitations

1. **Background sensitivity:** The model occasionally focuses on background elements (hands, soil, tools) rather than the leaf itself, especially on images with complex backgrounds. Grad-CAM visualizations reveal this when the heatmap highlights non-leaf regions.

2. **Class imbalance:** Some disease categories (e.g., Orange Haunglongbing) have significantly fewer training samples than others (e.g., Tomato Healthy), which may reduce recall for rare conditions.

3. **Resolution dependency:** The model expects 224×224 pixel inputs. Very low-resolution phone camera images may lose critical detail after resizing.

4. **No severity grading:** The system classifies disease presence/absence and type, but does not estimate the severity or stage of infection.

5. **CPU-only deployment:** The current deployment target (Streamlit Community Cloud) is CPU-only, which limits throughput for batch processing of large image sets.

---

## 🔮 What I'd Do in 3rd Year

See the full [3rd Year Extension Roadmap](docs/roadmap_3rd_year.md) for the detailed plan.

**High-level vision:** Extend FasalDacsaab from a single-image classifier into a multi-modal crop health monitoring platform with:
- Severity grading (mild/moderate/severe) using regression heads
- Multi-spectral image support for early disease detection before visible symptoms
- Edge deployment on Raspberry Pi with camera module for in-field kiosks
- Integration with weather API data for disease risk forecasting

---

## 📈 Weekly Progress

<details>
<summary><strong>Week 1 — Foundation & Data Layer</strong></summary>

- Data ingestion pipeline built (`src/dataset.py`)
- PlantVillage dataset downloaded and parsed
- Class metadata mapping generated
- EDA notebook created
- Design doc and tech stack finalized

**What I Learned:**
- PyTorch Dataset subclassing requires matching absolute filenames from an external index JSON file
- Using `.gitignore` prevents temporary binary files from polluting the git tree
- Incremental day-by-day commits build a robust progress record
</details>

<details>
<summary><strong>Week 2 — End-to-End Pipeline</strong></summary>

- Training pipeline with early stopping and LR scheduling
- Grad-CAM explainability engine and overlay generator
- ONNX model export and CPU latency benchmarking (78.1% speedup)
- Streamlit dashboard with tabbed navigation

**What Surprised Me:**
ONNX Runtime achieved over 75% latency reduction (30ms → 6ms) on CPU, making cheap edge deployment feasible without accuracy loss.
</details>

<details>
<summary><strong>Week 3 — Mini-Extension & Polish</strong></summary>

- Batch inference tab added to Streamlit
- Test suite created with pytest
- ADR-002 (Model Architecture) and ADR-003 (Explainability) documented
- README polished for < 20 min setup

**What I'd Do Differently:**
Spend more time curating the training dataset to remove background bias. The model occasionally focuses on background instead of leaf, revealed by Grad-CAM.
</details>

---

## 📄 License & Acknowledgements

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

### Acknowledgements
- **PlantVillage Dataset:** Hughes, D.P. and Salathé, M. (2015). "An open access repository of images on plant health to enable the development of mobile disease diagnostics."
- **PlantDoc Dataset:** Singh, D., et al. (2020). "PlantDoc: A Dataset for Visual Plant Disease Detection."
- **PyTorch** and **ONNX Runtime** teams for the open-source ML infrastructure.
- **Streamlit** for the rapid prototyping framework.
- LPU internship mentors and peers for guidance and feedback.