#!/bin/sh
set -eu
python3 -m unittest discover -v
python3 -m validation.validate data/santas_list_capacities.json solutions/santas_list_capacities_round5.json
for name in shadow audit; do
    clang++ -std=c++17 -O3 solvers/experiments/lead/r6/$name.cpp -o /tmp/r6-$name
done
python3 -m solvers.experiments.lead.r6.verify
