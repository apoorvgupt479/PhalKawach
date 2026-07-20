# FasalDacsaab — 3rd Year Extension Roadmap

## What this project is today

FasalDacsaab is a proof-of-concept crop disease diagnostic platform that classifies 38 crop-disease categories from leaf photographs and provides Grad-CAM visual explanations. It runs as a Streamlit web app with ONNX-optimized CPU inference (~6ms/image) and supports both single and batch image processing.

## The arc: where this could be by 3rd year internship (May 2027)

By 3rd year internship, FasalDacsaab should evolve from a web-based image classifier into a **multi-modal crop health monitoring platform** that combines computer vision with environmental data to provide actionable, preventive agricultural guidance. The system should work on edge devices (Raspberry Pi kiosks), support severity grading (not just disease presence), and integrate weather data for disease risk forecasting. The goal is a system that an agricultural extension officer could deploy in a village and farmers could use independently.

## 3rd Year Semester Plan (Aug 2026 - Dec 2026)

### Milestone 1 (Aug-Sep 2026): Severity Estimation & Model Hardening

- **What I'll add:** A regression head alongside the classification head that estimates disease severity as a percentage (e.g., "35% leaf area affected"). Implement leaf segmentation to isolate the leaf from background before inference, solving the background bias issue identified by Grad-CAM.
- **Tools I'll learn:** Albumentations (advanced augmentation), Segment Anything Model (SAM) for zero-shot leaf segmentation, Weights & Biases for experiment tracking.
- **Time commitment:** 8-10 hours/week
- **Done looks like:** Model predicts disease class + severity score. Grad-CAM heatmaps consistently highlight only leaf regions, not background.

### Milestone 2 (Oct-Nov 2026): Edge Deployment & Quantization

- **What I'll add:** Deploy the model on a Raspberry Pi 4 with a camera module, creating a standalone field diagnostic kiosk. Implement INT8 quantization to reduce model size and inference latency for edge hardware. Build a simple touch-screen UI using PyQt or Kivy.
- **Tools I'll learn:** ONNX quantization toolkit, Raspberry Pi GPIO and camera APIs, PyQt5 or Kivy for embedded UI, Docker for ARM-based containers.
- **Time commitment:** 10-12 hours/week
- **Done looks like:** A Raspberry Pi with attached camera that a farmer can point at a leaf, press a button, and receive a diagnosis on-screen within 2 seconds. No internet required.

### Milestone 3 (Nov-Dec 2026): Weather Integration & Risk Forecasting

- **What I'll add:** Integration with OpenWeatherMap API to correlate environmental conditions (temperature, humidity, rainfall) with disease outbreak probability. Build a simple time-series model (XGBoost or LSTM) that predicts disease risk for the next 7 days based on weather forecasts.
- **Tools I'll learn:** REST API integration, time-series forecasting (Prophet or LSTM), basic geospatial data handling, notification systems (SMS via Twilio or WhatsApp API).
- **Time commitment:** 8-10 hours/week
- **Done looks like:** Dashboard shows current diagnosis + "Risk forecast: 72% chance of Late Blight in next 7 days based on predicted humidity spike."

## 3rd Year Internship Plan (Jun-Jul 2027)

This project naturally maps to the **Applied Machine Learning** segment of the 3rd year internship. The internship extension would focus on scaling the system to multiple crops and regions, adding multi-spectral image support (using near-infrared cameras for early disease detection before visible symptoms appear), and conducting field validation trials with actual farming communities. The goal would be a deployable MVP that an agricultural cooperative could adopt.

## What I'll need from the placement / mentor ecosystem

- **Hardware access:** A Raspberry Pi 4 with camera module and a small touchscreen display (~₹5,000 budget).
- **Domain mentorship:** Access to an agricultural scientist or extension officer who can validate the severity estimation ground truth and provide field feedback.
- **Cloud credits:** AWS or GCP credits for training larger models and hosting the weather integration backend.
- **Peer collaboration:** A partner working on IoT or embedded systems who could help with the Raspberry Pi hardware integration.
- **Courses:** Fast.ai Practical Deep Learning (Parts 1 & 2), CS231n lectures on object detection and segmentation.

## Risks & open questions

1. **Severity annotation data:** Where do I get ground-truth severity labels? The PlantVillage dataset doesn't include severity scores. I may need to manually annotate a subset or find a specialized dataset.
2. **Raspberry Pi compute budget:** Can a quantized model run within 2 seconds on Pi 4? If not, I may need to fall back to a Coral TPU accelerator, adding cost and complexity.
3. **Weather-disease correlation validity:** The relationship between weather and disease outbreaks varies by crop and region. The forecasting model may need region-specific training data that's difficult to obtain.
4. **Field validation logistics:** Testing with real farmers requires travel, language translation, and ethical considerations around providing medical-grade agricultural advice.
5. **Scope creep:** This roadmap is ambitious. If I fall behind, Milestone 3 (weather integration) is the one to cut — Milestones 1 and 2 alone would make a strong 3rd year project.
