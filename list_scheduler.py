"""List-based greedy scheduler for identical parallel machines.

Selects the machine with the minimum current load by scanning a Python list
linearly, breaking ties deterministically by choosing the smallest machine ID.
"""

from __future__ import annotations

import math
import time
from typing import Any, Sequence


def validate_inputs(num_machines: int, jobs: Sequence[int | float]) -> list[float | int]:
    """Validate machine count and job processing times.

    Args:
        num_machines: Number of identical machines (must be an integer >= 1).
        jobs: Sequence of non-negative job processing times.

    Returns:
        A validated list of job durations.

    Raises:
        ValueError: If inputs are invalid (zero/negative machines, empty jobs,
            negative durations, or non-finite values).
        TypeError: If inputs have invalid types.
    """
    if isinstance(num_machines, bool) or not isinstance(num_machines, int):
        raise TypeError("num_machines must be an integer.")
    if num_machines <= 0:
        raise ValueError("num_machines must be greater than 0.")

    if jobs is None or isinstance(jobs, (str, bytes)):
        raise TypeError("jobs must be a sequence of numbers.")

    job_list = list(jobs)
    if len(job_list) == 0:
        raise ValueError("jobs list cannot be empty.")

    validated: list[float | int] = []
    for idx, duration in enumerate(job_list):
        if isinstance(duration, bool) or not isinstance(duration, (int, float)):
            raise TypeError(f"Job at index {idx} must be a number, got {type(duration).__name__}.")
        if not math.isfinite(duration):
            raise ValueError(f"Job at index {idx} must be finite.")
        if duration < 0:
            raise ValueError(f"Job at index {idx} has negative duration: {duration}.")
        validated.append(duration)

    return validated


def schedule_list(num_machines: int, jobs: Sequence[int | float]) -> dict[str, Any]:
    """Assign jobs to machines using a list-based greedy min-load scan.

    Args:
        num_machines: Number of identical machines (>= 1).
        jobs: Sequence of non-negative job processing times.

    Returns:
        Dictionary containing:
            - allocations: List of job lists per machine.
            - loads: Final total load on each machine.
            - makespan: Maximum machine load.
            - execution_time_ms: Elapsed wall-clock time in milliseconds.
            - operations: Dictionary of operation counts (comparisons, updates, total_ops).
    """
    validated_jobs = validate_inputs(num_machines, jobs)

    start_time = time.perf_counter()

    loads: list[float | int] = [0] * num_machines
    allocations: list[list[float | int]] = [[] for _ in range(num_machines)]

    comparisons = 0
    updates = 0

    for duration in validated_jobs:
        min_machine = 0
        min_load = loads[0]

        for m_id in range(1, num_machines):
            comparisons += 1
            if loads[m_id] < min_load:
                min_load = loads[m_id]
                min_machine = m_id

        allocations[min_machine].append(duration)
        loads[min_machine] += duration
        updates += 1

    makespan = max(loads)
    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    return {
        "algorithm": "List-Based",
        "allocations": allocations,
        "loads": loads,
        "makespan": makespan,
        "execution_time_ms": elapsed_ms,
        "operations": {
            "comparisons": comparisons,
            "updates": updates,
            "total_ops": comparisons + updates,
        },
    }
