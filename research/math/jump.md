# Delayed pooling

For positive integer inputs up to 100, W=100 and L=3 only. From repository root:

```sh
clang++ -std=c++17 -O3 solvers/experiments/math/deeper.cpp -o /tmp/santai-jump
python3 -m solvers.experiments.math.jump 256
```

Use the proof in proof.md with these modifications. The scan uses t processed items. Write S for their total weight and b(t) for (-S mod 100) in [0,99]. With excess e above the volume bound, total residual capacity is b(t)+100e. This holds at t=0 as well. Positive sizes are important here. State cost counts weighted excess only. At t=n the last unit of excess costs four instead of one. Python adds the original suffix bound separately.

Track e=0,1,2 as tuples of up to eight positive bundles padded with zeros. Each bundle sums unused capacity of a disjoint subset of the actual groups. As in the earlier proof, when explicitly expanding, try every distinct bundle fit and a new group. Derive successor e by integer division of the resulting total slack by 100. The far state represents e≥3. On a far step always permit staying far at charge three units, and if the volume bound rises also permit returning to e=2 with a single pooled bundle at charge two units. Since e changes by at most one this covers all possibilities. Equal tuples keep the cheapest path.

Instead of deleting states over the beam width, or a transition requiring a ninth slot, use this substitute. For an arbitrary such predecessor, choose a length d from 1 to min(16,n−t). For every j from 1 to d and each old bundle r, let q(r,j) denote the largest subset sum ≤r attainable with the next j items. Bitset shift and OR computes the set of reachable sums, starting with zero. No actual placement can put more than q into that old bundle. Thus residual capacity at t+j is at least

    w(j) = sum_r (r - q(r,j))

even allowing different bundles to use overlapping subsets to calculate q. Consequently the true excess there is at least

    a(j) = ceil((w(j)-b(t+j))/100).

This is nonnegative since b≤99 and at most three since w≤299. Jump directly to t+d, adding the weighted sum of a(1)...a(d) and allowing every level ≥a(d) with one pooled bundle (or far). This covers every true continuation of that predecessor including a possible ninth slot opening. Minima for matching jump targets preserve the guarantee. At the terminal time the least cost is therefore a lower bound by induction on t. Choice of d maximizing seven times the weighted sum minus d−1, and width ranking by the resulting score plus seven times past cost, are heuristics that affect only strength. Arithmetic uses 16-bit lanes for each w, signed 64-bit costs, and fixed limits as above. Expected time O(n width) for these fixed limits and hashing, space O(n+width).

The first version jump.cpp used far threshold 2, 8-bit lanes (total residual ≤199), and allowed all levels after each jump. At width 256 gains were 7, 65, 760 and 23304 in 0.007, 0.055, 0.53 and 18.29 seconds. The unrestricted return loses information when jump endpoints have positive mandatory excess. An intermediate threshold-3 test before retaining that excess gained 23466 at width 128. No candidate is generated. Tests in jump.py use seed 833, 100 random and four adversarial cases with exact_small and validator, and check the benchmark input hashes, lengths and original score bounds.

Final deeper.cpp, width 256, all 104 small checks passed. Wall times include process launch and original bound calculation.

| n | lower bound | increase | seconds |
|---:|---:|---:|---:|
|100|940|8|0.050|
|1000|115158|67|0.282|
|10000|11270621|769|0.748|
|300000|10245599687|23841|24.22|
