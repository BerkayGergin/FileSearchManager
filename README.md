# FileSearchManager V3.0.0

**COME 361 — Operating Systems · Group 14 · C++17 + Streamlit · V3 release candidate**

FileSearchManager is a local, multi-threaded text search application. V3 combines two file-level scheduling policies, Boolean line matching, per-worker metrics, reproducible performance experiments, bounded result previews, CSV exports and local search history.

> **Provenance:** The actual GitHub V2 source tree could not be fetched during preparation. This package reconstructs the documented V2 CLI and JSON contract and implements all eight selected V3 features independently. The independent ZIP includes 60 synthetic sample files; the integration helper preserves same-named files in the original repository. No changes were pushed to GitHub during candidate preparation. Use a separate folder until your team has reviewed and integrated the changes. The eight features are implemented in source, but Streamlit runtime testing remains a required local acceptance step.

## Highlights

- Static round-robin and dynamic atomic work allocation (1–8 workers).
- Boolean line search (AND / OR / NOT), case and whole-word options, recursive scanning and file filters.
- Per-worker statistics, five-repeat performance comparisons, speedup and efficiency.
- Context preview with highlights, local history, and CSV/JSON exports.
- CMake, automated tests, reproducible datasets, and a Windows desktop shortcut installer.

## Architecture

```mermaid
flowchart TD
    A[Streamlit interface] -->|CLI arguments| B[C++ file scanner]
    B --> C{Scheduling policy}
    C -->|Round-robin| D[Worker threads]
    C -->|Atomic next-file index| D
    D --> E[Line matcher]
    E --> F[Local results and synchronized aggregation]
    F -->|Join and JSON output| G[Results and worker metrics]
    G --> H[Preview, benchmark, history and export]
```

The dynamic mode assigns whole files to available workers. Worker-local results reduce shared-state contention; synchronized aggregation and joining all launched threads preserve result integrity. Python calls the C++ executable rather than duplicating the matching algorithm.

## Quick start — Ubuntu / WSL

Install prerequisites if missing:

```bash
sudo apt update
sudo apt install -y build-essential cmake python3 python3-venv
```

Open the extracted `FileSearchManager_V3` folder in Ubuntu. For the planned Windows launcher, place it at `~/FileSearchManager_V3`.

```bash
cd ~/FileSearchManager_V3
bash scripts/setup.sh
bash scripts/run_gui.sh
```

Open **http://localhost:8501**. Stop the server with Ctrl+C. The setup installs Python dependencies in `.venv`, builds the C++ application, generates both large benchmark datasets and runs tests. It needs package-network access and roughly 75 MB for generated data (plus dependencies/build). A previous Streamlit server on port 8501 must be stopped first. Python 3.10+ is recommended.

To reuse your existing V2 Python environment instead:

```bash
bash scripts/build.sh
python3 scripts/generate_benchmark.py
source ~/venvs/filesearch-v2/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run gui/app.py --server.address 127.0.0.1 --server.port 8501
```

### Windows desktop shortcut (one-time installation)

1. Extract the ZIP fully and place its project folder at `~/FileSearchManager_V3` in Ubuntu WSL, or integrate V3 into `~/FileSearchManager` as described below.
2. Complete `bash scripts/setup.sh` inside that Ubuntu project folder.
3. In **Windows Explorer**, double-click `Install_Desktop_Shortcut.bat`. It copies the launcher to your Windows user profile and creates a desktop shortcut named **FileSearchManager V3**. No Windows administrator rights are required.
4. Double-click the shortcut. It finds a folder marked with `V3_RELEASE` (integrated repository first), starts the C++/Streamlit app, and waits for the Streamlit health endpoint before opening **http://localhost:8503**. Keep the server window open; Ctrl+C stops it.

The shortcut uses a separate port (8503) so the original V2 server on 8501 can remain separate. Manual `bash scripts/run_gui.sh` still defaults to 8501; use `bash scripts/run_gui.sh 8503` for the shortcut's port. If port 8503 is already occupied, close the existing server first. The launcher assumes the WSL distro is named `Ubuntu`; edit `Start_V3.bat` before reinstalling if `wsl -l -v` shows a different name. The launcher is prepared but still needs a real Windows acceptance test. See [Windows shortcut guide](docs/WINDOWS_SHORTCUT_TR.md).

## GitHub integration and release

Repository: [BerkayGergin/FileSearchManager](https://github.com/BerkayGergin/FileSearchManager).

This ZIP is a separate release candidate, not a clone of the live repository. Follow [the release PR guide](docs/RELEASE_PR_TR.md) to preserve V2 history, review the overlay, keep original sample files, run checks and open a PR. A ready-to-use [PR description](docs/PULL_REQUEST_V3.md) is provided. Do not commit generated datasets, virtual environments, build output, or private search history. Merge only after review and successful checks.

## CLI examples

```bash
./build/filesearch --help
./build/filesearch samples/demo_corpus memory 2 --recursive --quiet
./build/filesearch benchmark_data memory 4 --schedule dynamic --json --limit 20
./build/filesearch samples/demo_corpus memory 4 --recursive --operator NOT --second-query virtual
./build/filesearch samples/demo_corpus network 2 --recursive --filename routing --json
./build/filesearch samples/demo_corpus MEMORY 2 --recursive --file edge_cases/uppercase_memory.txt
```

| Option | Meaning |
|---|---|
| `--recursive` | Include subdirectories; default off |
| `--extensions .txt,.md,.csv,.log,.json` | Literal extension allowlist; default `.txt` |
| `--filename TEXT` | Case-sensitive substring in basename |
| `--min-kb N`, `--max-kb N` | Size filter in KiB, max 0 = unlimited |
| `--file RELATIVE_PATH` | Include selected paths; repeatable, still respects filters and recursion |
| `--schedule static\|dynamic` | Static round-robin by default; dynamic shared atomic index |
| `--operator CONTAINS\|AND\|OR\|NOT` | Boolean line matching |
| `--second-query TEXT` | Required for AND, OR, NOT |
| `--ignore-case` | ASCII case-insensitive matching |
| `--whole-word` | Boundary check; ASCII letters/digits/underscore and non-ASCII bytes count as word characters |
| `--json` | Structured output with existing V2 metric and match fields, plus workers and digest |
| `--quiet` | Suppress match rows, preserve all counts |
| `--limit N` | Limit emitted match rows (0 = no rows); does not limit the C++ result collection |

Queries use literal substrings; phrases with spaces work when quoted. Boolean operators apply within a single line, NOT means `A AND NOT B`. Every matching line is reported at most once. Exit 0 is success, 1 invalid arguments or fatal error, 2 scanner/worker error. File error paths are reported; the GUI treats any nonzero exit as a failed operation, not a complete result.

## Datasets and demonstration

| Dataset | Path | Recursive | Expected lowercase `memory` |
|---|---|---|---:|
| Small | `samples/demo_corpus` | Yes | 53 files / 15 lines |
| Large | `benchmark_data` | No | 100 files / 2,000 lines out of 200,000 |
| Uneven | `benchmark_uneven` | No | 100 files / 10,000 lines out of 1,000,000 |

The GUI offers presets for all three. Small also contains `network` (30 matching lines), `database` (26), `error` (16), `thread` (1). All these counts were verified against the included reconstructed corpus. Large and uneven datasets are generated rather than bundled in the ZIP. `python3 scripts/generate_benchmark.py --dataset all` regenerates the dedicated generated files; do not store personal files in those folders. Unexpected files cause the generator to refuse rather than delete them.

## Tests and benchmarks

```bash
ctest --test-dir build --output-on-failure
python3 -m compileall -q gui scripts tests
python3 scripts/benchmark.py --dataset all --repeats 5
.venv/bin/python tests/test_streamlit.py
```

`benchmark_results/` contains summary/raw CSV, worker snapshots and JSON with environment metadata. The included `evidence/` contains actual execution records from the build environment: 120 timed runs (3 × 2 × 4 × 5) and exact matching-row equality checks for all 24 configurations. The timed runs also verify a full-result digest; this is a regression check, not a cryptographic proof. Timing varies by machine. The optional AppTest is not yet executed here, because Streamlit is absent; run it locally.

## Representative experimental results

Median C++ search time from five timed runs per configuration in the independent test environment (milliseconds; not a guarantee on other hardware):

| Dataset | 1 static | 4 static | 4 dynamic |
|---|---:|---:|---:|
| Small | 0.3315 | 0.4047 | 0.4668 |
| Large | 8.3640 | 3.2481 | 2.7785 |
| Uneven | 38.2600 | 34.5835 | 13.6107 |

On the intentionally imbalanced dataset, four dynamic workers took approximately 60.6% less search time than four static workers (2.54× time ratio). On small workloads, thread overhead can outweigh parallelism. Full raw results, environment details and methodology are in `evidence/` and `docs/EXPERIMENT_RESULTS.md`. Re-run locally after merging.

## Structure

```text
include/  C++ public types and APIs
src/      scanner, single-file search, scheduler, CLI/JSON
 gui/     app, CLI bridge, history, preview, CSV helpers
scripts/  build, setup, launch, corpus generation, benchmark
 tests/   core, CLI integration, Python helper tests, optional UI smoke test
samples/  60 synthetic example files
 docs/    architecture, acceptance/demo, team/Git plan, report notes
 evidence/ actual build, test and benchmark records
```

See [Architecture](docs/ARCHITECTURE.md), [Turkish demo and acceptance](docs/DEMO_AND_ACCEPTANCE_TR.md), [Git integration plan](docs/TEAM_AND_GIT_TR.md), and [Experimental results](docs/EXPERIMENT_RESULTS.md).

## Scope and limitations

Local trusted-user application, bound to loopback; do not deploy as a public file-access service. Input directories and files may change during search; there is no filesystem snapshot or race-proof sandbox. Directory symlinks and file symlinks discovered under the root are skipped; a user-supplied root may itself resolve to a symlink. Permission errors can stop a directory traversal. ASCII case folding is deliberate; full Unicode word segmentation and case folding, PDF/DOCX extraction, regex and indexing are outside scope. JSON replaces invalid UTF-8 with U+FFFD. CSV escapes spreadsheet-formula-like strings. Worker time is elapsed wall-clock time (including merge), not CPU utilization. The preview is bounded in returned rows, but C++ still retains all matches in memory and reads complete lines; very large/high-match datasets can exhaust resources. Full CSV export reruns the C++ search and can be expensive. The local history stores last 100 queries/settings, not document contents; it is intended for single-user operation, and concurrent sessions may overwrite each other's history. The atomic work queue dynamically assigns entire files, not pieces of a single huge file. Speedup is workload-dependent. The GitHub CI workflow is included but has not yet run on the remote repository.
