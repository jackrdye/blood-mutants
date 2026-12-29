# Contributing to `blood-mutants`

Contributions, bug reports, and new Blood-aware mutation operators are welcome.

## Design Principles

1. **100% pure Blood:** Keep `blood-mutants` zero-dependency native Blood (`blood build --release`) with zero `.Net` capability.
2. **Keep scanner & reporter pure:** `scanner.blood` and `report.blood` must require zero `needs {}` so they stay deterministically testable and fuzzable.
3. **Zero unviable spam:** Any new mutation operator must skip comments, strings, char literals, inline `test` blocks, and declarations to keep compile-error/unviable rates near 0%.

## Local Verification

```sh
blood check --all-errors
blood lint
blood test
blood test --release --engine native
blood test --release --guard=underflow
blood test --release --ubsan
blood test --release --asan
blood test --fuzz 5s
```

Run the POSIX lifecycle regression suite with Python 3 and its standard library. The release binary itself requires no Python runtime.

```sh
blood build --release -o target/blood-mutants
python3 tests/process_lifecycle.py
```

Contributions are dual-licensed under **`MIT OR Apache-2.0`**.
