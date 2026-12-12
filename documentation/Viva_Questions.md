# Viva Questions & Answers — Case Study No. 22

1. **What is the objective of Case Study No. 22?**  
   To assign $n$ jobs with known processing times to $m$ identical parallel machines so that the makespan (maximum machine load) is minimized.

2. **What is makespan?**  
   Makespan ($C_{\max}$) is the completion time of the last job to finish, i.e., $\max_{0 \le i < m} L_i$.

3. **Why does Min-Heap outperform the List-Based approach?**  
   Finding the minimum-load machine takes $O(m)$ in a list scan versus $O(\log m)$ in a binary min-heap. Across $n$ jobs, total time drops from $O(n \cdot m)$ to $O(m + n \log m)$.

4. **How is tie-breaking handled?**  
   Both implementations break ties deterministically by selecting the smallest `machine_id` (strict `<` in the list scan, and `(load, machine_id)` tuple ordering in `heapq`).

5. **Does greedy list scheduling always give the optimal makespan?**  
   No. It is a $(2 - \frac{1}{m})$-approximation algorithm. For example, on 2 machines with jobs `[3, 3, 2, 2, 2]`, greedy gives makespan `7`, while the optimal makespan is `6`.
