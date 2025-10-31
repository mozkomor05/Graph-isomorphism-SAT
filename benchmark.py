#!/usr/bin/env python3
import argparse
import json
import tempfile
import time
from pathlib import Path
from typing import List, Tuple, Dict, Optional

try:
    import matplotlib.pyplot as plt

    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

from src.generation import (
    generate_random_isomorphic,
    generate_k_regular_pair,
    generate_random_pair_same_edges
)

from src.input_parser import GraphPair
from src.encoder import encode_graph_isomorphism
from src.solver import call_sat_solver, SATResult


class BenchmarkResult:
    def __init__(self):
        self.isomorphic_times: List[Tuple[int, float]] = []
        self.regular_times: List[Tuple[int, float]] = []
        self.random_times: List[Tuple[int, float]] = []

    def add_isomorphic_result(self, n: int, time_seconds: float) -> None:
        self.isomorphic_times.append((n, time_seconds))

    def add_regular_result(self, n: int, time_seconds: float) -> None:
        self.regular_times.append((n, time_seconds))

    def add_random_result(self, n: int, time_seconds: float) -> None:
        self.random_times.append((n, time_seconds))

    def to_dict(self) -> Dict:
        return {
            'isomorphic': [{'n': n, 'time': t} for n, t in self.isomorphic_times],
            'regular': [{'n': n, 'time': t} for n, t in self.regular_times],
            'random': [{'n': n, 'time': t} for n, t in self.random_times]
        }


def run_solver(graphs: GraphPair, solver: str, timeout: int) -> Tuple[Optional[bool], float]:
    cnf_path = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cnf', delete=False) as cnf_file:
            cnf_path = cnf_file.name

        encoding = encode_graph_isomorphism(
            graphs.n1, graphs.edges1,
            graphs.n2, graphs.edges2
        )

        start_time = time.perf_counter()
        result = call_sat_solver(encoding.cnf, encoding.nr_vars, cnf_path, solver, 0)
        elapsed = time.perf_counter() - start_time

        if result.returncode == SATResult.SAT:
            return True, elapsed
        elif result.returncode == SATResult.UNSAT:
            return False, elapsed
        else:
            return None, elapsed

    except Exception:
        return None, float(timeout)

    finally:
        if cnf_path:
            Path(cnf_path).unlink(missing_ok=True)


def run_benchmark_test(
        test_name: str,
        graph_generator,
        n: int,
        seed: Optional[int],
        solver: str,
        timeout: int,
) -> Tuple[Optional[bool], Optional[float]]:
    print(f"  {test_name}... ", end='', flush=True)
    try:
        graphs = graph_generator(n, seed=seed)
        is_sat, elapsed = run_solver(graphs, solver, timeout)

        if is_sat is None:
            print("[FAIL] (error/timeout)")
            return None, None
        else:
            result_label = "SAT" if is_sat else "UNSAT"
            print(f"{result_label} {elapsed:.4f}s")
            return is_sat, elapsed
    except Exception as e:
        print(f"[FAIL] (exception: {e})")
        return None, None


def record_result(
        results: BenchmarkResult,
        n: int,
        is_sat: Optional[bool],
        elapsed: Optional[float],
        fallback_category_method=None
) -> None:
    if is_sat is None or elapsed is None:
        return
    if is_sat:
        results.add_isomorphic_result(n, elapsed)
    elif fallback_category_method:
        fallback_category_method(n, elapsed)


def print_result_section(title: str, times: List[Tuple[int, float]]) -> None:
    if not times:
        return

    print(f"\n{title}:")
    print("-" * 40)
    print(f"{'n':>5} | {'Time (s)':>10}")
    print("-" * 40)
    for n, t in sorted(times):
        print(f"{n:>5} | {t:>10.4f}")


def print_table(results: BenchmarkResult) -> None:
    print("\n" + "=" * 80)
    print("BENCHMARK RESULTS")
    print("=" * 80)

    print_result_section("Isomorphic (SAT)", results.isomorphic_times)
    print_result_section("Regular (UNSAT)", results.regular_times)
    print_result_section("Random same-edge count (UNSAT)", results.random_times)

    print("\n" + "=" * 80)


def plot_dataset(times: List[Tuple[int, float]], label: str, marker: str, color: str) -> None:
    if not times:
        return
    n_values, time_values = zip(*sorted(times))
    plt.plot(n_values, time_values, f'{marker}-', label=label,
             color=color, linewidth=2.5, markersize=8, alpha=0.8)


def plot_results(results: BenchmarkResult, output_file: str) -> None:
    if not MATPLOTLIB_AVAILABLE:
        print("\nMatplotlib not installed, skipping plot generation.")
        return

    if not results.isomorphic_times and not results.regular_times and not results.random_times:
        print("\nNo results to plot.")
        return

    plt.figure(figsize=(12, 7))

    plot_dataset(results.isomorphic_times, 'Isomorphic (SAT)', 'o', 'green')
    plot_dataset(results.regular_times, 'Regular (UNSAT)', 's', 'red')
    plot_dataset(results.random_times, 'Random (UNSAT)', '^', 'blue')

    plt.xlabel('Number of Vertices (n)', fontsize=14, fontweight='bold')
    plt.ylabel('Time (seconds)', fontsize=14, fontweight='bold')
    plt.title('Graph Isomorphism Solver Performance',
              fontsize=16, fontweight='bold', pad=20)
    plt.legend(fontsize=12, loc='best', framealpha=0.9)
    plt.grid(True, alpha=0.3, linestyle='--')
    plt.yscale('log')

    ax = plt.gca()
    ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True))

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"\nPlot saved to {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description='Benchmark graph isomorphism solver performance',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

    parser.add_argument('--min-n', type=int, default=3, help='Minimum number of vertices')
    parser.add_argument('--max-n', type=int, default=20, help='Maximum number of vertices')
    parser.add_argument('--step', type=int, default=1, help='Step size for number of vertices')
    parser.add_argument('--seed', type=int, default=None, help='Random seed for reproducibility')
    parser.add_argument('--solver', type=str, default='glucose-syrup', help='SAT solver to use')
    parser.add_argument('--timeout', type=int, default=300, help='Timeout per instance in seconds')
    parser.add_argument('--output-plot', type=str, default='benchmark_results.png', help='Output file for the plot')
    parser.add_argument('--output-json', type=str, default='benchmark_results.json',
                        help='Output file for JSON results')

    args = parser.parse_args()

    if args.min_n < 1:
        print("Error: min-n must be at least 1")
        return 1

    if args.max_n < args.min_n:
        print("Error: max-n must be >= min-n")
        return 1

    if args.step < 1:
        print("Error: step must be at least 1")
        return 1

    results = BenchmarkResult()

    print("=" * 80)
    print("GRAPH ISOMORPHISM BENCHMARK")
    print("=" * 80)
    print(f"Range: n={args.min_n} to n={args.max_n} (step={args.step})")
    print(f"Solver: {args.solver}")
    print(f"Timeout: {args.timeout}s per instance")
    if args.seed is not None:
        print(f"Random seed: {args.seed}")
    print("\nFor each n, generating:")
    print("  - 1 isomorphic pair (SAT)")
    print("  - 1 k-regular pair (UNSAT)")
    print("  - 1 random same edges pair (UNSAT)")
    print("=" * 80)

    for n in range(args.min_n, args.max_n + 1, args.step):
        print(f"\nTesting n={n}:")

        if args.seed is not None:
            n_seed_iso = args.seed + n * 3
            n_seed_reg = args.seed + n * 3 + 1
            n_seed_rand = args.seed + n * 3 + 2
        else:
            n_seed_iso = None
            n_seed_reg = None
            n_seed_rand = None

        is_sat, elapsed = run_benchmark_test(
            "Isomorphic pair", generate_random_isomorphic,
            n, n_seed_iso, args.solver, args.timeout
        )
        record_result(results, n, is_sat, elapsed)

        is_sat, elapsed = run_benchmark_test(
            "K-regular pair", generate_k_regular_pair,
            n, n_seed_reg, args.solver, args.timeout
        )
        record_result(results, n, is_sat, elapsed, results.add_regular_result)

        is_sat, elapsed = run_benchmark_test(
            "Random same edges pair", generate_random_pair_same_edges,
            n, n_seed_rand, args.solver, args.timeout
        )
        record_result(results, n, is_sat, elapsed, results.add_random_result)

    print("\n" + "=" * 80)
    print("BENCHMARK COMPLETE!")
    print("=" * 80)

    print_table(results)

    with open(args.output_json, 'w') as f:
        json.dump(results.to_dict(), f, indent=2)
    print(f"\nResults saved to {args.output_json}")

    plot_results(results, args.output_plot)
    return 0


if __name__ == '__main__':
    exit(main())
