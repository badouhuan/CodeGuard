# CodeGuard — Experiment Results

Review records: **20/20**. AI statuses: {'NOT_RUN': 20}.
Run fully collected: **False**. Results use original self-built holdout tests for CPE/UVa problems; no official AC/WA submission was made.

| Policy | False block | False pass | Review | Automated coverage |
|---|---:|---:|---:|---:|
| traditional | 0/10 (0.0%) | 5/10 (50.0%) | 0/20 (0.0%) | 20/20 (100.0%) |
| any_veto | 0/10 (0.0%) | 0/10 (0.0%) | 15/20 (75.0%) | 5/20 (25.0%) |
| CodeGuard | 0/10 (0.0%) | 0/10 (0.0%) | 15/20 (75.0%) | 5/20 (25.0%) |
| CodeGuard (no reproduction) | 0/10 (0.0%) | 0/10 (0.0%) | 15/20 (75.0%) | 5/20 (25.0%) |

REVIEW is undecided, and is counted separately. CodeGuard without reproduction is an ablation, not a fourth primary comparison.
API usage available for 0 records: {}. Calls in current records: 0. Actual charges not measured.

| Problem | Sample | Variant | Holdout | Unit | AI | Counterexample | CI | Veto | CodeGuard |
|---|---|---|---|---|---|---|---|---|---|
| 10055 | s4c6e2bbb9a | D | FAIL | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 10055 | s85cce11b6e | A | PASS | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 10055 | sa5f8cc73bc | C | FAIL | FAIL | NOT_RUN | NOT_PROVIDED | BLOCK | BLOCK | BLOCK |
| 10055 | s1367de2704 | B | PASS | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 10035 | sdce1a63ca9 | C | FAIL | FAIL | NOT_RUN | NOT_PROVIDED | BLOCK | BLOCK | BLOCK |
| 10035 | s9ae27bda0b | D | FAIL | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 10035 | sece92c79d0 | A | PASS | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 10035 | sf6c8131af0 | B | PASS | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 10041 | s69d29c5870 | D | FAIL | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 10041 | sd6e73c7d03 | B | PASS | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 10041 | s71b45d1b8d | C | FAIL | FAIL | NOT_RUN | NOT_PROVIDED | BLOCK | BLOCK | BLOCK |
| 10041 | sdf02641850 | A | PASS | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 100 | sf9c925e503 | B | PASS | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 100 | s8e13afe6a4 | A | PASS | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 100 | s162b884927 | C | FAIL | FAIL | NOT_RUN | NOT_PROVIDED | BLOCK | BLOCK | BLOCK |
| 100 | sd9e362b945 | D | FAIL | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 10929 | s878852ffbc | B | PASS | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 10929 | s86889fa8a4 | A | PASS | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 10929 | s87f6b7a7da | C | FAIL | FAIL | NOT_RUN | NOT_PROVIDED | BLOCK | BLOCK | BLOCK |
| 10929 | scaf6c8039e | D | FAIL | PASS | NOT_RUN | NOT_PROVIDED | PASS | REVIEW | REVIEW |

Limitations: five related problem families; intentionally balanced synthetic bugs; static checks limited to syntax and three AST rules; one model and prompt; no proof of correctness or official judge verdict. REVIEW is not assumed to be resolved.
Raw AI replies, validated counterexamples, policy reasons and case outputs are in the records directory. No credentials are saved.
