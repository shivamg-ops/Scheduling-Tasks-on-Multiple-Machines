"""Min-Heap-based greedy scheduler for identical parallel machines.

Uses Python's heapq module storing (load, machine_id) tuples so that the
machine with minimum load is extracted in O(log m) time and ties are broken
deterministically by smallest machine_id.
"""

from __future__ import annotations

import heapq
import time
from typing import Any, Sequence

from list_scheduler import validate_inputs


def schedule_heap(num_machines: int, jobs: Sequence[int | float]) -> dict[str, Any]:
    """Assign jobs to machines using a Min-Heap of (load, machine_id) pairs.

    Args:
        num_machines: Number of identical machines (>= 1).
        jobs: Sequence of non-negative job processing times.

    Returns:
        Dictionary containing:
            - allocations: List of job lists per machine.
            - loads: Final total load on each machine.
            - makespan: Maximum machine load.
            - execution_time_ms: Elapsed wall-clock time in milliseconds.
            - operations: Dictionary of operation counts (heap_pops, heap_pushes,
              updates, total_ops).
    """
    validated_jobs = validate_inputs(num_machines, jobs)

    start_time = time.perf_counter()

    # Tuple (load, machine_id) ensures deterministic tie-breaking by machine_id.
    heap: list[tuple[float | int, int]] = [(0, m_id) for m_id in range(num_machines)]
    heapq.heapify(heap)

    loads: list[float | int] = [0] * num_machines
    allocations: list[list[float | int]] = [[] for _ in range(num_machines)]

    heap_pops = 0
    heap_pushes = 0
    updates = 0

    for duration in validated_jobs:
        current_load, m_id = heapq.heappop(heap)
        heap_pops += 1

        new_load = current_load + duration
        allocations[m_id].append(duration)
        loads[m_id] = new_load
        updates += 1

        heapq.heappush(heap, (new_load, m_id))
        heap_pushes += 1

    makespan = max(loads)
    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    return {
        "algorithm": "Min-Heap",
        "allocations": allocations,
        "loads": loads,
        "makespan": makespan,
        "execution_time_ms": elapsed_ms,
        "operations": {
            "heap_pops": heap_pops,
            "heap_pushes": heap_pushes,
            "updates": updates,
            "total_ops": heap_pops + heap_pushes + updates,
        },
    }
