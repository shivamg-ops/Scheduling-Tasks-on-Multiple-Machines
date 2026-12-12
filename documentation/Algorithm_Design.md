# Algorithm Design Document

**Case Study No. 22:** Scheduling Tasks on Multiple Machines  
**Student Name:** Shivam Gupta | **Roll Number:** 29 | **Course:** MCA

---

## 1. Problem Definition

Given $m \ge 1$ identical parallel machines $M_0, M_1, \dots, M_{m-1}$ and $n \ge 1$ independent, non-preemptive jobs $J_0, J_1, \dots, J_{n-1}$ with known non-negative processing times $p_0, p_1, \dots, p_{n-1}$, assign each job to exactly one machine such that the **makespan**:

$$C_{\max} = \max_{0 \le i < m} L_i$$

is minimized, where $L_i$ is the sum of processing times of all jobs assigned to machine $M_i$.

## 2. Inputs and Outputs

- **Inputs:**
  - `num_machines` ($m$): Positive integer ($m \ge 1$).
  - `jobs` ($[p_0, \dots, p_{n-1}]$): Non-empty sequence of finite, non-negative numbers ($p_j \ge 0$).
- **Outputs:**
  - `allocations`: List of $m$ lists, where `allocations[i]` contains the job durations assigned to machine $i$.
  - `loads`: List of $m$ total loads $[L_0, L_1, \dots, L_{m-1}]$.
  - `makespan`: $\max(L_0, \dots, L_{m-1})$.
  - `execution_time_ms`: Wall-clock execution time in milliseconds.
  - `operations`: Recorded operation counts (comparisons/pushes/pops/updates).

## 3. Assumptions and Constraints

1. All $m$ machines are identical in speed and available from time $0$.
2. Jobs are non-preemptive (once started on a machine, a job runs to completion).
3. Jobs are processed in the given input order (online/list-scheduling model).
4. Deterministic tie-breaking: when multiple machines share the minimum load, the machine with the smallest `machine_id` is selected.
5. Invalid inputs ($m \le 0$, non-integer $m$, empty `jobs`, negative or non-finite durations) raise `ValueError` or `TypeError`.

## 4. Correctness Invariants

1. **Load Conservation Invariant:** After $k$ jobs have been scheduled ($0 \le k \le n$), the sum of all machine loads equals the sum of the first $k$ job durations:
   $$\sum_{i=0}^{m-1} L_i = \sum_{j=0}^{k-1} p_j$$
2. **Greedy Choice Invariant:** At step $k$, job $J_k$ is assigned to a machine $M_{i^*}$ such that $L_{i^*} = \min_{0 \le i < m} L_i$, with ties broken by smallest index $i^*$.
3. **Allocation-Load Consistency Invariant:** For every machine $i$, `sum(allocations[i]) == loads[i]` holds at every step of the algorithm.

## 5. Pseudocode

### Approach 1: List-Based Scheduling

```text
ALGORITHM ListSchedule(m, jobs):
  Validate m >= 1 and jobs non-empty with p_j >= 0
  loads[0..m-1] <- 0
  allocations[0..m-1] <- empty lists

  FOR each duration in jobs:
    min_machine <- 0
    min_load <- loads[0]
    FOR i <- 1 TO m - 1:
      IF loads[i] < min_load:
        min_load <- loads[i]
        min_machine <- i
    APPEND duration TO allocations[min_machine]
    loads[min_machine] <- loads[min_machine] + duration

  makespan <- MAX(loads)
  RETURN allocations, loads, makespan
```

### Approach 2: Min-Heap Scheduling

```text
ALGORITHM HeapSchedule(m, jobs):
  Validate m >= 1 and jobs non-empty with p_j >= 0
  heap <- [(0, 0), (0, 1), ..., (0, m - 1)]
  HEAPIFY(heap)
  loads[0..m-1] <- 0
  allocations[0..m-1] <- empty lists

  FOR each duration in jobs:
    (current_load, m_id) <- HEAP_POP(heap)
    new_load <- current_load + duration
    APPEND duration TO allocations[m_id]
    loads[m_id] <- new_load
    HEAP_PUSH(heap, (new_load, m_id))

  makespan <- MAX(loads)
  RETURN allocations, loads, makespan
```

## 6. Correctness Explanation

Both algorithms implement the exact same **Graham's List Scheduling** rule. Because both break ties deterministically by smallest `machine_id` (using strict `<` in the list scan and `(load, machine_id)` tuple ordering in `heapq`), both produce **identical** machine allocations, final loads, and makespan for every valid input.

Note that greedy list scheduling is a $(2 - \frac{1}{m})$-approximation algorithm for $P \parallel C_{\max}$ and does **not** guarantee the global optimal makespan on all inputs (as verified in `tests.py` with `m=2, jobs=[3, 3, 2, 2, 2]`, where greedy gives `7` and optimal is `6`).

## 7. Complexity Analysis

| Metric | List-Based (`schedule_list`) | Min-Heap (`schedule_heap`) |
| :--- | :--- | :--- |
| **Initialization** | $O(m)$ | $O(m)$ |
| **Per-Job Selection** | $O(m)$ linear scan | $O(\log m)$ pop + push |
| **Total Time Complexity** | $O(n \cdot m)$ | $O(m + n \log m)$ |
| **Auxiliary Space** | $O(n + m)$ | $O(n + m)$ |

## 8. Comparison of Both Approaches

- **List-Based** is simpler and has slightly lower constant overhead when $m$ is very small (e.g., $m \le 5$).
- **Min-Heap** scales logarithmically with $m$, making it dramatically faster as the number of machines grows (e.g., $27.88\times$ faster at $m = 500, n = 1000$).
