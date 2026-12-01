# Gate 1 — Localisation sign-off

Gate 1 sits between Phase 1 (Discovery and Localisation) and Phase 2 (Supplier Registration and e-Notices). Phase 2 starts only when MoFT–TPU signs off every item in "Needs SIG sign-off" below, or records a decision to proceed without it.

## Delivered in Phase 1 (verifiable in this repository)

- [x] SIG procurement rules encoded with a citation on every rule: 7 value-banded rule sets, 9 procurement methods, 14 statutory periods, 5 separation-of-duty rules (`config/procurement-rules.yaml`).
- [x] Legal issues register LI-01 to LI-15, including 10 drafting errors in the Regulations (`docs/legal-regulatory-mapping.md`).
- [x] Validator reports 0 errors and exactly the 4 legal gaps found by reading the Regulations (`python3 -m localisation.validate`); 26 automated tests pass (`python3 -m pytest`).
- [x] Identity realm with 19 roles traced to the Regulations and 34 procuring entities, imported cleanly by Keycloak (`identity/realm-sig-egp.json`).
- [x] Nine-service stack runs locally with generated secrets; smoke test passes 7/7 (`scripts/smoke_test.py`).
- [x] Core engine (ProZorro, Apache-2.0, pinned commit `b603cf0`) accepts a SIG procurement plan in SBD for MOFT, timestamped in Solomon Islands time, after the SBD currency and SIG identifier codelist overrides.
- [x] Core-engine localisation backlog with status per item (`core/method-mapping.yaml`).

## Needs SIG sign-off

- [ ] TPU checks every band, period and role in `config/procurement-rules.yaml` against current practice and instructions.
- [ ] TPU rules on the four gaps: purchases at or below SBD 10,000 (LI-05) and a tender of exactly SBD 5,000,000 (LI-07).
- [ ] TPU confirms the intended meaning of the drafting errors (LI-09, LI-11) and the FIDIC form above SBD 2.5M (LI-12).
- [ ] Attorney-General opinion on electronic signatures (LI-02) and electronic communications as "in writing" (LI-15).
- [ ] Minister and TPU agree a timetable for amending the Regulations to permit electronic submission and opening (LI-01). Phase 3 depends on it.
- [ ] TPU policy on whether e-GP supplier registration may ever be compulsory (LI-08), before Phase 2 builds registration.
- [ ] TPU confirms the procuring-entity list and whether provincial governments are in scope (`config/procuring-entities.yaml`).
- [ ] TPU supplies the gazetted public holiday list for working-day calculations.
- [ ] National Archives confirms electronic records satisfy reg 88 (LI-06).
- [ ] SIG ICT Services confirms data-centre capacity for the primary site and a separate DR site.
- [ ] The committed `docker compose build core` is run once on a SIG build host. (In the cloud sandbox used for Phase 1, the image was built from a proxy-aware copy of the upstream Dockerfile at the same pinned commit, because the sandbox blocks direct container egress.)

## Decisions for the Gate 1 meeting

| ID | Decision | Options | Recommendation |
| --- | --- | --- | --- |
| D-01 | Hosting | SIG ICT Services data centre with DR site; or a sovereign Pacific cloud region | SIG ICT Services, subject to the capacity check above |
| D-02 | Document storage | SeaweedFS (Apache-2.0, now in the stack); Ceph RGW; Garage | Keep SeaweedFS for Phases 1-2; test write-once retention before Phase 3 bid storage, with Ceph RGW as fallback. MinIO, named in the plan, is no longer published on Docker Hub. |
| D-03 | MongoDB licence | ProZorro requires MongoDB, licensed under SSPL (not OSI-approved). SSPL obligations apply when offering MongoDB itself as a service, which SIG would not do. | Accept, with AG confirmation |
| D-04 | Notifications engine | n8n (Sustainable Use License, source-available, not OSI); Node-RED (Apache-2.0); a small in-house service | Decide before Phase 2 builds supplier alerts. The plan called n8n open source; it is not. |
| D-05 | Commodity classification (RFI S10) | UNSPSC (registration with its owner); CPV (published by the EU, used natively by the core) | CPV, unless development partners require UNSPSC |
| D-06 | Identifiers | Register Solomon Islands schemes with org-id.guide (replacing provisional SB-SIG, SB-CHR) and an OCDS OCID prefix with the Open Contracting Partnership | Register both in Phase 2 |
| D-07 | Core fork ownership | Who maintains the SIG fork of openprocurement.api and merges upstream security fixes | Named TPU/ICT owner plus integrator support contract |
| D-08 | Single sign-on for reporting and notifications | Metabase OSS and n8n's free edition do not offer OIDC single sign-on; they keep separate logins | Accept for internal admin users in Phase 2; revisit if wider access is needed |

## Before any shared or production deployment

- Keycloak runs `start-dev` over HTTP; switch to `start` with a hostname and TLS.
- OpenSearch has its security plugin disabled; enable TLS and authentication.
- Put a TLS reverse proxy in front; services already bind to 127.0.0.1 only.
- Pin every third-party image by digest, not just tag.
- Back up MongoDB, Postgres and storage to the DR site, and test a restore.
- Replace the in-country service placeholders in `core/service.ini.template` (`*.egp.internal`) with real services, or disable the features that call them.

## Changes from the plan

| Plan said | Phase 1 did | Why |
| --- | --- | --- |
| MinIO for storage | SeaweedFS | `minio/minio` no longer exists on Docker Hub |
| (upstream) bitnamilegacy MongoDB image | Official `mongo:7.0.14` | The legacy image receives no security updates |
| n8n described as open source | Kept, licence flagged (D-04) | It is source-available, not OSI open source |
| (upstream) uv image from ghcr.io | Same digest from Docker Hub | One less foreign registry in the build chain |
