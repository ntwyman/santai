# Capacitated Partitioning with Minimum Sum of Group Maximum Indices

## 1. Problem statement

Given an ordered collection of `n` houses, each with a non-negative capacity requirement (weight), partition all houses into non-empty delivery groups.

Each delivery group must have total weight at most a fixed capacity. The cost of a group is a fixed preparation cost plus the travel time required to reach the furthest house in that group and return to the depot.

The objective is to minimise the sum of the costs of all groups.

The optimisation problem is defined entirely by the capacity list and the parameters below. The original character encoding is relevant only when converting the supplied sample into that list.

## 2. Input model

The primary input is an ordered list:

\[
C = [c_0,c_1,\ldots,c_{n-1}]
\]

where:

- `n` is the number of houses.
- `c_i` is the weight, in pounds, of the delivery for house `i`.
- House indices are **zero-based**: `0, 1, ..., n-1`.
- Each index identifies a distinct house, even if multiple houses have equal capacity requirements.

Parameters:

| Parameter | Value | Meaning |
|---|---:|---|
| `W` | 100 | Maximum total weight carried on one trip, in pounds |
| `L` | 3 | Fixed preparation/loading time per trip, in minutes |
| `v` | 1200 | Travel speed, in miles per hour |
| `distance_step` | 10 | Distance between successive houses, in miles |

House `i` is at distance:

\[
d_i = 10(i+1)\text{ miles}
\]

from the depot.

## 3. Decision variable: partition

Find a partition of the house indices:

\[
P = \{P_1,P_2,\ldots,P_m\}
\]

where each `P_j` is a non-empty subset of `{0, ..., n-1}`.

The groups must be pairwise disjoint and cover all house indices:

\[
P_a \cap P_b = \varnothing \quad \text{for }a\ne b
\]

\[
\bigcup_{j=1}^{m}P_j = \{0,1,\ldots,n-1\}
\]

Every house must appear in exactly one group.

## 4. Capacity constraint

Every group must fit within the carrying capacity:

\[
\boxed{\sum_{i\in P_j}c_i \leq W \quad \text{for every }j}
\]

With the supplied parameters, `W = 100`.

## 5. Group cost and objective

For a group `P_j`, the furthest house is the member with the greatest index. Its distance from the depot is:

\[
10\left(\max_{i\in P_j}i+1\right)\text{ miles}
\]

The trip is assumed to travel from the depot to that furthest house and return to the depot. At 1200 mph, the round-trip travel time is:

\[
\frac{2 \cdot 10(\max_{i\in P_j}i+1)}{1200}\cdot 60
= \max_{i\in P_j}i+1 \text{ minutes}
\]

Adding the fixed preparation time `L = 3` minutes, the cost of a group is:

\[
\boxed{\operatorname{cost}(P_j)=3+\max_{i\in P_j}(i+1)}
\]

The objective is to minimise total trip time:

\[
\boxed{
\min_{P}\sum_{j=1}^{m}
\left(3+\max_{i\in P_j}(i+1)\right)
}
\]

Equivalently:

\[
\min_{P}\sum_{j=1}^{m}\left(4+\max_{i\in P_j}i\right)
\]

The objective is measured in minutes.

## 6. Original-input conversion (sample provenance only)

The original sample was a string. Each character at position `i` was converted to a capacity requirement as follows:

- If the character is a decimal digit `k`, then `c_i = 5 * k` pounds.
- If the character is `C`, then `c_i = 2` pounds.

Thus:

\[
c_i =
\begin{cases}
5k & \text{if the original character at position }i\text{ is digit }k\\
2 & \text{if the original character at position }i\text{ is }C
\end{cases}
\]

An optimiser receiving `C` does not need to know about digits or the character `C`. It should operate directly on the numeric capacity list.

## 7. Required output

An agent solving the problem should return:

1. A list of non-empty groups, each containing zero-based house indices.
2. The total weight of each group.
3. The maximum index in each group.
4. The cost in minutes of each group.
5. The total objective value in minutes.

The output must be a valid partition and every group must satisfy the capacity constraint.

A suggested JSON structure is:

```json
{
  "groups": [
    [0, 3, 5],
    [1, 2, 4]
  ],
  "group_details": [
    {
      "indices": [0, 3, 5],
      "total_weight": 0,
      "max_index": 5,
      "cost_minutes": 9
    }
  ],
  "total_cost_minutes": 0
}
```

The numbers in this structure are illustrative only; they are not a proposed solution for the sample.

## 8. Correctness and evaluation requirements

- Every input index must occur exactly once across all output groups.
- No group may be empty.
- The sum of capacities in each group must be at most `W`.
- The reported group cost must be `L + max(i + 1)` for that group.
- The reported total cost must equal the sum of group costs.
- The goal is a **global minimum**, not merely a feasible or locally improved partition.
- If an exact optimum cannot be established, the agent must clearly label its result as a heuristic or bound rather than claiming optimality.

## 9. Agent task

Given `C` and the parameters `W`, `L`, and the distance/speed assumptions, find and justify an optimal partition. Agents may investigate exact algorithms, mathematical formulations, lower bounds, dynamic programming, integer programming, or approximation/heuristic methods, but must preserve the model and objective defined above.
