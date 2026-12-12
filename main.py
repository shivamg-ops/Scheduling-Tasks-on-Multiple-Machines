"""CLI entry point for Case Study No. 22: Scheduling Tasks on Multiple Machines."""

from __future__ import annotations

import argparse
from typing import Any

from heap_scheduler import schedule_heap
from list_scheduler import schedule_list


def format_result(result: dict[str, Any]) -> str:
    """Format a scheduler result dictionary for readable console output."""
    lines = [
        f"=== {result['algorithm']} Scheduling ===",
        f"Makespan         : {result['makespan']}",
        f"Execution Time   : {result['execution_time_ms']:.6f} ms",
        f"Operation Counts : {result['operations']}",
        "Machine-wise Allocation:",
    ]
    for m_id, (jobs_assigned, load) in enumerate(
        zip(result["allocations"], result["loads"])
    ):
        lines.append(f"  Machine {m_id}: jobs={jobs_assigned} | load={load}")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Case Study No. 22: Scheduling Tasks on Multiple Machines"
    )
    parser.add_argument(
        "-m",
        "--machines",
        type=int,
        default=3,
        help="Number of identical machines (default: 3)",
    )
    parser.add_argument(
        "-j",
        "--jobs",
        type=float,
        nargs="+",
        default=[4, 2, 7, 3, 5],
        help="Space-separated job processing times (default: 4 2 7 3 5)",
    )
    return parser.parse_args()


def main() -> None:
    """Run both List-Based and Min-Heap schedulers and print comparison."""
    args = parse_args()
    # Convert integer-valued floats to int for cleaner display.
    jobs = [int(j) if j.is_integer() else j for j in args.jobs]

    print(f"Input Machines: {args.machines}")
    print(f"Input Jobs    : {jobs}\n")

    list_res = schedule_list(args.machines, jobs)
    heap_res = schedule_heap(args.machines, jobs)

    print(format_result(list_res))
    print()
    print(format_result(heap_res))
    print()
    print(
        f"Makespan Match: {list_res['makespan'] == heap_res['makespan']} "
        f"(List={list_res['makespan']}, Heap={heap_res['makespan']})"
    )


if __name__ == "__main__":
    main()
