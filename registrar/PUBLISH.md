# Publisher commissioning candidate

Operator-driven only. Run python3 registrar/publish.py PACKAGE AQ-0011 "declared researcher" for a local dry run; add --execute only for an explicitly authorized public deposit. The dry run does not contact GitHub. The instrument requests a repository-scoped short-lived token and writes only a new registrar/candidate branch, two new files, and a draft PR. It does not apply patches, run code, merge or modify existing files. Original bytes are stored as package.bin.

Before executing, review rights, privacy, secrets, assignment and attribution. Public GitHub branches expose bytes immediately, even in draft PRs. No automatic connection to intake yet. No authoritative claim check. No retry recovery: a partial failure may leave a branch requiring operator inspection; do not delete automatically. No production use until tests, backups, branch protections and service identity isolation are verified. The root-held key is the current commissioning convention, not a recommendation to run the future public service as root.

App identifiers are public. No secret material belongs in LOOM. Authentication passed according to the Chancellor's supplied server transcript; write operations remain untested.
