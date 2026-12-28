# Empirical validation progress

Baseline: `a5a72d38a4a1988c272beae426ea897664d554e3`.
Branch: `codex/empirical-model-validation`.

## Preservation boundaries

Do not edit the manuscript, original synthetic data/scripts/results, production
database, existing mastery records or the 1,000-item question bank. New research
lives in `research/validation/`; raw educational data and row-level predictions
stay outside Git and outside the application database. Only aggregate verified
results may be published on the website. Preserve the existing BKT equations.

## Stages and status

1. Repository/manuscript inspection — COMPLETE; preferred dataset access PARTIAL.
   Existing simulator explicitly includes a group-specific efficiency bonus;
   current hard-null disables the adaptive policy too. A new ablation must keep
   the policy active when setting its bonus to zero. Original code stays intact.
   Latest located manuscript: outputs/research-paper-targeted/
   MathMind_AI_original_targeted_edits.docx read completely without editing.
   A 44-file SHA-256 preservation manifest covers original research, BKT,
   question bank and manuscript. See research/validation/preservation_manifest.json.
   ASSISTments official page links a corrected collapsed dataset and warns that
   older files contain duplicates. Its terms must be read before processing.
   KDD official DataShop download is currently inaccessible through web extraction;
   licensing/access remains unresolved. Corrected ASSISTments downloaded but
   NOT analysed: full linked terms require Google sign-in; user cannot access.
   Do not substitute a mirror to evade the terms requirement.
   Official Junyi Academy Kaggle v9 metadata explicitly grants CC BY-NC-SA 4.0.
   Downloaded publisher content metadata and problem log; no demographics file.
2. Frozen protocol at research/validation/protocol.json; preprocessing COMPLETE.
   Raw data is outside Git in ../empirical-data. Student sampling scans the
   entire archive before chronological history truncation; no early-row sample.
   Timestamp schema audit required outcome-blind single representatives per
   learner/time batch. Protocol amendment checkpoint b22f6bd preceded fitting
   and test scoring. Initial strict audit retained. Final eligible population:
   1,607 learners, 79,705 events; 253 test learners, 12,542 test events.
3. Eight empirical predictors INCLUDING small CPU DKT — EVALUATED and VERIFIED.
   PFA AUC .7058, default BKT .5861, calibrated BKT .5983. Calibration improves
   Brier .2772 -> .2111; PFA .1941. DKT .5430 AUC; validation still improving
   at the fixed five-epoch budget, so no model-class inferiority claim.
   Six BKT fits converged; PFA C=.1 chosen on validation only. Test bootstrap
   uses 200 student clusters. Independent rank-AUC/metric and Brier-CI checks PASS.
4. Paired synthetic ablations — RUN COMPLETE and VERIFIED against original maths.
   100 seeds x 60 paired learners x eight policies x six tracer settings.
   New outputs are under research/validation/outputs, not original study paths.
   Combined/no-bonus post difference -.055/20; assumed alpha=.25 +.410/20.
   Negative findings retained. Paired Monte Carlo CIs are not participant CIs.
5. Reports/figures/transfer decision — COMPLETE; bkt-default-v1 retained.
   No validated SAT transfer; no external parameters enabled or mastery rewrite.
   All 44 preservation hashes PASS. Nine numerical/preservation tests PASS,
   including causal DKT future-label checks. Independent skill-vocabulary audit PASS.
   New report and four standalone PNG/SVG figures at research/validation/outputs.
6. Model Validation dashboard/API IMPLEMENTED; deployment IN PROGRESS.
   First frontend build caught an ES target mismatch (replaceAll); fixed.
   First backend test invocation omitted the local sympy path; correcting the
   test environment corrected. Full local suite: 1,222 PASS; frontend build PASS;
   local functional script: 13/13 PASS. GitHub CI run 50601981775 at checkpoint
   57dd45d passed SQLite, PostgreSQL and frontend/Docker production builds.
   Extra research verification and report-link fixes are being checkpointed;
   no fitted model or question-bank change since that verified application build.
   Production database/environment unchanged. Staging remains the initial target.

## Deployment checkpoint

- Release 55a52e40ecc2afb4284886ab4494da78b2f37fc2 live on staging;
  Render deploy dep-dcjp4ktbedkc73becnpg. CI 50602225269 PASS:
  SQLite 1,222 tests, PostgreSQL 1,222 tests, frontend and Docker builds.
- Deployed functional checks 13/13 PASS; aggregate publication checks 4/4 PASS.
  Evidence saved outside Git under outputs/model-validation/.
- Real browser: metric/model/tracer controls update measured results; calibration
  and ROC charts render, no console errors; 390px layout has no page overflow.
  Tables scroll horizontally. Existing research tools remain separate.
- Final small presentation refinement: three-decimal chart tooltips/timings,
  heading hierarchy, readable mobile captions and keyboard-focusable table
  scroll regions. Production frontend build PASS after this refinement.
- A reusable read-only research publication/access-control smoke script added.
  Final staging verification will be recorded after this checkpoint deploys.

## Final verified review release

- Deployed application commit **f315d89efee03dd45da818a3ccf50f16e509faed**.
  Render staging deploy **dep-dcjp75gn74is739976p0** is LIVE.
  Review: https://mathmind-staging.onrender.com/research
- Final CI **50602739071** PASS: all 1,222 backend tests on SQLite and all
  1,222 on PostgreSQL, frontend production build and complete Docker build.
- Final deployed HTTP checks PASS: 13 functional checks plus five publication
  and administrator-access checks. Missing/invalid admin credentials rejected.
- Real browser PASS on final release: example-score onboarding and generated
  weekly plan, hint/bookmark, wrong answer/explanation, saved session, mistake
  filtering, successful retry, diagnostic autosave/flag/submit/results and
  recommendations. Research controls/charts render; no console errors.
  At 390px, page width stays within viewport and both wide tables have bounded,
  keyboard-focusable scroll regions. Viewport override reset after testing.
- Unchanged production read-only checks PASS: frontend/assets/routes, public
  question/lesson inventory and PostgreSQL-connected health. No production
  deploy, database migration, environment change or student write performed.
- BKT source, question bank, original research and manuscript hashes remain
  preserved (44-file verification). No external row-level data is in Git or
  the platform DB. bkt-default-v1 remains the only enabled model.
- Evidence/report bundle: workspace outputs/model-validation/. Detailed
  methodology and results are also in research/validation/outputs/report.md.

### Explicit remaining research limitations

The implemented Junyi benchmark and simulation publication are verified. The
requested ASSISTments/KDD replications remain BLOCKED by unverified full terms
and/or access, not completed. No validated SAT-domain transfer, independent
educator validation, participant intervention effect or learning-gain claim is
established. DKT is a limited five-epoch CPU comparison; additional tuning and
multi-split/refit uncertainty belong in a separately frozen follow-up protocol.
Do not modify the manuscript or deploy external fitted parameters on the basis
of this result. Staging is ephemeral SQLite; research artifacts are committed,
while existing production PostgreSQL remains the durable student store.

## Authorised finalisation — 20 December 2026

The user approved the validation results and explicitly authorised updating the
targeted-edit manuscript. This supersedes the earlier no-manuscript-edit boundary
for that document only. Its original 12-page DOCX/PDF and original archive are
preserved in outputs/research-paper-targeted/baseline-source/ outside Git.
The frozen original manuscript digest remains unchanged; preservation checks use
an explicit baseline-file argument instead of replacing the original hash.

- Branch: codex/mathmind-finalisation. No additional dataset or website feature.
- Existing manuscript updated directly; 17-page Word/PDF, same title/subtitle,
  original nine main sections, body type, styles and four original image bytes.
  Six total figures, 11 editable native equations, 18 verified references.
  Sixteen original paragraphs updated for consistency; 229 retain their text.
- All eight models' 32 point estimates and 32 uncertainty intervals transcribed
  and independently checked; fitted BKT parameters, calibration, timing and
  paired ablation findings incorporated. Original study results unchanged.
- Microsoft Word exported the PDF; Poppler rendered all 17 pages. Every page
  inspected; final notation change affects only page 4 and was rechecked.
  Source diagrams/styles are byte-preserved; table/caption/reference flow fixed.
- Current publisher v9 metadata reconfirms CC BY-NC-SA 4.0. Attribution,
  transformations, share-alike and noncommercial publication scope recorded in
  research/finalization/PUBLICATION_TERMS.md and publication_receipt.json.
- Original BKT, PostgreSQL schema, question bank and fixed forms remain identical
  to production a5a72d3. No external rows or fitted model will be deployed.
- Root README refreshed against actual features/configuration and real results.
  Production rollback plan records both prior Render deploy IDs and source SHA.
- Independent empirical verifier PASS after manuscript update, with original
  manuscript explicitly resolved to its preserved baseline; all 44 hashes PASS.
- Final application commit: a500231bc5a1774806eb9714278c3c6a6a1a67d1.
  The remote main merge-only history was preserved before fast-forward promotion.
- Final CI 50606686676 and production-branch CI 50607043631 PASS: complete
  SQLite/PostgreSQL backend suites (1,222 tests each), frontend production build
  and complete staging Docker image. Nine research tests and the independent
  empirical/preservation verifier PASS.
- Final staging deploy dep-dcjpqrc9v7es73aqif70 LIVE at the same application SHA;
  13 functional checks plus five publication/admin-boundary checks PASS.
- Production frontend dep-dcjpsfgm7kps739v1ang and backend
  dep-dcjpsfgm7kps739v1ahg are LIVE at the application SHA above. Ten production
  read-only HTTP checks PASS, including PostgreSQL live-query health, public
  bank inventory, routes/assets, exact aggregate publication and protected
  administrator endpoints. No production learner writes or environment changes.
- Production real-browser checks PASS: all eight models render; Brier metric,
  PFA calibration (ECE 0.021) and lower-learning ablation controls update;
  graphs render with no console errors. At 390px the document is 375px wide
  within the viewport; wide tables remain bounded scroll regions. Override reset.
- Rollback tag mathmind-production-before-validation-20261220 is pushed and
  pins a5a72d3. Prior Render deploy IDs and database-preserving steps are in
  docs/PRODUCTION_RELEASE.md; deployment evidence is in
  research/finalization/deployment_verification.json.
- Final editable DOCX/PDF and portable reproducibility ZIP are delivered in
  outputs/research-paper-targeted/. The unpacked delivered ZIP passes checksum,
  legacy archive, aggregate consistency and all 44 original-file checks. Raw
  external/student records, fitted models and credentials are excluded.
- Finalisation complete. Original BKT remains deployed; no SAT transfer or
  participant learning-effect inference is introduced. Any later documentation
  checkpoint is separate from the verified application SHA above.

Remote main's merge-only commit (6605c81) was merged without file changes into
the finalisation branch, preserving its history. Both main and the existing
production branch were safely fast-forwarded; no force push was used.

## Authorised individual-account follow-up — 20 December 2026

The user explicitly requested individual student sign-in and authorised relaying
the targeted privacy requirement to this development thread. Work is isolated
on codex/student-sign-in from finalisation checkpoint dd59840. No manuscript,
archive, empirical/synthetic output, question or BKT equation is changed.

- Implemented fresh username/password accounts; Argon2id passwords, opaque
  eight-hour revocable sessions, one-use saved recovery codes, database-backed
  per-IP/per-user limits and server-stored display profiles.
- Frontend gates personal routes and restores the server identity on reload;
  no shared/default identity or compiled credential fallback. API checks all
  student ownership, including request-body IDs and assessment sessions.
- Existing research credentials exchange for expiring browser sessions; direct
  privately issued credentials remain compatible. New accounts cannot claim
  existing student/demo history. Research administrator gate is unchanged.
- Migration is three additive tables plus an index only. Preserve existing
  PostgreSQL rows/environment, model equations and fixed forms. Account rollback
  must preserve isolation; see docs/STUDENT_ACCOUNTS.md.
- Local backend suite: 1,250 PASS (one upstream deprecation warning).
  Focused account/token suite after follow-up safeguards: 32 PASS.
  Production frontend build PASS. Local socket HTTP attempts were blocked by
  host loopback connectivity; no successful local HTTP check is claimed.
- Application checkpoint 1f7a640 is LIVE on staging
  (dep-dcjtemou01pc73ej99e0). CI runs 50631021010 and 50631020575 PASS on
  SQLite/PostgreSQL (1,250 tests each), frontend production and Docker builds.
- Staging checks PASS: ten account lifecycle/isolation checks, all 13 existing
  functional checks (including fixed forms/exports) under an individual account,
  and five publication/admin-boundary checks. The smoke script now selects an
  active bank question instead of retired alg_001 and reuses HTTP connections
  to avoid host DNS flakiness; no application correction was required.
- Browser PASS: registration/recovery-code acknowledgement, fresh onboarding,
  goal/focus/routine generation, refresh, test answer autosave/reload, sign-out,
  return sign-in, server-stored profile edit/reload and sign-out all. Mobile
  width is bounded (375px document within 390px viewport); no console errors.
  Browser QA is signed out, and the temporary viewport override was reset.
- The first production promotion was subsequently corrected and fully verified
  as recorded below; there are no remaining implementation/deployment steps.
- 840c9e6 passed final CI/staging and was promoted to production. During final
  source review, PostgreSQL REAL timestamp precision was identified in the new
  auth tables. Follow-up widens only their epoch fields to DOUBLE PRECISION;
  adds exact expiry-boundary and early-auth-schema preservation checks. No
  historical student/BKT columns or values are touched. Final verification
  continues on that correction before completion.

### Final verified account release

- Deployed commit 4288a2f3c1ffee69b656d81e2262768aa56520b0. Final CI run
  50632341580 PASS: PostgreSQL 1,252 tests, SQLite 1,251 tests with the one
  PostgreSQL-only check skipped, frontend production and full Docker builds.
  The PostgreSQL job confirms the early auth-column upgrade preserves records
  and active sessions; the expiry boundary test passes on both databases.
- Corrected staging dep-dcjtknm0tbcc7390m6qg LIVE: ten account checks and all 13
  functional checks PASS. Five publication/admin checks also PASS. Frontend
  application code/assets are unchanged from the fully browser-tested release.
- Production frontend dep-dcjtlmks728c73c6vfhg and backend
  dep-dcjtlmks728c73c6vfc0 LIVE at the final deployed SHA. Existing PostgreSQL,
  secrets, CORS and all environment values retained. Only new auth tables and
  their timestamp widening are applied; existing learner/mastery rows preserved.
- Production checks PASS: ten account lifecycle/isolation checks using two new
  QA learners only; five read-only functional checks with live PostgreSQL health;
  five research publication/admin-boundary checks. No existing learner writes,
  research enrolment, credential exposure or research-statistic changes.
- Production real browser PASS with one additional new, clearly labelled QA
  learner: cross-origin registration, recovery-code acknowledgement, fresh
  overview, refresh identity restoration, adaptive question delivery, correct
  answer/explanation, completed session, progress persistence across refresh
  and sign-out/sign-in, then sign-out all. No console errors. Mobile page width
  375px within 390px viewport; temporary override reset. Browser QA signed out.
- Authenticated rollback tag mathmind-student-accounts-verified-20261220 pushed.
  docs/STUDENT_ACCOUNTS_RELEASE.json records deployment IDs, test evidence and
  frozen manuscript/PDF/archive hashes. Research source, empirical outputs,
  question bank and BKT equations are unchanged by this account branch.
- Final checksum check observed a separate local Word/PDF revision relative
  to the frozen research release. Account work did not edit or revert those
  documents and does not claim to have reviewed the separate revision. The
  reproducibility ZIP remains unchanged and retains the frozen release Word/PDF.
  Both sets of hashes are explicitly distinguished in the deployment receipt.
- Final documentation-only checkpoint follows without redeploying production.
  Individual-account follow-up complete.

## Repository completion and Desmos follow-up — 20 December 2026

The user requested final GitHub publication/current README updates, then added
an explicit requirement for openable Desmos access during question solving before
the final push. Work is on codex/project-completion; existing manuscripts,
question/model content, research estimates and student records remain intact.

- Calculator checkpoint dbb1c9bdf5e91791e7d41fb4263224175b58227a is LIVE on
  staging (dep-dck1h4gu01pc73eopaqg). Full CI runs 50660604512 and 50660604252
  PASS: SQLite/PostgreSQL suites, frontend production and complete Docker builds.
- On-demand official Desmos College Board testing calculator is embedded in a
  sandboxed, no-referrer frame. No account/question data or API key is passed.
  Practice and all active assessment modes expose the same calculator control.
- Staging real-browser PASS: actual Desmos load and 3/12=0.25 evaluation;
  close/reopen and next-practice-question state retention; keyboard movement,
  pointer drag constrained to viewport, expansion/restoration and focus return.
  SAT answer 11 saved before opening and survived reload; timer continued from
  34:35 to 34:05 during the calculator checks. Mobile dialog bounds stay within
  390px viewport; graph/expression switching, modal inert boundary and closure
  were checked. No console errors; sign-out removed all calculator frames.
- Current root/backend/research guides and deployment/onboarding/content notes
  are being updated for the completed platform. The three original synthetic
  READMEs are frozen preservation inputs and remain byte-identical; a current
  research index explains their historical scope.
- The separately completed 20-page academic revision and its local verification
  report were inspected. Final publication will supply its Word/PDF alongside
  the unchanged frozen ZIP (which retains its 17-page integration checkpoint).
  No editorial or research result is being rewritten in this publication pass.
- Artifact publication checks PASS: current Word/PDF match the academic-pass
  digests; 20 PDF pages, six figures, nine unchanged table contents, 22 native
  equations and 18 unchanged references. A public verification copy omits local
  machine paths. Original documents are not edited; release assets are copies.
- Frozen archive unpack/portable verifier PASS: 233 file hashes, 44 preserved
  original files, eight empirical models and 48 ablation summaries. All nine
  research tests PASS after documentation edits. Relative-link check PASS across
  17 current guides and 85 local targets. Frozen synthetic READMEs are unchanged.
- Six release downloads were uploaded to a draft GitHub release, then downloaded
  to a separate directory. Every file's actual size and SHA-256 matches the
  verified local manifest, including the checksum file itself.
- Final application commit ec58688b2405210fe7b695add7634f050232aef9 passed CI
  50662301034: 1,252 PostgreSQL tests; 1,251 SQLite tests with one PG-only skip;
  frontend production and complete Docker builds. Final staging
  dep-dck1oelbedkc73bokm70 passed 13 functional, ten account and five publication
  checks. GitHub main and the existing production branch were safely fast-forwarded.
- Production frontend dep-dck1pk8473hc73di474g and backend
  dep-dck1pk8473hc73di46v0 are LIVE at ec58688. Five public functional checks
  (including PostgreSQL live-query health) and five publication/admin checks PASS.
  Real browser PASS with one new labelled QA learner: actual Desmos 2+3=5,
  practice/SAT access, mobile bounded dialog, continuing timer 35:00 to 34:20,
  answer 11 preserved after reload and sign-out removing every calculator frame.
  No console errors; viewport reset, QA signed out and no research enrolment.
- Repository About description/homepage now reflect the completed live platform.
  Final current READMEs, deployment/content/onboarding guides, documentation and
  research indexes, changelog, manuscript versions and release manifests are in
  GitHub. Existing PostgreSQL records/environment, bank, BKT and frozen research
  inputs are preserved. No manuscript edit or new experiment was performed.
- The final documentation receipt/tag checkpoint does not change deployed
  application logic. Release mathmind-final-2026-12-20 supplies the six verified
  downloads; its source includes this complete project documentation.

## Frozen evaluation safeguards

- Fixed student-level train/validation/test partitions; chronological histories
  within each learner. Freeze global parameters before testing. Predictions use
  only earlier responses, with the same online-history allowance for every model.
- Training-only skill vocabulary/feature transformations. No hints, correctness
  counts, outcome-derived times or current-response aggregates as predictors.
- Explicit duplicate/missing/multi-skill exclusions and chronological tie policy.
- Accuracy, ROC-AUC, log loss, Brier, calibration bins and efficiency under common
  conditions. Student-cluster bootstrap uncertainty and paired model comparisons.
- Synthetic ablations use separate paired populations/seeds and report modelling
  assumptions, not empirical treatment effects. External prediction performance
  alone cannot justify SAT parameter transfer or an educational-outcome claim.
- Default deployment decision is KEEP the original model until SAT transfer is
  supported. Version labels/rollback must not reinterpret old mastery silently.

Update this file at every checkpoint with commands, result paths and any blocks.
Do not present planned or pending experiments as completed results.

## Server wake-up recovery checkpoint
- Added an anonymous health preflight, bounded automatic retries, visible cold-start/offline status and manual/online retry. Existing pages stay mounted during later reconnects; writes are never replayed.
- Local: 15 connection safeguards passed; TypeScript/Vite production build passed. Backend, question bank, manuscript and research results unchanged.
- Deployment verification pending; see docs/CONNECTION.md.


## Server wake-up recovery verified
- Deployed application fe7afb83b09b1b3616dae357b76a1975bc00ce94 to staging and production. Receipt: docs/CONNECTION_VERIFICATION.json.
- CI passed: 15 connection tests, 1,252 PostgreSQL tests, 1,251 SQLite tests (one PostgreSQL-only skip), frontend and Docker builds.
- Staging: 13 functional and 10 account checks. Production: five read-only API/frontend/PostgreSQL checks. Browser: automatic recovery, prolonged-outage retry, one fixture sign-in write, staging and production entry/reload passed.
- No backend source, hosting plan, environment, student records, manuscript, bank or research results changed. Mobile viewport override did not apply in the test browser; no mobile browser result claimed.


## Free hosting continuity preparation
- User requires zero recurring charges. Proposed Neon Free PostgreSQL migration; published no fixed trial expiry, subject to usage quotas.
- Source Render database remains available and unchanged; expires 2027-01-17 22:26:37 UTC. External allowlist remains closed. No records exported or copied.
- Prepared docs/FREE_HOSTING.md with complete backup/restore verification, final write pause, preserved credentials and rollback safeguards. Runtime code, manuscript and research outputs unchanged.
- Access resolved with the user's connected Neon account and explicit approval of temporary single-IP source export access. Production is not yet migrated.
- A complete consistent PostgreSQL 16.16 backup restored into a private Neon rehearsal branch. All 21 application tables, row fingerprints and schema/index/constraint/sequence definitions match. Production Neon remains empty until the final frozen snapshot; private records and credentials are outside Git.
- Added an opt-in API maintenance guard for coordinated cutover and a health-query aggregation to avoid transferring the whole question bank on every probe. SQLite suite: 1,253 passed, 1 skipped. PostgreSQL CI, staging and live cutover remain pending at this checkpoint. No question, BKT, manuscript or research output changed.

## Free hosting migration verified — 28 December 2026

- Resolved the earlier free-hosting access block and completed production cutover
  to user-owned Neon Free, Oregon, PostgreSQL 16. No paid plan, billing method,
  new authentication provider or question/model/research change was introduced.
- Rehearsed a complete snapshot privately, then deployed the tested maintenance
  guard and froze production. Waited for the previous instance to drain before
  taking the final consistent custom-format backup. Transactional restore and
  complete row/schema/constraint/index/sequence comparisons passed for all 21
  tables, again after real production startup, before reopening access.
- Source database is intact; approved temporary /32 export access was removed
  and the original empty external allowlist verified. Private dumps, credentials
  and detailed manifests remain outside Git with restricted local ACLs.
- Corrected Render's TLS trust-path issue using its explicit Linux CA bundle
  with verify-full; deployed successfully and reopened at 15:42:08 UTC.
  Internal probes now use /healthz so idle database compute can suspend.
- Verified source commit 4fe54f8: PostgreSQL 1,255 passed; SQLite 1,254 passed and
  one PostgreSQL-only skip; 15 frontend connection tests; production frontend
  and full staging Docker builds passed. CI run 52325240572.
- Staging: 13 functional, 10 account and five research publication checks passed,
  plus maintenance-on/off recovery. Production: five public functional, 10 new-QA
  account/isolation/recovery and five research publication checks passed.
- Real browser: fresh account, goal-led setup, plan persistence after refresh,
  bookmark, correct numeric answer/explanation, completed session/history,
  return sign-in, Desmos iframe load and all-session logout passed. No console
  errors observed. QA activity was not enrolled as research participation.
- Updated README/deployment/backend/current-status/runbook documentation and
  docs/FREE_HOSTING_RELEASE.json. The retained source's expiry no longer governs
  the live application. Free plan usage caps and cold starts still apply.
- No manuscript, frozen research input/output, BKT equation/default, original
  student record or question-content edit was made in this migration.
