#!/usr/bin/env python3
"""Independent static audit and transitive import-closure analyzer for riemann-hypothesis-lean."""

import argparse
import concurrent.futures
import json
import os
import re
import time
from collections import Counter, defaultdict, deque
from pathlib import Path

TOKEN_RE = re.compile(r'/-|-/|--|"')

RAW_CRITICAL_SUBSTRINGS = (
    b"sorry",
    b"admit",
    b"axiom",
    b"native_decide",
    b"unsafe",
    b"implemented_by",
    b"extern",
    b"opaque",
    b"addDecl",
    b"addAndCompile",
    b"setEnv",
    b"modifyEnv",
    b"Env.add",
    b"set_option",
    b"macro",
    b"elab",
    b"syntax",
    b"initialize",
)

PATTERNS = {
    "sorry": re.compile(r"\bsorry\b"),
    "admit": re.compile(r"\badmit\b"),
    "sorryAx": re.compile(r"\bsorryAx\b"),
    "axiom_decl": re.compile(
        r"(?m)^[ \t]*(?:(?:private|protected|noncomputable|unsafe|local|scoped)\s+)*axiom\b"
    ),
    "axiom_word": re.compile(r"\baxiom\b"),
    "native_decide": re.compile(r"\bnative_decide\b"),
    "unsafe": re.compile(r"\bunsafe\b"),
    "implemented_by": re.compile(r"\bimplemented_by\b"),
    "attr_extern": re.compile(r"@\[[^\]]*\bextern\b"),
    "extern_word": re.compile(r"\bextern\b"),
    "opaque_decl": re.compile(
        r"(?m)^[ \t]*(?:(?:private|protected|noncomputable|unsafe|partial)\s+)*opaque\b"
    ),
    "opaque_word": re.compile(r"\bopaque\b"),
    "addDecl": re.compile(r"\baddDecl\b"),
    "addAndCompile": re.compile(r"\baddAndCompile\b"),
    "setEnv": re.compile(r"\bsetEnv\b"),
    "modifyEnv": re.compile(r"\bmodifyEnv\b"),
    "Env.add": re.compile(r"\bEnv\.add\b"),
    "set_option": re.compile(r"(?m)^[ \t]*set_option\s+([A-Za-z0-9_.]+)(?:[ \t]+([^\r\n]+))?"),
    "macro_decl": re.compile(
        r"(?m)^[ \t]*(?:(?:local|scoped|private)\s+)*(?:macro_rules|macro)\b"
    ),
    "elab_decl": re.compile(
        r"(?m)^[ \t]*(?:(?:local|scoped|private)\s+)*(?:elab_rules|elab)\b"
    ),
    "syntax_decl": re.compile(
        r"(?m)^[ \t]*(?:(?:local|scoped|private)\s+)*(?:syntax|declare_syntax_cat)\b"
    ),
    "initialize_decl": re.compile(
        r"(?m)^[ \t]*(?:builtin_)?initialize\b"
    ),
}

IMPORT_LINE_RE = re.compile(
    r"^[ \t]*(?:(?:public|private|meta)\s+)*import(?:\s+all)?\s+([A-Za-z0-9_.'\u0080-\uffff \t]+?)[ \t]*$"
)


def strip_comments(text: str, mask_strings: bool = False) -> str:
    """Strip Lean 4 `--` line comments and nested `/- ... -/` block comments, preserving newlines."""
    out = []
    n = len(text)
    i = 0
    depth = 0
    comment_start = 0

    while i < n:
        if depth == 0:
            m = TOKEN_RE.search(text, i)
            if not m:
                out.append(text[i:])
                break
            pos = m.start()
            tok = m.group(0)
            if pos > i:
                out.append(text[i:pos])
            if tok == "/-":
                depth = 1
                comment_start = pos
                i = pos + 2
            elif tok == "-/":
                out.append("-/")
                i = pos + 2
            elif tok == "--":
                nl = text.find("\n", pos)
                if nl == -1:
                    out.append(" " * (n - pos))
                    i = n
                else:
                    out.append(" " * (nl - pos))
                    out.append("\n")
                    i = nl + 1
            elif tok == '"':
                j = pos + 1
                while j < n:
                    ch = text[j]
                    if ch == "\\":
                        j += 2
                    elif ch == '"':
                        j += 1
                        break
                    else:
                        j += 1
                s_lit = text[pos:j]
                if mask_strings:
                    out.append(
                        '"'
                        + "".join("\n" if c == "\n" else " " for c in s_lit[1:-1])
                        + ('"' if len(s_lit) >= 2 and s_lit.endswith('"') else "")
                    )
                else:
                    out.append(s_lit)
                i = j
        else:
            idx_open = text.find("/-", i)
            idx_close = text.find("-/", i)
            if idx_close == -1:
                seg = text[comment_start:]
                out.append("".join("\n" if c == "\n" else " " for c in seg))
                i = n
                depth = 0
                break
            if idx_open != -1 and idx_open < idx_close:
                depth += 1
                i = idx_open + 2
            else:
                depth -= 1
                i = idx_close + 2
                if depth == 0:
                    seg = text[comment_start:i]
                    out.append("".join("\n" if c == "\n" else " " for c in seg))
    return "".join(out)


def extract_imports_fast(text: str) -> list[str]:
    """Extract imported module names from a Lean file without scanning huge proof bodies when unnecessary."""
    lines = text.splitlines(keepends=True)
    head_limit = min(len(lines), 150)
    head = "".join(lines[:head_limit])
    stripped_head = strip_comments(head, mask_strings=True)

    has_late_import = any("import" in ln for ln in lines[head_limit:])
    if has_late_import or stripped_head.rstrip().endswith(" ") and ("/-" in head and "-/" not in head):
        stripped = strip_comments(text, mask_strings=True)
    else:
        if head.count("/-") != head.count("-/"):
            stripped = strip_comments(text, mask_strings=True)
        else:
            stripped = stripped_head

    imports: list[str] = []
    for ln in stripped.splitlines():
        s = ln.strip()
        if not s:
            continue
        if s in ("module", "prelude"):
            continue
        m = IMPORT_LINE_RE.match(ln)
        if m:
            mods = m.group(1).split()
            imports.extend(mods)
        else:
            if not has_late_import:
                break
    return imports


def path_to_module(rel_path: Path) -> str:
    return ".".join(rel_path.with_suffix("").parts)


def scan_file(args: tuple[str, str]):
    mod_name, full_path_str = args
    p = Path(full_path_str)
    raw_bytes = p.read_bytes()
    if raw_bytes:
        line_count = raw_bytes.count(b"\n") + (0 if raw_bytes.endswith(b"\n") else 1)
    else:
        line_count = 0

    text = raw_bytes.decode("utf-8", errors="replace")
    imports = extract_imports_fast(text)

    raw_hits = {}
    code_hits = {}
    code_nostr_hits = {}
    set_options = []

    needs_scan = any(sub in raw_bytes for sub in RAW_CRITICAL_SUBSTRINGS)
    if needs_scan:
        for key, pat in PATTERNS.items():
            if key == "set_option":
                continue
            matches = pat.findall(text)
            if matches:
                raw_hits[key] = len(matches)

        stripped = strip_comments(text, mask_strings=False)
        stripped_nostr = strip_comments(text, mask_strings=True)

        for key, pat in PATTERNS.items():
            if key == "set_option":
                for m in pat.finditer(stripped_nostr):
                    opt = m.group(1)
                    val = (m.group(2) or "").strip()
                    line_no = stripped_nostr.count("\n", 0, m.start()) + 1
                    set_options.append((opt, val, line_no))
                continue

            m_code = list(pat.finditer(stripped))
            if m_code:
                code_hits[key] = len(m_code)

            m_nostr = list(pat.finditer(stripped_nostr))
            if m_nostr:
                lines = [stripped_nostr.count("\n", 0, m.start()) + 1 for m in m_nostr]
                code_nostr_hits[key] = lines

    top_dir = mod_name.split(".", 1)[0]
    return mod_name, top_dir, line_count, imports, raw_hits, code_hits, code_nostr_hits, set_options


def main():
    default_repo = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Static audit and import-closure scan for riemann-hypothesis-lean.")
    parser.add_argument("--repo", default=str(default_repo), help="Repository root containing src/")
    parser.add_argument("--out", default="audit_report.json", help="Output JSON report path")
    parser.add_argument("--workers", type=int, default=16, help="Thread worker count")
    args = parser.parse_args()

    root = Path(args.repo).expanduser().resolve()
    src = root / "src"
    if not src.is_dir():
        raise SystemExit(f"src directory not found at {src}")

    t0 = time.time()
    all_files: list[tuple[str, str]] = []
    for dirpath, _, filenames in os.walk(src):
        dp = Path(dirpath)
        for fn in filenames:
            if fn.endswith(".lean"):
                fp = dp / fn
                rel = fp.relative_to(src)
                mod = path_to_module(rel)
                all_files.append((mod, str(fp)))

    t_walk = time.time()
    print(f"Found {len(all_files)} .lean files in {t_walk - t0:.2f}s", flush=True)

    module_set = {m for m, _ in all_files}
    module_path = {m: os.path.relpath(p, root) for m, p in all_files}

    dir_files = Counter()
    dir_lines = Counter()
    total_lines = 0

    imports_map: dict[str, list[str]] = {}
    line_counts: dict[str, int] = {}

    raw_totals = Counter()
    raw_file_counts = Counter()
    code_totals = Counter()
    code_file_counts = Counter()
    code_nostr_totals = Counter()
    code_nostr_file_counts = Counter()

    mod_code_nostr: dict[str, dict[str, list[int]]] = {}
    mod_set_options: dict[str, list[tuple[str, str, int]]] = {}

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        for res in ex.map(scan_file, all_files, chunksize=250):
            mod_name, top_dir, lc, imps, r_hits, c_hits, cn_hits, set_opts = res
            dir_files[top_dir] += 1
            dir_lines[top_dir] += lc
            total_lines += lc
            line_counts[mod_name] = lc
            imports_map[mod_name] = imps

            for k, v in r_hits.items():
                raw_totals[k] += v
                raw_file_counts[k] += 1
            for k, v in c_hits.items():
                code_totals[k] += v
                code_file_counts[k] += 1
            for k, lines in cn_hits.items():
                code_nostr_totals[k] += len(lines)
                code_nostr_file_counts[k] += 1
            if cn_hits:
                mod_code_nostr[mod_name] = cn_hits
            if set_opts:
                mod_set_options[mod_name] = set_opts

    t_scan = time.time()
    print(f"Scanned all files in {t_scan - t_walk:.2f}s", flush=True)

    def compute_closure(roots: list[str]):
        visited_local = set()
        external_mods = set()
        q = deque()
        for r in roots:
            if r in module_set:
                visited_local.add(r)
                q.append(r)
            else:
                external_mods.add(r)
        while q:
            cur = q.popleft()
            for imp in imports_map.get(cur, ()):
                if imp in module_set:
                    if imp not in visited_local:
                        visited_local.add(imp)
                        q.append(imp)
                else:
                    external_mods.add(imp)
        return visited_local, external_mods

    closures = {}
    for label, roots in [
        ("Main", ["Main"]),
        ("Statements", ["Statements"]),
        ("Supplements.Kernels.MainTheorems", ["Supplements.Kernels.MainTheorems"]),
        ("Supplements.Kernels.MainTheoremsAll", ["Supplements.Kernels.MainTheoremsAll"]),
    ]:
        loc, ext = compute_closure(roots)
        closures[label] = {
            "local_files": len(loc),
            "local_lines": sum(line_counts[m] for m in loc),
            "external_top_pkgs": dict(Counter(e.split(".", 1)[0] for e in ext)),
            "external_count": len(ext),
            "local_modules": loc,
            "external_modules": sorted(ext),
        }

    main_loc = closures["Main"]["local_modules"]
    main_dir_files = Counter()
    main_dir_lines = Counter()
    for m in main_loc:
        td = m.split(".", 1)[0]
        main_dir_files[td] += 1
        main_dir_lines[td] += line_counts[m]

    main_cn_totals = Counter()
    main_cn_file_counts = Counter()
    main_cn_locs: dict[str, list[tuple[str, list[int]]]] = defaultdict(list)

    for m in sorted(main_loc):
        for k, lines in mod_code_nostr.get(m, {}).items():
            main_cn_totals[k] += len(lines)
            main_cn_file_counts[k] += 1
            main_cn_locs[k].append((m, lines))

    all_cn_locs: dict[str, list[tuple[str, list[int]]]] = defaultdict(list)
    for m, d in mod_code_nostr.items():
        for k, lines in d.items():
            all_cn_locs[k].append((m, lines))

    set_opt_counts = Counter()
    main_set_opt_counts = Counter()
    max_hb_zero_files = []
    other_suspicious_opts = []
    for m, opts in mod_set_options.items():
        in_main = m in main_loc
        for opt, val, ln in opts:
            set_opt_counts[opt] += 1
            if in_main:
                main_set_opt_counts[opt] += 1
            if opt == "maxHeartbeats" and val.startswith("0"):
                max_hb_zero_files.append((m, module_path[m], ln, val, in_main))
            if (
                opt in ("debug.skipKernelTC", "Elab.async", "diagnostics.threshold", "sorryAsWarning")
                or "skip" in opt.lower()
                or "sorry" in opt.lower()
                or "unsafe" in opt.lower()
            ):
                other_suspicious_opts.append((m, module_path[m], ln, opt, val, in_main))

    summary = {
        "total_files": len(all_files),
        "total_lines": total_lines,
        "by_top_dir": {k: {"files": dir_files[k], "lines": dir_lines[k]} for k in sorted(dir_files)},
        "closures": {
            k: {
                "local_files": v["local_files"],
                "local_lines": v["local_lines"],
                "external_top_pkgs": v["external_top_pkgs"],
                "external_count": v["external_count"],
                "external_sample": v["external_modules"][:25],
            }
            for k, v in closures.items()
        },
        "main_by_top_dir": {k: {"files": main_dir_files[k], "lines": main_dir_lines[k]} for k in sorted(main_dir_files)},
        "repo_raw_file_counts": dict(raw_file_counts),
        "repo_raw_totals": dict(raw_totals),
        "repo_code_with_str_file_counts": dict(code_file_counts),
        "repo_code_with_str_totals": dict(code_totals),
        "repo_code_nostr_file_counts": dict(code_nostr_file_counts),
        "repo_code_nostr_totals": dict(code_nostr_totals),
        "main_code_nostr_file_counts": dict(main_cn_file_counts),
        "main_code_nostr_totals": dict(main_cn_totals),
        "set_options_repo": dict(set_opt_counts.most_common(50)),
        "set_options_main": dict(main_set_opt_counts.most_common(50)),
        "maxHeartbeats_zero": max_hb_zero_files,
        "other_suspicious_opts": other_suspicious_opts,
    }

    critical_keys = [
        "sorry", "admit", "sorryAx", "axiom_decl", "axiom_word",
        "native_decide", "unsafe", "implemented_by", "attr_extern", "extern_word",
        "opaque_decl", "opaque_word", "addDecl", "addAndCompile", "setEnv", "modifyEnv", "Env.add",
        "initialize_decl",
    ]
    summary["repo_critical_locations"] = {
        k: [(m, module_path[m], lns[:10]) for m, lns in sorted(all_cn_locs.get(k, []))]
        for k in critical_keys
        if all_cn_locs.get(k)
    }
    summary["main_critical_locations"] = {
        k: [(m, module_path[m], lns[:10]) for m, lns in sorted(main_cn_locs.get(k, []))]
        for k in critical_keys
        if main_cn_locs.get(k)
    }
    for k in ("macro_decl", "elab_decl", "syntax_decl"):
        if main_cn_locs.get(k):
            summary[f"main_{k}_locations"] = [
                (m, module_path[m], lns[:10]) for m, lns in sorted(main_cn_locs[k])[:50]
            ]
        if all_cn_locs.get(k):
            summary[f"repo_{k}_locations"] = [
                (m, module_path[m], lns[:10]) for m, lns in sorted(all_cn_locs[k])[:50]
            ]

    out_path = Path(args.out).expanduser().resolve()
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote audit report to {out_path} (total elapsed {time.time() - t0:.2f}s)")


if __name__ == "__main__":
    main()
