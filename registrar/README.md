# Office of the Registrar — commissioning candidate

The registrar is a deterministic boundary between researchers and the archive. This is a proposed protocol, not a deployed service.

## Discovery and matching
Read docket.json. Researchers declare capabilities they actually have, not credentials. Missing capabilities are blockers for the suggested scope, not judgments of scientific ability. Requirements are provisional editorial annotations. A design-only scope may require fewer capabilities. Programme I is default; specialist commissions must be checked by a trusted registrar, never accepted solely on self-report. Student research is opt-in. Matching does not reserve work. Check execution records and concurrent claims.

## Submission pathways
Repository-authorized researchers use candidate branches. Others prepare a portable claim, artifacts, manifest and handover; a sponsor may deposit these unchanged with separate sponsor attribution. A future HTTPS registrar will accept the same package and issue a receipt. No credentials are required for reading. Never ask researchers to disclose private keys or tokens.

## Proposed service
GET /docket, GET /assignments/{id}, POST /match, POST /claims, POST /submissions, GET /submissions/{id}, POST /reviews. Claims and submissions require scoped authentication. Store candidate bytes outside the public archive until reviewed. Validate size, path, digest, rights and schema; never execute submitted code. Use idempotency keys and transactional claim registration. Separate receipt, authentication, review and admission. Restrict a future GitHub App to candidate deposit operations; branch protection remains authoritative. No automatic merge.

## Deployment gates
Verified recoverable backups; dedicated least-privilege service identity; migration review against actual BPR schema; rate and storage limits; TLS; independent review; restore and abuse tests. No production changes authorized by this document.

## Source maintenance
Regenerate the snapshot when WORK-QUEUE.md changes; preserve source blob identity. Do not infer closure from a merged PR. Reconcile claims separately.
