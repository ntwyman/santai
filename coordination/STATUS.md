# Research status · Round 8 · 2026-12-19

RD-005-R8 completed on main. [Evidence 13c5062](https://github.com/ntwyman/santai/commit/13c50625aae7ce9a451dbb60a0efc2298ad17471) · [Fixed cuts](../research/exact/r8/README.md) · [Canonical diagnostics](../research/math/r8/README.md) · [Controller](../tools/director_watch.md)

The revalidated incumbent is 10,245,623,478. The [Round 7 certificate](../research/lead/round7.md) remains 10,245,617,457. Neither bound changed. Gap 6,021 minutes (0.588 ppm), global optimality open. Director numerical replay still pending. Canonical input SHA-256 `1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f`. Reproduce the certificate with `sh research/lead/round7.sh`. The two linked experiments give commands for this round.

One fixed trim improved synthetic fixture 14 by four. Both canonical prefix batches tied the control. Stopped without a full run or primal search. Each specialist reports under 30 CPU seconds of 15 minutes. No budget renewal. Recommend testing cumulative fits on 35–45 pound items with canonical-alphabet exact fixtures only under new allocation.

Controller implemented and tested, awaiting Nick's optional exclusive startup. No service active. No research blocker. Awaiting director guidance.
