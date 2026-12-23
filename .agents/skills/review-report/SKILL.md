---
name: review-report
description: Produce a high-level summary of an evaluation report, including why evaluations failed, cross-checked against the eval session's amended files and logs. Use when the user says "review report", "summarize this report" or passes a path to evals/reports/ or an evals/results/ session report.md. Takes a path to a report.md (curated report or eval session directory). Does not deep-dive into individual runs or full logs.
---

# Review report

Summarize an evaluation report at a glance. Explaining **why evaluations
failed** is essential: scores and tool counts alone are not a useful review.
Do **not** deep-dive: no lengthy judge reasons, per-run transcripts, or log
analysis. One screen of output.

The argument is a path to a `report.md` (e.g. `evals/reports/ols-agentic/20260930.md`)
or an eval session directory under `evals/results/` (use its `report.md`).

## What to report

1. **Overview** — date range, tool (OLS Agentic / OLS Chat), number of scenarios,
   number of agents, judge model. All from the header line and first table.
2. **Iterations (repeats)** — the repeat count per agent/scenario, e.g. "3 repeats".
   From the header line; falls back to counting `run N/M` headings in the report.
3. **Models used** — the agent column names from the first table (these are the
   models under test). List them; note the top performer (🥇) and pass rate /
   avg score per model from the summary rows.
4. **Why evaluations failed** — briefly compare the expected diagnosis or
   behavior with what the models actually reported or did. Group recurring
   misses; distinguish quality failures from setup failures, timeouts, and
   other technical errors. Include the score threshold when it explains a
   failure. If all runs passed, say so. Do not claim a tool limitation or
   approval problem caused a failure without evidence; state what remains
   unknown instead.
5. **Tool calls executed** — how many tool calls the models made.
   - OLS Chat: grep the session's `<agent>/run_N/*amended*.yaml` for `tool_calls`
     entries (non-null lists) and count them. If only a curated report is given
     and no session directory is available, skip this and say so.
   - OLS Agentic: count proposed remediation options: grep -c "option(s) proposed"
     and `Option N (Approved|Rejected)` lines.
6. **Tool calls approved** — count `Option N (Approved)` lines in the report
     (Agentic), or approved tool calls in the amended YAML (Chat). Report
     approved vs. total.

## Relate the report to the session evidence

Find the eval session that produced the report and cross-check the summary
numbers and failure explanations — still shallow, not a run-by-run investigation.

1. **Locate the session.** If given a `evals/results/<session>/` path, use it
   directly. For a curated report under `evals/reports/`, find the session by
   matching the report date (header line) against `evals/results/` directory
   names (`YYYYMMDD_HHMMSS`) and comparing agents in `progress.json`.
2. **Amended files** — `<agent>/run_N/*amended*.yaml` hold the actual
   responses and recorded turn data. Relate report entries to them by
   `conversation_group_id` + `turn_id` + run number. Count non-null
   `tool_calls` entries here as the authoritative "tool calls executed"
   number for Chat. For failures, compare the relevant responses with the
   session's saved scenario expectations and metric results, consulting brief
   judge reasons if needed. Use `progress.json` for technical failure details.
   Explain the observed gap, not an unverified underlying cause.
3. **Chat app-server logs** — `logs/<scenario>/<agent>-run_N.log`. Read the
   file header first: calls with several agents or repeats share the same log
   window, so grep within the right time window / repeat section, not the
   whole file blindly. Count executed tool rounds per run with
   `grep -c "Tool loop iteration.*after_tool_execution" <log>`, and executed
   tool calls from the `tool_results=` deltas in those lines. Also check
   `logs/lightspeed-app-server-setup.log` for setup/cleanup-time messages.
   Snapshots cover current and previous container logs, so counts can miss
   entries lost to rotation, pod deletion, or container restarts — note when a
   count may be an undercount.
4. **Agentic sandbox logs** — `logs/AGENTICRUN-PHASE.log`; get the sandbox
   name from `claimName` in the amended YAML's
   `openshift_agentic_run_status.steps.<phase>.sandbox` and find it in
   `capture-logs.log`.
5. **Report discrepancies** — state when the report's option/tool counts and
   the session's amended/log counts disagree, and when a log is missing
   (rotation, pod deletion, phase never started — a missing log alone is not
   evidence of failure).

## How

Use `grep -c` and `head` on the report; start with the first ~150 lines, then
read targeted failure evidence as needed. Keep the output to these six
sections, each 1-3 lines. Prioritize explaining failures over tool-count detail.
No tables of per-scenario results unless the user asks.
