# Week 4 Submission — Apoorv Gupta — I3

- [x] **Live deployment URL.** The application is deployed and accessible at:
  🌐 **[https://fasaldacsaab.streamlit.app](https://fasaldacsaab.streamlit.app)**

- [ ] **3-min Loom walkthrough** of the deployed product.
  🎥 _[Link to be added after recording]_

- [x] **All 3 ADRs finalised.** (Total: 3)
  - [ADR-001: Combined Dataset Selection & Split Methodology](docs/adr/ADR-001.md)
  - [ADR-002: Model Architecture Selection](docs/adr/ADR-002.md)
  - [ADR-003: Explainability Engine (Grad-CAM)](docs/adr/ADR-003.md)

- [x] **At least 20 GitHub commits total on main.** Currently at **44 commits** on main.

- [x] **Reflection piece** (1 written deliverable) — submitted as [`docs/reflection.md`](docs/reflection.md).
  ~1300 words covering 5 sections: What I Built, What I Learned About the Tools, What I Learned About Myself, What I'd Do Differently, and What's Next.

- [x] **Resume bullets draft.** 2-3 bullets in "Action verb + tech + outcome" format — submitted as [`docs/resume_bullets.md`](docs/resume_bullets.md).
  1. **Engineered** an end-to-end crop disease diagnostic platform using PyTorch transfer learning (ResNet50) and custom Grad-CAM explainability, achieving real-time leaf pathology classification across 38 disease categories with visual activation map overlays for diagnostic transparency.
  2. **Optimized** model inference latency by 78% (30ms → 6ms per image) through ONNX Runtime serialization and CPU-targeted graph optimization, enabling deployment on resource-constrained cloud environments without GPU dependencies.
  3. **Built** a production-ready Streamlit web application with batch inference processing, interactive dataset exploration, and confidence-calibrated predictions, deployed to Streamlit Community Cloud for public access by agricultural stakeholders.

- [x] **Status one-pager.** Below.

---

### Status One-Pager

- **What's done:**
  - Live deployment on Streamlit Community Cloud with production model weights (~14MB .onnx).
  - All Milestone 1 "Alpha Build" deliverables shipped and tagged as `v1.0-m1`.
  - Milestone 2 written deliverables completed: reflection piece (1300 words), 3rd year extension roadmap, resume bullets, mock interview Q&A (5 pairs), and postmortem (bonus).
  - Full README restructured with all 12 mandatory sections (problem statement, architecture diagram, quickstart, data sources, ADR links, mini-extension, known limitations, 3rd year roadmap link, license & acknowledgements).
  - Test suite fixed (null byte corruption resolved) — 7 tests passing via pytest.
  - MIT License added.

- **What's stuck:**
  - Loom video recording is pending — will be completed before final submission.

- **3 goals for next week:**
  1. Record and embed the 3-5 minute Loom walkthrough demo.
  2. Final polish pass on README, reflection, and roadmap for Milestone 2 / Final submission.
  3. Prepare showcase slide (1 slide, PNG/PDF) and self-evaluation form for final submission.

- **One thing I'd like help from my mentor on:**
  - Feedback on the 3rd Year Extension Roadmap — is the severity estimation + Raspberry Pi edge deployment arc realistic for the 3rd year semester timeline?
