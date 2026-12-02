# Trust Base, Static Audit & Semantic Verification Reference

To establish that a 17.37-million-line Lean 4 proof genuinely establishes the classical **Riemann Hypothesis** and **Dirichlet Generalized Riemann Hypothesis** without hidden axioms, kernel bypasses, or non-standard definitions, we verified four independent layers:

```mermaid
flowchart LR
    L1["1. Static Source Audit (audit_repo.py)"] --> L2["2. Lean Kernel Build & Axiom Check (lake build Main + Check.lean)"]
    L2 --> L3["3. Independent Rust Kernel Replay (con-ron --verified)"]
    L3 --> L4["4. Semantic Audit of Mathlib 0df444a3 Definitions"]
```

---

## Remaining Trusted Computing Base (TCB)

After passing all four layers, trusting the final theorems requires trusting **only**:
1. The soundness of Lean 4's dependent type theory kernel (`leanprover/lean4:v4.33.1`) **independently corroborated** by Rust `con-ron --verified` (`de06320f`), so a soundness bug in one kernel alone is insufficient unless shared by both independent checkers.
2. The standard mathematical axioms `[propext, Classical.choice, Quot.sound]`.
3. Mathlib `0df444a3`'s definitions of `riemannZeta`, `RiemannHypothesis`, `DirichletCharacter`, `conductor`, `IsPrimitive`, and `DirichletCharacter.LFunction`, audited in Layer 4 below.
4. Correctness of standard hardware, OS, and filesystem execution.

---

## Layer 1: Static Source Audit (`verification/audit_repo.py`)

[verification/audit_repo.py](../verification/audit_repo.py) runs a comment-aware Lean 4 lexer (`--` line comments and nested `/- ... -/` block comments, with optional string-literal masking) and a full BFS import-closure resolver across every `.lean` file in `src/`.

### CLI Usage

```bash
python3 verification/audit_repo.py \
  --repo /path/to/riemann-hypothesis-lean \
  --out audit_report.json \
  --workers 16
```

### Escape-Hatch & Metaprogramming Scan Results

All **175,187** files (**17,374,215** lines) in `src/` are transitively imported by `Main` (see [ARCHITECTURE.md](./ARCHITECTURE.md#4-transitive-import-closure)). Both raw text and comment-stripped, string-masked code produced identical non-zero sets:

| Pattern / Construct | Files Matching | Total Occurrences | Status / Inspection Outcome |
|---|---:|---:|---|
| `sorry` / `admit` / `sorryAx` | **0** | **0** | Clean |
| `axiom` (declarations & bare word) | **0** | **0** | Clean |
| `native_decide` | **0** | **0** | Clean |
| `unsafe` / `implemented_by` | **0** | **0** | Clean |
| `@[extern]` / `extern` | **0** | **0** | Clean |
| `opaque` (declarations & bare word) | **0** | **0** | Clean |
| `addAndCompile` / `setEnv` / `Env.add` | **0** | **0** | Clean |
| `initialize` / `builtin_initialize` | **0** | **0** | Clean |
| `syntax` / `declare_syntax_cat` | **0** | **0** | Clean |
| `addDecl` | **1** | **2** | Inspected — kernel-checked helper (`CutCptCopy.lean`) |
| `modifyEnv` | **5** | **5** | Inspected — `nameDenyListExt` only (`BuildAid/D1`–`D5`) |
| `elab` / `elab_rules` | **3** | **4** | Inspected — tactic/command shorthands |
| `macro` / `macro_rules` | **64** | **87** | Local/scoped syntax shorthands |

### Manual Inspection of Every Non-Zero Metaprogramming Item

1. **`addDecl` (1 file, 2 calls):**
   [src/Formalism/HermitianCurvature/HermitianCurvatureProofs/CutCptCopy.lean](../src/Formalism/HermitianCurvature/HermitianCurvatureProofs/CutCptCopy.lean#L68-L89) defines `copyAll` and `elab "cpt_copy_thms"`. It duplicates existing `.defnInfo` and `.thmInfo` declarations under renamed constants via `Lean.addDecl`. Every declaration added via `Lean.addDecl` passes through Lean's kernel type-checker and proof checker (and is re-checked independently by `con-ron`).
2. **`modifyEnv` (5 files, 5 calls):**
   `src/BuildAid/D1.lean` through `D5.lean` (e.g., [src/BuildAid/D1.lean](../src/BuildAid/D1.lean#L4)) each contain a single `run_cmd Lean.modifyEnv fun env => Lean.LibrarySuggestions.nameDenyListExt.addEntry env ...` registering namespaces in Lean's library-suggestions deny list. Zero axioms or kernel constants are touched.
3. **`elab` (3 files, 4 declarations):**
   * [CutCptCopy.lean](../src/Formalism/HermitianCurvature/HermitianCurvatureProofs/CutCptCopy.lean#L87): `elab "cpt_copy_thms"` (command calling `copyAll false`).
   * [src/Formalism/LocalToGlobal/IndefiniteReal/HeckeNonvanishing/Imports.lean](../src/Formalism/LocalToGlobal/IndefiniteReal/HeckeNonvanishing/Imports.lean#L5): `elab "kexactB" e:term : tactic`, elaborating and assigning `e` to the current goal (kernel-checked on assignment/closing).
   * [src/Formalism/LocalToGlobal/NumberFieldFamilies/OwnStruct.lean](../src/Formalism/LocalToGlobal/NumberFieldFamilies/OwnStruct.lean#L53-L64): `elab "kcopy"` (tactic) and `elab "#kcopy_probe"` (diagnostic command) performing structure-field eta reconstruction.

### Option Overrides (`set_option`) Inventory

Across the transitive closure of `Main`, the top `set_option` directives are purely resource, linter, or elaboration-tuning settings:

| Option | Occurrences in `Main` Closure | Purpose |
|---|---:|---|
| `maxHeartbeats` | 57,555 | Per-command/section deterministic elaboration budget |
| `autoImplicit` | 11,203 | Explicit `false` guard |
| `maxSynthPendingDepth` | 7,478 | Typeclass synthesis depth limit |
| `synthInstance.maxHeartbeats` | 7,380 | Typeclass search heartbeat budget |
| `backward.isDefEq.respectTransparency` | 1,879 | Definitional-equality transparency behavior |
| `linter.unusedSectionVars` | 874 | Linter suppression |
| `linter.unusedVariables` | 503 | Linter suppression |
| `linter.unusedSimpArgs` | 272 | Linter suppression |
| `genSizeOfSpec` / `genInjectivity` | 181 / 179 | Structural equation/sizeOf generation flags |
| `linter.style.haveILetI` | 122 | Style linter suppression |
| `backward.isDefEq.respectTransparency.types` | 87 | Elaborator type-unification flag |
| `synthInstance.maxSize` | 51 | Typeclass search instance size bound |
| `linter.dupNamespace` / `linter.overlappingInstances` | 46 / 40 | Linter suppressions |

Audited special options:
* **`debug.skipKernelTC`, `sorryAsWarning`:** **0** occurrences anywhere in the repository.
* **`set_option maxHeartbeats 0` (4 files):**
  1. `src/Development/WeilBound/CoreStatements/PublishedTheorems/PoitouTateDuality/PtfsShaFinal.lean` (line 26)
  2. `src/Formalism/HermitianCurvature/HermitianCurvatureProofs/CutMainCpt.lean` (line 944)
  3. `src/Formalism/SharpRestriction/LevelLetterCocycles/UniformizerClauseOfAdmitted.lean` (line 48)
  4. `src/Formalism/SharpRestriction/LevelLetterCocycles/UniformizerClauseOfAdmittedAlt.lean` (line 51)
  *(Note: `Admitted` in the last two filenames refers to a mathematical "admitted" predicate, not Lean's `admit` tactic.)*
* **`set_option allowUnsafeReducibility true` (37 occurrences across 33 files):** Relaxes elaborator reducibility hints during tactic/typeclass unification; it does not introduce unsafe terms or bypass kernel type-checking.
* **`set_option Elab.async false` (1 occurrence):** `src/Development/AutomorphicArithmetic/AutomorphicVarieties/ModularityArgument/LinkedUnramifiedChains/TeichmullerParts/SubalgebraIntegrality/Decomp.lean` (line 167), disabling asynchronous elaboration on a single declaration.

---

## Layer 2: Kernel Type-Checking & Axiom Audit

In addition to compiling `Main` (`183,893/183,893` jobs, `0` errors, `0` failed jobs, `0` `sorry` warnings in [verification/logs/build_summary.txt](../verification/logs/build_summary.txt)), [verification/Check.lean](../verification/Check.lean) prints `RiemannHypothesis`, checks all 5 theorem types in [src/Main.lean](../src/Main.lean), and runs `#print axioms`.

Verbatim output in [verification/logs/axioms.log](../verification/logs/axioms.log):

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

Every theorem depends exclusively on Lean 4's three standard constructive/classical foundation axioms:
* `propext` (propositional extensionality)
* `Classical.choice` (axiom of choice)
* `Quot.sound` (quotient soundness)

No `sorryAx`, `Lean.ofReduceBool`, `Lean.trustCompiler`, or custom `axiom` appears anywhere in the dependency cone.

---

## Layer 3: Independent Rust Kernel Replay (`con-ron --verified`)

To eliminate single-implementation bias in Lean's C++ kernel, we replayed every compiled `.olean` environment from `Init` through `Mathlib` to `Main` using an independent type-checker written in Rust: [`leanprover/con-ron`](https://github.com/leanprover/con-ron) at commit `de06320fcdce1ee999bb7a751725e5840d54c3fe` (with `STACK_BYTES` raised from `1 << 30` to `1 << 34`).

From [verification/logs/con_ron.log](../verification/logs/con_ron.log):

* **Command mode:** `con-ron --verified --olean --jobs=16 --search-path=... -- Main`
* **Result:** `con-ron: accepted 2660201 declarations (--verified)`
* **Elapsed wall time:** `32m 06.90s` (`22,239.21s` user, `508.54s` sys, `1180%` CPU)
* **Peak RSS:** `17.9 GiB` (`18,723,384` KB)
* **Exit status:** `0`

In `--verified` mode, `con-ron` re-checks the types, universes, inductive rules, and proof terms of all `2,660,201` declarations loaded in `Main`'s transitive closure.

---

## Layer 4: Semantic Audit of Target Definitions (`Mathlib 0df444a3`)

Even an axiom-free formal proof is vacuous if the statement definitions do not match standard mathematics. Because [src/Statements.lean](../src/Statements.lean) imports **only** `Mathlib`, semantic faithfulness reduces cleanly to verifying `Statements.lean`, `Main.lean`, and Mathlib commit `0df444a360eaa60ab8c11dca51a86af692955474`.

### Target Statements (`src/Statements.lean` & `src/Main.lean`)

From [src/Statements.lean](../src/Statements.lean):

```lean
def RiemannZetaZerosOnLine : Prop :=
  ∀ s : ℂ, riemannZeta s = 0 → (¬∃ n : ℕ, s = -2 * ((n : ℂ) + 1)) → s ≠ 1 → s.re = 1 / 2

def DirichletLNonvanishingRightOfHalf : Prop :=
  ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
    1 / 2 < s.re → (χ ≠ 1 ∨ s ≠ 1) → DirichletCharacter.LFunction χ s ≠ 0

def DirichletLZerosOnLine : Prop :=
  ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
    0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2

def PrimitiveDirichletLZerosOnLine : Prop :=
  ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N), χ.IsPrimitive →
    ∀ s : ℂ, 0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2
```

From [src/Main.lean](../src/Main.lean):

```lean
theorem riemannHypothesis : RiemannHypothesis := rhOfAll
theorem riemannZeta_eq_zero_re : RiemannZetaZerosOnLine := rhOfAll
theorem LFunction_ne_zero_of_half_lt_re : DirichletLNonvanishingRightOfHalf := allChi
theorem LFunction_eq_zero_re : DirichletLZerosOnLine := claimAll.2.1
theorem LFunction_eq_zero_re_of_isPrimitive : PrimitiveDirichletLZerosOnLine := critAll
```

### Mathlib `0df444a3` Semantic Checks

Auditing the pinned Mathlib sources at commit `0df444a3` confirms:

1. **`RiemannHypothesis` (`Mathlib/.../RiemannZeta.lean#L185-L186`):** Quantifies over `∀ (s : ℂ)`, excluding precisely the trivial zeros `s = -2 * (↑n + 1)` (`n : ℕ`) and the pole `s = 1`, asserting `s.re = 1 / 2`. `RiemannZetaZerosOnLine` is definitionally identical.
2. **Uniqueness of `riemannZeta` (Identity Theorem):** Mathlib proves `differentiableAt_riemannZeta` (holomorphic on $\mathbb{C}\setminus\{1\}$), `zeta_eq_tsum_one_div_nat_add_one_cpow` (agreement with $\sum_{n \ge 1} n^{-s}$ for $\operatorname{Re}(s) > 1$), `riemannZeta_zero` ($\zeta(0) = -1/2$), and `riemannZeta_residue_one` (simple pole of residue $1$ at $s = 1$). By analytic continuation on the connected domain $\mathbb{C}\setminus\{1\}$, `riemannZeta` is **uniquely** pinned to the classical Riemann zeta function.
3. **`DirichletCharacter`, `conductor`, and `IsPrimitive` (`DirichletCharacter/Basic.lean`, `MulChar/Basic.lean`):** `DirichletCharacter ℂ N` is `MulChar (ZMod N) ℂ`, returning $0$ on non-units modulo $N$ and multiplicative on $(\mathbb{Z}/N\mathbb{Z})^\times$; `IsPrimitive` characterizes characters whose conductor equals $N$.
4. **`DirichletCharacter.LFunction` (`DirichletContinuation.lean`, `ZMod.lean`, `LSeries/Basic.lean`):** Constructed via Hurwitz zeta analytic continuation, holomorphic everywhere for $\chi \neq 1$ (and on $\mathbb{C}\setminus\{1\}$ for $\chi = 1$), and proven equal to $\sum_{n \ge 1} \chi(n) n^{-s}$ for $\operatorname{Re}(s) > 1$, likewise uniquely determined by the Identity Theorem.
