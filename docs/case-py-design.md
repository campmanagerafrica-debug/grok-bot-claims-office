# case lifecycle tool: design

The production tool is a single Python command, `case.py`, about 1,300 lines, installed on the self-hosted
server for the external legal agent. It could not be published as code: it is tightly bound to the layout of a private
registry (column letters, Russian section names, folder conventions, file names that contain client data).
This document describes the design instead; [`examples/safe-apply`](../examples/safe-apply) contains a small,
fully generic implementation of the same pattern with its own tests.

## Problem

Opening a case, archiving it, reopening it or changing its money status required the bot to edit 5-8 places by
hand, each as a separate action in an order it chose itself: the case folder, the registry workbook (several
sheets), a case index, a navigation file, a case card, a lists sheet. Forgetting one made the places drift
apart, and the reconciliation check did not cover all of them.

## Commands

```
case.py open     CASE --folder FOLDER --record record.json          [--apply]
case.py archive  CASE --money-status S --reason "..." [...]          [--apply]
case.py reopen   CASE --money-status S --reason "..." [...]          [--apply]
case.py status   CASE --money-status S --reason "..." [...]          [--apply]
case.py rollback [OP_ID]                                             [--apply]
case.py check
```

## Design

- **Dry-run by default.** Everything is prepared in an operation directory; the tool prints a per-file diff,
  the changed workbook cells per sheet, the predicted reconciliation result and warnings. Live files are not
  touched.
- **`--apply` recomputes the plan from scratch**, re-checks the SHA-256 of every input file, then commits in a
  fixed order: new folders, text files, folder move, workbook, pointer last.
- **Automatic rollback on any failure** inside the commit; exit code 4 and a journal entry
  `failed_rolled_back`.
- **Lock file**: a second operation while one runs exits with code 5.
- **Reconciliation prediction.** The tool predicts the check result before committing and stops (code 1) if the
  operation would add a new inconsistency. It never changes the frozen baseline.
- **Warnings need a human.** With warnings, `--apply` is refused (code 3) unless `--warnings-ok` is passed,
  and the bot is required to show the warnings to the owner first.
- **Validation.** Money status is checked against a closed list of 9 values; `--reason` is mandatory and is
  written to the registry history, the case card, the index and the operation journal.
- **Rollback** undoes only the *last* applied operation and refuses if any touched file was edited by hand
  since (exit code 1, naming the file).
- **Journal**: one JSON line per operation (dry-run, applied, rolled back) for audit.

Exit codes: `0` clean/applied, `3` warnings (ask the owner), `1` STOP (would add inconsistencies), `2`
refusal (bad input), `4` commit failed and everything restored, `5` busy.

## Verification

The test report `tests/RESULTS.md` of the production tool lists 57 numbered checks, all PASS (57 of 57), each
run from a clean copy of the real structure: dry-run leaves files untouched; `--apply` with warnings is
refused; archive/reopen/status round trips; two rollbacks in a row restore byte-for-byte; compound and
unnumbered case keys; failure injection at five commit points (two text steps, folder move, workbook, pointer) with full
restore; SHA re-check races; lock contention; invalid input refusals; rollback refused after a manual edit;
a one-off cleanup of leftovers applied and rolled back on a copy; formulas recalculated in LibreOffice with 0
errors. The report was produced during development; it is not re-run in this showcase repo because the test
fixtures contain real client data.
