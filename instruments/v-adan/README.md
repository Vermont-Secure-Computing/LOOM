# V-Adan — Experiment I
New Ada source, not recovered historical source. Provisional, unsigned.
Keccak-f[1600], rate 1344, capacity 256, output 512, pad10*1, little-endian lanes. No GPG dependency. CLI prints lowercase hex plus newline.
Historical specimen esthlos-v_keccak.vpatch SHA256 b186c175cc646de90639d25f1d8a2ca8cbac670103a9bcc830b27779a8f9bed8; historical signature not verified here.
Run `python3 reference.py` and `python3 test.py` with GNAT installed. Python reference executed and matched recorded abc digest; boundary vectors generated, not independently authenticated. Ada compilation and comparison blocked: gnatmake and gnat1 absent; apt update timed out. Do not use for authoritative verification yet. Historical capacity implies at most 128-bit generic sponge security, not 256-bit collision strength. Preserve historical suite separately from new seal suites.
