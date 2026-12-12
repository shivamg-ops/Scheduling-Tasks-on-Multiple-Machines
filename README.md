# Case Study No. 22: Scheduling Tasks on Multiple Machines

**Student Name:** Shivam Gupta  
**Roll Number:** 29  
**Course:** MCA  
**Topics:** Greedy Algorithms, Min-Heap, Data Structures and Algorithm Analysis

## Project Overview

This project is an algorithmic investigation of **List Scheduling** on identical parallel machines ($P \parallel C_{\max}$). Given $m$ identical machines and $n$ jobs with known non-negative processing times, the goal is to assign each job to a machine so as to minimize the **makespan** (maximum machine completion time).

Two greedy implementations are compared:
1. **List-Based Scheduling** (`list_scheduler.py`): Linearly scans a Python list of machine loads in $O(m)$ per job, giving $O(n \cdot m)$ total time.
2. **Min-Heap Scheduling** (`heap_scheduler.py`): Uses Python's `heapq` priority queue storing `(load, machine_id)` tuples in $O(\log m)$ per job, giving $O(n \log m)$ total time.

## Folder Structure

```text
Case-Study-22/
├── main.py
├── list_scheduler.py
├── heap_scheduler.py
├── tests.py
├── benchmark.py
├── requirements.txt
├── README.md
├── results/
│   ├── benchmark.csv
│   ├── graph.png
│   └── test_results.txt
├── documentation/
│   ├── Algorithm_Design.md
│   ├── Benchmark_Report.md
│   └── Viva_Questions.md
└── presentation/
    └── Case_Study_22_Presentation.pptx
```

## Setup

```bash
pip3 install -r requirements.txt
```

## Reproducible Commands

1. **Run the CLI comparison (default: 3 machines, jobs `[4, 2, 7, 3, 5]`):**
   ```bash
   python3 main.py
   ```
   Or with custom arguments:
   ```bash
   python3 main.py --machines 4 --jobs 10 5 8 3 7 2
   ```

2. **Run all unit tests and brute-force oracle checks:**
   ```bash
   python3 tests.py
   ```

3. **Run benchmarks and regenerate `results/benchmark.csv` and `results/graph.png`:**
   ```bash
   python3 benchmark.py
   ```

## Expected Output

### 1. `python3 main.py`
Prints the machine-wise job allocations, final loads, makespan (`9`), execution time, and operation counts for both **List-Based** (`15` ops) and **Min-Heap** (`15` ops), ending with `Makespan Match: True (List=9, Heap=9)`.

### 2. `python3 tests.py`
Runs all 8 unit tests (7 edge-case scenarios + brute-force optimal oracle) and outputs:
```text
Ran 8 tests in 0.001s

OK
```

### 3. `python3 benchmark.py`
Runs 12 `(m, n)` configurations (5 trials each), prints the comparison table (showing up to `27.88x` speedup for Min-Heap at `m=500, n=1000`), and saves:
- `results/benchmark.csv`
- `results/graph.png`

