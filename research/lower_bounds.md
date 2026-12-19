# Suffix-weight bound

Let n>0, W>0, L>=0 and 0<=c_i<=W. For each k=0,...,n-1 let S_k be the
sum of weights c_i for i>=k. Let N_k count groups with maximum index at least k.
Every item in the suffix must be placed into one of these groups; their total
capacity is W*N_k. Thus N_k >= ceil(S_k/W). A nonempty suffix also needs at
least one group, so B_k = max(1, ceil(S_k/W)) is a valid bound on N_k.

Each group with maximum index h contributes one to N_k for k=0,...,h.
Therefore sum_k N_k = sum_groups (1+max(group)), and N_0 is the group count.
The exact objective is F = L*N_0 + sum_k N_k. Because L>=0,

    LB = L*B_0 + sum_{k=0}^{n-1} B_k <= F* <= F(candidate).

A single reverse scan evaluates LB in O(n) time and O(1) extra memory.
The nonempty-suffix refinement only matters for inputs containing zero sizes.

The relative certificate gap reported here is 100*(F(candidate)-LB)/LB.
Because LB>0 for nonempty instances, this is an upper bound on the actual
relative suboptimality 100*(F(candidate)-F*)/F*. Equality F(candidate)=LB
certifies optimality; nonzero gap does not prove the candidate is suboptimal.

The bound ignores item indivisibility beyond the capacity constraint and may
be loose. A valid stronger suffix bound may replace B_k if independently
proved. Do not sum independent global lower bounds unless additive structure
has been proved.
