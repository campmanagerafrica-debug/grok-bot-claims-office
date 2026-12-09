# safe-apply: generic dry-run / apply / rollback sketch

A small, self-contained illustration of the pattern used by the production case tool, on a toy dataset
(`cases.json` + `index.md`). It is a reference sketch, not the production tool.

```
python3 safe_apply.py --root DIR set-status EX-1 closed --reason "done"            # dry run, prints diff
python3 safe_apply.py --root DIR set-status EX-1 closed --reason "done" --apply
python3 safe_apply.py --root DIR rollback --apply
python3 safe_apply.py --root DIR check
python3 -m unittest tests/test_safe_apply.py -v
```

Exit codes: 0 ok, 1 STOP, 2 refusal, 4 commit failed and restored, 5 busy.
