# Reproducible Verification & Operations Guide

Building and independently verifying all **175,187** Lean 4 modules in this repository requires careful attention to memory limits, Windows/NTFS vs. WSL2 ext4 filesystem performance, and Lake's `.setup.json` artifact explosion. This guide documents the exact setup, scripts, and operational fixes used for the verified run in [VERIFICATION.md](../VERIFICATION.md).

---

## 1. Hardware Requirements & Observed Resource Profile

### Verified Host Configuration
* **CPU:** Intel Core i9-12900 (16 physical cores / 24 logical processors)
* **RAM:** 128 GB physical host RAM (WSL2 allocated `96GB` RAM + `32GB` swap)
* **OS:** Windows 11 Pro running WSL2 `Ubuntu-26.04` (WSL 3.0.5.0)
* **Storage:** 952 GB NVMe SSD (`C:`), with sparse VHDX enabled on `Ubuntu-26.04`

### Actual Observed Consumption (`JOBS=16`)

| Stage | Wall Clock | CPU Time / Utilization | Peak RSS | Disk Footprint |
|---|---:|---|---:|---|
| **Static Audit (`audit_repo.py`)** | `8m 34s` | Multi-process Python 3 | — | Negligible |
| **1. `lake build Main` (`183,893` jobs)** | `45h 58m 37s` | `2,635,099.75s` user + `416,538.41s` sys (~`847.7` CPU-hrs, `1843%` CPU) | **53.7 GiB** (`56,333,448` KB) | `.lake/build` = **98 GiB** *(after reaping `1,005.42 GiB` of `.setup.json`)* |
| **2. `lake env lean verification/Check.lean`** | ~`2m 29s` *(incl. final reap)* | Single Lean process | — | — |
| **3. `con-ron --verified --olean --jobs=16`** | `32m 06.90s` | `22,239.21s` user + `508.54s` sys (`1180%` CPU) | **17.9 GiB** (`18,723,384` KB) | Reads compiled `.olean`s |
| **Total Pipeline** | **`46h 33m 13s`** | — | **53.7 GiB** | **~100–120 GiB** net *(with reaper)* |

> **Scaling `JOBS`:** Peak RSS during `lake build Main` was **53.7 GiB** at `JOBS=16` (`LEAN_NUM_THREADS=16`). If you have 64 GB RAM (instead of 96–128 GB), lower `JOBS=8` or `JOBS=10` to avoid swap thrashing.

---

## 2. Step-by-Step Windows + WSL2 Setup

### Step 2.1: Configure `%USERPROFILE%\.wslconfig`
Create or update `C:\Users\<user>\.wslconfig`:

```ini
[wsl2]
memory=96GB
swap=32GB

[experimental]
autoMemoryReclaim=gradual
```

> **WSL Version Note:** On WSL 3.0.5.0, placing `autoMemoryReclaim=gradual` inside `[wsl2]` emits `Unknown key 'wsl2.autoMemoryReclaim'`. It must live under `[experimental]`.

Restart WSL (`wsl --shutdown`) so limits apply.

### Step 2.2: Enable Sparse VHDX on WSL2
Because `.setup.json` creation and reaping writes and deletes **~1 TB** of temporary JSON during the build, enable sparse VHDX reclamation so NTFS frees reclaimed ext4 blocks back to Windows immediately:

```powershell
wsl --manage Ubuntu-26.04 --set-sparse true
```

### Step 2.3: Clone on Native ext4 (and Enable Long Paths on Windows)
On Windows (for static audits or local inspection of this repo), enable long path support before cloning:

```powershell
git config --global core.longpaths true
```

For the full Linux build in WSL2, **do not build on `/mnt/c/...`** (9P filesystem translation across 175,187 files is drastically slower than native ext4). Clone directly inside ext4 at `~/rh`:

```bash
git clone https://github.com/CocoSgt/riemann-hypothesis-lean.git ~/rh
cd ~/rh
git checkout 7cbf7a0c32fca1badf05931879a37c3f8a2b03b4
```

### Step 2.4: Install `elan`, Pull Mathlib Cache, and Run Smoke Build
Inside `Ubuntu-26.04`:

```bash
curl https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -sSf | sh -s -- -y --default-toolchain none
. "$HOME/.elan/env"

cd ~/rh
elan show          # triggers install of leanprover/lean4:v4.33.1 via lean-toolchain
lake exe cache get # fetches 8,690 prebuilt Mathlib cache files
lake build Statements
```

On our WSL2 setup, `lake build Statements` completed `8,706/8,706` jobs in `2.4s` (`/usr/bin/time` wall clock `6.03s`, peak RSS `7,199,356` KB).

> **Toolchain Gotcha:** Because `elan` was installed with `--default-toolchain none`, commands like `lean --print-libdir` fail with `no default toolchain configured` if executed outside `~/rh`. Always `cd ~/rh` (where `lean-toolchain` resides) before invoking `lean` or `lake`.

---

## 3. Solving Lake's `.setup.json` Disk Trap (`reap_setup_json.py`)

### Why Unmanaged Builds Overflow 1 TB Disks
During the initial `Statements` smoke test, `Statements.setup.json` alone measured **7.7 MB** on Windows (**5.3 MB** on Linux `~/rh`), embedding `8,690` transitive `importArts` entries. Sampling `500` random project modules showed **78.4%** directly `import Mathlib`.

Inspecting Lake `v4.33.1` (`Lake/Build/Actions.lean:54` and `Lake/Build/Module.lean:635-647`, `877-888`) confirmed:
1. Lake writes a full transitive `.lake/build/ir/**/*.setup.json` for every compiled module.
2. Lake never deletes `.setup.json` files once compilation succeeds.
3. Lake does **not** include `.setup.json` in `Module.computeArtifacts` for incremental cache validation.

Across `175,187` modules at ~5.7 MB average, un-reaped `.setup.json` files would consume **>1 TB** of disk space (`1,005.42 GiB` observed in our run).

### Race-Safe Deletion Logic (`verification/reap_setup_json.py`)
[verification/reap_setup_json.py](../verification/reap_setup_json.py) polls `.lake/build/ir/` every `--interval` seconds and deletes a `<Module>.setup.json` **only when all three checks pass**:

1. Both `<Module>.olean` and `<Module>.trace` exist under `.lake/build/lib/lean/`.
2. `trace.st_mtime_ns >= setup.st_mtime_ns` (confirming the module build finished cleanly after `.setup.json` was written).
3. `(now - trace.st_mtime) >= min_age` (default `3.0` seconds grace window against concurrent filesystem readers).

Before launching the 46-hour build, we verified on `Statements` that reaping `Statements.setup.json` leaves a subsequent `lake build Statements` as an instant cached no-op without regenerating `.setup.json`.

### CLI Flags for `reap_setup_json.py`

| Flag | Default | Description |
|---|---|---|
| `--repo` | `~/rh` | Path to the Lean repository root |
| `--interval` | `5.0` | Seconds between sweep passes |
| `--min-age` | `3.0` | Minimum age (seconds) after `.trace` mtime before deleting `.setup.json` |
| `--report-interval` | `60.0` | Seconds between telemetry log lines in `progress.log` |
| `--log` | `~/rh-verify/progress.log` | Path to the appended progress/resource log |
| `--once` | `False` | Run a single sweep (e.g. final `--min-age 0` cleanup) and exit |

---

## 4. Building `con-ron` Without `sudo` or System `gcc`

To independently re-check all exported kernel terms, we build [`leanprover/con-ron`](https://github.com/leanprover/con-ron) at commit `de06320fcdce1ee999bb7a751725e5840d54c3fe` with Rust `1.100.0` (`0ef1bc386`).

### Patching Stack Size (`STACK_BYTES`)
Deep proof DAGs in `Main` overflow `con-ron`'s default `1 GiB` (`1 << 30`) worker stack. Before compiling, patch `crates/con-ron/src/driver.rs` to raise `STACK_BYTES` from `1 << 30` to **`1 << 34`** (`16 GiB` virtual reservation per thread stack; OS pages are only committed as touched).

### Linking via Lean's Bundled Toolchain (`verification/lean-cc.sh`)
In minimal WSL environments lacking `sudo`, `gcc`, or `libc6-dev`, default `con-ron` C dependencies (`mimalloc`) and standard `-lgcc` / `-lgcc_s` linker flags fail. We work around both cleanly without root privileges:

1. Disable C-compiled allocators with `--locked --no-default-features` (using pure Rust `std` + glibc `malloc`).
2. Route Cargo's linker through [verification/lean-cc.sh](../verification/lean-cc.sh), which strips `-lgcc`, `-lgcc_s`, `-lgcc_eh`, and `-lutil` and invokes Lean's bundled `clang` + `ld.lld` against `--sysroot "$TC"`, `$TC/lib/glibc`, static `libunwind`, and `libclang_rt.builtins.a`.

> **Portability Note:** [verification/lean-cc.sh](../verification/lean-cc.sh) currently sets `TC="/home/nkostov/.elan/toolchains/leanprover--lean4---v4.33.1"`. Update `TC` to `TC="${HOME}/.elan/toolchains/leanprover--lean4---v4.33.1"` (or your local path) before running under a different Linux username.

```bash
# Inside WSL2, after installing Rust 1.100.0 and cloning con-ron into ~/rh-verify/con-ron:
cd ~/rh-verify/con-ron
chmod +x ~/rh-verify/lean-cc.sh
CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER="$HOME/rh-verify/lean-cc.sh" \
  cargo build --release --locked --no-default-features
```

### Recommended Smoke Tests Before `Main`

```bash
cd ~/rh
CON_RON="$HOME/rh-verify/con-ron/target/release/con-ron"
"$CON_RON" --verified --olean --jobs=16 --search-path="$(lake env printenv LEAN_PATH)" -- Init
# Expected: con-ron: accepted 63936 declarations (--verified)

"$CON_RON" --verified --olean --jobs=16 --search-path="$(lake env printenv LEAN_PATH)" -- Statements
# Expected: con-ron: accepted 750226 declarations (--verified)
```

---

## 5. Running & Monitoring the Full 3-Stage Pipeline

Stage your verification directory `VDIR=~/rh-verify` by copying the scripts from `verification/` into `~/rh-verify` (`audit_repo.py`, `Check.lean`, `reap_setup_json.py`, `run_full_verify.sh`, `lean-cc.sh`) and ensuring `con-ron` is compiled at `~/rh-verify/con-ron/target/release/con-ron`.

### Step 5.1: Optional Static Source Audit

```bash
python3 "$HOME/rh-verify/audit_repo.py" \
  --repo "$HOME/rh" \
  --out "$HOME/rh-verify/audit_report.json" \
  --workers 16
```

### Step 5.2: Launch Unattended in `tmux`
[verification/run_full_verify.sh](../verification/run_full_verify.sh) orchestrates:
1. Background `.setup.json` reaper (`reap_setup_json.py`) with `trap cleanup EXIT INT TERM`
2. `LEAN_NUM_THREADS="$JOBS" /usr/bin/time -v lake build Main`
3. Final synchronous `--once --min-age 0` `.setup.json` reap
4. `lake env lean "$VDIR/Check.lean"` + automated Python assertion verifying zero `sorryAx` and exclusively `[propext, Classical.choice, Quot.sound]` across all 5 theorems
5. `/usr/bin/time -v "$CON_RON" --verified --olean --jobs="$JOBS" --search-path="$(lake env printenv LEAN_PATH)" -- Main`

Run inside `tmux`:

```bash
tmux new-session -d -s rh-verify "JOBS=16 bash $HOME/rh-verify/run_full_verify.sh"
```

Environment variables respected by `run_full_verify.sh`:
* `JOBS` (default `16`) — passed as `LEAN_NUM_THREADS` and `con-ron --jobs`
* `REPO` (`$HOME/rh`) — Lean workspace path
* `VDIR` (`$HOME/rh-verify`) — verification scripts & output log directory

### Step 5.3: Monitoring Live Progress

```bash
# Watch olean count (out of 175,187), reaped GB, RAM/swap, and NTFS C: free space:
tail -f ~/rh-verify/progress.log

# Watch raw Lake build output (or attach to tmux: tmux attach -t rh-verify):
tail -f ~/rh-verify/build.log
```

Captured outputs from our completed run are preserved in:
* [verification/logs/build_summary.txt](../verification/logs/build_summary.txt)
* [verification/logs/axioms.log](../verification/logs/axioms.log)
* [verification/logs/con_ron.log](../verification/logs/con_ron.log)

---

## 6. Verification Directory Reference

| File | Purpose |
|---|---|
| [verification/audit_repo.py](../verification/audit_repo.py) | Dual raw/comment-stripped pattern scanner & BFS transitive import-closure analyzer (`--repo`, `--out`, `--workers`) |
| [verification/Check.lean](../verification/Check.lean) | Prints `RiemannHypothesis`, `#check`s types, and runs `#print axioms` on all 5 theorems in `src/Main.lean` |
| [verification/reap_setup_json.py](../verification/reap_setup_json.py) | Deletes completed `.setup.json` files once `.olean`/`.trace` exist and logs RAM/swap/disk stats |
| [verification/run_full_verify.sh](../verification/run_full_verify.sh) | End-to-end 3-stage pipeline runner (`lake build Main` → `Check.lean` → `con-ron --verified`) |
| [verification/lean-cc.sh](../verification/lean-cc.sh) | Rootless linker wrapper driving Lean's `clang`/`ld.lld`/`glibc` for building Rust `con-ron` |

---

## 7. Troubleshooting & Windows/WSL2 Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `bash: line 1: $'\357\273\277'set: command not found` or `$'\r'` errors when piping from PowerShell | PowerShell adds UTF-8 BOM and `\r\n` CRLF endings | Strip BOM + CR inside WSL: `... \| wsl.exe -d Ubuntu-26.04 -- bash -c "sed '1s/^\xef\xbb\xbf//' \| tr -d '\r' \| bash -s"` |
| PowerShell 5.1 parser error on `&&` | Windows PowerShell 5.1 does not support `&&` | Use `;` and check `$LASTEXITCODE` explicitly |
| `Unknown key 'wsl2.autoMemoryReclaim'` | Key placed under `[wsl2]` on WSL 3.0.5.0 | Move `autoMemoryReclaim=gradual` under `[experimental]` in `.wslconfig` |
| `con-ron` panics with stack overflow on `Main` | Default `STACK_BYTES = 1 << 30` is too small for deep DAGs | Patch `STACK_BYTES` to `1 << 34` in `crates/con-ron/src/driver.rs` |
| `lean --print-libdir` fails with `no default toolchain` | `elan` initialized with `--default-toolchain none` | Run inside `~/rh` so `lean-toolchain` is picked up |
| NTFS `C:` stays bloated after deleting files in WSL | Non-sparse VHDX does not shrink automatically | Enable `--set-sparse true` or run `Optimize-VHD` / `compact vdisk` after `wsl --shutdown` |

### Post-Build Cleanup
After verification completes, `.lake/build` occupies **~98 GiB** inside `~/rh`. If you only want to retain logs and source, delete `~/rh/.lake/build` (or compact the WSL2 VHDX with `wsl --shutdown` first if sparse trim has not reclaimed all extents).
