# Recovery baseline

Historical recovery checkpoint, retained as an audit trail. Recovery and the
subsequent platform upgrade are complete. For the current bank, tests, student
accounts and deployment, see the [project README](../README.md) and
[final project status](PROJECT_STATUS.md). Counts and environment details below
describe the initial recovery baseline, not the current release.

Development branch: `codex/mathmind-upgrade`, based on `879ad1b`.

The original checkout remains unchanged. This checkout includes its Git history,
modified question bank and all untracked research source/data/figures. Generated
caches, dependencies, environment files and the live local database were not
copied into source control. `recovery/source-inventory.json` records hashes of
all 107 original source, research and database files without exposing records.

Claude's last session was inspected. It stopped immediately after writing 65
questions and before mirroring them to the frontend. Its only tracked change was
`backend/data/questions.json`. The original 16 IDs were reused for different
questions, including replacement of a calculus item. Database seeding uses
insert-ignore, so changing JSON alone cannot update already-seeded questions.

Both question versions are preserved verbatim in `recovery/`. The upgrade keeps
legacy question rows immutable for historical attempts, retires them from new
selection, and gives recovered items distinct `c65_` IDs. Corrections include
the median explanation's invalid claimed ordering, an ambiguous polynomial
question missing `= 0`, similarity ratio direction, and inflated difficulty tags.
The legacy calculus item is retained only for historical integrity.

Baseline: all 20 existing backend tests pass on a throwaway SQLite database.
The original BKT equations and parameters are preserved. Research scripts and
synthetic outputs remain separate from application records; their different
four-topic taxonomy is intentional and is not silently rewritten as SAT data.

The original frontend build uses local installed dependencies. Registry access
in the sandbox initially failed, so the existing dependency installation was
copied into this isolated checkout for verification.
