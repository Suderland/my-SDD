---
name: multimodal-engineering
description: Design and validate multimodal input/output for image, audio, documents and video in LLM-native systems. Use for non-text sources or multimodal workflows.
---

# Multimodal engineering

- Model modality-specific input contracts, size/type limits, permissions, extraction provenance and uncertainty.
- Validate uploads, sandbox risky decoding, strip unnecessary metadata and apply privacy controls.
- Preserve references to original artifacts, timestamps/pages/regions and extracted evidence; do not equate OCR/transcript with original truth.
- Budget image/audio/video separately; use specialized parsers or models where evaluated.
- Test noisy and missing modalities, accessibility, adversarial content, hallucinated visual details, latency and cost.
