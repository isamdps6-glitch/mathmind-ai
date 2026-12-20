# Production promotion and rollback

This document records the historical research release at a500231. The subsequent
mandatory-account release is recorded in [STUDENT_ACCOUNTS_RELEASE.json](STUDENT_ACCOUNTS_RELEASE.json).
For live promotion/rollback, follow [STUDENT_ACCOUNTS.md](STUDENT_ACCOUNTS.md):
preserve account enforcement, and never restore the old anonymous-demo artifact
with its old authentication setting against current student records.

The validated research build is promoted through the existing Render services
in the user-confirmed **isam’s workspace** (`tea-dchs3t8n74is73arqgcg`).

| Resource | Existing identifier | Source |
|---|---|---|
| Frontend | srv-dciqj1ss728c73dv0mm0 | deploy/render-postgres, static dist |
| Backend | srv-dcir6p8n74is739oh4v0 | deploy/render-postgres, backend/ |
| Staging | srv-dcj6jmks728c73cji1fg | codex/mathmind-upgrade, Docker |

Publication terms are recorded in
[PUBLICATION_TERMS.md](../research/finalization/PUBLICATION_TERMS.md). Only
verified aggregate research artifacts are deployed; no external records or
trained model are shipped. Applicable derived artifacts retain CC BY-NC-SA 4.0
attribution and share-alike terms within the noncommercial research publication.

## Record and configuration safeguards

- Existing PostgreSQL remains connected through its existing environment.
  No database provisioning, migration, reset, export or restore is required.
- BKT equations, database schema/adapter, question bank and fixed forms are
  byte-identical to pre-validation production commit
  `a5a72d38a4a1988c272beae426ea897664d554e3`.
- The only enabled model is `bkt-default-v1`; absent model configuration selects
  the same defaults. No student mastery state is recalculated or relabelled as
  an external calibrated state.
- Keep every existing environment value, including database URL, HMAC secret,
  research token and student-auth mode. No secret is copied into this document,
  frontend assets or the reproducibility archive.
- Full write-mode acceptance checks use isolated staging and synthetic QA
  learners. Production verification uses public/read-only endpoints and
  database-connected health; it does not extract or change student records.

## Verification and promotion

1. Commit the finalisation branch and run full SQLite/PostgreSQL CI, frontend
   production and staging Docker builds. Numerical research checks and manuscript
   source/figure/style checks are separate.
2. Fast-forward the existing staging branch, verify its live deployment and run:

   ```powershell
   python backend/scripts/verify_deployment.py https://mathmind-staging.onrender.com --full-staging
   python backend/scripts/verify_validation_deployment.py https://mathmind-staging.onrender.com
   ```

3. Pin the current production commit with the release rollback tag. Record the
   current frontend/backend deploy IDs before promotion. Fast-forward the
   existing production branch only after terms and checks pass; do not force-push
   or change Render settings. Both services auto-deploy from that branch.
4. Wait until **both** Render deployments are live at the intended commit, then:

   ```powershell
   python backend/scripts/verify_deployment.py https://mathmind-api-tqxo.onrender.com --frontend https://mathmind-ai-6xwf.onrender.com
   python backend/scripts/verify_validation_deployment.py https://mathmind-api-tqxo.onrender.com --frontend https://mathmind-ai-6xwf.onrender.com
   ```

5. Inspect the production research page in a real browser, including controls,
   graphs, direct reload and mobile layout. Record observed deployment IDs, SHA,
   checks and links in RESEARCH_PROGRESS.md. A trigger alone is not verification.

## Rollback

Verified live application release: `a500231bc5a1774806eb9714278c3c6a6a1a67d1`.
Frontend deploy: `dep-dcjpsfgm7kps739v1ang` (live 20 December 2026).
Backend deploy: `dep-dcjpsfgm7kps739v1ahg` (live 20 December 2026).
Staging deploy: `dep-dcjpqrc9v7es73aqif70` at the same revision.
The complete acceptance record is in
[deployment_verification.json](../research/finalization/deployment_verification.json).

Prior production source:
`a5a72d38a4a1988c272beae426ea897664d554e3`.
Prior frontend deploy: `dep-dcje30u0tbcc738hqucg`.
Prior backend deploy: `dep-dcje30u0tbcc738hqu70`.
Rollback tag: `mathmind-production-before-validation-20261220`.

If a regression appears, roll each affected Render service back to its recorded
prior deploy while the build artifact is retained. Verify the resulting live
revision, API/DB health and frontend. **Do not restore or reset PostgreSQL**:
both application versions use the same schema, equations and records.

Render rollback disables automatic deployments and does not restore database
state. Check the resulting auto-deploy setting and re-enable the intended
workflow only after resolving the regression. If the old artifact is no longer
retained, deploy the pinned prior Git revision through Render's supported
specific-commit workflow, preserving the existing environment and database.
Never force-push the production branch or infer that a service rollback reverts
student activity. See [Render rollback documentation](https://render.com/docs/rollbacks).
