# Check an existing app

Use the project's language in the findings. Keep technical IDs as written. Work from the project root and use the absolute path to this skill for every script. Use a temporary directory outside the project for forms. For a strict no-write review, skip all file-creation steps and report directly in the conversation. The saved checkup and HTML can contain local paths and project details. Keep them private.

## Scope

- **Focused** covers the individual checks for the requested flow or scenarios. Use this for a score on a small change.
- **Quick launch check** starts with the main task. Inspect the entry point, auth and session management, network client, storage, payment, permissions, update gating and notifications where present. Choose about 8–12 applicable patterns. For small apps, choose fewer. Read each pattern's section from [the catalog](index.md). A new review can expand a previous scope.
- **Full** covers all catalog checks. Work one area at a time. Use `na` for absent features.
- **Recheck** starts from the last saved form. Look again at the implementation. Prior verdicts tell you where to look, not which verdict to give.

Trace the main journey once before grading individual screens. Start from a real entry point, follow the first available action, check that every destination is registered and receives the required data, and look for a reachable confirmation. Check startup imports against the manifest and workspace boundaries. If the project is an excerpt, explain what could be elsewhere. See `core-task-blocked.9`, `core-task-blocked.10` and `wont-open.9` in [stability](stability.md).

A previous run is worth comparing only on items judged both times. Avoid counting a change of scope as an improvement.

```sh
python3 "$SK/scripts/scorecard.py" show --project "$PROJECT" --lang en
WORK=$(mktemp -d)
python3 "$SK/scripts/first_run.py" --project "$PROJECT" --limit 12 --json > "$WORK/suggestions.json"
```

Choose **one** form, adapting the list to the project. Keep the form file out of the repository.

```sh
python3 "$SK/scripts/scorecard.py" template --from-preview "$WORK/suggestions.json" > "$WORK/form.json"
python3 "$SK/scripts/scorecard.py" template --ids login-fails.1,login-fails.2 > "$WORK/form.json"
python3 "$SK/scripts/scorecard.py" template --patterns login-fails,logged-out,wont-open > "$WORK/form.json"
python3 "$SK/scripts/scorecard.py" template --all > "$WORK/form.json"
python3 "$SK/scripts/scorecard.py" template --last --project "$PROJECT" > "$WORK/form.json"
```

## Make a judgment

For every row, reason from the actual code. Check for server-side handling, fallback paths and tests that would disprove the concern. Silence in a search is insufficient. The suggested check IDs cover related paths and may extend beyond the matched line.

| Verdict | Evidence |
|---|---|
| `pass` | The implementation meets the check. Give its location. |
| `partial` | Some parts work and there is a specific part that fails. Identify both. |
| `gap` | An identifiable path lacks the behavior the user needs. Point to the decision that causes it. |
| `unknown` | The relevant server, configuration, provider or runtime evidence is unavailable. Explain in `note` exactly what would settle it. |
| `na` | This product has no such feature. |

For `pass`, `partial` and `gap`, set `where` to one actual project-relative `path:line` or `path:start-end`. Put extra references in `note`. Save checks reject unavailable lines, secret files, symlinks and sources over 8 MiB. The location guard cannot verify that the cited code supports the verdict. Read it yourself.

For `partial` and `gap`, fill in:

- `severity` — `critical` for confirmed money loss, private data disclosure, unrecoverable loss or blocking everyone from the core task. `high` for a broken main flow under ordinary conditions. `medium` for a recoverable wrong result. `low` for polish.
- `problem` — what the person using the app experiences.
- `cause` — the decision in the cited code. Required for high and critical findings.
- `fix` — a specific direction for the smallest change.
- `verify` — concrete steps including an expected outcome, safe for a test environment.
- `note` — useful context, extra locations or limits.

A client sending a proposed price is observable. Whether its server trusts that price is a separate question. Mark a missing server check `unknown`. When several checks point to one flaw, group them in the conversation and use the most consequential impact. Keep counts in units of checks.

## Give the result in the current conversation

Use this command to validate the form, calculate coverage and print the findings without writing to the project. Set `--lang ko` for Korean. The findings themselves stay in the language in which you wrote them.

```sh
python3 "$SK/scripts/scorecard.py" check "$WORK/form.json" --project "$PROJECT" --lang en
```

Lead with any regression or high-impact issue. Number problems in priority order. For each, show the file and line, cause, smallest change and how to verify it. Keep concrete details in the conversation so the reader can follow up by number. Report passed / judged, separate partial and gap counts, unknowns and inapplicable items. Compare only checks judged in both runs, and mention any previous issue left unverified. Add `--details` to include every check, including passing items and check IDs.

When the user wants a saved history or a continuing comparison, use `save` in place of `check`. It prints the same findings and stores a JSON record in `.app-pitfalls/checkups/`. Read it back in the terminal with `report.py`.

```sh
python3 "$SK/scripts/scorecard.py" save "$WORK/form.json" --project "$PROJECT" --lang en
python3 "$SK/scripts/report.py" --project "$PROJECT" --lang en
```

Only for an explicit HTML request, add `--html` to the last command to write `.app-pitfalls/report.html`. Alternatively use `--out <new-file.html>`. The optional page lets the reader copy a test plan request or a repair request for selected items. A selection alone never authorizes changes.
