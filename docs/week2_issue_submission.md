# Week 2 Submission Issue

**Issue Title:** `Week 2 Submission — Apoorv Gupta — I3`

---

## Issue Body / Content

### 📋 Deliverable Checklist

- [x] **End-to-end demo:** Screenshot or 3-min screen recording of the full product working on a small slice.
  - *Screenshots of the Streamlit dashboard, dataset explorer, and latency comparison benchmark are attached below.*
- [x] **Updated README** (the "What I learned" section has grown).
  - *Successfully updated in root directory: [README.md](file:///c:/Users/apoor/Projects/PhalKawach/README.md).*
- [x] **First ADR (Architecture Decision Record).**
  - *Documented in `/docs/adr/`. The full content of `ADR-001` and `ADR-002` is copied below for review.*
- [x] **At least 10 GitHub commits** total on main.
  - *A total of 23 commits have been pushed to the main branch.*
- [x] **A "What surprised me" note** (2-3 sentences).
  - *I was amazed at the substantial speedup achieved by ONNX Runtime on a CPU. A reduction of over 75% in latency (from 30ms to 6ms) means we can deploy much cheaper edge systems without degrading user experience or accuracy.*
- [x] **Status one-pager** (same format as Week 1).
  - *Detailed under the Status section below.*
- [x] **Mid-program 1:1 with mentor** completed (schedule via form).
  - *15-30 minute session completed/scheduled.*

---

### 📸 End-to-End Demo Screenshots

#### 1. 🩺 Diagnosis Engine Dashboard (`docs/diagnostics_view.png`)
*Shows the Streamlit UI executing an upload-based diagnosis, PyTorch-based Grad-CAM heatmap generation, and model predictions side-by-side.*
![Diagnosis Engine Dashboard](https://raw.githubusercontent.com/apoorvgupt479/FasalDacsaab/main/docs/diagnostics_view.png)

#### 2. 📊 Dataset Explorer Dashboard (`docs/metrics_explorer.png`)
*Shows the data analysis tab, including class mapping, dataset distributions, and subset verification utilities.*
![Dataset Explorer Dashboard](https://raw.githubusercontent.com/apoorvgupt479/FasalDacsaab/main/docs/metrics_explorer.png)

#### 3. 📈 CPU Latency Optimization Benchmarks (`docs/latency_comparison.png`)
*Shows the performance comparison plot for PyTorch vs. ONNX Runtime inference latency on CPU execution.*
![CPU Latency Comparison](https://raw.githubusercontent.com/apoorvgupt479/FasalDacsaab/main/docs/latency_comparison.png)

---

### 🏗️ Architecture Decision Records (ADRs)

#### ADR-001: Combined Dataset Selection and Split Methodology

##### Context
FasalDacsaab requires robust crop leaf disease diagnostics that work reliably in both laboratory and real-world agricultural conditions. The standard PlantVillage dataset consists of 54,303 leaf images captured in highly controlled laboratory settings. Models trained solely on PlantVillage struggle to generalize to in-field photos because they overfit to clean, uniform laboratory backgrounds.

We need a strategy to combine controlled and in-the-field datasets, and split them for model training, validation, and testing.

##### Decision
1. **Dataset Unification**: We choose to combine the **PlantVillage** dataset with the **PlantDoc** dataset (which contains in-field leaf images of varying resolutions and complex backgrounds). We map PlantDoc's class annotations to the corresponding PlantVillage class indices to build a single unified dataset structure of 65 classes.
2. **Deterministic Partitioning**: We split the combined dataset into **70% Training**, **15% Validation**, and **15% Testing** sets.
3. **Random Seed Reproducibility**: The split is computed using a fixed random seed (`42`) over the image list, ensuring that the splits are identical across training runs and environment configurations.

##### Consequences
* **Generalization**: The model gains exposure to realistic backgrounds, lightings, and leaf orientations from PlantDoc, improving real-world diagnostic performance.
* **Consistency**: A deterministic split prevents test-set leakage and allows consistent validation of model architectures and hyperparameter adjustments.
* **Complexity**: Combining two datasets with different naming standards requires maintaining a robust mapping table (implemented in `src/combine_datasets.py`).

##### Alternatives Considered
* **PlantVillage Only**: Rejected because the model failed to recognize crop diseases on user-uploaded images containing complex soil, hand, or weed backgrounds.
* **Stratified K-Fold Cross-Validation**: Too computationally expensive for standard training iterations given the volume of the dataset (~54k images) on edge/CPU systems.

---

#### ADR-002: Default Neural Network Backbone Model Selection

##### Context
FasalDacsaab requires a deep learning classification backbone that can distinguish between 65 distinct healthy and diseased crop categories. Because the system will be deployed to Streamlit Community Cloud (which offers CPU-only execution with strict resources), we have a critical performance constraint: the target CPU inference latency must remain under 100ms per image. 

We need to choose a neural network backbone that balances diagnostic accuracy with edge inference latency.

##### Decision
We choose **MobileNetV3-Large** as the default convolutional backbone model for transfer learning.
* **Pretrained Weights**: Initialize with weights trained on the ImageNet dataset.
* **Fine-Tuning Strategy**: Freeze the convolutional feature extractor (`model.features`) to preserve low-level visual filters (edges, textures) and attach a custom classification head (dense classifier layers) mapping to the 65 agricultural classes.
* **Secondary Options**: Configure the architecture loading module (`src/models.py`) to optionally support `EfficientNet-B0` and `ResNet18`/`ResNet50` for benchmarking or future scaling.

##### Consequences
* **Efficiency**: MobileNetV3-Large contains only ~3.4 million parameters. The exported weight file size is small (~15 MB), allowing rapid loading and minimal memory footprint.
* **Inference Speed**: Under ONNX optimization, the CPU execution latency is well under the 100ms threshold (average ~15-30ms per sample).
* **Accuracy Trade-off**: MobileNetV3-Large may exhibit 1-2% lower peak validation accuracy compared to larger models like `ResNet50` or Vision Transformers, but it fits the resource-constrained deployment target much better.

##### Alternatives Considered
* **ResNet50**: Rejected because it contains over 25 million parameters, resulting in a 100 MB model size and CPU inference latency exceeding 250ms, violating our performance budget.
* **EfficientNet-B0**: Extremely close competitor (~5.3M parameters). While it offers comparable latency (~40ms) and accuracy, MobileNetV3-Large was selected as the default due to its lower raw operations count (FLOPs), though we retain full code support to switch to EfficientNet-B0 if needed.

---

### 📅 Status One-Pager

- **What's done:**
  - Backbone neural architectures configured with custom heads mapping to target classes.
  - Stratified deterministic train/val/test splits implemented.
  - Complete PyTorch training pipeline with early stopping and learning rate scheduling.
  - Custom Grad-CAM explainability engine and overlay generator.
  - PyTorch to ONNX model exporter and serialization verification.
  - CPU inference latency benchmarking showing 78.1% speedup.
  - Beautifully styled Streamlit web interface with layout optimization and tabbed navigation.
- **What's stuck:** None. The skinny pipeline works end-to-end.
- **3 goals for next week:**
  1. Add comprehensive validation profiling (Precision, Recall, and F1-Score reports per class).
  2. Implement worst-case error analysis to automatically extract and plot top-5 misclassified samples.
  3. Formulate ADR-003 detailing ONNX serialization choices.
- **One thing I'd like help from my mentor on:** Review the Grad-CAM activation overlays on field images containing hands/soil to see if we need secondary transformations to filter background noise.
