# Revive Ṭeʻamim in the cloud

Brief written 2026-12-30. Builds on [hosting-plan.md](hosting-plan.md).

## Goal

Get the Ṭeʻamim web app (`taam.im`) running fully in the cloud.

## Start here (read-only)

1. Read `docs/hosting-plan.md`, `apps/web/lib/cloud-runtime.ts`, the Postgres reader and migration utility merged in September 2026 (PRs 98 and 99), and the branch `codex/vercel-local-worker-rollout`.
2. Establish which phases of the plan are built, which cloud resources already exist (Vercel, Supabase Postgres, Cloudflare R2, Clerk), and what is missing.
3. Give a short status, the decisions needed, and an ordered plan.

Get approval before provisioning services, uploading data, deploying, or changing DNS.

## Decisions needed

- Does "fully in the cloud" mean no Mac at all? The hosting plan keeps the Mac mini as the OCR/import worker.
- Which images go to cloud storage? The plan stops uploads at 9 GB to stay in the free tier, and the OCR crops alone are about 12 GB.
- The open decisions at the end of `hosting-plan.md`.

## Current state (2026-12-30)

Since this was written, `taam.im` has moved to the review site on Cloudflare, and the editor is switched off on the Mac mini.

- The app runs on the Mac mini (M1, 8 GB) through PM2 on port 3000, with a Cloudflare tunnel. Both start only after a desktop login. Fixing that is on hold because of the cloud move.
- `data/app.db`: SQLite, 273 MB, 5,829 verses, 27 patches, unchanged since 2026-09-29.
- `data/imports/manuscripts`: about 14 GB, including about 12 GB in `crops/`.
- `region_ocr_artifacts` holds 7,870 crop paths, stored as absolute Mac paths; `crops/` has 7,800 files. The difference has not been investigated.
- One verified database backup is in `data/backups`, on the same disk as the live database.

## Recently merged

- `scripts/backup-db.sh`: backs up only when the database has changed and keeps 24 copies.
- `apps/web/lib/cloud-runtime.ts`: only Vercel counts as a cloud deployment, so a production build on the Mac mini stays local.

## Done when

- The web app is deployed and smoke-tested against managed Postgres and object storage.
- Data counts match the local SQLite database.
- `taam.im` has been moved, after approval.

Never print secrets from `.env` files.
