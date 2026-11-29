# Ascillian Press — AS-0004

Status: provisional, unsigned. Historical source redistribution is pending permission. The locally authored bootstrap script retrieves nine historical patches, checks their recorded SHA-256 digests, applies them with GNU patch and builds the recovered Common Lisp instruments. This is not authenticated V pressing.

## Build

On Ubuntu 24.04 install `sbcl gnupg patch make gawk curl coreutils` and run from the repository root:

```sh
bash instruments/ascillian-press/bootstrap.sh ./press-work
```

Outputs: `press-work/bootstrap/esthlos-v/bin/v`, `vdiff`, `ksum`. Use a new work directory. Review historical code before executing it; use an isolated disposable environment without credentials.

The previous laboratory trial succeeded at [run 46245157255](https://github.com/Vermont-Secure-Computing/LOOM/actions/runs/46245157255). See [recovery record](../../archive/AS-0004/recovery-03.md). The new script is a transcription of that procedure with digest checks and a regression check; it has not yet been executed. Historical seals, independent digest verification and authenticated self-press remain AQ-0002.
