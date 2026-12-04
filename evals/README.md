# Evals

Paid: every case is a full Claude Code session, so run them by hand, never in CI.

```sh
claude plugin eval . --case '*trigger*' --ablation none --no-publish            # does the skill load when it should
claude plugin eval . --case 'outcome-*' --allow-tools Bash --no-publish  # what it adds, against a run without it
```

- `trigger-*`: a request in plain words that should load the skill, without naming it.
- `no-trigger-*`: a near miss that should not.
- `outcome-*`: a task with a known answer. Inputs in `fixtures/`, the answer only in `graders/`.

Trigger results are optimistic when the skill runs alone; real sessions have other design skills competing for the
same request.
