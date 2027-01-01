<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg" />
    <img src="assets/banner-dark.svg" alt="blood-mutants — Native parallel mutation testing runner written 100% in Blood" width="100%" />
  </picture>
</div>

<p align="center">
  <strong>Native parallel mutation testing runner written 100% in Blood.</strong>
</p>

<p align="center">
  <a href="https://github.com/anomalyco/blood"><img src="https://img.shields.io/badge/Blood-0.0.30-dc2626?style=flat-square" alt="Blood 0.0.30" /></a>
  <img src="https://img.shields.io/badge/caps-%5B.Fs%2C%20.Process%2C%20.Env%2C%20.Stdio%2C%20.Scheduler%5D-30363d?style=flat-square" alt="caps: [.Fs, .Process, .Env, .Stdio, .Scheduler]" />
  <a href="https://github.com/jackrdye/blood-mutants"><img src="https://img.shields.io/badge/mutants-80.49%25-238636?style=flat-square" alt="Mutation kill rate 80.49%" /></a>
  <a href="LICENSE-MIT"><img src="https://img.shields.io/badge/license-MIT%20%2F%20Apache--2.0-1f6feb?style=flat-square" alt="MIT OR Apache-2.0" /></a>
</p>

<p align="center">
  <a href="#worked-demo-pr-diff-gate--exact-surviving-fileline-output">Demo</a> ·
  <a href="#build--install">Quickstart</a> ·
  <a href="#verification--performance-scorecard">Scorecard</a> ·
  <a href="#architecture--capability-isolation">Architecture</a> ·
  <a href="https://github.com/jackrdye?tab=repositories">All Blood Tools</a>
</p>

<p align="center">
  <img src="assets/demo.gif" alt="blood-mutants live demo: parallel native Blood mutation testing" width="100%" />
</p>

> [!WARNING]
> **Pre-alpha / unaudited.** Built on pre-alpha `anomalyco/blood` (`v0.0.30`). Not audited and not intended for production real-money funds — use synthetic data only.

## Worked Demo: PR Diff Gate + Exact Surviving `file:line` Output

Mutate only the `.blood` lines touched since `origin/main` and fail CI if the exact unrounded kill rate drops below `85%`:

```sh
./blood-mutants --repo . --diff origin/main --workers 6 --fail-under 85 --json mutants.json
```

Preview generated mutants without running tests, or inspect surviving diffs directly:

```sh
./blood-mutants --repo . --list-only --max-mutants 25
```

Every surviving mutant is reported with its exact operator class, file, line, and single-line substitution (`GUARD`, `REL`, `EQ`, `LOGIC`, `BOOL`, `ARITH`, `BITWISE`) alongside per-file and total counts (`Killed`, `Survived`, `Unviable`, `Timeouts`, and exact basis-point kill rate), with optional JSON, SARIF v2.1.0, GitHub Actions inline `::warning` annotations, and Markdown step-summary outputs.

## Build & Install

Built and verified on **Blood `0.0.30`** (requires `blood` on `PATH` or at `~/.blood/bin/blood` / `$BLOOD_BIN`; `git` required only for `--diff`):

```sh
git clone https://github.com/jackrdye/blood-mutants.git
cd blood-mutants
blood build --release -o blood-mutants
```

## Quickstart

```sh
# Exhaustive parallel mutation run across a Blood package or workspace
./blood-mutants --repo . --workers 8

# PR / CI mode: only mutate lines changed vs origin/main, emit inline annotations + SARIF + summary, and fail below 85%
./blood-mutants --repo . --diff origin/main --workers 6 --fail-under 85 --github-annotations --sarif mutants.sarif --github-summary

# Fast preview of generated/sampled mutants (supports --json too, no tests executed)
./blood-mutants --repo . --list-only --max-mutants 25

# Target specific files, operator classes, or release native engine
./blood-mutants --repo . --files storage.blood wire.blood --categories GUARD,REL,EQ --engine native --release
```

> Star `blood-mutants` to catch weak assertions in Blood PRs before they ship.

## Verification & Performance Scorecard

| Axis | Verified Status (`Blood 0.0.30 #76630ce8` check/lint/test/fuzz; baseline mutants/benches `0.0.26`, Apple M4 Max) |
| :--- | :--- |
| **Capability Isolation** | Runner: `[.Fs, .Process, .Env, .Stdio, .Scheduler]` (zero `.Net`) · `scanner.blood` & `report.blood`: **`needs {}`** |
| **Checks & Sanitizers** | `blood check --all-errors` · `0` lint · 7/7 VM & `-O3` · `--guard=underflow` · `--asan` *(note: `--ubsan` also passes, instruments C/ObjC only)* |
| **Timed VM Fuzzing** | `blood test --fuzz 5s` — **0 failures** (750 structured UTF-8 cases / 1,000 edges observed) |
| **Self-Mutation (`blood-mutants`)** | `report.blood`: **80.49%** (33/41, **0 unviable**) · `scanner.blood`: **39.84%** (153/384, **0 unviable** — baseline for v0.2 test hardening) |
| **End-to-End Regressions** | Verified live compiled CLI across nested `--diff`, UTF-8 `café.blood` + `diff.noprefix`, `0/0` → `null` + exit `1`, `--allow-empty`, `--list-only --max-mutants --json`, and broken worker baseline → exit `2` |
| **Native `-O3` Throughput** | Sweeps **2,496 mutants** across 5 real Blood repos in **~5.7 min** (`--workers 8`) with **0 unviable/compile-error mutants** |

## Measured Results on `blood-finance` (Wave 1 `v0.1.0` Snapshot)

Dated **Wave 1 `v0.1.0` snapshot** of unfiltered runs (`blood-mutants --repo <repo> --workers 8`, Blood `0.0.26` `#26b18274`, timeouts counted as kills) across the initial 5-repository [`blood-finance`](https://github.com/blood-finance) suite — **0 unviable/compile-error mutants across 2,496 generated mutants** *(note: newer releases such as `tigerblood v0.2.0` report updated totals in their own READMEs after adding new modules)*:

| Repository (`v0.1.0` snapshot) | Killed / Viable | Raw Kill Rate | Unviable | Timeouts |
| :--- | :---: | :---: | :---: | :---: |
| [`blood-finance/blood-ledger`](https://github.com/blood-finance/blood-ledger) | 292 / 314 | **92.99%** | 0 | 0 |
| [`blood-finance/blood-x402`](https://github.com/blood-finance/blood-x402) | 171 / 193 | **88.60%** | 0 | 0 |
| [`blood-finance/blood-iso8583`](https://github.com/blood-finance/blood-iso8583) | 240 / 263 | **91.25%** | 0 | 0 |
| [`blood-finance/tigerblood`](https://github.com/blood-finance/tigerblood) (`v0.1.0`) | 175 / 192 | **91.15%** | 0 | 2 |
| [`blood-finance/blood-iso20022`](https://github.com/blood-finance/blood-iso20022)* | 1,074 / 1,534 | **70.01%** | 0 | 2 |
| **Total (Wave 1 `v0.1.0`, Unfiltered)** | **1,952 / 2,496** | **78.21%** | **0** | **4** |

*\*`blood-iso20022` scores **87.65%** (573/656) across `xml.blood`, `messages.blood`, and `types.blood`, and **57.06%** (501/878) across the static ISO country/IBAN tables in `ids.blood`.*

## Architecture & Capability Isolation

- **Pure scanner & reporter (`scanner.blood`, `report.blood`):** Zero `needs {}` — lexical masking, inline `test` block skipping, mutant generation, unified `git diff -U0` parsing, Blood output classification, and exact integer basis-point JSON/human reporting are 100% pure Blood.
- **Zero `.Net` on the runner itself:** `package.blood` declares `caps: [.Fs, .Process, .Env, .Stdio, .Scheduler]` (no `.Net` capability on `blood-mutants`; note that spawned `blood test` / `git` subprocesses run under OS process permissions — see [SECURITY.md](SECURITY.md)).
- **Pristine, verified worker sandboxes:** Never runs tests inside your working copy; copies pristine sources (excluding dotfiles and `target/`) into a private `0700` temp directory and requires every worker sandbox to pass its unmodified baseline before any mutant runs.

## CLI Reference

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--repo PATH` | `.` | Path to Blood package or workspace |
| `--diff [BASE_REF]` | *(off)* | Only mutate `.blood` lines added/modified vs `BASE_REF` (defaults to `HEAD` when given bare `--diff`; uses hardened `git diff --relative --no-ext-diff`) |
| `--files SUBSTR...` | *(all)* | Substring filter(s) for relative `.blood` source paths |
| `--categories LIST` | `GUARD,REL,EQ,LOGIC,BOOL,ARITH,BITWISE` | Comma-separated operator classes to generate |
| `--workers N` | `6` | Maximum parallel warm sandboxes, capped by the runtime pool width and selected mutant count |
| `--json [PATH]` | *(off)* | Write structured JSON report (`--json report.json` or `--json -` / bare `--json` for stdout); works with `--list-only` |
| `--out PATH` | *(off)* | Alias for `--json PATH` |
| `--sarif PATH` | *(off)* | Write SARIF v2.1.0 JSON report for GitHub Code Scanning (`-` for stdout) |
| `--github-annotations` | *(off)* | Emit GitHub Actions `::warning file=...,line=...` inline annotations for surviving mutants |
| `--github-summary [PATH]` | *(off)* | Write Markdown step summary to `PATH` (defaults to `$GITHUB_STEP_SUMMARY`, or stdout when unset) |
| `--fail-under PCT` | *(off)* | Exit code `1` if exact unrounded kill rate (`killed / viable`) is `< PCT`, or if `viable == 0` unless `--allow-empty` is set |
| `--allow-empty` | *(off)* | Exit `0` instead of `1` when `--fail-under` runs with `0` viable mutants |
| `--max-mutants N` | `0` *(all)* | Deterministic Fisher-Yates random sample cap |
| `--seed N` | `42` | Sampling seed used with `--max-mutants` |
| `--timeout SEC` | `20` | Blood per-test timeout in seconds (`1..=86400`). The outer deadline is `SEC + 5` seconds per mutant. |
| `--engine auto\|vm\|native` | `auto` | Blood test engine (`auto` omits `--engine`, `vm` passes `--engine vm`, `native` passes `--engine native`) |
| `--release` | *(off)* | Pass `--release` (`-O3`) to `blood test` |
| `--include-main` | *(off)* | Include `main.blood` (skipped by default) |
| `--blood-bin PATH` | auto | Override `blood` executable path (default: `$BLOOD_BIN`, `~/.blood/bin/blood`, or `PATH`) |
| `--list-only` | *(off)* | Print generated/sampled mutants without executing tests |
| `--version` | — | Print version and exit |
| `-h`, `--help` | — | Print usage help and exit |

## Mutation Operator Classes

`blood-mutants` uses a Blood-aware lexical scanner that skips `//` line comments, regular and triple-quoted strings, character literals, generic type annotations, `*_tests.blood` / `bench_tests.blood` files, inline `test "..." { ... }` blocks (single-line or multiline headers), and type declarations:

- **`GUARD`** — Disables single-line, multi-line, and `else if` fail-closed guards (`if cond { fail ... }` / `if cond { return ... }` → `if false { ... }`, skipping pattern-binding `if x is ...` guards)
- **`REL`** — Boundary shifts (`<` ↔ `<=`, `>` ↔ `>=`)
- **`EQ`** — Equality inversions (`==` ↔ `!=`)
- **`LOGIC`** — Boolean combinator flips (`&&` ↔ `||`)
- **`BOOL`** — Return literal flips (`return true` ↔ `return false`)
- **`ARITH`** — Off-by-one integer mutations (`+ 1` → `+ 2`, `- 1` → `- 0`, `u64` suffixed forms) and multiplicative/division flips (`*` ↔ `/`, `%` → `/`)
- **`BITWISE`** — Shift and bitwise combinator flips (`<<` ↔ `>>`, `&` ↔ `|`, `^` → `&` / `|`; skips `|` inside `match`-arm patterns)

## Timeouts and cancellation

Each sandbox runs `blood test --fail-fast` with `BLOOD_JOBS=1` and `BLOOD_NO_VERDICT_CACHE=1`. Set `--workers` to control concurrent sandboxes. The native pool also respects `BLOOD_THREADS`. Actual CPU usage depends on how much work each job performs.

A per-test timeout reported by Blood with an executed, failed test counts as a kill. The outer deadline covers compilation and the entire suite. For baseline runs the inner limit is at least 60 seconds or twice the configured timeout, whichever is higher. The outer deadline adds five seconds in both phases. An outer timeout or interrupted launcher stops the run with exit code 2. No partial mutation score is written. Check the exit code before using a report from an existing path.

On POSIX the CLI handles Ctrl-C, TERM and HUP. It stops scheduling work, sends TERM to active Blood launchers, allows up to two seconds for each to reap its native workers, then forces cleanup of the private launcher groups. Send TERM and allow time for cleanup before escalating in CI. A SIGKILL to the CLI or launcher bypasses cooperative shutdown and can still strand workers in separate groups.

## Exit Codes

- `0` — Run succeeded (and satisfied exact `--fail-under`, if provided)
- `1` — Exact kill rate strictly below `--fail-under`, or `0` viable mutants without `--allow-empty`
- `2` — Invalid arguments, `git diff` failure, failed baseline, cancellation, outer timeout or runner error

## Verification & Self-Mutation

```sh
blood check --all-errors
blood lint
blood test
blood test --release --engine native
blood test --release --guard=underflow
blood test --release --asan
blood test --fuzz 5s

# Dogfood: mutation-test blood-mutants' own pure report & scanner modules!
blood build --release -o blood-mutants
./blood-mutants --repo . --files report.blood scanner.blood --workers 8
```

## Contributing & Security

See [AGENTS.md](AGENTS.md) (for coding agents & fast repo orientation), [CONTRIBUTING.md](CONTRIBUTING.md), and [SECURITY.md](SECURITY.md).

## License

Dual-licensed under **`MIT OR Apache-2.0`** ([LICENSE-MIT](LICENSE-MIT) / [LICENSE-APACHE](LICENSE-APACHE)).
