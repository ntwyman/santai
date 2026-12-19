#!/bin/sh
set -eu
python3 -m unittest discover -v
clang++ -std=c++17 -O3 solvers/experiments/lead/r6/audit.cpp -o /tmp/r7-audit
clang++ -std=c++17 -O3 solvers/experiments/math/r7/levels.cpp -o /tmp/r7-levels
python3 -m solvers.experiments.lead.r7.verify
