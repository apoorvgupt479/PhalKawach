# Mock Interview Q&A — FasalDacsaab Project

**5 questions a 3rd-year internship interviewer might ask, with answers.**

---

## Q1: Walk me through how your model goes from a raw leaf image to a prediction. What happens at each step?

**Answer:** The pipeline has four stages. First, the uploaded image is loaded as a PIL RGB object and passed through a `torchvision.transforms` pipeline that resizes it to 224×224 pixels, converts it to a float tensor, and normalizes each channel using ImageNet statistics (mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]). Second, the normalized tensor is fed into the ONNX Runtime inference session, which executes the serialized ResNet50 graph and returns raw logits — one score per disease class. Third, I apply softmax over the logits to convert them to calibrated probabilities, then take the argmax to identify the top prediction. Fourth, for explainability, I separately run the same input through the PyTorch model with Grad-CAM hooks registered on the final convolutional layer. The backward pass computes gradients of the target class score with respect to the feature maps, which are globally average-pooled to produce channel importance weights. These weights are multiplied with the forward activation maps, summed, and passed through ReLU to produce the heatmap. The heatmap is upsampled to 224×224 and overlaid on the original image using a Jet colormap with alpha=0.5.

---

## Q2: Why did you choose ONNX Runtime over just using PyTorch for inference? What are the trade-offs?

**Answer:** PyTorch's eager execution mode is great for training and debugging because it evaluates operations line-by-line, making it easy to inspect intermediate tensors. But this flexibility comes with overhead — Python interpreter calls, dynamic graph construction, and unoptimized operator scheduling. ONNX Runtime converts the model into a static computation graph and applies optimizations like operator fusion (combining consecutive Conv→BatchNorm→ReLU into a single kernel), constant folding, and memory planning. On our CPU benchmark, this reduced average inference latency from 30.21ms to 6.63ms — a 78% improvement — with a maximum logit difference of 3.61e-06, meaning predictions are effectively identical. The trade-off is that ONNX doesn't support all PyTorch operations (particularly dynamic control flow like data-dependent if-else), so you need to verify exportability. In our case, ResNet50 is fully static, so this wasn't an issue. I'd use PyTorch directly only if I needed dynamic batching or operations ONNX can't express.

---

## Q3: Your Grad-CAM sometimes highlights the background instead of the leaf. How would you fix this?

**Answer:** This is the background bias problem I documented in my reflection. The root cause is that the training data (especially PlantVillage) was captured against uniform backgrounds, so the model learned correlations between background color and disease class. Three approaches to fix it:

1. **Leaf segmentation preprocessing:** Use a lightweight segmentation model (like SAM or a simple U-Net) to mask out the background before feeding the image to the classifier. This forces the model to learn from leaf pixels only.

2. **Background augmentation:** During training, randomly replace the background of each training image with different textures (soil, sky, other plants) using albumentation transforms. This breaks the spurious correlation between background and class label.

3. **Attention mechanisms:** Replace the standard classification head with an attention-based pooling layer that learns to weight spatial regions by their relevance. This is more architecturally complex but would be built into the model rather than added as a preprocessing step.

I'd start with approach 1 (segmentation) because it's the most interpretable and doesn't require retraining the backbone.

---

## Q4: How did you decide on your train/validation/test split? Why not use k-fold cross-validation?

**Answer:** I used a 70/15/15 split with a fixed random seed (42) for deterministic reproducibility. This means every training run uses exactly the same images for training, validation, and testing, which is critical for fair comparison when experimenting with different architectures or hyperparameters.

I chose a holdout split over k-fold cross-validation for two practical reasons. First, the combined dataset has ~57,000 images. K-fold with k=5 would require training 5 separate models, which on CPU takes several hours per fold — the total training time would have exceeded my weekly time budget. Second, for an internship prototype where the goal is to demonstrate a working pipeline rather than squeeze out the last 0.5% accuracy, a single well-constructed holdout set is sufficient. K-fold would be appropriate if I were publishing a paper or competing in a Kaggle competition where marginal accuracy gains matter.

The split is stratified to ensure each subset has proportional representation of all 38 classes. I also ensured that PlantDoc images (which have different characteristics than PlantVillage images) are distributed across all three sets, not concentrated in one.

---

## Q5: If you had to deploy this to 1,000 concurrent users, what would need to change?

**Answer:** The current Streamlit Cloud deployment handles single-digit concurrent users. Scaling to 1,000 users would require changes at multiple levels:

1. **Inference backend:** Replace Streamlit's synchronous execution model with an asynchronous API server (FastAPI) that serves predictions via REST endpoints. Each request would be processed independently without blocking the event loop.

2. **Model serving:** Move from loading the model in-process to using a dedicated model serving framework like Triton Inference Server or TorchServe, which handles batching, GPU scheduling, and model versioning automatically.

3. **Horizontal scaling:** Deploy multiple API server replicas behind a load balancer (nginx or AWS ALB). The model serving layer should be stateless so any replica can handle any request.

4. **GPU acceleration:** At 1,000 concurrent users, CPU inference becomes the bottleneck. A single NVIDIA T4 GPU can process ~500 images/second with batched ONNX inference, compared to ~150/second on CPU.

5. **Caching:** Add a Redis cache keyed on image hash to avoid re-running inference on duplicate uploads (common in production when users retry failed requests).

The Streamlit frontend could remain as an admin dashboard, but end-user access would go through the FastAPI endpoints, potentially consumed by a mobile app or a lightweight React frontend.
