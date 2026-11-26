# Senior ML Engineering: LLM Serving, Quantization & Latency Optimization

Production engineering guide for deploying, serving, compressing, and sizing large language models at scale.

---

## 1. Serving Engine Architectures: vLLM (PagedAttention) & SGLang (RadixAttention)

Traditional transformer inference allocates static contiguous memory blocks for the Key-Value (KV) cache based on maximum sequence length, wasting 60–80% of GPU VRAM due to internal and external fragmentation. Modern serving engines solve this through block-paged KV management and iteration-level scheduling.

### 1.1 vLLM & PagedAttention
- **Non-Contiguous Paging:** Divides the KV-cache into discrete, non-contiguous physical memory blocks (analogous to OS virtual memory pages) mapped by per-sequence block tables.
- **Dynamic Allocation:** Allocates KV blocks incrementally as tokens are generated, virtually eliminating internal fragmentation.
- **Continuous Batching:** Iteration-level scheduling allows newly arrived requests to join the running batch at the next forward pass rather than waiting for an entire static batch to finish.

### 1.2 SGLang & RadixAttention
SGLang extends paged KV management with **RadixAttention** and an asynchronous runtime tailored for multi-turn, RAG, structured-output, and agentic workloads:

- **RadixAttention (Prefix KV Tree):** Replaces isolated per-request block tables with a global **radix tree (prefix tree)** indexing cached token sequences to physical KV-cache pages. Whenever a new prompt shares a prefix (system prompt, few-shot exemplars, retrieved RAG passages, multi-turn conversation history, or Tree-of-Thought branches), SGLang automatically reuses the cached KV blocks with zero recomputation. Memory pressure is governed by an **LRU eviction policy** on leaf nodes so hot prefixes remain resident while cold branches are reclaimed.
- **Zero-Overhead CPU Scheduler:** Decouples CPU-side batch scheduling and result post-processing from GPU forward execution (`run_batch`) via asynchronous overlap. By preparing the next batch on the CPU while the GPU executes the current step, Python/scheduler overhead is hidden and GPU compute utilization stays near 100%.
- **Structured / Constrained Decoding (XGrammar):** Integrates **XGrammar** (`--grammar-backend xgrammar`) to compile JSON schemas, regular expressions, and EBNF grammars into a **Compressed Finite State Machine (FSM)** over the vocabulary. Per-step token logit masking executes in single-digit microseconds without blocking generation.
- **Chunked Prefill:** Splits long prefill prompts into bounded chunks (`--chunked-prefill-size`) interleaved with ongoing decode iterations, preventing long-prompt head-of-line blocking and stabilizing Inter-Token Latency (ITL).
- **Parallelism & Prefill-Decode (PD) Disaggregation:** Combines Tensor Parallelism (`--tp`) and Data Parallelism (`--dp`) with **PD Disaggregation** (`--disaggregation-mode prefill` and `--disaggregation-mode decode`), isolating compute-bound prefill pools from memory-bandwidth-bound decode pools over high-speed KV transfer (e.g., Mooncake / NIXL) to eliminate prefill-decode interference.

#### SGLang Launch CLI Examples
```bash
# Single-node serving with RadixAttention, chunked prefill, and XGrammar structured decoding
python -m sglang.launch_server \
  --model-path meta-llama/Llama-3.3-70B-Instruct \
  --tp 4 \
  --chunked-prefill-size 8192 \
  --grammar-backend xgrammar \
  --port 30000

# Disaggregated Prefill-Decode (PD) pools for strict TTFT / ITL SLO isolation
python -m sglang.launch_server --model-path <model> --tp 4 --disaggregation-mode prefill
python -m sglang.launch_server --model-path <model> --tp 4 --disaggregation-mode decode
```

### 1.3 Choosing Between vLLM and SGLang
- **Choose SGLang** when workloads feature heavy prefix sharing (agent loops, multi-turn chat, shared system/RAG context), high-throughput structured JSON/grammar decoding (XGrammar), or strict TTFT/ITL separation via PD disaggregation.
- **Choose vLLM** when broad model/hardware ecosystem support, mature Kubernetes/Ray integration, or existing vLLM production tooling is the priority.
- Both engines natively load quantized checkpoints in the unified **`compressed-tensors`** format exported by LLM Compressor.

---

## 2. Quantization Trade-offs & NVIDIA Blackwell NVFP4

| Quantization Format | Target Precision | Accuracy Retention | VRAM Reduction | Inference Speedup | Ideal Use Case |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **FP16 / BF16** | 16-bit | 100% (Baseline) | None | Baseline | Training, reference evaluation |
| **FP8 (`e4m3` / `FP8_DYNAMIC`)** | 8-bit | > 99% | ~50% | 1.5x–2x (Ada/Hopper) | Enterprise serving on H100/H200/L40S |
| **NVFP4 (Blackwell 4-bit)** | 4-bit (`E2M1` + microscaling) | Near-BF16 (~99%+) | ~72–75% (~3.5x–4x vs BF16) | ~2x over FP8 (Blackwell) | Frontier LLM serving on NVIDIA B200/GB200 |
| **AWQ (Activation-aware)** | 4-bit (W4A16) | > 97% | ~70% | 2x–3x (memory-bound decode) | High-throughput serving on Ampere/Ada/Hopper |
| **GGUF (`llama.cpp`)** | 4-bit / 5-bit | > 95% | ~70% | High on CPU/Metal | Edge devices, local inference, Apple Silicon |

> [!TIP]
> AWQ preserves salient weights based on activation magnitudes, yielding higher accuracy than naive weight-only 4-bit round-to-nearest (RTN) quantization on pre-Blackwell GPUs.

### NVIDIA Blackwell NVFP4 (SM100 — B200 / GB200 / GB300)
NVIDIA's **NVFP4** format brings hardware-accelerated 4-bit floating-point execution for both weights and activations to 5th-generation Blackwell Tensor Cores:

1. **E2M1 4-Bit Payload:** Each value uses 1 sign bit, 2 exponent bits, and 1 mantissa bit (representable magnitudes: `0, ±0.5, ±1, ±1.5, ±2, ±3, ±4, ±6`).
2. **Two-Level Microscaling Hierarchy:**
   - **16-Element Micro-Blocks:** Tighter block granularity than OCP MXFP4's 32-element blocks, isolating activation and weight outliers to smaller neighborhoods.
   - **Per-Block Local Scale in FP8 (`E4M3`):** Uses fractional FP8 E4M3 scaling factors per 16 elements rather than coarse power-of-two `E8M0` scales, substantially reducing block rounding error.
   - **Per-Tensor Global Scale in FP32:** Normalizes tensor-wide dynamic range before micro-block quantization:
     $$\text{Value} \approx \text{E2M1} \times \text{Scale}_{\text{E4M3 (per 16)}} \times \text{Scale}_{\text{FP32 (per tensor)}}$$
3. **Compression & Throughput Impact:**
   - **Memory Footprint:** ~4.5 effective bits per parameter (including E4M3 scales per 16 values), yielding **~3.5x–4x memory reduction vs. BF16** and **~1.8x reduction vs. FP8**, fitting 70B+ and 400B+ class models onto fewer GPUs.
   - **Compute Throughput:** Executed natively on Blackwell Tensor Cores with on-the-fly micro-block rescaling and FP32 accumulation, delivering **~2x Tensor Core throughput over FP8** on B200/GB200 while maintaining near-BF16 task accuracy.

---

## 3. LLM Compressor (`llmcompressor`) & `compressed-tensors` Workflow

**LLM Compressor (`llmcompressor`)** is the vLLM project's unified model compression library. It applies data-free or calibrated post-training quantization (PTQ) recipes to Hugging Face checkpoints via the `oneshot()` API and serializes outputs in the standardized **`compressed-tensors`** safetensors format—consumed natively by both **vLLM** and **SGLang** without custom loader wrappers.

### Key Modifiers & Schemes
- **`QuantizationModifier`**: General quantization supporting data-free `FP8_DYNAMIC` (static FP8 weights + dynamic per-token FP8 activations), `NVFP4` (weights + activations, calibrated per-tensor scales), `NVFP4A16` (FP4 weights + 16-bit activations), and RTN schemes.
- **`AWQModifier`**: Activation-aware Weight Quantization (`W4A16`) protecting salient weight channels identified from calibration activations.
- **`GPTQModifier`**: Second-order Hessian-guided block-wise PTQ (`W4A16` / `W8A8`) for maximum 4-bit weight fidelity on non-FP4 hardware.
- **`SmoothQuantModifier`**: Migrates activation outlier difficulty into weights ahead of `W8A8` (`INT8` or `FP8`) quantization.

### Recipe Examples (`oneshot()`)

#### Data-Free FP8 Dynamic (Hopper / Ada)
```python
from llmcompressor import oneshot
from llmcompressor.modifiers.quantization import QuantizationModifier

recipe = QuantizationModifier(
    targets="Linear",
    scheme="FP8_DYNAMIC",
    ignore=["lm_head"],
)

oneshot(
    model="meta-llama/Llama-3.3-70B-Instruct",
    recipe=recipe,
    output_dir="./Llama-3.3-70B-Instruct-FP8-Dynamic",
)
```

#### Calibrated NVFP4 (NVIDIA Blackwell)
```python
from datasets import load_dataset
from llmcompressor import oneshot
from llmcompressor.modifiers.quantization import QuantizationModifier

ds = load_dataset("HuggingFaceH4/ultrachat_200k", split="train_sft[:512]")

recipe = QuantizationModifier(
    targets="Linear",
    scheme="NVFP4",
    ignore=["lm_head"],
)

oneshot(
    model="meta-llama/Llama-3.3-70B-Instruct",
    dataset=ds,
    recipe=recipe,
    max_seq_length=2048,
    num_calibration_samples=512,
    output_dir="./Llama-3.3-70B-Instruct-NVFP4",
)
```

> [!NOTE]
> Both output directories contain `config.json` with a `compressed-tensors` `quantization_config` and can be launched directly with `vllm serve ./Llama-3.3-70B-Instruct-NVFP4` or `python -m sglang.launch_server --model-path ./Llama-3.3-70B-Instruct-NVFP4`.

---

## 4. KV-Cache Sizing Math

$$\text{KV-Cache Size per Token (bytes)} = 2 \times n_{\text{layers}} \times n_{\text{heads}} \times d_{\text{head}} \times \text{bytes\_per\_element}$$

For Llama-3-8B (32 layers, 8 KV heads in Grouped-Query Attention, head dimension 128, FP16 = 2 bytes):
$$\text{Per Token} = 2 \times 32 \times 8 \times 128 \times 2 = 131,072\text{ bytes} \approx 128\text{ KB per token}$$
For a context of 8,192 tokens:
$$128\text{ KB} \times 8192 \approx 1\text{ GB per concurrent request!}$$

- **FP8 KV-Cache (`--kv-cache-dtype fp8` / `fp8_e4m3`):** Halves `bytes_per_element` from `2` bytes (FP16/BF16) to `1` byte (~64 KB/token on Llama-3-8B), doubling concurrent sequence capacity at high context lengths.
- **Prefix Sharing Impact:** With **SGLang RadixAttention** or **vLLM Automatic Prefix Caching**, shared system prompts, tool schemas, and RAG context blocks are stored once in physical VRAM and referenced across concurrent requests rather than duplicated per user.
- Tune `--gpu-memory-utilization` (vLLM) or `--mem-fraction-static` (SGLang) alongside KV-cache sizing to reserve headroom for activations and CUDA graphs.
