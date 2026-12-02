# Documentation Hub

This repository mirrors [CocoSgt/riemann-hypothesis-lean](https://github.com/CocoSgt/riemann-hypothesis-lean) at commit `7cbf7a0c32fca1badf05931879a37c3f8a2b03b4` (mirroring Levent Alpöge & Claude's Lean 4 formalization of the Riemann Hypothesis and Dirichlet Generalized Riemann Hypothesis) and pairs the unmodified upstream formalization with an independent verification suite, mathematical walkthrough, and operational documentation.

---

## Repository Layers

1. **Upstream Formalization (unmodified):** [src/](../src/Main.lean), [lakefile.toml](../lakefile.toml), [lake-manifest.json](../lake-manifest.json), [lean-toolchain](../lean-toolchain), [README.md](../README.md) — **175,187** Lean 4 files (**17,374,215** lines) pinned to Lean `v4.33.1` and Mathlib `0df444a360eaa60ab8c11dca51a86af692955474`.
2. **Independent Verification & Documentation Layer:** [VERIFICATION.md](../VERIFICATION.md), [PROOF_EXPLAINED.md](../PROOF_EXPLAINED.md), `docs/`, and [verification/](../verification/run_full_verify.sh) — scripts, logs, mathematical exposition, architectural guides, and trust-boundary audit reports.

---

## Verification Quick Facts

| Metric | Verified Result | Source |
|---|---|---|
| **Upstream Commit** | `7cbf7a0c32fca1badf05931879a37c3f8a2b03b4` | [VERIFICATION.md](../VERIFICATION.md) |
| **Lean / Mathlib** | `leanprover/lean4:v4.33.1` / `0df444a360eaa60ab8c11dca51a86af692955474` | [lean-toolchain](../lean-toolchain), [lakefile.toml](../lakefile.toml) |
| **Codebase Size** | `175,187` `.lean` files, `17,374,215` lines (all transitively imported by `Main`) | [ARCHITECTURE.md](./ARCHITECTURE.md) |
| **Static Source Audit** | `0` `sorry` / `admit` / `sorryAx` / `axiom` / `unsafe` / `native_decide` / `extern` / `opaque` | [TRUST_AUDIT.md](./TRUST_AUDIT.md) |
| **From-Source Build (`JOBS=16`)** | `183,893/183,893` jobs, `45h 58m 37s`, peak RSS `53.7 GiB`, exit `0` | [build_summary.txt](../verification/logs/build_summary.txt) |
| **`.setup.json` Reaping** | `175,186` files reaped (`1,005.42 GiB`); final `.lake/build` = `98 GiB` | [REPRODUCING.md](./REPRODUCING.md) |
| **Axiom Audit (`Check.lean`)** | `[propext, Classical.choice, Quot.sound]` for all 5 theorems | [axioms.log](../verification/logs/axioms.log) |
| **Independent Kernel Replay (`con-ron`)** | `2,660,201` declarations accepted (`--verified`), `32m 06.90s`, peak RSS `17.9 GiB` | [con_ron.log](../verification/logs/con_ron.log) |
| **Total Pipeline Wall Time** | `46h 33m 13s` (`2026-11-21 13:35:10Z` → `2026-11-23 12:08:23Z`), exit `0` | [VERIFICATION.md](../VERIFICATION.md) |

---

## Reading Guide ("Start Here If You Want To...")

* **See the high-level verdict and chronological run summary:** Read [VERIFICATION.md](../VERIFICATION.md).
* **Understand the mathematical proof:** Read [PROOF_EXPLAINED.md](../PROOF_EXPLAINED.md), which writes out Parts I–IV (classical reductions, windowed Landau theorem, Galois-frame Fourier inversion, Bost slope inequality, and main-term cancellation) and summarizes the three automorphic/arithmetic-geometry pillars in Part V.
* **Navigate the 175,187-file Lean codebase and build targets:** Read [ARCHITECTURE.md](./ARCHITECTURE.md).
* **Reproduce the WSL2 / Linux full build, `.setup.json` reaping, and `con-ron` replay:** Read [REPRODUCING.md](./REPRODUCING.md).
* **Inspect every trust assumption, escape-hatch scan, metaprogramming check, and Mathlib definition audit:** Read [TRUST_AUDIT.md](./TRUST_AUDIT.md).

---

## Complete Documentation & Artifact Index

### Narrative & Technical Documentation

| File | Purpose |
|---|---|
| [VERIFICATION.md](../VERIFICATION.md) | Top-level verification verdict, hardware/provenance table, and chronological run log |
| [PROOF_EXPLAINED.md](../PROOF_EXPLAINED.md) | Mathematical exposition of the Riemann Hypothesis and Dirichlet GRH proof |
| [docs/ARCHITECTURE.md](./ARCHITECTURE.md) | Lake configuration, top-level & depth-2 library breakdown, dependency graph, and entry-point files |
| [docs/REPRODUCING.md](./REPRODUCING.md) | Windows + WSL2 setup, `.setup.json` reaper internals, no-`sudo` `con-ron` build, `tmux` pipeline, troubleshooting |
| [docs/TRUST_AUDIT.md](./TRUST_AUDIT.md) | 4-layer trust model: static source scan, inspected metaprogramming/options, axioms, `con-ron`, Mathlib semantics |

### Verification Harness & Captured Logs

| File | Purpose |
|---|---|
| [verification/audit_repo.py](../verification/audit_repo.py) | Portable Python 3 static audit and transitive import-closure analyzer |
| [verification/Check.lean](../verification/Check.lean) | Lean entry check printing `RiemannHypothesis` and `#check` / `#print axioms` on all 5 theorems |
| [verification/reap_setup_json.py](../verification/reap_setup_json.py) | Race-safe `.setup.json` reaper and memory/disk/progress logger |
| [verification/run_full_verify.sh](../verification/run_full_verify.sh) | End-to-end 3-stage verification runner (`lake build Main`, `Check.lean`, `con-ron --verified`) |
| [verification/lean-cc.sh](../verification/lean-cc.sh) | Linker wrapper driving Lean's bundled `clang`, `ld.lld`, `glibc`, and `libunwind` without system `gcc`/`sudo` |
| [verification/logs/build_summary.txt](../verification/logs/build_summary.txt) | Build start timestamp, `build.log` counts, final jobs, `/usr/bin/time -v` metrics, and `progress.log` head/tail |
| [verification/logs/axioms.log](../verification/logs/axioms.log) | Verbatim `#print axioms` output for all 5 theorems in `src/Main.lean` |
| [verification/logs/con_ron.log](../verification/logs/con_ron.log) | Verbatim `con-ron --verified` command, output (`2,660,201` declarations), and `/usr/bin/time -v` metrics |

### Theorem Entry Points

| File | Purpose |
|---|---|
| [src/Statements.lean](../src/Statements.lean) | Clean, self-contained propositions (`RiemannZetaZerosOnLine`, `DirichletLNonvanishingRightOfHalf`, `DirichletLZerosOnLine`, `PrimitiveDirichletLZerosOnLine`) importing only `Mathlib` |
| [src/Main.lean](../src/Main.lean) | Top-level target proving `riemannHypothesis` and the 4 `Statements` propositions without new axioms |
