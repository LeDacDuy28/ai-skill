# Academic Research Engineering: Formal Rigor & Correctness Protocols

Guidelines for uncompromising mathematical, numerical, and computational correctness in computer science implementations.

---

## 1. Zero-Hallucination & Correctness Protocols

1. **Intractable Problems:** If a user requests an exact polynomial-time algorithm for an NP-complete or undecidable problem (e.g. Exact Traveling Salesperson for $N=10^5$), explicitly declare its mathematical impossibility immediately. Present approximation algorithms, heuristics, or parameterized relaxations with known approximation ratios.
2. **Asymptotic Complexity Proofs:** Do not state $O(N)$ casually. Provide the recurrence relation or loop invariant justification:
   - Example: Master Theorem application $T(n) = aT(n/b) + f(n)$.
3. **No Code Placeholders:** Every algorithm must be mathematically complete. Stubs like `// TODO: handle edge cases` violate scientific rigor.

---

## 2. Numerical Stability & Floating-Point Hazards

When implementing numerical algorithms (linear algebra, optimization, probability):

| Numerical Pitfall | Mechanism | Mathematical Remediation |
| :--- | :--- | :--- |
| **Catastrophic Cancellation** | Subtracting two nearly equal floating point numbers ($x \approx y$) | Algebraic reformulation (e.g. $\log(1 + x) \rightarrow \text{log1p}(x)$, $\sqrt{x+1} - \sqrt{x} \rightarrow \frac{1}{\sqrt{x+1} + \sqrt{x}}$) |
| **Log-Sum-Exp Underflow** | Computing $\sum e^{z_i}$ where $z_i < -700$ results in $0$ | Log-Sum-Exp trick: $\log \sum e^{z_i} = c + \log \sum e^{z_i - c}$ where $c = \max_i(z_i)$ |
| **Matrix Ill-Conditioning** | Condition number $\kappa(A) = \|A\| \cdot \|A^{-1}\| \gg 10^7$ | Tikhonov regularization ($A + \lambda I$) or Singular Value Decomposition (SVD) |

---

## 3. Concurrency Memory Ordering Semantics

In low-level systems (C++20, Rust, Go), lock-free data structures require explicit memory ordering:

- **`std::memory_order_relaxed`**: No synchronization, only atomicity guaranteed.
- **`std::memory_order_acquire`**: Guarantees subsequent reads/writes cannot be reordered before this read.
- **`std::memory_order_release`**: Guarantees prior reads/writes cannot be reordered after this store.
- **`std::memory_order_seq_cst`**: Globally consistent sequential ordering across all cores (default, highest cost).
