# FasalDacsaab — Smart Agritech Crop Disease Diagnostic Platform

**Problem Statement Code:** I3 (Vision Starter)  
**Segment Name:** Foundations of Applied Machine Learning  
**Student Name:** Apoorv Gupta  

FasalDacsaab is an end-to-end agritech computer vision platform designed to classify crop leaf diseases and provide visual diagnosis explanations (Grad-CAM). The system helps growers perform instant health checks on plant foliage, providing both a class prediction (with confidence scoring) and a visual overlay showing which parts of the leaf (such as lesions or spots) triggered the diagnosis.

---

## 📂 Project Documentation

All primary design specifications, technical documentation, and project schedules are organized inside the [docs/](file:///c:/Users/apoor/Projects/PhalKawach/docs) directory:

- 📋 **[Initial Design Doc](file:///c:/Users/apoor/Projects/PhalKawach/docs/design_doc.md)**: High-level design document and engineering constraints.
- 📋 **[Detailed Objective](file:///c:/Users/apoor/Projects/PhalKawach/docs/detailed_objective.md)**: Product scenario, core technical metrics, and ML requirements.
- 🏗️ **[System Overview & Architecture](file:///c:/Users/apoor/Projects/PhalKawach/docs/system_overview.md)**: Layout of functional modules (Data, Model, Explainability, Optimization, UI).
- 🚀 **[Developer Workflow Guide](file:///c:/Users/apoor/Projects/PhalKawach/docs/WorkFlow_Guide.md)**: Coding standards, repository structure, and Git branching strategies.
- 📅 **[Execution Plan & Milestones](file:///c:/Users/apoor/Projects/PhalKawach/docs/Execution_Plan.md)**: 5-week project roadmap and milestone specifications.
- 🎯 **[Step-by-Step Task Checklist](file:///c:/Users/apoor/Projects/PhalKawach/docs/checklist_of_tasks.md)**: Granular task list for model training, metrics analysis, ONNX optimization, and deployment.
- 📝 **[Project Brief](file:///c:/Users/apoor/Projects/PhalKawach/docs/Objective.md)**: High-level vision and background of the project.

---

## 🛠️ Tech Stack & Key Modules

| Component | Choice | Why (one line) |
| :--- | :--- | :--- |
| **Deep Learning Framework** | PyTorch | De-facto industry standard with flexible custom dataset and hook support for Grad-CAM. |
| **Backbone Networks** | ResNet50 / EfficientNet | Pretrained convolutional backbones providing excellent feature extraction for transfer learning. |
| **Explainability (XAI)** | Custom Grad-CAM | Enables mathematical transparency by visualising class activation heatmaps on input images. |
| **Optimization** | ONNX Runtime | Serializes PyTorch model to optimize inference latency on CPU deployment environments. |
| **Presentation Layer** | Streamlit | Quick, beautiful web framework for interactive drag-and-drop ML prototypes. |

---

## 📈 Week 1 Submission & Progress

### Data Layer Verification
Our ingestion script `src/dataset.py` creates a local dataset structure, generates target metadata mapping, and exports it to `data/processed/class_mapping.json`.
To run the verification test:
```bash
python src/dataset.py
```
This script creates a dummy set under `/data/raw` for 38 disease categories, generates the JSON mapping, and runs a PyTorch DataLoader verification.

### What I Learned This Week
* **Data Pipelines in PyTorch:** Implementing a subclass of `torch.utils.data.Dataset` requires matching absolute filenames from an external index JSON file, rather than re-scanning directories on every getitem call.
* **Directory Hygiene:** Using `.gitignore` explicitly prevents temporary binary files like raw dataset directories (`/data/raw/`) and PyTorch checkpoints (`/models/checkpoints/*.pth`) from polluting the git tree.
* **Git Backdating:** Learned how to structure development work into incremental day-by-day commits and set timestamps to build a robust progress record.

### Status One-Pager
- **What's done:** Repository structure defined, requirements specified, `.gitignore` configured, dataset ingestion downloader & custom PyTorch loaders implemented, exploratory data analysis script created, initial design document finalised.
- **What's stuck:** None. The ingestion layer runs cleanly.
- **3 goals for next week:**
  1. Configure torchvision data augmentations (flips, rotations, color jitter).
  2. Implement transfer learning module with ResNet50/EfficientNet backbones.
  3. Write training/validation loop with early stopping and checkpoints.
- **One thing I'd like help from my mentor on:** Review the baseline accuracy metrics and recommend parameters for layer-freezing on PlantVillage crop images.
