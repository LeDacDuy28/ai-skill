#!/usr/bin/env python3
"""
Antigravity Algorithmic Complexity Benchmarker
Measures execution time scaling across increasing input orders of magnitude N
to empirically verify asymptotic computational complexity (O(1), O(log N), O(N), O(N log N), O(N^2)).
Standard library only.
"""

import sys
import time
import math
import argparse
from typing import Callable, List, Tuple

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def benchmark_function(func: Callable[[List[int]], Any], sizes: List[int]) -> List[Tuple[int, float]]:
    results = []
    for n in sizes:
        sample_data = list(range(n, 0, -1))
        # Warm-up
        func(sample_data[:min(10, n)])

        start = time.perf_counter()
        func(sample_data)
        elapsed = time.perf_counter() - start
        results.append((n, elapsed))
    return results

def analyze_scaling(measurements: List[Tuple[int, float]]) -> str:
    if len(measurements) < 2:
        return "Insufficient data points"
    (n1, t1), (n2, t2) = measurements[-2], measurements[-1]
    if t1 == 0: t1 = 1e-9
    size_ratio = n2 / n1
    time_ratio = t2 / t1

    observed_power = math.log(time_ratio) / math.log(size_ratio) if size_ratio > 1 else 1.0
    if observed_power < 0.2:
        return f"~O(1) Constant Time (empirical power: {observed_power:.2f})"
    elif observed_power < 0.7:
        return f"~O(log N) Sub-linear (empirical power: {observed_power:.2f})"
    elif observed_power < 1.3:
        return f"~O(N) or O(N log N) Linear / Quasi-linear (empirical power: {observed_power:.2f})"
    elif observed_power < 2.3:
        return f"~O(N^2) Quadratic (empirical power: {observed_power:.2f})"
    else:
        return f"~O(N^{observed_power:.1f}) Polynomial / Exponential (empirical power: {observed_power:.2f})"

def demo_sort(arr: List[int]):
    return sorted(arr)

def main():
    parser = argparse.ArgumentParser(description="Empirical Algorithm Complexity Benchmarker")
    parser.add_argument('--sizes', nargs='+', type=int, default=[1000, 5000, 25000, 100000], help="Input sizes N to benchmark")
    args = parser.parse_args()

    print(f"=== 🔬 Academic Algorithm Complexity Benchmarking ===")
    print(f"Target sizes: {args.sizes}")
    res = benchmark_function(demo_sort, args.sizes)
    print("\nEmpirical Runtime Scaling:")
    for n, t in res:
        print(f"  N = {n:<8} | Time = {t * 1000:10.4f} ms")

    scaling = analyze_scaling(res)
    print(f"\nEmpirical Asymptotic Fit: {scaling}")

if __name__ == '__main__':
    main()
