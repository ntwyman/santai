#!/bin/sh
# Full candidate reconstruction and dual certificate verification from repo root.
set -eu
mkdir -p solutions/experiments/heuristic
if [ ! -f solutions/experiments/heuristic/guided_100_320_100.json ] ||
   [ ! -f solutions/experiments/heuristic/guided_1000_320_100.json ] ||
   [ ! -f solutions/experiments/heuristic/guided_10000_320_100.json ]; then
    clang++ -std=c++17 -O3 solvers/experiments/heuristic/guided.cpp -o /tmp/santai-guided
    python3 -m solvers.experiments.heuristic.guided 320 100
fi
clang++ -std=c++17 -O3 solvers/experiments/heuristic/target.cpp -o /tmp/santai-target
python3 -m solvers.experiments.heuristic.target 4096
cmp solutions/experiments/heuristic/target_300000_4096.json solutions/santas_list_capacities_round5.json
for s in tokens audit; do
    clang++ -std=c++17 -O3 solvers/experiments/lead/r5/$s.cpp -o /tmp/santai-$s
done
python3 -m solvers.experiments.lead.r5.verify
