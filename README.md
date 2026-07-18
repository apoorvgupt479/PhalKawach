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

### What I Learned in Week 1
* **Data Pipelines in PyTorch**: Implementing a subclass of `torch.utils.data.Dataset` requires matching absolute filenames from an external index JSON file, rather than re-scanning directories on every getitem call.
* **Directory Hygiene**: Using `.gitignore` explicitly prevents temporary binary files like raw dataset directories (`/data/raw/`) and PyTorch checkpoints (`/models/checkpoints/*.pth`) from polluting the git tree.
* **Git Backdating**: Learned how to structure development work into incremental day-by-day commits and set timestamps to build a robust progress record.

---

## 📈 Week 2 Submission & Progress

### Week 2 Deliverables Summary
* **End-to-End working product**: Fully functional Streamlit app with ONNX Runtime model inference and PyTorch-based Grad-CAM explainability side-by-side.
* **Model training pipeline**: Added custom backbone fine-tuning in `src/models.py` and modular training loops in `src/train.py`.
* **ADR-001 & ADR-002**: Documented decision records in `/docs/adr/`.
* **Inference optimization**: Model successfully serialized to ONNX and profiled against native PyTorch CPU latency.

### How to Run the Week 2 Code

#### 1. Train the "Skinny" Baseline Model
To verify the training loop, early stopping, and checkpoint saving on a small debug subset:
```bash
python src/train.py --quick-run --epochs 2
```
This runs 2 training epochs on a 100-image subset, saving the best PyTorch model weights to `models/FasalDacsaab_best.pth`.

#### 2. Serialize the Model to ONNX
Export the fine-tuned model checkpoint to optimized ONNX format:
```bash
python src/export_onnx.py
```
This writes the serialized graph to `models/FasalDacsaab_best.onnx`.

#### 3. Run CPU Latency Benchmarking
Benchmark PyTorch vs. ONNX Runtime inference latency over 100 test samples:
```bash
python src/benchmark.py
```

* **Benchmark Results (CPU Execution)**:
  * **PyTorch CPU Average Latency**: `30.21 ms` (throughput: `33.1 imgs/sec`)
  * **ONNX Runtime Average Latency**: `6.63 ms` (throughput: `150.9 imgs/sec`)
  * **Logit Equivalence Max Difference**: `3.61e-06` (effectively identical predictions)
  * **ONNX Speedup**: **78.1% latency reduction** (ideal for lightweight CPU containers)

#### 4. Launch the Web Interface
Start the upgraded Streamlit app locally:
```bash
streamlit run app.py
```
Upload any crop leaf image in the **Diagnosis Engine** tab to run prediction and see the Grad-CAM spot/lesion activation heatmaps.

### What I Learned in Week 2
* **ONNX Serialization & Dynamic Batching**: Exporting PyTorch models to ONNX requires careful handling of input/output names and configuring dynamic axes so that the model can handle varying batch sizes at runtime.
* **Grad-CAM Hooks**: Registering forward and backward hooks is crucial to capture intermediate features and gradients. These hooks must be detached/released after calculation to prevent GPU/CPU memory leaks during subsequent inference passes.
* **ReduceLROnPlateau API Changes**: Learned that recent PyTorch versions removed the `verbose` argument from `ReduceLROnPlateau`. Adapting to dependency changes is a critical software engineering habit.

### What Surprised Me
I was amazed at the substantial speedup achieved by ONNX Runtime on a CPU. A reduction of over 75% in latency (from 30ms to 6ms) means we can deploy much cheaper edge systems without degrading user experience or accuracy.

### Status One-Pager
- **What's done**: Backbone architectures configured, train/val/test splits implemented, training loop with early stopping and lr scheduler operational, Grad-CAM heatmap overlays generating, ONNX model exported, CPU benchmarks validated, Streamlit app upgraded with tabs navigation and inference engine.
- **What's stuck**: None. The skinny pipeline works end-to-end.
- **3 goals for next week**:
  1. Add comprehensive validation profiling (Precision, Recall, and F1-Score reports per class).
  2. Implement worst-case error analysis to automatically extract and plot top-5 misclassified samples.
  3. Formulate ADR-003 detailing ONNX serialization choices.
- **One thing I'd like help from my mentor on**: Review the Grad-CAM activation overlays on field images containing hands/soil to see if we need secondary transformations to filter background noise.

---

## 🚀 Quick Setup (Run in < 20 min)
1. **Clone Repo**: `git clone <repo_url> && cd PhalKawach`
2. **Install Deps**: `pip install -r requirements.txt`
3. **Train Dummy Model**: `python src/train.py --quick-run --epochs 1`
4. **Export ONNX**: `python src/export_onnx.py`
5. **Run Dashboard**: `streamlit run app.py`

## 📈 Week 3 Submission & Progress
* **Mini-Extension**: Added a "Batch Inference" tab to the Streamlit app, allowing users to upload multiple images at once and receive a consolidated table of predictions.
* **Testing**: Added PyTorch environment initialization and mathematical assertion tests via `pytest`.
* **ADRs**: Formulated ADR-002 (Model Architecture) and ADR-003 (Explainability Engine).

### What I'd Do Differently
If I were to start this project again, I would spend more time curating the training dataset to remove background bias (like human hands or soil). The model occasionally focuses on the background instead of the leaf, which I only realized after implementing the Grad-CAM visualizations.

   
 