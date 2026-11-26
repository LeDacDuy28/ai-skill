---
name: senior-ml-engineer
description: >-
  Senior machine learning systems engineering (MLOps) and model serving skill. Specializes in low-latency inference engines (vLLM PagedAttention, SGLang RadixAttention, TensorRT-LLM, Triton), model quantization and compression (NVFP4 on NVIDIA Blackwell, FP8, AWQ, GGUF, LLM Compressor / compressed-tensors), distributed training/fine-tuning (PyTorch FSDP, DeepSpeed, LoRA), KV-cache VRAM sizing, and production Model Card documentation. Activate when deploying ML/LLM models to production, optimizing inference latency and throughput, sizing GPU clusters, quantizing models, or setting up MLOps pipelines.
---

# Senior ML Engineer Skill for Antigravity IDE

Production MLOps, inference serving, and distributed machine learning toolkit tailored for Google Antigravity IDE. Guides model deployment, quantization, VRAM capacity planning, and inference acceleration.

---

## 1. Automated Model Card Generator

Generate standardized Model Cards adhering to enterprise MLOps documentation standards:

```bash
# Generate production Model Card with legacy AWQ / vLLM defaults
python ~/.gemini/config/skills/senior-ml-engineer/scripts/model_card_generator.py "Llama-3-8B-Instruct" --quantization "AWQ 4-bit" --vram 16 -o MODEL_CARD.md

# Generate Blackwell NVFP4 Model Card for SGLang + LLM Compressor
python ~/.gemini/config/skills/senior-ml-engineer/scripts/model_card_generator.py "Llama-3.3-70B-Instruct" --framework "SGLang" --quantization "NVFP4" --gpu "NVIDIA B200" --vram 48 --context-length 32768 --compression-format "compressed-tensors (via llmcompressor)" --kv-cache-dtype "FP8 (e4m3)" -o MODEL_CARD.md
```

---

## 2. In-Depth Reference Documentation

- [LLM Serving, Quantization & Latency Optimization](./references/llm_serving_and_quantization.md): vLLM PagedAttention & SGLang RadixAttention architectures (zero-overhead CPU scheduler, XGrammar structured decoding, PD disaggregation), NVIDIA Blackwell NVFP4 microscaling vs. FP8/AWQ/GGUF trade-offs, LLM Compressor (`llmcompressor` / `compressed-tensors`) `oneshot()` quantization recipes, and KV-cache VRAM sizing math.

---

## 3. Core ML Systems Tenets

1. **Continuous Batching & Prefix-Aware Scheduling:** Always deploy LLM APIs with iteration-level continuous batching engines (vLLM PagedAttention, SGLang RadixAttention, TensorRT-LLM) to eliminate idle GPU compute. Use SGLang's radix-tree KV prefix reuse, zero-overhead CPU scheduler, XGrammar compressed-FSM constrained decoding, and Prefill-Decode (PD) disaggregation for multi-turn, RAG, and agentic workloads.
2. **Account for KV-Cache VRAM & Precision:** Model weights are only a portion of memory requirements; at large context windows, the KV-cache consumes several gigabytes per concurrent user. Combine FP8 KV-cache quantization with prefix/radix caching and calculate capacity before sizing instances.
3. **Quantization with Accuracy Preservation:** On NVIDIA Blackwell (B200/GB200), prefer **NVFP4** two-level microscaling (~3.5x–4x compression vs. BF16, ~2x Tensor Core throughput over FP8, near-BF16 accuracy). On Ada/Hopper/Ampere, use FP8 (`FP8_DYNAMIC`) or AWQ. Author reproducible checkpoints with **LLM Compressor (`llmcompressor`)** into the unified **`compressed-tensors`** format for native serving in both vLLM and SGLang.
4. **Reproducibility & Lineage:** Track models, `compressed-tensors` quantization recipes, calibration datasets, hyperparameters, and evaluation artifacts in a model registry.
