#!/usr/bin/env python3
"""Safely delete completed .setup.json build artifacts once .olean and .trace exist."""

import argparse
import os
import signal
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path


def read_meminfo():
    info = {}
    try:
        with open("/proc/meminfo", "r", encoding="utf-8") as f:
            for line in f:
                parts = line.split(":", 1)
                if len(parts) == 2:
                    key = parts[0].strip()
                    val_parts = parts[1].strip().split()
                    if val_parts:
                        info[key] = int(val_parts[0])  # KiB
    except OSError:
        pass
    return info


def fs_free_gb(path: Path) -> str:
    try:
        st = os.statvfs(path)
        free_b = st.f_bavail * st.f_frsize
        total_b = st.f_blocks * st.f_frsize
        return f"{free_b / (1024 ** 3):.1f}G/{total_b / (1024 ** 3):.1f}G"
    except OSError:
        return "n/a"


def count_oleans(lib_dir: Path) -> int:
    if not lib_dir.exists():
        return 0
    total = 0
    for _, _, files in os.walk(lib_dir):
        for fn in files:
            if fn.endswith(".olean"):
                total += 1
    return total


def sweep_once(ir_dir: Path, lib_dir: Path, min_age: float) -> tuple[int, int, int]:
    """Delete completed *.setup.json files; return (deleted_count, freed_bytes, remaining_setup)."""
    if not ir_dir.exists():
        return 0, 0, 0
    now = time.time()
    deleted = 0
    freed = 0
    remaining = 0
    suffix = ".setup.json"

    for root, _, files in os.walk(ir_dir):
        root_path = Path(root)
        try:
            rel_root = root_path.relative_to(ir_dir)
        except ValueError:
            continue
        for fn in files:
            if not fn.endswith(suffix):
                continue
            setup_path = root_path / fn
            stem = fn[:-len(suffix)]
            target_dir = lib_dir / rel_root
            olean_path = target_dir / f"{stem}.olean"
            trace_path = target_dir / f"{stem}.trace"
            try:
                setup_st = setup_path.stat()
                olean_path.stat()
                trace_st = trace_path.stat()
            except OSError:
                remaining += 1
                continue

            if trace_st.st_mtime_ns >= setup_st.st_mtime_ns and (now - trace_st.st_mtime) >= min_age:
                try:
                    size = setup_st.st_size
                    setup_path.unlink()
                    deleted += 1
                    freed += size
                except OSError:
                    remaining += 1
            else:
                remaining += 1

    return deleted, freed, remaining


def format_status(
    repo: Path,
    lib_dir: Path,
    total_deleted: int,
    total_freed: int,
    remaining_setup: int,
) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    oleans = count_oleans(lib_dir)
    mem = read_meminfo()
    mem_total = mem.get("MemTotal", 0) / (1024 ** 2)
    mem_avail = mem.get("MemAvailable", 0) / (1024 ** 2)
    mem_used = max(0.0, mem_total - mem_avail)
    swap_total = mem.get("SwapTotal", 0) / (1024 ** 2)
    swap_free = mem.get("SwapFree", 0) / (1024 ** 2)
    swap_used = max(0.0, swap_total - swap_free)
    disk_root = fs_free_gb(repo)
    disk_c = fs_free_gb(Path("/mnt/c"))
    return (
        f"[{ts}] olean={oleans}/175187 "
        f"reaped={total_deleted} ({total_freed / (1024 ** 3):.2f} GiB) "
        f"pending_setup={remaining_setup} "
        f"ram={mem_used:.1f}/{mem_total:.1f} GiB (avail {mem_avail:.1f} GiB, swap {swap_used:.1f}/{swap_total:.1f} GiB) "
        f"free(/={disk_root}, C:={disk_c})"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Reap completed Lake .setup.json files.")
    parser.add_argument("--repo", default=os.path.expanduser("~/rh"), help="Path to Lean repo")
    parser.add_argument("--interval", type=float, default=5.0, help="Sweep interval seconds")
    parser.add_argument("--min-age", type=float, default=3.0, help="Min seconds after .trace mtime")
    parser.add_argument("--report-interval", type=float, default=60.0, help="Progress log interval seconds")
    parser.add_argument("--log", default=os.path.expanduser("~/rh-verify/progress.log"), help="Progress log file")
    parser.add_argument("--once", action="store_true", help="Run a single sweep and exit")
    args = parser.parse_args()

    repo = Path(args.repo).expanduser().resolve()
    ir_dir = repo / ".lake" / "build" / "ir"
    lib_dir = repo / ".lake" / "build" / "lib" / "lean"
    log_path = Path(args.log).expanduser().resolve()
    log_path.parent.mkdir(parents=True, exist_ok=True)

    stop_event = threading.Event()

    def handle_signal(signum, frame):
        stop_event.set()

    signal.signal(signal.SIGTERM, handle_signal)
    signal.signal(signal.SIGINT, handle_signal)

    total_deleted = 0
    total_freed = 0
    last_report = 0.0

    def emit(msg: str):
        print(msg, flush=True)
        with open(log_path, "a", encoding="utf-8") as lf:
            lf.write(msg + "\n")

    if args.once:
        d, f, rem = sweep_once(ir_dir, lib_dir, args.min_age)
        total_deleted += d
        total_freed += f
        emit(format_status(repo, lib_dir, total_deleted, total_freed, rem))
        return 0

    emit(f"[{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%SZ')}] reaper started on {repo} (interval={args.interval}s, min_age={args.min_age}s)")
    while not stop_event.is_set():
        d, f, rem = sweep_once(ir_dir, lib_dir, args.min_age)
        total_deleted += d
        total_freed += f
        now = time.monotonic()
        if (now - last_report) >= args.report_interval:
            emit(format_status(repo, lib_dir, total_deleted, total_freed, rem))
            last_report = now
        stop_event.wait(args.interval)

    # Final sweep on shutdown with current min_age
    d, f, rem = sweep_once(ir_dir, lib_dir, args.min_age)
    total_deleted += d
    total_freed += f
    emit(format_status(repo, lib_dir, total_deleted, total_freed, rem) + " [stopped]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
