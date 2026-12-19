# Two crossing-window pilots

The first batch rebuilds the three full intervals from the descending side. The second extends to the adjacent empty cuts and searches from the ascending side. Grouping consecutive twos in fives at their highest index restricts the search. A virtual item stays in the same trip as the four twos it reserves. The 24-slot beam tracks residuals, with a subset test for completion and a holding-cost estimate to rank states. Expanded windows can change the original endpoints, but their outer endpoints are still fixed. Only strict improvements to the full score are accepted. With fixed slots and horizon, expected time and traceback space are O(window length times beam width), using hashing.

Both passes use width 8192 and seed 614 for 32 tiny oracle comparisons per direction. Prefix diagnostics use the exact-fill heuristic from the first research round. Full runs start from Round 5. Results in batch0.txt and batch1.txt include times in seconds and counts of changed cuts before rejection. The first batch tied, with 197, 421 and 90 differing cuts. The second lost 56, 33 and 16 minutes despite changing 341, 500 and 343 cuts. Both returned the unchanged validated full score. Two unsuccessful batches end this pilot. No inference about optimality follows.

```sh
mkdir -p solutions/experiments/heuristic/r6
clang++ -O3 -std=c++17 solvers/experiments/heuristic/r6/closed.cpp -o solutions/experiments/heuristic/r6/closed
python3 -m solvers.experiments.heuristic.r6.closed 0
python3 -m solvers.experiments.heuristic.r6.closed 1
```
