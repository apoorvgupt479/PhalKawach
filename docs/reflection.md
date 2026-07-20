# Reflection — FasalDacsaab Internship Project

**Apoorv Gupta | Problem Code: I3 (Vision Starter) | Foundations of Applied Machine Learning**

---

## Section 1: What I Built (250 words)

FasalDacsaab is an end-to-end crop disease diagnostic platform that takes a photograph of a plant leaf and returns two things: a disease classification with confidence scores, and a Grad-CAM visual overlay showing exactly which regions of the leaf the model focused on when making its prediction. The system supports 38 crop-disease categories spanning 14 plant species, covering conditions from Apple Black Rot to Tomato Late Blight. Users interact with the platform through a Streamlit web dashboard that supports single-image diagnosis, batch inference for multiple images, and a dataset exploration view.

The project addresses a real agricultural problem: smallholder farmers in India often lack access to plant pathologists, and crop diseases cause 10-30% annual yield losses. By combining deep learning classification with visual explainability, FasalDacsaab doesn't just tell a farmer "this leaf has Early Blight" — it shows them the spots and lesions that led to that conclusion, building the trust needed for adoption.

The mini-extension I chose was batch inference. In a real agricultural workflow, a farmer walking through a field photographs dozens of leaves, not just one. The batch tab lets them upload multiple images at once and receive a consolidated table of predictions, transforming the tool from a single-image demo into something closer to a practical field survey assistant. I chose this extension because it represented a natural "next step" in usability — the core inference engine was already built, so wrapping it in a batch loop and presenting results as a table was a logical progression that added real utility.

---

## Section 2: What I Learned About the Tools (350 words)

### PyTorch
PyTorch is a tensor computation framework that lets you define neural networks as Python classes and train them with automatic differentiation. What surprised me most was how much of the work happens *outside* the model definition — data loading, augmentation pipelines, and hook registration for Grad-CAM took more code and debugging time than the actual network architecture. I'd tell a friend starting with PyTorch: "Don't rush to build complex models. Spend your first week understanding `Dataset`, `DataLoader`, and `transforms`. The model is the easy part; getting data in and out cleanly is where you'll spend 60% of your time."

### ONNX Runtime
ONNX Runtime is a C++ inference engine that executes models exported from frameworks like PyTorch in a heavily optimized graph format. I expected maybe a 20-30% speedup over native PyTorch inference — I got 78%. Going from 30ms to 6ms per image on CPU was genuinely shocking. The catch is that ONNX doesn't support all PyTorch operations (dynamic control flow, certain custom layers), so you need to design your model with exportability in mind from the start. I'd tell a friend: "Export to ONNX early, not at the end. If your model uses something ONNX doesn't support, you want to find out in week 1, not week 4."

### Streamlit
Streamlit turns Python scripts into web apps with almost no frontend code. It's genuinely magical for ML demos — I went from a command-line script to a polished dashboard in a single afternoon. The limitation is that Streamlit re-runs the entire script on every interaction, which means you need `@st.cache_resource` for expensive operations like model loading. I'd tell a friend: "Streamlit is perfect for prototypes and internal tools. Don't try to build a production SaaS product with it — that's not what it's for."

### Grad-CAM
Grad-CAM uses gradients flowing into the final convolutional layer to produce a coarse localization map highlighting discriminative regions. The implementation taught me about PyTorch hooks — a mechanism I'd never used before. Registering forward and backward hooks to capture intermediate activations is powerful but fragile. If you forget to release hooks after inference, you get memory leaks that are invisible until your app crashes after 50 requests.

---

## Section 3: What I Learned About Myself (350 words)

The hardest part of this project was not the machine learning — it was the data engineering. Setting up the ingestion pipeline, combining two datasets with different naming conventions, and ensuring deterministic splits took far more time and patience than I expected. I kept wanting to jump ahead to "the fun part" (training the model, seeing Grad-CAM heatmaps), but the unglamorous work of data plumbing was what made everything else possible. This taught me that I'm someone who is motivated by visible output, and I need to actively manage my tendency to skip foundational work in favor of flashy results.

What was easier than expected: deployment. I had built up Streamlit Cloud deployment as this scary DevOps challenge in my head, but connecting a GitHub repo and clicking "Deploy" took less than 10 minutes. The lesson is that modern deployment tooling has gotten remarkably good, and the barrier is more psychological than technical.

I genuinely enjoyed the explainability work. Writing the Grad-CAM module and seeing heatmaps light up over disease lesions was the most satisfying moment of the project — it felt like the model was "showing its work." I also enjoyed structuring the Streamlit UI with custom CSS to make it feel polished rather than like a default Streamlit template. I discovered that I care about the presentation layer more than I expected.

What I hated: writing documentation while coding. I understand why ADRs and README standards exist, but in the moment, stopping to document a decision I just made feels like friction. I'm working on reframing this — documentation is part of the engineering, not separate from it. The ADRs I wrote in weeks 2 and 3 actually helped me make better decisions in later weeks because I could refer back to my own reasoning.

Did I stick to the schedule? Mostly. Weeks 1 and 2 went according to plan. Week 3 was slightly rushed because I underestimated how long the batch inference UI would take. I tend to be optimistic about timelines, which is something I need to account for with buffer time in future projects.

---

## Section 4: What I'd Do Differently (250 words)

If I started over, three things would change immediately.

**First, I'd curate the training data more aggressively.** The Grad-CAM visualizations revealed that the model sometimes focuses on background elements (hands, soil, trays) rather than the leaf itself. I would add a preprocessing step to segment the leaf from the background before training, using either a simple color-based mask or a lightweight segmentation model. This would have cost maybe 2-3 days upfront but would have improved every downstream result.

**Second, I'd set up proper experiment tracking from day one.** I used print statements and manual notes to track training runs, which became chaotic by week 2 when I was comparing multiple backbone architectures. Tools like Weights & Biases or MLflow would have made hyperparameter comparisons, loss curve tracking, and model versioning automatic. I didn't use them because I thought they'd add unnecessary complexity — in hindsight, the complexity of *not* tracking experiments was worse.

**Third, I'd write tests earlier.** I added tests in week 3, which meant I spent weeks 1 and 2 manually verifying that things worked. Automated tests would have caught the PyTorch `ReduceLROnPlateau` deprecation issue and the null byte file corruption much sooner. Testing felt like "extra work" at the start, but by week 3 I realized it's actually a time-saver.

What I wish my mentor had told me on Day 1: "Your first model will be wrong. Ship it anyway, then use the explainability tools to understand *why* it's wrong. That's where the real learning happens."

---

## Section 5: What's Next — The 3rd Year Plan (200 words)

FasalDacsaab is currently a proof-of-concept: it classifies diseases and explains its reasoning, but it's limited to single-species identification on controlled inputs. The 3rd year extension transforms it into a multi-modal crop health monitoring system.

The immediate next step (Aug-Sep 2026) is adding severity estimation — not just "this leaf has Early Blight" but "this is moderate-stage Early Blight affecting approximately 30% of the leaf surface." This requires a regression head alongside the classification head, trained on annotated severity data.

By Oct-Nov 2026, I want to deploy the system on a Raspberry Pi with a camera module, creating a standalone field kiosk that farmers can use without a smartphone. This involves model quantization (INT8) and edge-specific ONNX optimizations.

The capstone goal for the 3rd year internship (Jun-Jul 2027) is integrating weather API data with disease predictions to create a risk forecasting system: "Based on current humidity and temperature, your tomato crop has a 72% risk of Late Blight in the next 7 days." This moves FasalDacsaab from reactive diagnosis to proactive prevention.

See the full [3rd Year Extension Roadmap](roadmap_3rd_year.md) for the month-by-month plan with specific tools, time commitments, and success criteria.
