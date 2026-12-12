"""Unit tests and brute-force optimal oracle comparison for Case Study No. 22."""

from __future__ import annotations

import itertools
import random
import unittest
from typing import Sequence

from heap_scheduler import schedule_heap
from list_scheduler import schedule_list


def brute_force_optimal_makespan(num_machines: int, jobs: Sequence[int | float]) -> float | int:
    """Compute the exact minimum possible makespan by exhaustive search.

    Only suitable for small (num_machines, len(jobs)) instances.
    """
    best_makespan = float("inf")
    for assignment in itertools.product(range(num_machines), repeat=len(jobs)):
        loads = [0] * num_machines
        for job_dur, m_id in zip(jobs, assignment):
            loads[m_id] += job_dur
        makespan = max(loads)
        if makespan < best_makespan:
            best_makespan = makespan
    return best_makespan


class TestSchedulers(unittest.TestCase):
    """Test suite for List-Based and Min-Heap schedulers."""

    def assert_schedulers_consistent(
        self, num_machines: int, jobs: Sequence[int | float]
    ) -> tuple[dict, dict]:
        """Verify both schedulers produce identical allocations, loads, and makespan."""
        res_list = schedule_list(num_machines, jobs)
        res_heap = schedule_heap(num_machines, jobs)

        self.assertEqual(res_list["makespan"], res_heap["makespan"])
        self.assertEqual(res_list["loads"], res_heap["loads"])
        self.assertEqual(res_list["allocations"], res_heap["allocations"])

        # Conservation of jobs and total processing time
        self.assertEqual(sum(res_list["loads"]), sum(jobs))
        assigned_count = sum(len(m) for m in res_list["allocations"])
        self.assertEqual(assigned_count, len(jobs))
        return res_list, res_heap

    def test_1_fewer_jobs_than_machines(self) -> None:
        """Scenario 1: Fewer jobs than machines."""
        res_list, _ = self.assert_schedulers_consistent(5, [4, 2, 7])
        self.assertEqual(res_list["loads"], [4, 2, 7, 0, 0])
        self.assertEqual(res_list["makespan"], 7)

    def test_2_identical_job_durations(self) -> None:
        """Scenario 2: Identical job durations."""
        res_list, _ = self.assert_schedulers_consistent(3, [5, 5, 5, 5, 5, 5])
        self.assertEqual(res_list["loads"], [10, 10, 10])
        self.assertEqual(res_list["makespan"], 10)

    def test_3_one_very_long_job(self) -> None:
        """Scenario 3: One very long job dominates makespan."""
        res_list, _ = self.assert_schedulers_consistent(3, [100, 1, 2, 3, 4])
        self.assertEqual(res_list["makespan"], 100)

    def test_4_random_job_orders(self) -> None:
        """Scenario 4: Random job orders produce consistent results between algorithms."""
        rng = random.Random(42)
        for _ in range(20):
            m = rng.randint(1, 8)
            n = rng.randint(1, 30)
            jobs = [rng.randint(1, 50) for _ in range(n)]
            self.assert_schedulers_consistent(m, jobs)

    def test_5_one_machine(self) -> None:
        """Scenario 5: Single machine receives all jobs."""
        jobs = [4, 2, 7, 3, 5]
        res_list, _ = self.assert_schedulers_consistent(1, jobs)
        self.assertEqual(res_list["loads"], [sum(jobs)])
        self.assertEqual(res_list["makespan"], sum(jobs))

    def test_6_empty_job_list(self) -> None:
        """Scenario 6: Empty job list raises ValueError."""
        with self.assertRaises(ValueError):
            schedule_list(3, [])
        with self.assertRaises(ValueError):
            schedule_heap(3, [])

    def test_7_invalid_inputs(self) -> None:
        """Scenario 7: Invalid inputs raise appropriate exceptions."""
        # Zero or negative machines
        for bad_m in [0, -1, -5]:
            with self.assertRaises(ValueError):
                schedule_list(bad_m, [1, 2, 3])
            with self.assertRaises(ValueError):
                schedule_heap(bad_m, [1, 2, 3])

        # Non-integer machines
        for bad_m in [2.5, "3", True]:
            with self.assertRaises(TypeError):
                schedule_list(bad_m, [1, 2, 3])  # type: ignore[arg-type]
            with self.assertRaises(TypeError):
                schedule_heap(bad_m, [1, 2, 3])  # type: ignore[arg-type]

        # Negative job duration
        with self.assertRaises(ValueError):
            schedule_list(2, [3, -1, 4])
        with self.assertRaises(ValueError):
            schedule_heap(2, [3, -1, 4])

        # Non-finite job duration
        with self.assertRaises(ValueError):
            schedule_list(2, [3, float("inf")])
        with self.assertRaises(ValueError):
            schedule_heap(2, [3, float("nan")])

        # Invalid job type
        with self.assertRaises(TypeError):
            schedule_list(2, [3, "4"])  # type: ignore[list-item]
        with self.assertRaises(TypeError):
            schedule_heap(2, [3, True])

    def test_8_brute_force_oracle_comparison(self) -> None:
        """Compare greedy schedulers against brute-force optimal oracle."""
        # Case A: Greedy achieves optimal makespan
        jobs_opt = [7, 5, 4, 3, 2]
        res_list, _ = self.assert_schedulers_consistent(3, jobs_opt)
        opt_makespan = brute_force_optimal_makespan(3, jobs_opt)
        self.assertEqual(res_list["makespan"], opt_makespan)

        # Case B: Classic counterexample where greedy is suboptimal
        # Greedy on m=2, [3, 3, 2, 2, 2] -> loads [7, 5], makespan 7
        # Optimal: [3, 3] and [2, 2, 2] -> loads [6, 6], makespan 6
        jobs_subopt = [3, 3, 2, 2, 2]
        res_subopt, _ = self.assert_schedulers_consistent(2, jobs_subopt)
        opt_subopt = brute_force_optimal_makespan(2, jobs_subopt)
        self.assertEqual(res_subopt["makespan"], 7)
        self.assertEqual(opt_subopt, 6)
        self.assertGreater(res_subopt["makespan"], opt_subopt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
