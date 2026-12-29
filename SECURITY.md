# Security Policy

## Scope

`blood-mutants` compiles and executes local `blood test` subprocesses inside isolated temporary copies of the target repository. It declares zero `.Net` capability in `package.blood`, but running tests on untrusted repositories still executes arbitrary test code from that repository — use OS/container isolation for untrusted code.

## Reporting a Vulnerability

If you discover a security issue (such as unsafe temp-directory cleanup, symlink traversal during workspace copy, or command argument injection), please report it privately via **GitHub Security Advisories** ("Security" → "Report a vulnerability") rather than opening a public issue.
