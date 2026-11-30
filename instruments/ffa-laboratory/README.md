# FFA recovery laboratory

Use a fresh temporary directory with Bash, Python 3, GNU Patch, GnuPG, GNAT,
GPRbuild and binutils. Obtain the witnesses from the acquisition records and
compare their SHA-256 values before processing. The captured article bodies may
change over time. Keep each edition's ancestry in publication order.

```sh
python3 instruments/ffa-laboratory/bootstrap.py "$lab/pgp.asc" "$lab/genesis" \
  "$lab/ffa_ch1_genesis.kv.vpatch"
cp -a "$lab/genesis/tree/ffa" "$lab/ffa-build"
gprbuild -p -P "$lab/ffa-build/ffademo/ffa_demo.gpr"
```

The bootstrap verifies the detached publisher seal and the rejection of a
modified patch. It checks V preimage and postimage digests around a GNU Patch
application with fuzz disabled. It uses SHA-512 for early patches and the
existing V-Adan Python reference for the historical Keccak regrind. Its scope
is the linear ancestry supplied on the command line. Authenticated V graph
selection and V self-press belong to AQ-0002.

On GNAT 12 the untouched Chapter 1 and 2 releases fail at body-level
`Inline_Always` directives. Apply this compatibility edit to the build copy
after recording the pristine failure. Build in release mode and record the
executable identity and linkage with `sha256sum` and `readelf -lW -dW`.

```sh
find "$lab/ffa-build" -name '*.adb' \
  -exec sed -i '/^[[:space:]]*pragma Inline_Always([^)]*);[[:space:]]*$/d' {} +
gprbuild -p -v -P "$lab/ffa-build/ffademo/ffa_demo.gpr"
"$lab/ffa-build/ffademo/bin/ffa_demo"
```

To verify Genesis, build the probe from an empty object directory and feed it
the independent Python test vectors. Set `instrument` to the absolute path to
this directory.

```sh
gnatmake -v -O2 -gnata -I"$lab/ffa-build/ffademo" -I"$lab/ffa-build/libffa" \
  "$instrument/genesis_probe.adb" -largs -static
python3 "$instrument/check_genesis.py" \
  "$lab/ffa-build/ffademo/bin/ffa_demo" ./genesis_probe
```

## Unprivileged Debian 12 toolchain used in this cycle

The package identities are in the Chapter 1 evidence. Download the listed
packages from Debian using `apt-get download`, verify their hashes, and extract
each with `dpkg-deb -x` to the same directory. The host compiler must match
the Ada frontend. In this run both were Debian GCC 12.2.0-14+deb12u1.

Point `tool` at the extracted `usr` directory. The XML edit adjusts the
GPRconfig target detection expression to accept the relocated GNAT path.
The compiler wrapper supplies the Ada frontend and runtime lookup prefix.
The compatibility symlink addresses the versioned static library name requested
by GNATMAKE.

```sh
ada="$tool/lib/gcc/x86_64-linux-gnu/12"
export PATH="$tool/bin:$PATH"
export LD_LIBRARY_PATH="$tool/lib/x86_64-linux-gnu"
export COMPILER_PATH="$ada"
export LIBRARY_PATH="$ada/adalib"
export ADA_INCLUDE_PATH="$ada/adainclude"
export ADA_OBJECTS_PATH="$ada/adalib"
sed -i 's@\^   /usr/lib/gcc/@^   .*/lib/gcc/@' "$tool/share/gprconfig/compilers.xml"
cat > "$tool/bin/x86_64-linux-gnu-gcc-12" <<EOF_WRAPPER
#!/bin/sh
exec /usr/bin/x86_64-linux-gnu-gcc-12 -B"$ada/" "\$@"
EOF_WRAPPER
chmod +x "$tool/bin/x86_64-linux-gnu-gcc-12"
ln -s libgnat.a "$ada/adalib/libgnat-12.a"
```

Run `python3 check_demos.py 2 /path/to/ch02/bin/ffa_demo` or
`python3 check_demos.py 3 /path/to/ch03/bin/ffa_demo` from the instrument
directory to check the Chapter 2 and 3 demonstrations.

Chapter 4 builds `ffacalc/ffa_calc.gpr` in place of the demo project.
Run the maximum-of-seven exercise against the compiled calculator with

```sh
python3 "$instrument/check_max_seven.py" "$lab/ffa-build/ffacalc/bin/ffa_calc" \
  archive/AQ-0003/ch04/max-seven.tape
```

Chapter 5 also builds `ffacalc/ffa_calc.gpr`. Run the check against
the release calculator and the preserved exercise tape.

```sh
python3 "$instrument/check_egypt.py" "$lab/ffa-build/ffacalc/bin/ffa_calc" \
  archive/AQ-0003/ch05/arithmetic-check.tape
python3 "$instrument/check_bit_walks.py"
```

For the fault injection, use a separate Chapter 5 compatibility copy. Before
the end of the multiplication routine in `libffa/fz_mul.adb`, insert
`XY_Lo(XY_Lo'First) := XY_Lo(XY_Lo'First) xor 1;`. Build that copy and
pass its calculator to `check_egypt.py` via `--faulty`.
