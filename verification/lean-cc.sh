#!/usr/bin/env bash
set -euo pipefail
TC="/home/nkostov/.elan/toolchains/leanprover--lean4---v4.33.1"
ARGS=()
for a in "$@"; do
  case "$a" in
    -lgcc|-lgcc_s|-lgcc_eh|-lutil) ;;
    *) ARGS+=("$a") ;;
  esac
done
exec "$TC/bin/clang" \
  --sysroot "$TC" \
  -fuse-ld=lld \
  -rtlib=compiler-rt \
  -unwindlib=libunwind \
  -L"$TC/lib" \
  -L"$TC/lib/glibc" \
  -L"$TC/lib/clang/22/lib/x86_64-unknown-linux-gnu" \
  "${ARGS[@]}" \
  -lc -lc_nonshared -Wl,--as-needed -l:ld.so -Wl,--no-as-needed -lpthread_nonshared \
  -Wl,-Bstatic -lunwind -Wl,-Bdynamic \
  "$TC/lib/clang/22/lib/x86_64-unknown-linux-gnu/libclang_rt.builtins.a" \
  -Wno-unused-command-line-argument
