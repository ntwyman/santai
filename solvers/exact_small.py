"""Exact subset DP, intentionally capped at 16 items (exponential)."""
from functools import lru_cache
from problem import Instance

def solve_exact(instance: Instance) -> tuple[int, list[list[int]]]:
    c = instance.capacities
    n = len(c)
    if n > 16:
        raise ValueError("exact reference solver capped at 16 items")
    size = 1 << n
    weights = [0] * size
    for mask in range(1, size):
        bit = mask & -mask
        weights[mask] = weights[mask ^ bit] + c[bit.bit_length() - 1]
    choices = {}

    @lru_cache(None)
    def dp(mask: int) -> int:
        if not mask:
            return 0
        top = 1 << (mask.bit_length() - 1)
        rest = mask ^ top
        sub = rest
        best = float("inf")
        while True:
            group = sub | top
            if weights[group] <= instance.W:
                value = instance.L + top.bit_length() + dp(mask ^ group)
                if value < best:
                    best = value
                    choices[mask] = group
            if sub == 0:
                break
            sub = (sub - 1) & rest
        return best

    mask = size - 1
    value = dp(mask)
    groups = []
    while mask:
        group = choices[mask]
        groups.append([i for i in range(n) if group & (1 << i)])
        mask ^= group
    return value, groups
