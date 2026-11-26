#!/usr/bin/env python3
"""
Antigravity MLOps Model Card Generator
Generates production-grade Model Card documentation adhering to Mitchell et al. standards.
Includes model architecture, quantization and compression lineage, serving hardware
requirements (Ampere/Hopper/Blackwell), KV-cache sizing, and latency benchmark targets.
Zero external dependencies.
"""

import argparse
from datetime import date
from pathlib import Path

MODEL_CARD_TEMPLATE = '''# Model Card: {model_name}

- **Version:** {version}
- **Date:** {date_str}
- **Model Type:** {model_type}
- **Quantization:** {quantization}
- **Compression Format:** {compression_format}
- **Primary Framework:** {framework}

---

## 1. Intended Use & Boundaries

- **Primary Application:** {use_case}
- **Out-of-Scope Uses:** Safety-critical medical diagnosis, fully autonomous financial execution without human signoff.

---

## 2. Serving & Infrastructure Sizing

| Metric | Target / Specification |
| :--- | :--- |
| **Recommended GPU** | {gpu} (Min VRAM: {vram_gb} GB) |
| **Inference Engine** | {engine_desc} |
| **Max Context Window** | {context_length:,} tokens |
| **KV-Cache Precision** | {kv_cache_dtype} |
| **Target Latency (TTFT)** | p95 < 150 ms |
| **Throughput Target** | > 80 tokens/sec/user |

---

## 3. KV-Cache & VRAM Sizing Calculation

$$\\text{{VRAM}} = \\text{{Model Weights (GB)}} + \\text{{KV-Cache (GB)}} + \\text{{Activation Overhead}}$$
- **Model Weights:** {quantization} (~{vram_gb} GB budget)
- **KV-Cache per Request:** $2 \\times \\text{{layers}} \\times \\text{{kv\\_heads}} \\times \\text{{head\\_dim}} \\times {context_length} \\times {kv_bytes_note}$
- **Prefix / Caching Note:** {prefix_note}

---

## 4. Evaluation & Metrics Benchmark

- **Primary Quality Metric:** MMLU / Task Accuracy
- **Inference Benchmark:** Throughput (tok/s) vs Concurrent Users & TTFT/ITL SLOs

---

## 5. Quantization & Compression Lineage

- **Scheme:** {quantization}
- **Serialization Format:** {compression_format}
- **Target Architecture Notes:** {arch_notes}
'''


def infer_gpu(quantization: str) -> str:
    q = quantization.lower()
    if "nvfp4" in q or "fp4" in q:
        return "NVIDIA B200 / GB200 (Blackwell SM100)"
    if "fp8" in q:
        return "NVIDIA H100 / H200 / L40S (Hopper/Ada)"
    return "NVIDIA A10G / L4 / A100"


def infer_engine_description(framework: str) -> str:
    fw = framework.lower()
    has_sglang = "sglang" in fw
    has_vllm = "vllm" in fw
    if has_sglang and has_vllm:
        return "vLLM (PagedAttention) / SGLang (RadixAttention, Zero-Overhead Scheduler, XGrammar)"
    if has_sglang:
        return "SGLang (RadixAttention, Zero-Overhead Scheduler, XGrammar)"
    if has_vllm:
        return "vLLM (Continuous Batching & PagedAttention)"
    return framework


def infer_compression_format(quantization: str) -> str:
    q = quantization.lower()
    if "nvfp4" in q or "fp4" in q or "fp8" in q or "compressed-tensors" in q:
        return "compressed-tensors (via llmcompressor)"
    if "awq" in q:
        return "AWQ Safetensors / compressed-tensors"
    if "gptq" in q:
        return "GPTQ Safetensors / compressed-tensors"
    if "gguf" in q:
        return "GGUF (llama.cpp)"
    return "Safetensors (Unquantized / BF16)"


def infer_kv_bytes_note(kv_cache_dtype: str) -> str:
    kv = kv_cache_dtype.lower()
    if "fp8" in kv or "int8" in kv or "e4m3" in kv:
        return "1\\text{ byte (FP8 KV-cache)}"
    return "2\\text{ bytes}"


def infer_prefix_note(framework: str) -> str:
    if "sglang" in framework.lower():
        return "SGLang RadixAttention shares common prompt/tool/RAG KV-cache prefixes across requests via radix-tree LRU management."
    if "vllm" in framework.lower():
        return "vLLM Automatic Prefix Caching (APC) reuses shared system prompt KV blocks across concurrent requests."
    return "Enable prefix/KV-cache sharing where supported to reduce effective VRAM per concurrent session."


def infer_arch_notes(quantization: str, framework: str) -> str:
    q = quantization.lower()
    notes = []
    if "nvfp4" in q or "fp4" in q:
        notes.append(
            "NVFP4 two-level microscaling (E2M1 4-bit payload, 16-element micro-blocks, "
            "FP8 E4M3 block scales, FP32 tensor scale) targeting 5th-gen Blackwell Tensor Cores "
            "(~3.5x-4x compression vs BF16, ~2x throughput vs FP8)"
        )
    elif "fp8" in q:
        notes.append("FP8 E4M3 weights/activations targeting Ada/Hopper/Blackwell Tensor Cores (~50% VRAM reduction vs BF16)")
    elif "awq" in q:
        notes.append("4-bit Activation-aware Weight Quantization protecting salient channels (~70% VRAM reduction vs BF16)")
    else:
        notes.append(f"Standard {quantization} deployment profile")

    if "sglang" in framework.lower():
        notes.append("Served with SGLang RadixAttention, chunked prefill, XGrammar constrained decoding, and optional PD disaggregation")
    elif "vllm" in framework.lower():
        notes.append("Served with vLLM PagedAttention and continuous batching (native compressed-tensors loader)")
    return "; ".join(notes) + "."


def main():
    parser = argparse.ArgumentParser(description="Antigravity Model Card Generator")
    parser.add_argument('model_name', help="Name of the model (e.g. Llama-3-8B-Instruct)")
    parser.add_argument('--framework', default="PyTorch / vLLM", help="Serving framework (e.g. PyTorch / vLLM, SGLang)")
    parser.add_argument('--quantization', default="AWQ 4-bit", help="Quantization method (e.g. NVFP4, FP8, AWQ 4-bit, GGUF)")
    parser.add_argument('--vram', type=int, default=16, help="Estimated VRAM in GB")
    parser.add_argument('--gpu', default=None, help="Target GPU hardware (auto-inferred from quantization if omitted)")
    parser.add_argument('--context-length', type=int, default=8192, help="Maximum context window in tokens (default: 8192)")
    parser.add_argument('--compression-format', default=None, help="Checkpoint serialization format (e.g. compressed-tensors)")
    parser.add_argument('--kv-cache-dtype', default="FP16 / BF16", help="KV-cache element precision (e.g. FP16 / BF16, FP8 (e4m3))")
    parser.add_argument('--output', '-o', default="MODEL_CARD.md", help="Output file path")
    args = parser.parse_args()

    gpu = args.gpu or infer_gpu(args.quantization)
    compression_format = args.compression_format or infer_compression_format(args.quantization)

    content = MODEL_CARD_TEMPLATE.format(
        model_name=args.model_name,
        version="1.0.0",
        date_str=date.today().isoformat(),
        model_type="Transformer Decoder",
        quantization=args.quantization,
        compression_format=compression_format,
        framework=args.framework,
        use_case="Production high-throughput text generation / API service",
        gpu=gpu,
        vram_gb=args.vram,
        engine_desc=infer_engine_description(args.framework),
        context_length=args.context_length,
        kv_cache_dtype=args.kv_cache_dtype,
        kv_bytes_note=infer_kv_bytes_note(args.kv_cache_dtype),
        prefix_note=infer_prefix_note(args.framework),
        arch_notes=infer_arch_notes(args.quantization, args.framework),
    )

    p = Path(args.output)
    if p.parent and not p.parent.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding='utf-8')
    print(f"Generated Model Card: {p}")


if __name__ == '__main__':
    main()
