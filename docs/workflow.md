# From rehearsal to finished film

**English** · [한국어](workflow.ko.md) · [README](../README.md) · [Models and skills](models-and-skills.md) · [Visual direction](visual-direction.md)

A guitarist looks across the room. The drummer answers. Do we hold the glance or cut to the sticks? A marks the two moments. B and C propose different ways to show them. C cuts the film. D and E see it without the proposals.

![Optional indexing, analysis, two independent proposals, editing, two independent reviews and delivery](workflow.svg)

[Full size](workflow.svg) · [HTML](workflow.html) · [Architecture](architecture.svg)

## How instructions reach a session

[Install the global skill](../README.md#set-up-a-mac) first. C uses its [role guides](https://github.com/soom-kang/ensemble-flow/tree/main/references/) and [dispatcher](https://github.com/soom-kang/ensemble-flow/blob/main/scripts/dispatch.sh) from the video project root. A Run path outside the selected project stops dispatch.

The global skill sets the sequence, models and effort. The [project bindings](../style/SKILL_BINDINGS.md) specify which guides a role may consult. Each **packet** names one task, its permitted inputs and its outputs.

1. C confirms the session and model and reads `common` and `coordinator`. Missing bindings or a missing, empty or duplicate section among the eight required sections stop the Run.
2. The dispatcher adds shared limits and one role section per worker. H receives `ingest`, A receives `analysis` and B receives `opus`.
3. C locks a candidate and loads both `creative` and `editorial` before requesting parallel reviews. D and E choose their own samples from that cut.

## Session map

A Run covers one production. C stays in the same session through delivery. H joins only for requested bulk indexing. Effort is the reasoning setting assigned by Ensemble Flow.

| Session | Role | Orca agent | Model ID | Effort |
|---|---|---|---|---|
| C | Direct, edit and deliver | Codex | `gpt-6.3-astra` | `xhigh` |
| H | Index footage on request | Antigravity | `gemini-helium` | `medium` |
| A | Analyze performances and references | Antigravity | `gemini-4-neon` | `high` |
| B | Propose a story and flag omissions | Claude | `claude-opus-5-6` | `xhigh` |
| D | Review the viewing experience | Claude | `claude-opus-5-6` | `high` |
| E | Review timing and framing | Codex | `gpt-6.3-astra` | `high` |

B and D share a model, as do C and E. B works at `xhigh` to propose the story and flag omissions before rendering. D works at `high` and sees only the locked cut materials. Fresh sessions keep reviewers from filling in missing clues with knowledge of the edit. They share the workspace but must leave proposals and each other’s reports closed.

This table covers video Runs only. The [system architecture](../README.md#system-architecture) shows how the sessions connect.

## Handoffs

[Start an edit](../README.md#start-an-edit). Working paths below are relative to `work/ensemble-flow/<run-id>/`. Consult the [27 skills](models-and-skills.md) only for the decisions that need them.

| Stage | Decision | Typical tools | Handoff |
|---|---|---|---|
| 01 Prepare | C records sources, credits, direction and output requirements. | `ensemble-flow`, `orca-cli`, `orchestration` | `brief.md` |
| 01 Optional | H marks speech and music boundaries before A starts. | `ffmpeg-skill` | `ingest.tsv` |
| 02 Analyze | A records lead changes, replies, glances, occlusions and references. | `watch`, `beat-sync-editing`, `music-to-video`, `taste-distillation`, MLX Whisper | `analysis/index.md`, song files such as `analysis/S001.tsv`, `analysis/references.md` |
| 03 Propose | B chooses when to reveal a reaction. | `video-editing`, `beat-sync-editing` | `direction/opus.md` |
| 03 Propose | C chooses framing and movement from the [manifest](../style/shotcraft-manifest.json) and saves the proposal before opening B’s. | `beat-sync-editing`, `remotion-markup`, `video-shotcraft` | `direction/astra.md` |
| 04 Combine | C records the card, style, file, engine and alternative in `origin`. B flags up to three omissions once. C records decisions. | `ensemble-flow` | `direction/edit.tsv`, `direction/objections.md` |
| 04 Edit | C cuts picture, adds [graphics](visual-direction.md#type-on-the-first-hit) and captions, and syncs original sound. | `ffmpeg-skill`, `remotion-best-practices`, `remotion-markup`, `remotion-captions` | `cut/v01/` with `candidate.mp4`, `timeline.tsv`, `review.md`, `frames/` and `chapters.txt` |
| 05 Review | D finds distractions and repeated effects. | Assigned cut materials only | `review/v01/creative.md` |
| 05 Review | E inspects phrase endings, hands, instruments and chapter starts. | Read-only FFprobe if needed | `review/v01/editorial.md` |
| 06 Deliver | C aligns song starts with the locked film. | FFmpeg, Remotion, `yt-chapters` | `master.mp4`, `chapters.txt` |

## Follow-ups and retries

A dispatch request alone does not prove completion. C waits for a successful `worker_done` before using the result.

A **follow-up** adds a question to the latest successful Dispatch ID for that role. Its packet uses `common` and `follow`. B sees only the brief, B’s proposal and the edit table for the omissions pass. D and E revisit only the named ranges. No follow-up opens skill files.

A **retry** requires confirmed failure. C matches the Run, task, model and effort, resolves the cause and uses the still-valid packet once if Orca permits. Successful work stays intact.

## Who reviews a revision?

C groups notes by final timestamp and uses `timeline.tsv` to trace a missing attack back to the source. One clear observation is enough to warrant a fix. Keep earlier versions.

- E checks occlusion, framing, motion, readability, color continuity, timing, chapters and sync. D checks pacing, humor, reactions and reveals. Use both for overlapping or uncertain changes.
- C checks every attempt. Only a typo preserving meaning, length and layout can skip both reviewers. Disclose that choice.

Keep each render under `cut/<V>/attempts/<attempt>/`. [Lock one attempt](../style/VISUAL_QA.md#production-and-lock) before review. If C proves a launch never occurred or a message was never sent, follow the installed recovery procedure once for only that role or key (`recover-start` or `recover-follow`). Stop if uncertain.

The normal revision limit is `v03`. If a serious defect remains, C identifies the candidate and issue and withholds the master. Approved files go to `output/ensemble-flow/<run-id>/`. Publication is separate.
