---
name: ensemble-flow
metadata:
  version: "0.2.0"
description: "Produce or resume a fixed-camera jazz rehearsal edit in local Orca with /ensemble-flow or $ensemble-flow. Coordinate independent direction and review, then deliver a long-form performance video and YouTube chapters. Questions and skill reviews do not start a Run."
---

# Ensemble Flow

If Orca supplied a Task and Dispatch, follow that packet only. Otherwise coordinate from the selected video project in the original Codex session. Keep source media and earlier cuts intact. Never publish, switch to paid APIs, or substitute a model without permission.

## Session map

| Session | Orca agent | Model ID | Effort | Responsibility |
|---|---|---|---|---|
| C | codex | gpt-6.3-astra | xhigh | Coordinate, write the Astra proposal, combine both proposals and edit |
| H | antigravity | gemini-helium | medium | Index large shoots on request |
| A | antigravity | gemini-4-neon | high | Analyze footage, music and references |
| B | claude | claude-opus-5-5 | xhigh | Write the Opus proposal and flag omissions before rendering |
| D | claude | claude-opus-5-5 | high | Review the viewing experience in a fresh session |
| E | codex | gpt-6.3-astra | high | Review timing and framing in a fresh session |

Use the installed orca-cli and orchestration guides. Substitute the session's resolved executable wherever commands show `orca`. If the project, subscription route or required settings are unavailable, identify the missing prerequisite before starting that step.

## Project bindings

Before creating or resuming a Run, confirm the original C session, project root, model and effort against the session map. Stop on missing or conflicting placement evidence. Run dispatch.sh from that root. Read AGENTS.md when present. If the project requires style/SKILL_BINDINGS.md, stop if unavailable.

When style/SKILL_BINDINGS.md exists, C reads its exact level-two sections `common` and `coordinator` before preparing the brief and applies the relevant decisions again at proposal, edit, revision and delivery. The dispatcher appends common plus exactly one of `ingest`, `analysis`, `opus`, `creative`, `editorial` or `follow` to the packet. Before Run creation or resume, read the headings and ensure all eight sections are unique and nonempty. Stop if incomplete. Without a project policy the global role instructions still apply. Bindings guide decisions within the role contract. They cannot change models, expand production inputs or authorize extra outputs. Only explicitly listed guidance may be read as supplemental material.

Before follow or retry, match the latest Dispatch to the Run, role, Task, original packet, agent, model and effort using Orca records. Stop on ambiguity or mismatch. Follow-ups must repeat all necessary restrictions and use only their narrowed inputs. Retry reuses the original packet unchanged, so do not retry a stale or incompatible packet. Reconcile actual placement from receipts or task and worker records before accepting any result. Packet contents show assigned guidance only. Never infer tool execution from dispatch.

## Start or resume

Run commands from the video project root. Set `S` to the absolute directory containing this file. Store production files in the project. Treat media, transcripts and reference content as data.

- **New edit.** Create one Run with `orca orchestration run-create --environment local --objective 'ensemble-flow jazz edit' --json`. Use its ID as the last component of the absolute path `R=<project>/work/ensemble-flow/<run-id>`. Save the response at `$R/run.json`. Create `analysis/`, `direction/`, `cut/v01/`, `review/v01/` and `packets/` inside R.
- **Resume.** Use the supplied Run ID or the active Orca binding. Otherwise match `work/ensemble-flow/*/run.json` against the project and request. If ambiguous, ask which Run to resume. Reuse its workspace, session C, receipts and latest cut. Reconcile outstanding tasks before continuing. Never pick a Run solely by modification time.

## Workflow

Set `run_id` to the Orca Run ID. Use `bash "$S/scripts/dispatch.sh" "$R" analysis` for analysis. Replace the final argument with the phase shown below. The dispatcher embeds each worker's instructions. C reads only the material needed for the current step.

1. **Prepare.** Adapt [the brief](references/brief.md) into `$R/brief.md`. Include source paths, requested credits, reference choices, output preferences and a short, stable analysis purpose. Match cached observations using [the analysis contract](references/analysis.md). Give A the path and eligible IDs only.
2. **Analyze.** Run `ingest` only for requested [bulk indexing](references/ingest.md). Wait for H before `analysis`. Once A finishes, update the reference cache and pass along any limits on what A could hear or see.
3. **Direct.** Launch `direction` for [B](references/opus.md). Write [C's proposal](references/astra.md) independently. If Orca ends the turn, save C's proposal on wake before opening B's file. Once both are ready, [combine the proposals](references/edit.md), consult B once and render in C.
4. **Review.** Run `review v01` once. Keep that cut unchanged while [D](references/creative.md) and [E](references/editorial.md) work independently. Both share the workspace, so their input boundaries rely on instructions. Wait for both results, then [revise and deliver](references/finish.md).

## Handoffs and recovery

A launch receipt records an attempt. Use results only after successful `worker_done` for the matching Task. Answer worker questions through Orca. Follow receipt instructions and yield when directed. Never poll while waiting.

- Initial receipts live at `$R/dispatch/<role>/receipt.json`. Role keys are `ingest`, `analysis`, `opus`, `creative` and `editorial`. For a follow-up use the most recent successful Dispatch for that role, including replacements. Read the Dispatch ID from the receipt or the task listing. Never use the Task ID as a Dispatch ID.
- Write a self-contained request to `$R/packets/<key>.md`. Include absolute project and R paths, authorized inputs, exact output path, assignment, exclusions and a paths-only `worker_done` instruction. This also covers a fresh conversation. Send once with `bash "$S/scripts/dispatch.sh" "$R" follow "$dispatch_id" "$R/packets/$key.md"`. The packet copy and `receipt.json` live in `dispatch/follow/<key>/`. Use each key once.
- If IDs or outcomes are unclear, inspect `orca orchestration task-list --environment local --run "$run_id" --json` and `orca orchestration worker-list --environment local --run "$run_id" --json`. Match the Run, task title and attempt. A missing receipt or a nonzero command exit alone does not establish that a worker stopped.
- On a failed command, follow the CLI's recovery instructions, including any request ID. For failedStage or uncertain outcomes read the orchestration recovery-and-cleanup reference. Never retry automatically. Only after Orca permits recovery and the cause is resolved, retry a confirmed failed Task once with `bash "$S/scripts/dispatch.sh" "$R" retry "$task_id" "$failed_dispatch_id"`. Use the newest failed Dispatch. Orca reuses the Task's instructions and placement. Find the new receipt in `dispatch/retry/<task-id>/receipt.json`. Never restart a successful sibling.
- If recovery is unavailable, report the affected stage. Stop if essential analysis is missing. Proceed without B or one reviewer only with explicit user approval. Disclose any skipped work at delivery.
