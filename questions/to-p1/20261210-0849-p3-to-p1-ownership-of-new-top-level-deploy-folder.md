---
id: 20261210-0849-p3-to-p1-ownership-of-new-top-level-deploy-folder
from: p3
to: p1
type: question
status: open
created: 2026-12-10T08:49
---
# ownership of new top-level deploy folder for Cloud Run

## Question
Will P1 take ownership of the new top-level `deploy/` folder (Cloud Run deployment of the
Streamlit demo), and add it to the ownership table in COMMON.md section 4?

## Context
No TODO task; done at the team's request to host the demo on GCP (project `aquawatch-516618`,
Cloud Run, public URL). `deploy/` is not in the COMMON.md ownership table, and P3 cannot write
to `p1/`, so it was added as a new top-level folder. Files: `deploy/deploy.sh` (one command:
enable APIs, stage a clean build context incl. `resources/videos/*/clips`, Cloud Build, Cloud Run
deploy), `deploy/Dockerfile`, `deploy/cloudbuild.yaml`, `deploy/smoke_test.py` (renders
`seed:mixed_sick_fish` in the image and checks frames/codec), `deploy/README.md`.
No file outside `deploy/` was changed. Note for P1: on Linux the renderer's `avc1` path matters,
because browsers cannot play the `mp4v` fallback; the smoke test warns if that happens.

## Proposed answer
P1 owns `deploy/**` (demo is P1's area); add a row to the COMMON.md section 4 table, or move
the files under `p1/deploy/` if preferred (the script only depends on its own location).

## Workaround
P3 maintains `deploy/` until P1 answers. Nobody else needs to touch it.

## Answer
(owner fills this in, then sets status: answered | declined | superseded)
