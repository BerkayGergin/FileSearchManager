# Architecture and algorithm notes

## Module boundaries

```mermaid
flowchart TD
  U[Streamlit local interface] --> P[Python backend: argument list and subprocess]
  P --> C[C++ CLI: validation]
  C --> F[File scanner: sorted eligible paths]
  F --> S{Scheduling method}
  S --> R[Static round-robin]
  S --> D[Dynamic atomic next index]
  R --> W[1 to 8 worker threads]
  D --> W
  W --> M[Single-file matcher: getline and Boolean predicate]
  M --> L[Worker-local result and counters]
  L --> A[Mutex-protected aggregation]
  A --> J[Join all workers]
  J --> O[Sort, digest, JSON]
  O --> P
  P --> U
  U --> H[Local JSON history and CSV exports]
```

The CLI owns input parsing, scanner options, scheduling selection and serialization. The core does not depend on Python or Streamlit. Python uses a subprocess argument list, never `shell=True`; it only renders and analyzes the C++ output. The default scheduling policy is static for backward compatibility.

## Static versus dynamic

Given sorted file paths `files` and `N` workers, static worker `id` executes indices `id, id+N, id+2N, …`. Each file is assigned exactly once and no shared queue operation is necessary. It can be efficient when file sizes are similar. When file sizes differ, a worker can receive a disproportionate workload.

Dynamic scheduling uses a shared atomic `next` initialized to 0. Each worker takes an index via `next.fetch_add(1, std::memory_order_relaxed)`. The unique value is checked against `files.size()` before the file is opened. The vector is immutable, and there is no dependency between index assignment and publication of file content, so relaxed ordering is sufficient for unique index claims. Workers do not need a condition variable because the entire work list is available before launch. This is a finite work queue implemented as an atomic index, not an OS scheduler or persistent thread pool. No preemption or priority scheduling is simulated.

## Concurrency invariants

- A worker owns its local `SearchResult`; it never mutates another worker's buffer.
- A shared result merge occurs inside `std::lock_guard<std::mutex>` only after local processing; file I/O is outside the critical section.
- Each worker writes only its own element of the preallocated statistics and failure arrays. The main thread reads these after `join()`.
- `stop` is atomic; startup or unexpected worker errors request cancellation of remaining work. Already started workers are joined before returning. A fatal launch/worker error discards partial matches and worker stats instead of reporting success.
- Normal per-file I/O errors are accumulated; the CLI marks the run unsuccessful. A test-only injected launch failure exercises cleanup at positions 0, 1, and 3 for both scheduling methods. This is controlled failure injection, not an observed real OS resource exhaustion.
- Sorting after all workers join restores deterministic result order. The C++ unit suite and the benchmark CLI compare full sorted results across both policies and 1/2/4/8 workers.

## Search semantics

Each regular eligible file is opened with `std::ifstream` in binary mode; `std::getline` supplies lines, trailing CR is removed for CRLF. Line numbers start at 1. Empty files are successful reads, and a final line without newline is searched. A line matching multiple occurrences is returned only once. For query A and optional B: Contains=A; AND=A∧B; OR=A∨B; NOT=A∧¬B. Case-sensitive literal substring matching is default. Optional ASCII case-fold and word-boundary behavior apply to both terms. Read failure clears partial matches of that file.

## Timing boundaries

- `scan_ms`: directory traversal, filtering and file-list sorting.
- `search_ms`: worker creation, file reading, matching, local result aggregation, final merge and joins.
- `total_ms`: scanner + search + final match sorting. It excludes digest generation, output, process startup and GUI rendering.
- Per-worker `elapsed_ms`: wall time from worker entry to after merge/failure handling. These intervals overlap; do not sum them as total elapsed time or interpret them as CPU usage.
- `bytes_read` is actual bytes consumed by getline including line delimiters; partial reads may contribute bytes but not completed files.

## JSON contract

The V2 fields `files_discovered`, `files_scanned`, `matching_lines`, `threads`, `scan_ms`, `search_ms`, `total_ms`, `matches`, and `errors` are retained. V3 adds `version`, `thread_count`, `match_count`, `scheduling`, `bytes_read`, `result_digest`, `returned_matches`, `truncated`, and `workers`. Match records retain `file_path`, `line_number`, `line_text`. Worker records contain `worker_id` (zero-based), `files_attempted`, `files_scanned`, `match_count`, `error_count`, `bytes_read`, `elapsed_ms`.

The FNV-1a 64-bit digest is calculated over all sorted rows with length-prefixed strings and line numbers. `--limit 0` does not suppress correctness metrics or digest. Benchmark exact equality checks guard against ordinary digest collisions; digest alone is not mathematical equality.

## User-interface decisions

The application has Search, Performance analysis, Thread activity, and History tabs. Search filters are shared by the two execution screens. Worker activity is a post-run snapshot, not a live timeline. Preview selects a matching line and reads surrounding lines from the current file, validates the resolved path against the searched root, and HTML-escapes content before highlighting. Results are paginated in the UI; all matches are retained by C++ so counts and digest remain correct. Full export reruns with the same settings and verifies the result digest first. History stores only settings and summary metrics in `.local/history.json`, with atomic file replacement and a 100-entry cap. It is designed for a single local user.
