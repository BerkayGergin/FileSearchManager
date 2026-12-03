# V3 — Experimental evidence / Ön deney sonuçları

Actual runs from the independent V3 package; these are not measurements from your WSL computer.

- Environment: Linux-6.18.64-x86_64-with-glibc2.41, 5 reported logical CPUs, g++ (Debian 14.2.0-19) 14.2.0, Python 3.13.5.
- CMake Release build; one warm-up and five timed runs per configuration, plus independent baseline and full-row equality checks.
- Search time only: thread creation, file I/O, matching, result merging and joins; scan, final sort, digest, JSON, process startup and GUI excluded.
- Within each scheduling method, speedup = median(1 thread)/median(N threads); efficiency = speedup/N × 100.
- 120 timed runs; 24 configurations verified by exact sorted match comparison; all timed runs passed count and digest checks.

| Dataset | Policy | Threads | Median (ms) | Min (ms) | Max (ms) | Speedup | Efficiency |
|---|---|---:|---:|---:|---:|---:|---:|
| small | static | 1 | 0.3315 | 0.3271 | 0.4124 | 1.00× | 100.0% |
| small | static | 2 | 0.4430 | 0.2989 | 0.4924 | 0.75× | 37.4% |
| small | static | 4 | 0.4047 | 0.3275 | 0.4551 | 0.82× | 20.5% |
| small | static | 8 | 0.7334 | 0.7031 | 0.9431 | 0.45× | 5.7% |
| small | dynamic | 1 | 0.3693 | 0.3177 | 0.3993 | 1.00× | 100.0% |
| small | dynamic | 2 | 0.3713 | 0.2871 | 0.4363 | 0.99× | 49.7% |
| small | dynamic | 4 | 0.4668 | 0.3666 | 0.6027 | 0.79× | 19.8% |
| small | dynamic | 8 | 0.8095 | 0.6393 | 1.1386 | 0.46× | 5.7% |
| large | static | 1 | 8.3640 | 7.0977 | 9.1674 | 1.00× | 100.0% |
| large | static | 2 | 4.1628 | 3.9623 | 5.0346 | 2.01× | 100.5% |
| large | static | 4 | 3.2481 | 2.5810 | 3.4818 | 2.58× | 64.4% |
| large | static | 8 | 3.6507 | 3.1058 | 5.8790 | 2.29× | 28.6% |
| large | dynamic | 1 | 7.5162 | 7.0982 | 9.7529 | 1.00× | 100.0% |
| large | dynamic | 2 | 4.0255 | 3.9751 | 4.6658 | 1.87× | 93.4% |
| large | dynamic | 4 | 2.7785 | 2.6628 | 3.3847 | 2.71× | 67.6% |
| large | dynamic | 8 | 3.2502 | 2.5635 | 5.1141 | 2.31× | 28.9% |
| uneven | static | 1 | 38.2600 | 37.2940 | 39.2706 | 1.00× | 100.0% |
| uneven | static | 2 | 35.7719 | 33.2344 | 36.6834 | 1.07× | 53.5% |
| uneven | static | 4 | 34.5835 | 32.5079 | 40.1728 | 1.11× | 27.7% |
| uneven | static | 8 | 34.6312 | 32.2057 | 39.5653 | 1.10× | 13.8% |
| uneven | dynamic | 1 | 36.2174 | 35.9918 | 43.7997 | 1.00× | 100.0% |
| uneven | dynamic | 2 | 27.9736 | 19.3052 | 28.0970 | 1.29× | 64.7% |
| uneven | dynamic | 4 | 13.6107 | 11.9264 | 15.5419 | 2.66× | 66.5% |
| uneven | dynamic | 8 | 13.1872 | 11.6314 | 15.4580 | 2.75× | 34.3% |

## Interpretation

Small dataset: overhead dominates; the fastest measured run configuration is not necessarily the one with more threads. Large dataset: parallel processing provides a clearer benefit. Uneven dataset: ten 91,000-line files are deliberately placed at indices divisible by eight; the other 90 files have 1,000 lines each. This makes the static round-robin assignment intentionally imbalanced for 2/4/8 workers. It is a controlled stress case, not a representative sample of all real workloads.

For four workers on the uneven dataset, static median is 34.5835 ms and dynamic median 13.6107 ms, a ratio of about 2.54× (static divided by dynamic, not same-policy speedup). Dynamic scheduling is not universally faster. The independent worker snapshots show actual bytes processed:
- static: worker 0: 54,465,850 bytes, worker 1: 1,472,050 bytes, worker 2: 1,472,050 bytes, worker 3: 1,472,050 bytes
- dynamic: worker 0: 17,429,072 bytes, worker 1: 17,075,780 bytes, worker 2: 7,006,958 bytes, worker 3: 17,370,190 bytes

## Test status

- CTest: 3/3 groups passed (C++ core assertions, 21 CLI integration cases, 8 Python helper cases).
- Simulated thread creation failure verified through test-only failure injection; no real OS exhaustion was induced.
- Python files compile successfully.
- Streamlit AppTest / manual UI / Windows launcher: not run here (Streamlit unavailable). GitHub CI: not run remotely.
- Repeat all checks on the actual repository and local WSL before final submission.

## Report preparation

The instructor template has not been supplied yet. Use the actual template for the final report. Collect genuine screenshots, local machine metadata, raw timing CSV, GitHub PR/commit identifiers, verified individual contributions, and discuss limitations. Do not attribute generated code or hypothetical tests to individual students as if they had performed them.
