---
name: compare-reports
description: Compare two evaluation sessions (or two report.md files) and produce a single side-by-side markdown comparison table plus brief failure analysis. Use when the user says "compare reports/sessions", "confronta report", or passes two paths under evals/results/ or evals/reports/. Builds on the review-report skill; use compare-reports when two runs of the same scenario need a delta view.
---

# Compare reports

Compare two eval sessions and output one side-by-side markdown table in the
canonical format (see "Table format" below), plus two short paragraphs:
common failure reasons and key differences. Keep it to one screen.

The arguments are two paths, each either an eval session directory under
`evals/results/` (use its `report.md`) or a `report.md` file. Both sides must
be the same tool (OLS Chat / OLS Agentic); if scenarios or agents differ,
still produce the table but call out the differences in the setup section.

## How

Reuse the review-report skill's evidence rules (report.md first, then
`progress.json`, `<agent>/run_N/*amended*.yaml`, `logs/`). One read of each
side, one comparison — no per-run deep dive.

1. **Verify identical setup.** Diff the shared inputs: `system-*.yaml`,
   `scenarios/` definitions, `ols-chat-image.txt`, `crs/olsconfig-cluster.yaml`
   (or equivalent). State "Identical setup" or list what differs. If the user
   provides domain knowledge (e.g. one session approved tool requests, the
   other did not), include it as its own table row and mark it as user-provided.
2. **Collect per side, from `report.md` header and tables:** tool, scenario(s),
   agent(s), judge, repeats, exit code (from `progress.json`), PASS/FAIL/ERROR,
   avg score, score per run, avg duration, avg tokens.
3. **Evidence counts, per side:**
   - Tool calls executed: count `tool_name:` entries in each
     `<agent>/run_N/*amended*.yaml` (authoritative for Chat).
   - Agentic: count "option(s) proposed" / Approved lines instead.
   - Tool loop iterations: `grep -c 'after_tool_execution'` in
     `logs/<scenario>/<agent>-run_N.log`. Logs share a window across runs;
     note possible undercounts from rotation/pod deletion.
4. **Failure analysis.** From judge reasons and responses in `report.md`:
   why runs failed, grouped; quality failures vs technical errors
   (setup, token-budget refusals, timeouts). Grep amended/logs for the
   technical error signature (e.g. `tool_result_budget_exceeded`, HTTP 403s)
   to explain score gaps. Attribute score differences to noise vs real
   behavior differences only when evidence supports it.

## Table format

One markdown table, session A (older) left, session B right. Rows in this
order, with the older session's label using its start time (from the
`report.md` header) as short form:

| Tool | Scenario | Agent | Judge | Repeats | Exit code |
| PASS | FAIL | ERROR | Avg score | Score per run | Avg duration |
| Avg tokens (in/out) | **ManagedClusterViews** (or the user-provided
behavioral difference, bolded) | Tool calls per run (amended) |
Tool loop iterations (log snapshot) | 403s on spoke logs (or the recurring
technical-error count, if any) | RCA confirmed | Run with token-budget
refusal (or technical-error run count) |

Bold the higher score and Yes/No style cells. Follow the table with:

- **Common failure reason**: 1–3 lines, what both sessions got wrong and why
  (quality vs setup).
- **Key difference**: 1–3 lines, score-gap attribution (noise vs real
  difference), and what remains unverified.

Translate on request; do not translate by default.

## Rules

- Keep every number traceable: say which file it came from when it matters
  (amended vs log snapshot).
- If a session is missing evidence (no logs, no amended files), put "n/a" in
  the row and say why in one clause.
- Do not claim a cause (tool limitation, approval problem) without evidence;
  state unknowns explicitly.
