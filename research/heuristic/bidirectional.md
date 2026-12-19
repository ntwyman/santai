# Bidirectional neighbourhood search

From the repository root, reproduce with Python assertions enabled. Input candidates are the three guided 320/100 diagnostic arrays from round four plus solutions/santas_list_capacities_round4.json. The guided command is only needed to regenerate missing diagnostics. It also writes its own full solution, which is not used for this round's full search.

```
mkdir -p solutions/experiments/heuristic
clang++ -std=c++17 -O3 solvers/experiments/heuristic/guided.cpp -o /tmp/santai-guided
python3 -m solvers.experiments.heuristic.guided 320 100
clang++ -std=c++17 -O3 solvers/experiments/heuristic/meet.cpp -o /tmp/santai-meet
python3 -m solvers.experiments.heuristic.meet 512
clang++ -std=c++17 -O3 solvers/experiments/heuristic/target.cpp -o /tmp/santai-target
python3 -m solvers.experiments.heuristic.target 4096
```

Each window starts with the reference residual capacities at both ends. Scanning descending indices, consume an item from a residual r or open a group with r=100. Scanning ascending indices, undo that action by adding the item to an available residual (zero can represent a completed bin), deleting the slot if the sum reaches 100. In both directions charge the absolute index plus four for an opening. Generate new placements in both searches, retain the cheapest history per identical multiset, and reserve one beam position for the reference multiset. At every cut, join matching residuals from opposite searches, keeping the cheapest improvement. The reference itself supplies a fallback. Replaying actions by residual value is sufficient because equal slots have identical future capacity. There is no reindexing. Batches of five twos from a single reference group are reserved together at their largest index, then expanded on replay. Remaining twos stay explicit.

Slack divided by 100 rounded down estimates extra open groups. For ranking, offset the accumulated cost by that count times the next index cost, positive in ascending scans and negative in descending scans. Add fragmentation and repeated-residual penalties. Limit to 24 residuals and prefer exact fits over other transitions except on the reserved reference path. These are heuristic restrictions. With fixed slots, window length H and beam B, expected time O(n B) using hashing, storage O(n + H B) for boundary states, two window searches and traceback. Supported inputs have positive sizes, W=100 and L=3 and the reference must fit 24 slots.

The initial 320-item search (meet.txt) allocated more width in windows with high 32-step summed excess over the virtual volume bound. It tied all initializations and took 15.49 s on the full instance. The targeted search instead uses 128-item windows. It skips windows beyond the first 640 items if peak summed excess is below 18. It keeps all low twos explicit, relaxes exact-fit restrictions there and lets the lowest endpoint have any feasible slack distribution. Descending search estimates future residual holding cost over 24 steps as in the previous round. The sample improved from 942 to 941 and the 1k prefix from 115262 to 115260.

Both deterministic experiments first test three adversarial and 25 random instances (seed 825) from both first-fit and exact_small starts. Each checks that no result beats the exact optimum or worsens its starting score. Each benchmark revalidates the saved file with the existing validator. Times include virtual item preparation, subprocess, replay and in-memory validation, excluding serialization and reload. Logs give n, input score, output score and wall seconds.
