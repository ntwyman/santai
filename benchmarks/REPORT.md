# Baseline benchmark report

Environment: Python 3.12.16, Linux-6.18.64-x86_64-with-glibc2.41.
Single serial wall-clock solver run per configuration; loading, scoring and serialization excluded. Times are illustrative, not repeated statistical estimates. Peak memory was not measured.

| Dataset / prefix | Method | Groups | Cost (min) | Lower bound | Gap upper bound | Solver seconds |
|---|---|---:|---:|---:|---:|---:|
| sample_data.json / 100 | first_fit | 19 | 946 | 932 | 1.502146% | 0.000299 |
| sample_data.json / 100 | best_fit | 19 | 946 | 932 | 1.502146% | 0.000147 |
| santas_list_capacities.json / 1,000 | first_fit | 234 | 115,735 | 115,091 | 0.559557% | 0.002159 |
| santas_list_capacities.json / 1,000 | best_fit | 234 | 115,545 | 115,091 | 0.394470% | 0.003525 |
| santas_list_capacities.json / 10,000 | first_fit | 2,256 | 11,291,067 | 11,269,852 | 0.188246% | 0.021307 |
| santas_list_capacities.json / 10,000 | best_fit | 2,256 | 11,290,640 | 11,269,852 | 0.184457% | 0.009922 |
| santas_list_capacities.json / 300,000 | first_fit | 68,359 | 10,262,545,196 | 10,245,575,846 | 0.165626% | 0.662098 |
| santas_list_capacities.json / 300,000 | best_fit | 68,360 | 10,262,795,935 | 10,245,575,846 | 0.168073% | 0.338137 |

Every run passed independent in-memory validation; complete sample and full candidate JSON files were additionally reloaded and validated. SHA-256 hashes appear in results.json. All five unittest methods passed, including 1,364 exhaustive small instances and 100 seeded random instances (each compared with independent brute force and naive greedy).

First-fit is the stronger full-instance baseline, despite best-fit winning at 1,000 and 10,000 prefixes. The full first-fit candidate is at most approximately 0.165626% above the optimum relative to the suffix-weight certificate. Neither full candidate nor the sample optimum is proved by these benchmarks.

Best full candidate: solutions/santas_list_capacities_first_fit.json. Use this as the starting incumbent and replace only after verification.
