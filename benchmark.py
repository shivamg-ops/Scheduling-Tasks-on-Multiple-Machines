"""Benchmarking script for Case Study No. 22: List-Based vs Min-Heap Scheduling.

Measures average execution time, peak memory usage (via tracemalloc),
operation counts, and makespan consistency across varying machine and job counts.
Exports results to results/benchmark.csv and generates results/graph.png.
"""

from __future__ import annotations

import csv
import os
import random
import tracemalloc
from typing import Any

import matplotlib.pyplot as plt

from heap_scheduler import schedule_heap
from list_scheduler import schedule_list


def measure_peak_memory_kb(func: Any, num_machines: int, jobs: list[int]) -> float:
    """Measure peak memory allocated by a scheduler call in kilobytes."""
    tracemalloc.start()
    func(num_machines, jobs)
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak_bytes / 1024.0


def run_benchmark_case(
    suite: str,
    num_machines: int,
    num_jobs: int,
    trials: int = 5,
    seed: int = 42,
) -> dict[str, Any]:
    """Run repeated trials for a single (num_machines, num_jobs) configuration."""
    rng = random.Random(seed + num_machines * 31 + num_jobs)
    jobs = [rng.randint(1, 1000) for _ in range(num_jobs)]

    list_times: list[float] = []
    heap_times: list[float] = []
    list_res: dict[str, Any] = {}
    heap_res: dict[str, Any] = {}

    for _ in range(trials):
        list_res = schedule_list(num_machines, jobs)
        heap_res = schedule_heap(num_machines, jobs)
        list_times.append(list_res["execution_time_ms"])
        heap_times.append(heap_res["execution_time_ms"])

    list_mem_kb = measure_peak_memory_kb(schedule_list, num_machines, jobs)
    heap_mem_kb = measure_peak_memory_kb(schedule_heap, num_machines, jobs)

    avg_list_ms = sum(list_times) / trials
    avg_heap_ms = sum(heap_times) / trials
    speedup = avg_list_ms / avg_heap_ms if avg_heap_ms > 0 else 0.0
    makespan_match = list_res["makespan"] == heap_res["makespan"]

    return {
        "suite": suite,
        "num_machines": num_machines,
        "num_jobs": num_jobs,
        "trials": trials,
        "list_avg_ms": round(avg_list_ms, 4),
        "heap_avg_ms": round(avg_heap_ms, 4),
        "speedup_x": round(speedup, 2),
        "list_peak_kb": round(list_mem_kb, 2),
        "heap_peak_kb": round(heap_mem_kb, 2),
        "list_total_ops": list_res["operations"]["total_ops"],
        "heap_total_ops": heap_res["operations"]["total_ops"],
        "makespan": list_res["makespan"],
        "correctness_match": makespan_match,
    }


def save_csv(rows: list[dict[str, Any]], csv_path: str) -> None:
    """Write benchmark results to a CSV file."""
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    fieldnames = list(rows[0].keys())
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate_graph(rows: list[dict[str, Any]], graph_path: str) -> None:
    """Generate a two-panel comparison graph of List-Based vs Min-Heap runtime."""
    os.makedirs(os.path.dirname(graph_path), exist_ok=True)

    machine_rows = [r for r in rows if r["suite"] == "vary_machines"]
    job_rows = [r for r in rows if r["suite"] == "vary_jobs"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    # Panel 1: Varying Machines (Fixed Jobs = 1000)
    m_vals = [r["num_machines"] for r in machine_rows]
    ax1.plot(
        m_vals,
        [r["list_avg_ms"] for r in machine_rows],
        marker="o",
        linewidth=2,
        label="List-Based O(n·m)",
    )
    ax1.plot(
        m_vals,
        [r["heap_avg_ms"] for r in machine_rows],
        marker="s",
        linewidth=2,
        label="Min-Heap O(n log m)",
    )
    ax1.set_title("Runtime vs. Number of Machines (n = 1000 jobs)")
    ax1.set_xlabel("Number of Machines (m)")
    ax1.set_ylabel("Average Execution Time (ms)")
    ax1.grid(True, linestyle="--", alpha=0.5)
    ax1.legend()

    # Panel 2: Varying Jobs (Fixed Machines = 50)
    n_vals = [r["num_jobs"] for r in job_rows]
    ax2.plot(
        n_vals,
        [r["list_avg_ms"] for r in job_rows],
        marker="o",
        linewidth=2,
        label="List-Based O(n·m)",
    )
    ax2.plot(
        n_vals,
        [r["heap_avg_ms"] for r in job_rows],
        marker="s",
        linewidth=2,
        label="Min-Heap O(n log m)",
    )
    ax2.set_title("Runtime vs. Number of Jobs (m = 50 machines)")
    ax2.set_xlabel("Number of Jobs (n)")
    ax2.set_ylabel("Average Execution Time (ms)")
    ax2.grid(True, linestyle="--", alpha=0.5)
    ax2.legend()

    fig.suptitle(
        "Case Study No. 22: List-Based vs. Min-Heap Scheduling Performance",
        fontsize=13,
        fontweight="bold",
    )
    plt.tight_layout()
    plt.savefig(graph_path, dpi=150)
    plt.close(fig)


def main() -> None:
    """Run all benchmark suites, export CSV, and generate comparison graph."""
    rows: list[dict[str, Any]] = []

    # Suite 1: Varying machines (fixed n = 1000)
    for m in [5, 10, 25, 50, 100, 250, 500]:
        rows.append(run_benchmark_case("vary_machines", m, 1000, trials=5))

    # Suite 2: Varying jobs (fixed m = 50)
    for n in [100, 500, 1000, 2500, 5000]:
        rows.append(run_benchmark_case("vary_jobs", 50, n, trials=5))

    csv_path = os.path.join("results", "benchmark.csv")
    graph_path = os.path.join("results", "graph.png")

    save_csv(rows, csv_path)
    generate_graph(rows, graph_path)

    print(f"Benchmark completed: {len(rows)} configurations.")
    print(f"CSV saved to  : {csv_path}")
    print(f"Graph saved to: {graph_path}\n")
    print(
        f"{'Suite':<14} {'m':>5} {'n':>6} {'List(ms)':>10} {'Heap(ms)':>10} "
        f"{'Speedup':>8} {'Match':>6}"
    )
    print("-" * 65)
    for r in rows:
        print(
            f"{r['suite']:<14} {r['num_machines']:>5} {r['num_jobs']:>6} "
            f"{r['list_avg_ms']:>10.4f} {r['heap_avg_ms']:>10.4f} "
            f"{r['speedup_x']:>7.2f}x {str(r['correctness_match']):>6}"
        )


if __name__ == "__main__":
    main()
