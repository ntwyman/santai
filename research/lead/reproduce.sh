#!/bin/sh
# Rebuild the ten input paths, then verify the canonical saved result.
set -eu
mkdir -p solutions/experiments/lead solutions/experiments/heuristic
clang++ -std=c++17 -O3 solvers/experiments/lead/search.cpp -o /tmp/santai-search
clang++ -std=c++17 -O3 solvers/experiments/lead/forecast.cpp -o /tmp/santai-forecast
clang++ -std=c++17 -O3 solvers/experiments/heuristic/adapt.cpp -o /tmp/santai-adapt
clang++ -std=c++17 -O3 solvers/experiments/exact/bundle.cpp -o /tmp/santai-bundle
python3 -m solvers.experiments.lead.run 128 1
python3 -m solvers.experiments.lead.run 128 2
python3 -m solvers.experiments.lead.run 64 1
python3 -m solvers.experiments.heuristic.adapt 128 -24
python3 -m solvers.experiments.heuristic.adapt 128 20
python3 -m solvers.experiments.heuristic.adapt 256 28
python3 -m solvers.experiments.lead.forecast 48 3 2
python3 -m solvers.experiments.lead.forecast 128 1 0
python3 -m solvers.experiments.lead.forecast 160 2 1
python3 -m solvers.experiments.heuristic.adapt 384 18
python3 -m solvers.experiments.lead.splice 'lead/{}_128_1.json' 'lead/{}_128_2.json' 'lead/{}_64_1.json' 'heuristic/adapt_{}_128_-24.json' 'heuristic/adapt_{}_128_20.json' 'heuristic/adapt_{}_256_28.json' 'lead/forecast_{}_48_3_2.json' 'lead/forecast_{}_128_1_0.json' 'lead/forecast_{}_160_2_1.json' 'heuristic/adapt_{}_384_18.json'
cmp solutions/experiments/lead/splice_300000_10.json solutions/santas_list_capacities_splice.json
python3 -c 'from solvers.experiments.exact.bundle import bound,load_instance; assert bound(load_instance("data/santas_list_capacities.json"),4,512,3)==10245608823'
