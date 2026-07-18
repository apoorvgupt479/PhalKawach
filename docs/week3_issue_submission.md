# Week 3 Submission — Apoorv Gupta — I3

- [x] **Mini-extension demo.** Added batch inference in Streamlit.
  ![Batch Inference Demo](https://raw.githubusercontent.com/apoorvgupt479/FasalDacsaab/main/docs/batch_inference.png)
- [x] **At least 1 test added.** Added `tests/test_basic.py` to verify functionality.
  ```
  tests/test_basic.py .. [100%]
  2 passed in 0.01s
  ```
- [x] **README polished.** Set up in under 20 mins.
- [x] **2 more ADRs added.** (ADR-002, ADR-003)
- [x] **At least 15 GitHub commits total on main.**
- [x] **A "What I'd do differently" note.** If I were to start this project again, I would spend more time curating the training dataset to remove background bias (like human hands or soil). The model occasionally focuses on the background instead of the leaf, which I only realized after implementing the Grad-CAM visualizations.
- [x] **Status one-pager.** Below.

---

### Status One-Pager
- **What's done**: Mini-extension built (Batch inference), automated testing configured with pytest, Grad-CAM ADR documented, ResNet backbone ADR documented. README polished.
- **What's stuck**: No major blockers.
- **3 goals for next week**:
  1. Ship Milestone 1 (Alpha Build).
  2. Record 3-5 min demo video.
  3. Deploy the Streamlit app to a cloud platform.
- **One thing I'd like help from my mentor on**: Reviewing the batch inference UI UX.