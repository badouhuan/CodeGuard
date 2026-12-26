# API preflight and transport diagnostics

- THU `/models`: successful; `coder` and `ornith-35b` were listed.
- `coder` minimal chat: HTTP 500; excluded before the frozen comparison.
- `ornith-35b` minimal chat through PowerShell: returned `{"ok":true}` (usage 1,247 tokens; not counted in experiment).
- First Python urllib experiment request: HTTP 403; saved under `runs/experiment-v1/records/`, excluded from the live comparison.
- Identical prompt sent through PowerShell: model returned FAIL and a valid input `5 3` for 10055 D. Diagnostic call only (1,638 tokens); not reused as a formal observation.
- The live experiment uses PowerShell Invoke-RestMethod with the same provider, key and model, and a separate frozen configuration. No alternate key was used. All cases are re-requested; diagnostic calls are excluded from the comparison.

