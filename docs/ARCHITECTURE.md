# Codebase & Proof Architecture

This document maps the Lake build configuration, directory hierarchy, module scale, transitive import closure, and top-level proof assembly of the formalization in `src/`. For the step-by-step mathematical argument itself, see [PROOF_EXPLAINED.md](../PROOF_EXPLAINED.md).

---

## 1. Lake Build Configuration

Defined in [lakefile.toml](../lakefile.toml) and [lean-toolchain](../lean-toolchain):

* **Package Name:** `tree`
* **Source Root:** `srcDir = "src"`
* **Lean Toolchain:** `leanprover/lean4:v4.33.1` (`Lake version 5.0.0-src+819816b`)
* **Pinned Dependency:** `mathlib4` at commit `0df444a360eaa60ab8c11dca51a86af692955474` (`8,690` prebuilt cache files fetched via `lake exe cache get`)
* **Thread Stack Flag:** `moreLeanArgs = ["--tstack=400000"]`
* **Global `[leanOptions]`:**
  * `autoImplicit = false`
  * `relaxedAutoImplicit = false`
  * `maxSynthPendingDepth = 3`
  * `pp.unicode.fun = true`
  * `maxHeartbeats = 4000000`
* **Default Targets (11 `[[lean_lib]]` entries):**
  `BuildAid`, `CompanionTheory`, `Development`, `Formalism`, `GroundTheory`, `GroundTheoryFields`, `Lemmata`, `PositivityTheory`, `ReciprocityTheory`, `Supplements`, `Main`

### Library Targets in `lakefile.toml`

| `lean_lib` Target | Globs / Roots | Special Options |
|---|---|---|
| `BuildAid` | `BuildAid.+` | — |
| `CompanionTheory` | `CompanionTheory.+` | — |
| `Development` | `Development.+` | — |
| `Formalism` | `Formalism.+` | — |
| `GroundTheory` | 10 `GroundTheory.*.+` globs (`ArithmeticGeometry`, `AutomorphicForms`, `Brauer`, `FunctionField`, `HeightsAndTheta`, `IdeleRoots`, `PAdicHodge`, `PowerSubgroups`, `ProfiniteCohomology`, `TateCohomology`) | — |
| `GroundTheoryFields` | `GroundTheory.LocalFields.+`, `GroundTheory.GlobalFields.+` | `synthInstance.maxHeartbeats = 400000` |
| `Lemmata` | `Lemmata.+` | — |
| `PositivityTheory` | `PositivityTheory.+` | — |
| `ReciprocityTheory` | `ReciprocityTheory.+` | — |
| `Supplements` | `Supplements.+` | — |
| `Main` | `roots = ["Statements", "Main"]` | — |

---

## 2. Top-Level Scale Breakdown

Measured directly across all `.lean` files under `src/` by [verification/audit_repo.py](../verification/audit_repo.py):

| Top-Level Entry | `.lean` Files | Total Lines | Share of Files | Role |
|---|---:|---:|---:|---|
| `src/Development/` | 141,928 | 12,232,663 | 81.02% | Deep foundational developments (abelian varieties, automorphic arithmetic/spectrum, Weil bound, étale cohomology, resolution of singularities) and main theorem assembly |
| `src/Formalism/` | 18,254 | 3,200,748 | 10.42% | Core analytic, local-to-global, period-integral, sharp-restriction, curvature, and zero-free reduction machinery |
| `src/GroundTheory/` | 8,507 | 1,119,138 | 4.86% | Heights & theta functions, automorphic forms, local/global fields, profinite & Tate cohomology, $p$-adic Hodge theory |
| `src/ReciprocityTheory/` | 3,845 | 563,016 | 2.19% | Reductive groups, $L^2$ $\bar\partial$-estimates, class field theory, Chebotarev, semistable reduction, dual lattices |
| `src/CompanionTheory/` | 2,027 | 194,218 | 1.16% | Spectral geometry, real groups, Harish-Chandra modules, companion automorphic & thickening estimates |
| `src/PositivityTheory/` | 449 | 55,130 | 0.26% | Positivity and automorphic representation inputs |
| `src/Lemmata/` | 167 | 9,232 | 0.10% | Standalone atomic helper lemmas |
| `src/BuildAid/` | 5 | 20 | < 0.01% | Library-suggestion namespace deny-list helpers (`D1.lean`–`D5.lean`) |
| `src/Supplements/` | 3 | 22 | < 0.01% | Kernel bridge modules re-exporting final theorems (`MainTheorems`, `MainTheoremsCritical`, `MainTheoremsAll`) |
| `src/Statements.lean` | 1 | 16 | < 0.01% | Clean statement propositions importing only `Mathlib` |
| `src/Main.lean` | 1 | 12 | < 0.01% | Top-level entry module proving the 5 final theorems |
| **Total** | **175,187** | **17,374,215** | **100.00%** | Entire codebase transitively imported by `Main` |

---

## 3. Subsystem Map (Depth-2 Breakdown)

### `src/Development/` (`141,928` files)

| Subdirectory | Files | Summary of Role |
|---|---:|---|
| `AbelianVarietyTheory` | 99,187 | Abelian varieties, CM theory, Serre–Tate reduction, torsion/Lefschetz fixed-point correspondences |
| `AutomorphicArithmetic` | 18,431 | Automorphic varieties, modularity/automorphy lifting, threshold Sha/Selmer bounds, theta lifts, character boxes, and `MainConclusion` |
| `AutomorphicSpectrum` | 15,147 | Spectral decomposition, Siegel/cusp-form bounds, and representation-theoretic inputs |
| `WeilBound` | 7,051 | Poitou–Tate duality, exponential/character sum bounds, and published arithmetic inputs |
| `EtaleCohomology` | 1,398 | Étale cohomology infrastructure |
| `ResolutionOfSingularities` | 499 | Characteristic-zero resolution of singularities for toroidal compactifications |
| `DiscreteGroups` | 215 | Discrete subgroups and arithmetic lattice theory |

### `src/Formalism/` (`18,254` files across 9 root files and 99 subdirectories)

The largest `Formalism/` modules by file count are:

| Subdirectory | Files | Subdirectory | Files |
|---|---:|---|---:|
| `LocalToGlobal` | 5,501 | `GaussJetBounds` | 90 |
| `PeriodIntegrals` | 4,350 | `SatakeDualWeyl` | 85 |
| `SharpRestriction` | 3,093 | `PadicSubsetSums` | 82 |
| `HermitianCurvature` | 1,922 | `FlagUnipotentLattices` | 77 |
| `GL3MeanSquares` | 440 | `SizeWindowBrackets` | 64 |
| `ThetaLogCoordinates` | 292 | `QuotientMetricDivisors` | 63 |
| `WachLatticeTwists` | 262 | `LandauZeroFreeBounds` | 58 |
| `LocalRingCardinality` | 173 | `CharacterColumnKernels` | 54 |
| `GradedWeylDivisibility` | 103 | `MahlerMeasure` | 54 |
| `PieriBlockIdeals` | 98 | `RealPlaceAnalysis` | 54 |
| `AdmissibleDesigns` | 93 | `EllipticTorsion` | 48 |

Analytic reductions directly in the upper assembly also live in `Formalism/`: `LandauZeroFreeBounds` (58 files), `ZeroFreeRegion` (34 files), `ZetaNonvanishing` (15 files), and `GammaFactorNonvanishing` (2 files).

### `src/GroundTheory/` (`8,507` files across 12 subdirectories)

| Subdirectory | Files | Lake Target | Subdirectory | Files | Lake Target |
|---|---:|---|---|---:|---|
| `HeightsAndTheta` | 6,410 | `GroundTheory` | `LocalFields` | 159 | `GroundTheoryFields` |
| `AutomorphicForms` | 542 | `GroundTheory` | `TateCohomology` | 56 | `GroundTheory` |
| `ProfiniteCohomology` | 450 | `GroundTheory` | `Brauer` | 20 | `GroundTheory` |
| `GlobalFields` | 384 | `GroundTheoryFields` | `PowerSubgroups` | 20 | `GroundTheory` |
| `PAdicHodge` | 226 | `GroundTheory` | `FunctionField` | 12 | `GroundTheory` |
| `ArithmeticGeometry` | 218 | `GroundTheory` | `IdeleRoots` | 10 | `GroundTheory` |

### `src/ReciprocityTheory/` (`3,845` files across 24 subdirectories)

| Subdirectory | Files | Subdirectory | Files |
|---|---:|---|
| `ReductiveGroups` | 2,799 | `Chebotarev` | 47 |
| `L2DbarEstimates` | 227 | `GeometryOfNumbers` | 39 |
| `AnalyticForms` | 192 | `CommutativeAlgebra` | 26 |
| `DualLattices` | 183 | `NeutralLocalFields` | 20 |
| `SemistableReduction` | 119 | `GaloisValuations` | 9 |
| `ClassFieldTheory` | 91 | `ReducedBases` | 9 |
| `GroupCohomology` | 56 | Other 11 directories (`Theta*`, `Hypotheses`, etc.) | 28 |

### `src/CompanionTheory/`, `src/PositivityTheory/`, `src/Lemmata/`, `src/BuildAid/`, `src/Supplements/`

* **`src/CompanionTheory/` (`2,027` files):** `SpectralGeometry` (1,254), `AutomorphicTheory` (457), `RealGroups` (155), `HarishChandraModules` (130), `ThickeningEstimates` (22), `EightfoldTheory` (9).
* **`src/PositivityTheory/` (`449` files):** `AutomorphicForms` (445), `PublishedTheorems` (3), `Representations` (1).
* **`src/Lemmata/` (`167` files):** 167 single-file modules (`FirstBlockLemma*`, `GeneralBFact*`, `MiscLemmas*`, elementary algebraic/analytic helpers).
* **`src/BuildAid/` (`5` files):** `D1.lean`–`D5.lean`, each registering a namespace deny-list entry for Lean's library-suggestions extension.
* **`src/Supplements/Kernels/` (`3` files):** [MainTheorems.lean](../src/Supplements/Kernels/MainTheorems.lean), [MainTheoremsCritical.lean](../src/Supplements/Kernels/MainTheoremsCritical.lean), and [MainTheoremsAll.lean](../src/Supplements/Kernels/MainTheoremsAll.lean).

---

## 4. Transitive Import Closure

From [verification/audit_repo.py](../verification/audit_repo.py), parsing every `import` statement across the repository yields the exact reachability graph below:

| Entry Module | Local Files Reached | Local Lines Reached | External Modules Reached | External Breakdown |
|---|---:|---:|---:|---|
| `Statements` | 1 | 16 | 1 | `Mathlib` (1) |
| `Supplements.Kernels.MainTheorems` | 175,179 | 17,373,901 | 348 | `Mathlib`: 344, `Lean`: 3, `Batteries`: 1 |
| `Supplements.Kernels.MainTheoremsAll` | 175,185 | 17,374,187 | 348 | `Mathlib`: 344, `Lean`: 3, `Batteries`: 1 |
| `Main` | **175,187** | **17,374,215** | **348** | `Mathlib`: 344, `Lean`: 3, `Batteries`: 1 |

Notably:
1. `Statements` imports **only** `Mathlib` and zero project-internal modules, cleanly isolating the theorem definitions from the proof machinery.
2. `Main` transitively imports **100% of all `175,187` `.lean` files** in `src/`.

---

## 5. Proof Assembly Graph

The high-level flow from foundational pillars to the 5 final theorems in [src/Main.lean](../src/Main.lean):

```mermaid
flowchart TD
    Mathlib["Mathlib4 (0df444a3)"] --> Statements["src/Statements.lean"]
    Mathlib --> Foundations["Lower Libraries (Ground, Reciprocity, Companion, Positivity, Lemmata, Development)"]

    Foundations --> Pillar1["Pillar 1: Iterated Theta Lifts, Rallis/Siegel-Weil & Hodge Covolumes"]
    Foundations --> Pillar2["Pillar 2: Schur / Hilbert-Schmidt Near-Orthogonality (LinkS)"]
    Foundations --> Pillar3["Pillar 3: Cyclotomic-CM Selmer / Sha Bounds (VWin -> HypV)"]

    Pillar1 --> DesWin["Bost Frame Slope & Main-Term Cancellation (DesWin.lean)"]
    Pillar2 --> DesWin
    Pillar3 --> DesWin

    DesWin --> Fourier["Galois-Frame Fourier Inversion (LevelGmLeOnFamilyScales.lean)"]
    Fourier --> ZeroFree["Windowed Landau Theorem (ZeroFreeAllOfTopG.lean)"]
    ZeroFree --> MainConc["UpperTheory.FinalTheorems.everyCharacter (MainConclusion.lean)"]

    MainConc --> CritLine["Critical Strip & Line (ClaimStrip.lean, CritLine.lean)"]
    MainConc --> MainThms["src/Supplements/Kernels/MainTheorems.lean"]
    CritLine --> MainThms

    MainThms --> MainCrit["MainTheoremsCritical.lean"]
    MainCrit --> MainAll["MainTheoremsAll.lean"]
    Statements --> MainLean["src/Main.lean (5 Final Theorems)"]
    MainAll --> MainLean
```

---

## 6. Annotated Key Entry-Point Files

| File | Symbol / Responsibility |
|---|---|
| [src/Statements.lean](../src/Statements.lean) | Defines `RiemannZetaZerosOnLine`, `DirichletLNonvanishingRightOfHalf`, `DirichletLZerosOnLine`, and `PrimitiveDirichletLZerosOnLine` using only `Mathlib` |
| [src/Main.lean](../src/Main.lean) | Proves `riemannHypothesis`, `riemannZeta_eq_zero_re`, `LFunction_ne_zero_of_half_lt_re`, `LFunction_eq_zero_re`, and `LFunction_eq_zero_re_of_isPrimitive` |
| [src/Supplements/Kernels/MainTheoremsAll.lean](../src/Supplements/Kernels/MainTheoremsAll.lean) | Pulls in `MainTheoremsCritical` and `CorGKOf` |
| [src/Supplements/Kernels/MainTheoremsCritical.lean](../src/Supplements/Kernels/MainTheoremsCritical.lean) | Bridges `MainTheorems` with small-class-number components |
| [src/Supplements/Kernels/MainTheorems.lean](../src/Supplements/Kernels/MainTheorems.lean) | Proves `allChi`, `rhOfAll`, `critAll`, and `claimAll` from `MainConclusion`, `ClaimStrip`, and `CritLine` |
| [src/Development/AutomorphicArithmetic/CharacterBoxes/MainConclusion.lean](../src/Development/AutomorphicArithmetic/CharacterBoxes/MainConclusion.lean) | Exports `UpperTheory.FinalTheorems.everyCharacter` (Dirichlet half-plane nonvanishing for $\operatorname{Re}(s) > 1/2$) |
| [src/Development/AutomorphicArithmetic/CharacterBoxes/ClaimStrip.lean](../src/Development/AutomorphicArithmetic/CharacterBoxes/ClaimStrip.lean) | Extends half-plane nonvanishing to the full critical strip $0 < \operatorname{Re}(s) < 1$ via functional equation |
| [src/Formalism/GammaFactorNonvanishing/CritLine.lean](../src/Formalism/GammaFactorNonvanishing/CritLine.lean) | Connects `everyCharacter` to `riemannHypothesis` and primitive critical-line theorem `critLine` |
| [src/Development/AutomorphicArithmetic/CharacterBoxes/ZeroFreeAllOfTopG.lean](../src/Development/AutomorphicArithmetic/CharacterBoxes/ZeroFreeAllOfTopG.lean) | Windowed Landau theorem converting smoothed prime-power bounds on $[Y, Y^{3/2}]$ to $\operatorname{Re}(s) > 1/2$ nonvanishing |
| [src/Development/AutomorphicArithmetic/PrimitiveCosets/LevelGmLeOnFamilyScales.lean](../src/Development/AutomorphicArithmetic/PrimitiveCosets/LevelGmLeOnFamilyScales.lean) | Galois-frame Fourier inversion (`ASK - MAIN = De`) yielding prime-power error $\le x^{1/2 + O(\varepsilon)}$ |
| [src/Development/AutomorphicArithmetic/CharacterBoxes/DesWin.lean](../src/Development/AutomorphicArithmetic/CharacterBoxes/DesWin.lean) | Core Bost slope inequality and archimedean/analytic cancellation (`topDesWin`) |
| [src/Development/AutomorphicArithmetic/Foundations/GaloisRepresentations/IntegralStructures/RowSrc.lean](../src/Development/AutomorphicArithmetic/Foundations/GaloisRepresentations/IntegralStructures/RowSrc.lean) | Unconditional proofs of Galois-representation literature inputs (`galoisRepresentations_of_thetaLift`) |
| [src/Development/AutomorphicArithmetic/Foundations/LocalLanglands/LocalCentralUnits/RecTExists.lean](../src/Development/AutomorphicArithmetic/Foundations/LocalLanglands/LocalCentralUnits/RecTExists.lean) | Unconditional proof of local Langlands compatibility (`recTExists`) |
