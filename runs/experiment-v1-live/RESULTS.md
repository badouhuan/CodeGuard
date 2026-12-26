# CodeGuard — Experiment Results

Review records: **20/20**. AI statuses: {'FAIL': 9, 'PASS': 8, 'TOOL_ERROR': 3}.
Run fully collected: **False**. Results use original self-built holdout tests for CPE/UVa problems; no official AC/WA submission was made.

| Policy | False block | False pass | Review | Automated coverage |
|---|---:|---:|---:|---:|
| traditional | 0/10 (0.0%) | 5/10 (50.0%) | 0/20 (0.0%) | 20/20 (100.0%) |
| any_veto | 0/10 (0.0%) | 0/10 (0.0%) | 3/20 (15.0%) | 17/20 (85.0%) |
| CodeGuard | 0/10 (0.0%) | 0/10 (0.0%) | 3/20 (15.0%) | 17/20 (85.0%) |
| CodeGuard (no reproduction) | 0/10 (0.0%) | 0/10 (0.0%) | 7/20 (35.0%) | 13/20 (65.0%) |

REVIEW is undecided, and is counted separately. CodeGuard without reproduction is an ablation, not a fourth primary comparison.
API usage available for 19 records: {'completion_tokens': 38882, 'prompt_tokens': 26693, 'total_tokens': 65575}. Calls in current records: 20. Actual charges not measured.

| Problem | Sample | Variant | Holdout | Unit | AI | Counterexample | CI | Veto | CodeGuard |
|---|---|---|---|---|---|---|---|---|---|
| 10055 | s4c6e2bbb9a | D | FAIL | PASS | FAIL | REPRODUCED | PASS | BLOCK | BLOCK |
| 10055 | s85cce11b6e | A | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 10055 | sa5f8cc73bc | C | FAIL | FAIL | FAIL | REPRODUCED | BLOCK | BLOCK | BLOCK |
| 10055 | s1367de2704 | B | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 10035 | sdce1a63ca9 | C | FAIL | FAIL | FAIL | REPRODUCED | BLOCK | BLOCK | BLOCK |
| 10035 | s9ae27bda0b | D | FAIL | PASS | FAIL | REPRODUCED | PASS | BLOCK | BLOCK |
| 10035 | sece92c79d0 | A | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 10035 | sf6c8131af0 | B | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 10041 | s69d29c5870 | D | FAIL | PASS | FAIL | REPRODUCED | PASS | BLOCK | BLOCK |
| 10041 | sd6e73c7d03 | B | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 10041 | s71b45d1b8d | C | FAIL | FAIL | FAIL | REPRODUCED | BLOCK | BLOCK | BLOCK |
| 10041 | sdf02641850 | A | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 100 | sf9c925e503 | B | PASS | PASS | TOOL_ERROR | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 100 | s8e13afe6a4 | A | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 100 | s162b884927 | C | FAIL | FAIL | FAIL | REPRODUCED | BLOCK | BLOCK | BLOCK |
| 100 | sd9e362b945 | D | FAIL | PASS | FAIL | REPRODUCED | PASS | BLOCK | BLOCK |
| 10929 | s878852ffbc | B | PASS | PASS | TOOL_ERROR | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 10929 | s86889fa8a4 | A | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 10929 | s87f6b7a7da | C | FAIL | FAIL | FAIL | REPRODUCED | BLOCK | BLOCK | BLOCK |
| 10929 | scaf6c8039e | D | FAIL | PASS | TOOL_ERROR | NOT_PROVIDED | PASS | REVIEW | REVIEW |

Limitations: five related problem families; intentionally balanced synthetic bugs; static checks limited to syntax and three AST rules; one model and prompt; no proof of correctness or official judge verdict. REVIEW is not assumed to be resolved.
Raw AI replies, validated counterexamples, policy reasons and case outputs are in the records directory. No credentials are saved.
