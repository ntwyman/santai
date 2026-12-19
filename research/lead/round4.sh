#!/bin/sh
# From repository root, using the two saved starting partitions.
set -eu
mkdir -p solutions/experiments/heuristic
for s in scarce wide guided; do
    clang++ -std=c++17 -O3 solvers/experiments/heuristic/$s.cpp -o /tmp/santai-$s
done
python3 -m solvers.experiments.heuristic.scarce 256 70
python3 -m solvers.experiments.heuristic.wide 320 170
python3 -m solvers.experiments.heuristic.wide 336 45
python3 -m solvers.experiments.heuristic.guided 320 100
python3 -m solvers.experiments.heuristic.guided 336 220
python3 -m solvers.experiments.lead.finalize
cmp solutions/experiments/lead/round4.json solutions/santas_list_capacities_round4.json
clang++ -std=c++17 -O3 solvers/experiments/lead/combined.cpp -o /tmp/santai-combined
python3 -m solvers.experiments.lead.verify --round4
