# Independent Verification Record

This repository mirror of [CocoSgt/riemann-hypothesis-lean](https://github.com/CocoSgt/riemann-hypothesis-lean) (commit `7cbf7a0c32fca1badf05931879a37c3f8a2b03b4`, mirroring Levent Alpöge & Claude's Lean 4 formalization of the Riemann Hypothesis and Dirichlet Generalized Riemann Hypothesis) was independently downloaded, statically audited, compiled from source, axiom-checked, and kernel-replayed locally.

## Verdict

**All verification stages passed with exit code `0` (`2026-11-21 13:35:10Z` → `2026-11-23 12:08:23Z`, total wall-clock time `46h 33m 13s`).**

| Stage | Result | Wall Time | Peak RSS | Artifact |
|---|---|---:|---:|---|
| **Static Source Audit (`audit_repo.py`)** | **PASS** — `175,187` files (`17,374,215` lines); `0` `sorry`/`admit`/`axiom`/`unsafe`/`native_decide`/`extern`/`opaque` | 8m 34s | — | [verification/audit_repo.py](verification/audit_repo.py) |
| **1. From-Source Build (`lake build Main`, `JOBS=16`)** | **PASS** — `183,893/183,893` jobs; `0` errors, `0` failed jobs, `0` `sorry` warnings | 45h 58m 37s | 53.7 GiB (`56,333,448` KB) | [verification/logs/build_summary.txt](verification/logs/build_summary.txt) |
| **2. Axiom Audit (`Check.lean`)** | **PASS** — all 5 target theorems depend solely on `[propext, Classical.choice, Quot.sound]` | ~2m 29s *(incl. final reap)* | — | [verification/logs/axioms.log](verification/logs/axioms.log) |
| **3. Independent Rust Kernel Replay (`con-ron --verified`, `JOBS=16`)** | **PASS** — `accepted 2660201 declarations (--verified)` | 32m 06.90s | 17.9 GiB (`18,723,384` KB) | [verification/logs/con_ron.log](verification/logs/con_ron.log) |
| **4. Semantic Audit (Mathlib `0df444a3`)** | **PASS** — `RiemannHypothesis`, `riemannZeta`, and `DirichletCharacter.LFunction` match classical definitions | — | — | [PROOF_EXPLAINED.md](PROOF_EXPLAINED.md) |

---

## Environment & Provenance

* **Host Machine:** Windows 11 Pro, Intel Core i9-12900 (16 cores / 24 logical processors), 128 GB RAM, NVMe SSD
* **WSL2 Environment:** `Ubuntu-26.04` configured via `.wslconfig` (`memory=96GB`, `swap=32GB`, `[experimental] autoMemoryReclaim=gradual`) with sparse VHDX enabled (`wsl --manage Ubuntu-26.04 --set-sparse true`)
* **Repository Commit:** `7cbf7a0c32fca1badf05931879a37c3f8a2b03b4` (unmodified upstream working tree)
* **Lean Toolchain:** `elan 4.4.0`, `leanprover/lean4:v4.33.1`, `Lake version 5.0.0-src+819816b`
* **Pinned Mathlib:** `0df444a360eaa60ab8c11dca51a86af692955474` (`8,690` prebuilt cache files fetched via `lake exe cache get`)
* **Independent Kernel Checker:** Rust `1.100.0` (`0ef1bc386`), [`leanprover/con-ron`](https://github.com/leanprover/con-ron) at commit `de06320fcdce1ee999bb7a751725e5840d54c3fe`, compiled with `--locked --no-default-features` using [verification/lean-cc.sh](verification/lean-cc.sh). Only modification to `con-ron`: raised `STACK_BYTES` from `1 << 30` to `1 << 34` in `crates/con-ron/src/driver.rs` to handle deep expression DAGs.

---

## What We Did (Chronological Log)

### 1. Windows Setup & Statements Sanity Check
1. Cloned `CocoSgt/riemann-hypothesis-lean` with `core.longpaths=true`.
2. Installed `elan` and `leanprover/lean4:v4.33.1`, fetched the pinned Mathlib cache (`lake exe cache get`), and ran `lake build Statements` (`8,706/8,706` jobs in 14s).

### 2. Independent Static Audit & Dependency Closure (`verification/audit_repo.py`)
Scanned all **175,187** `.lean` files (**17,374,215** lines) under `src/` across both raw text and comment-stripped source:
* **Transitive Import Closure:** `Main` transitively imports **all 175,187 local `.lean` files** plus **348 external modules** (`Mathlib`: 344, `Lean`: 3, `Batteries`: 1). `Supplements.Kernels.MainTheorems` alone reaches `175,179` local files.
* **Escape-Hatch Counts (Raw & Comment-Stripped Code):**
  * `sorry`, `admit`, `sorryAx`: **0**
  * `axiom` (both declarations and occurrences of the word): **0**
  * `native_decide`: **0**
  * `unsafe`, `implemented_by`, `@[extern]` / `extern`, `opaque`: **0**
  * `setEnv`, `addAndCompile`, `Env.add`, `initialize`: **0**
* **Inspected Metaprogramming & Option Overrides:**
  * `addDecl` (**1 file**, 2 calls): `src/Formalism/HermitianCurvature/HermitianCurvatureProofs/CutCptCopy.lean` defines `cpt_copy_thms`, which clones existing `.defnInfo` / `.thmInfo` declarations under renamed constants via `Lean.addDecl` (still checked by Lean's kernel).
  * `modifyEnv` (**5 files**): `src/BuildAid/D1.lean`–`D5.lean`, adding namespaces to `Lean.LibrarySuggestions.nameDenyListExt`.
  * `elab` / `macro` (**3 `elab` files**, **64 `macro` files**): tactic/elaboration shorthands (`kexactB`, `kcopy`, `cpt_copy_thms`, `scoped macro` helpers).
  * `set_option maxHeartbeats 0` (**4 files**): `PtfsShaFinal.lean`, `CutMainCpt.lean`, `UniformizerClauseOfAdmitted.lean`, and `UniformizerClauseOfAdmittedAlt.lean` (where `admitted` is a mathematical hypothesis predicate, not Lean's `admit` tactic). Also 37 uses of `set_option allowUnsafeReducibility true` and 1 `set_option Elab.async false`.

### 3. Solving the Lake `.setup.json` Disk Trap
During the `Statements` test build, Lake generated `Statements.setup.json` at **7.7 MB** on Windows (**5.3 MB** on WSL2 `/home/nkostov/rh`) containing `8,690` transitive `importArts` entries. Inspecting Lake `v4.33.1` (`Lake/Build/Module.lean` and `Lake/Build/Actions.lean`) confirmed that Lake writes a full transitive `.setup.json` for every built module and never deletes or hashes it.

To keep disk usage bounded on a 216 GB free Windows drive, we wrote [verification/reap_setup_json.py](verification/reap_setup_json.py) to delete `.lake/build/ir/**/*.setup.json` only after the matching `.olean` and `.trace` files exist and are newer (`--min-age 3.0`).
* **Smoke-tested before full build:** reaping `Statements.setup.json` kept `lake build Statements` as an instant cached no-op without recreating the `.setup.json` file.
* **During the full build:** `reap_setup_json.py` reaped **175,186** `.setup.json` files totaling **1,005.42 GiB**, keeping final `/home/nkostov/rh/.lake/build` at **98 GiB** (**91 GiB** still free on `C:`, **842 GiB** free on WSL `/`).

### 4. WSL2 Setup & `con-ron` Smoke Tests
1. Installed `elan` + Lean `v4.33.1` in WSL2 (`Ubuntu-26.04`), cloned the repo to native ext4 (`/home/nkostov/rh`), fetched Mathlib cache, and built `Statements` (`8,706/8,706` jobs in 2.4s; `/usr/bin/time` elapsed `6.03s`, peak RSS `7,199,356 KB`).
2. Installed Rust `1.100.0`, cloned and patched `con-ron`, compiled it cleanly with Lean's bundled `clang` + `ld.lld` + `lib/glibc` via [verification/lean-cc.sh](verification/lean-cc.sh), and smoke-tested `--verified` mode on:
   * `Init`: `con-ron: accepted 63936 declarations (--verified)`
   * `Statements`: `con-ron: accepted 750226 declarations (--verified)` (elapsed `1m 56.66s`, peak RSS `2,868,004 KB`)

### 5. Full 3-Stage Verification Run (`verification/run_full_verify.sh`)
Launched inside `tmux` with `JOBS=16`:
1. **`lake build Main`:** Completed `183,893/183,893` jobs in **45h 58m 37s** (`2,635,099.75s` user + `416,538.41s` sys, `1843%` CPU, peak RSS `56,333,448 KB`, `2,401,696` lines in `build.log`, `0` errors, `0` failed jobs, `0` `sorry` warnings).
2. **`lake env lean verification/Check.lean`:** Verified all 5 theorems in `src/Main.lean` against Mathlib's `RiemannHypothesis` and `src/Statements.lean`:
   ```text
   def RiemannHypothesis : Prop :=
   ∀ (s : ℂ), riemannZeta s = 0 → (¬∃ n, s = -2 * (↑n + 1)) → s ≠ 1 → s.re = 1 / 2
   riemannHypothesis : RiemannHypothesis
   riemannZeta_eq_zero_re : RiemannZetaZerosOnLine
   LFunction_ne_zero_of_half_lt_re : DirichletLNonvanishingRightOfHalf
   LFunction_eq_zero_re : DirichletLZerosOnLine
   LFunction_eq_zero_re_of_isPrimitive : PrimitiveDirichletLZerosOnLine
   'riemannHypothesis' depends on axioms: [propext, Classical.choice, Quot.sound]
   'riemannZeta_eq_zero_re' depends on axioms: [propext, Classical.choice, Quot.sound]
   'LFunction_ne_zero_of_half_lt_re' depends on axioms: [propext, Classical.choice, Quot.sound]
   'LFunction_eq_zero_re' depends on axioms: [propext, Classical.choice, Quot.sound]
   'LFunction_eq_zero_re_of_isPrimitive' depends on axioms: [propext, Classical.choice, Quot.sound]
   ```
3. **`con-ron --verified --olean --jobs=16 -- Main`:** Independently re-verified all **2,660,201** declarations in **32m 06.90s** (`22,239.21s` user + `508.54s` sys, `1180%` CPU, peak RSS `18,723,384 KB`, exit status `0`).

### 6. Semantic Audit & Proof Walkthrough
* Audited Mathlib's definitions of `riemannZeta`, `RiemannHypothesis`, `DirichletCharacter`, `conductor`, `IsPrimitive`, and `DirichletCharacter.LFunction` at commit `0df444a3`, confirming uniqueness via the Identity Theorem (holomorphicity on $\mathbb{C}\setminus\{1\}$ and agreement with the classical Dirichlet series on $\operatorname{Re}(s) > 1$).
* Wrote a self-contained human-readable mathematical exposition of the proof in [PROOF_EXPLAINED.md](PROOF_EXPLAINED.md).

---

## Included Artifacts
* [docs/README.md](docs/README.md) — Documentation hub and quick navigation index
* [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — Lake targets, subsystem breakdown, import closures, and proof assembly graph
* [docs/REPRODUCING.md](docs/REPRODUCING.md) — Reproducible Windows + WSL2 setup, `.setup.json` reaper guide, and no-`sudo` `con-ron` build
* [docs/TRUST_AUDIT.md](docs/TRUST_AUDIT.md) — Full 4-layer trust model, inspected metaprogramming/option audit, and Mathlib semantic checks
* [PROOF_EXPLAINED.md](PROOF_EXPLAINED.md) — Detailed human-readable walkthrough of the proof
* [verification/audit_repo.py](verification/audit_repo.py) — Portable static source & transitive import-closure scanner
* [verification/Check.lean](verification/Check.lean) — Statement type-check and `#print axioms` target file
* [verification/reap_setup_json.py](verification/reap_setup_json.py) — Safe `.setup.json` reaper & resource monitor
* [verification/run_full_verify.sh](verification/run_full_verify.sh) — End-to-end 3-stage verification runner
* [verification/lean-cc.sh](verification/lean-cc.sh) — Linker wrapper using Lean's bundled `clang`/`ld.lld`/`glibc`
* [verification/logs/build_summary.txt](verification/logs/build_summary.txt) — Build counts, final jobs, `/usr/bin/time -v` metrics, and reaper summary
* [verification/logs/axioms.log](verification/logs/axioms.log) — Verbatim `#print axioms` output
* [verification/logs/con_ron.log](verification/logs/con_ron.log) — Verbatim `con-ron --verified` output and timing
