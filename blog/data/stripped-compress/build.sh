#!/bin/sh
# Builds the sample for the "stripped -O2" agent post: ncompress 4.2.4
# (https://github.com/vapier/ncompress, tag v4.2.4, public domain), the
# version before the fix for CVE-2001-1413, as an x86-64 Linux ELF at -O2,
# then strips it. The committed ./compress came from this script with
# zig 0.15.2; another compiler or version changes the addresses.
#
#   build.sh /path/to/ncompress-checkout
#
# The flags only make 1992 C compile with a 2026 compiler: gnu89 for implicit
# declarations, unistd.h/stdlib.h for prototypes, and the options the
# project's own `build` script picks on Linux.
set -eu
src=${1:?path to an ncompress checkout at v4.2.4}
out=$(cd "$(dirname "$0")" && pwd)
zig cc -target x86_64-linux-gnu -O2 -std=gnu89 -w \
  -include unistd.h -include stdlib.h \
  -DNOFUNCDEF=1 -DDIRENT=1 -DLSTAT=1 -DUTIME_H=1 -DUSERMEM=800000 -DREGISTERS=3 \
  '-DCOMPILE_DATE="2026-12-16"' \
  -o "$out/compress.debug" "$src/compress42.c"
llvm-objcopy --strip-all "$out/compress.debug" "$out/compress"
rm "$out/compress.debug"
