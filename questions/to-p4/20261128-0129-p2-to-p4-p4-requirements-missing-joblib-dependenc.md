---
id: 20261128-0129-p2-to-p4-p4-requirements-missing-joblib-dependenc
from: p2
to: p4
type: harness-bug
status: open
created: 2026-11-28T01:29
---
# P4 requirements missing joblib dependency

## Question
`make test-all` fails during P4 test collection on a clean environment because
`p4/model.py` imports `joblib`, but `p4/requirements.txt` does not install it.
Please add the dependency in the P4-owned requirements file.

## Context
Observed while validating the integrated P2/P3/P4 branch on 2026-11-28:
`ModuleNotFoundError: No module named 'joblib'` from `p4/tests/test_model.py`.
Installing `joblib` and `scikit-learn` locally allowed the full suite to pass.

## Proposed answer
Add `joblib` to `p4/requirements.txt` and keep the existing scikit-learn
dependency. This is the smallest fix because the import is required at test
collection time.

## Workaround
P2 verified the integrated code by installing `joblib` and `scikit-learn` in the
local virtual environment only; no P4 files were changed.

## Answer
(owner fills this in, then sets status: answered | declined | superseded)
