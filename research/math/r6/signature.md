# RD-002 · Reservation signatures at overflow

This experiment changes only state pooling in the [Round 5 reservation bound](../../lead/r5/reservations.md). Use that proof and input assumptions, including positive sizes of 2 or multiples of 5 up to W=100, L=3, and at most 300,000 items. A zero size is rejected. Each digit represents one 5-pound unit per count.

## Why the signatures give global lower bounds

With original volume slack s, current excess e=0,1,2 and prepaid count r=0,...,4, the sum of the tracked residuals cannot exceed T=floor((s+100e−2r)/5). At more than K states, retain every cost strictly below the Kth cost. Group all remaining states by r and an unordered pair of nonnegative integers summing to T.

- Mode 0 uses {0,T}, reproducing the previous relaxation.
- Mode 1 keeps the largest residual a and groups the others into T−a.
- Mode 2 assigns the residuals in decreasing order to whichever of two pools is currently smaller. Use their smaller sum a and enlarge their larger sum to T−a.

Each pair represents a coarsening of each contributing state, up to surplus capacity. Place all future contents of slots combined into the same pool together. Their total fits, since each pool is at least the sum of its assigned slots. Keep the least historical cost per pair and credit. Its continuation can use the witness's plan even if that plan belongs to a different removed state. The exact-fit exchange on fictitious bins, credit consumption and high-excess transitions then apply as before. A coarse bucket of nearby sizes rounded to the same value could shrink one side and invalidate this argument. Instead, when more than max(5,floor(K/8)) pairs across credits would be required, merge both sides completely at the least removed cost per credit. This is mode 0 at that step.

There are at most K−1+max(5,floor(K/8)) rows per trimmed layer. At most two predecessor layers contribute to a tracked level, each row with at most 22 transitions, plus at most five aggregate exits. Thus the open table size of at least 64(K+8) suffices. With fixed ten slots and expected constant-time hashing the time is O(nK) and storage O(n+K). Full scores use signed 64-bit integers. The signatures preserve more information at a single overflow but may change later overflow times. No monotonicity claim is made.

## Reproduction

From the repository root with Python assertions enabled:

```sh
clang++ -O3 -std=c++17 solvers/experiments/math/r6/signature.cpp -o signature
python3 -m solvers.experiments.math.r6.run 512 0 0 1 2
python3 -m solvers.experiments.math.r6.run 512 10000 0 1 2
python3 -m solvers.experiments.math.r6.run 512 300000 0
python3 -m solvers.experiments.math.r6.run 440 300000 1
python3 -m solvers.experiments.math.r6.run 512 300000 1
```

The first test passed 100 exact_small comparisons in each mode, including three adversarial sequences and 97 random ten-item sequences (seed 6158). Each compared with a validated exact candidate and the volume bound. Tests and both baseline solvers from the repository also reproduced. The [pilot](pilot.txt) and [full](full.txt) rows report n, K, mode, lower bound, gain over suffix volume, child user+system CPU seconds and wall seconds. CPU excludes Python-driver work. n=100 is the sample (SHA-256 0ab8c11f92801b3b070dd52d71530f0112cf33aafc5d5e99cf071ff6fcfbd92c). All other runs are prefixes of 1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f.

On 10k mode 1 improved by 3 minutes at 17% more CPU. Mode 2 gained only 2 at 26% more CPU. The full pilot therefore uses mode 1 with K=440 (512 divided by the pilot time ratio, rounded) and the same cap as control, with the aim of comparing at matched CPU and at matched state budget.

Full control K=512 reached 10,245,613,497 in 20.4584 CPU s. The pilot-adjusted K=440 reached only 10,245,613,110 in 17.5453 CPU s. Equal-cap K=512 turned out to be the better matched comparison, using 19.836 CPU s (3.0% less than control) and returning 10,245,613,481, **16 minutes weaker**. Single runs on a shared machine cannot resolve small throughput differences. The small 10k gain reversed on full data. Neither full signature batch beat control, so stop under the two-batch rule and retain the independently accepted Round 5 K=2048 bound. No candidate generated.
