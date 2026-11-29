#!/usr/bin/env bash
set -euo pipefail
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
work=${1:?Specify a new work directory}
mkdir -- "$work"
cd "$work"
mkdir patches bootstrap tools
base=https://web.archive.org/web/20240723030915id_/http://btc.info.gf/devel/lisp/esthlos-v/patches
for p in genesis keccak gpg patch toposort defsystem gpg-fix main makefile-and-vdiff; do
  f=esthlos-v_$p.vpatch
  curl --fail --location --retry 2 --connect-timeout 15 --max-time 90 "$base/$f" -o "patches/$f"
done
(cd patches; sha256sum -c "$script_dir/SHA256SUMS")
for p in genesis keccak gpg patch toposort defsystem gpg-fix main makefile-and-vdiff; do
  patch --batch --forward --fuzz=0 -p1 -d bootstrap < "patches/esthlos-v_$p.vpatch"
done
cat > tools/sbcl <<'EOF'
#!/bin/sh
exec /usr/bin/sbcl --eval '(require :asdf)' "$@"
EOF
chmod +x tools/sbcl
export PATH="$PWD/tools:$PATH"
cd bootstrap/esthlos-v
make
ls -l bin
printf abc > abc.test
bin/ksum abc.test | tee ksum-test.log
grep -Fq ed992674a628509bb2dce176b7c03672ee73b2de6d7fcea0b1bc94729d4e75f95dde5b2e0f92a378d2d5cf9ccc9d6ae4ad1bd7a35ea29c0ae7e869a23ab59573 ksum-test.log
