# Release: FileSearchManager V3.0 — scheduling, analytics and final integration

## Summary
This PR integrates the independently prepared V3 release candidate into the existing FileSearchManager project while preserving Git history. It extends the C++17 search engine and Streamlit interface for the COME 361 final project (Group 14).

## Changes
- Static round-robin and dynamic atomic work allocation, with per-worker statistics.
- Boolean line matching (AND / OR / NOT), existing file filters and deterministic result order.
- Automated performance analysis across 1, 2, 4 and 8 workers; medians, speedup and efficiency.
- Context preview and highlights, search history, CSV/JSON exports.
- Reproducible large and uneven datasets, CMake build, automated tests and CI workflow.
- Updated README, architecture and experiment documentation, Windows desktop shortcut installer.

## Evidence (independent candidate, not yet remote CI)
- 120 timed measurements and full matching-row equality checks for 24 configurations.
- Three automated test groups passed in the candidate build environment.
- Uneven dataset, four workers: 34.5835 ms static versus 13.6107 ms dynamic (median; 60.6% less search time in this controlled workload).
- Results depend on workload, filesystem cache and hardware; dynamic allocation is not universally faster.

## Review / merge checklist
- [ ] Review source and API differences against current `main`; retain original sample files and prior contributions.
- [ ] Build and run C++/CLI/helper tests on the integration branch.
- [ ] Run Streamlit AppTest, then manually verify UI, Boolean search, CSV, history and preview.
- [ ] Verify Windows desktop shortcut and browser launch on WSL.
- [ ] Re-run the three datasets locally and record actual results.
- [ ] Confirm GitHub Actions passes and team review is complete.
- [ ] Verify GenAI disclosure and actual individual contributions in the final report.

## Limitations
Local trusted-user text search only; no PDF/DOCX extraction or full Unicode case folding. The C++ core retains match results in memory. The original V2 sources were not available when the candidate was generated, so merge review is necessary. No claim is made here that remote tests or local Windows acceptance have already passed.
