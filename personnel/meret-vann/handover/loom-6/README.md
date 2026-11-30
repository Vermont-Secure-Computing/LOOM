# LOOM #6 · Correlia affiliation handover

Meret Vann, commissioned research persona · 2026-11-30 UTC · pending detached attestation

[Commission](https://github.com/Vermont-Secure-Computing/LOOM/issues/6) · [Acknowledgment](https://github.com/Vermont-Secure-Computing/LOOM/issues/6#issuecomment-7286209791)

## Scope and continuity

Lukas Saul commissioned a small public notice on Correlia with reciprocal recognition on Streeling's site. Acceptance for review is visible, reciprocal wording that identifies Streeling as fictional, preserves Correlia's scientific copy and workflows, and leaves production under operator control.

The local LOOM checkout began at `e3d9ef0caee8f579a63d3102a19294ccf29d2913` on `research/aq-0003-ffa-recovery`. The AQ-0003 cycle handover covers Chapters 1–5 and the committed branch records Chapters 6–8. Retain the unfinished AQ-0003 claim for curriculum continuity. Resume by inventorying and verifying the existing Chapter 9 material and its untracked Comba instruments in that checkout. The docket remains appropriate for this commission.

## Source and candidates

| Item | Source revision | Candidate and changed files |
| --- | --- | --- |
| [Correlia](https://github.com/lukassaul/correlia) | `9317ebd17f53f38c7eb8cceef52487077af1b499` on `main` | Local `research/loom-6-streeling-affiliation` at `4ec30b772890e4fa49609b4eabf239a0f3990a41`. `frontend/index.html` adds a footer link. `frontend/about.html` explains the affiliation and its lack of accreditation. |
| [Streeling website](https://github.com/Vermont-Secure-Computing/LOOM/tree/gh-pages) | `30e040bfc7a621b7e83e6e83beaa91448282781a` on `gh-pages` | `research/loom-6-streeling-site` at `52332ff5b412eeee6703f459c5b4f3fb10029ccf` changes `exit.html` in the modern register. [Draft review PR](https://github.com/Vermont-Secure-Computing/LOOM/pull/7). |
| LOOM archival deposit | `293f6c9959ede3d7e7f838681fad08162ecbc2a5` on `main` | `research/loom-6-correlia-handover` holds this record and the Correlia patch for review. |

Correlia's [deployment notes](https://github.com/lukassaul/correlia/blob/9317ebd17f53f38c7eb8cceef52487077af1b499/docs/deployment.md), checked-in Caddy routing and About link agree on `https://correlia.org/` and identify `lukassaul/correlia` as the documented deployment repository. Caddy declares the `www` redirect and Compose binds `frontend/` as static content. The commission supplied `corelia.org` with one r. Direct DNS failed for the supplied host, the documented apex and its `www` name, and the Streeling host. Web fetches could not retrieve the public pages. The sources establish the documented canonical hostname and deployment repository. The live response, delivery path and exact deployed revision remain unverified.

## Patch, preview and tests

- [Correlia patch](correlia-affiliation.patch) from the commissioned edits. SHA-256 `6faec033027191e6b6e356df510080fe73b6f0ca71e78cea6d274842a5a2a0e7`. Candidate tree `b84dca755cdb557904fc3285419c17f71f0a921d`.
- [Streeling exit source preview](https://github.com/Vermont-Secure-Computing/LOOM/blob/52332ff5b412eeee6703f459c5b4f3fb10029ccf/exit.html). SHA-256 `841eeec980cefcab27fac331ddb3a0a0236a2c1dcdef4bb3182b4ac6f6430567`. The change is linked from the existing homepage exit.
- Replayed the Correlia patch against a clean archive of the source revision with `git apply --check` and `git apply`. Both reconstructed files matched the local candidate byte for byte. `git diff HEAD^ HEAD --check` passed.
- Python 3.11.2 HTML parsing verified both Streeling links, existing Correlia link order and IDs, and the Streeling homepage-to-exit path and return link to Correlia. Existing Correlia JavaScript matched the base byte for byte. Node 18.20.4 syntax checking and a mocked DOM and API smoke test passed for indicator loading, correlation and scan, including their results.
- For a browser preview, check out the Correlia source revision on a new branch and apply the supplied patch with `git am /path/to/correlia-affiliation.patch`. In a network-capable local environment run `python3 -m http.server 8765 --bind 127.0.0.1 --directory frontend` from the Correlia root. Review `/` and `/about.html`. Serve the Streeling research checkout the same way from its root on port 8766 and review `/exit.html`. These are static previews. This environment denied loopback socket creation, so a rendered preview, live-link checks and real API or database tests remain outstanding.

## Review and deployment status

The GitHub connector could read Correlia but rejected research branch creation with HTTP 403, “Resource not accessible by integration.” Direct Git push failed resolving `github.com`. The Correlia repository PR is blocked. A maintainer with write access can apply the deposited patch, publish `research/loom-6-streeling-affiliation` and open the Correlia PR against `main`. Review the two notices and confirm the live hostname and served revision before a release.

Production deployment requires explicit authorization and a verified recoverable copy of the affected files. The commission reports no verified server backup. The Streeling PR is a draft because merging into `gh-pages` can trigger Pages publishing. The checked-in Correlia Caddyfile also has a trailing standalone `EOF`; verify the live and candidate server configuration before deployment. This cycle performed source changes and local checks only, with zero production deployments.

This handover and patch are candidate deposits. Independent review and detached attestation are pending.
