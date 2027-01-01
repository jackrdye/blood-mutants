# `blood-mutants` — Agent & Contributor Guide

Fast, parallel mutation testing runner written in pure Blood (`v0.2.0`, verified on Blood `0.0.30`).

## 1. Fast Orientation
```sh
blood map .                 # Package symbols
blood show blood_mutants.RunConfig
```

## 2. File Map
- `main.blood` — CLI argument parser (`parse_cli_args`), usage text, exit codes (`0` pass, `1` fail-under, `2` operational/baseline error).
- `scanner.blood` — `VERSION`, lexical mask (skips comments/strings/char literals/generics/inline tests), and 7 mutation categories (`GUARD`, `REL`, `EQ`, `LOGIC`, `BOOL`, `ARITH`, `BITWISE`).
- `runner.blood` — Repo discovery, git `--diff` parser, cross-platform path helpers (`join_path`, `path_basename`, `path_parent`, `sanitize_temp_label`), private worker sandbox pool, baseline validation, and mutation execution.
- `supervisor.blood` — Subprocess watchdog (`run_test`, `stop_test`) ensuring native K2 workers are terminated cleanly on timeout or cancellation.
- `report.blood` — Pure human, JSON, SARIF v2.1.0, GitHub Actions `::warning` annotation, and Markdown step-summary formatters plus exact unrounded basis-point `--fail-under` math.
- `blood_mutants_tests.blood` — Unit + seeded fuzz tests.
- `tests/process_lifecycle.py` — End-to-end subprocess timeout, SIGINT/SIGTERM, and K2 worker cleanup tests.

## 3. Hard Invariants
- **Capabilities:** Keep `package.blood` at `caps: [.Fs, .Process, .Env, .Stdio, .Scheduler]` (never add `.Net`).
- **Never fabricate kills:** Unmodified worker baselines must pass; outer timeouts or interrupted launchers return operational errors (exit `2`), never kills.
- **Cross-platform paths:** Handle both `/` and `\`, Windows drive roots (`D:\`, `D:`), UNC/verbatim (`\\server\share`, `\\?\`), and safe temp dir slugs.
- **Lint clean:** `blood lint` (`{"lexicon": true}`) must report `0` findings.

## 4. Mandatory Verification Gate
```sh
blood check --all-errors && blood lint
blood test && blood test --release --engine native
blood test --release --guard=underflow && blood test --release --asan
blood test --fuzz 5s
blood build blood_mutants.main --release -o target/blood-mutants
./target/blood-mutants --repo . --diff origin/main --fail-under 85
python3 tests/process_lifecycle.py
```
