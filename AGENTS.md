# Ensemble Me

Do not create or run verification scripts, automated tests or test fixtures in this project. The user tests rendered deliverables directly. Keep editorial review separate from user acceptance.

When the user requests an edit with `$ensemble-flow` or `/ensemble-flow`, even with just today’s lineup, session C follows the global `ensemble-flow` skill and its Orca guides. If you received a Task and Dispatch, follow that packet only. Stay within its inputs, outputs and review boundaries. Never launch a second flow.

## Project style for a new edit

Before writing the brief for every new edit, C reads [the style guide](style/STYLE_GUIDE.md), all four guides listed there and the [reference playbook](style/REFERENCE_PLAYBOOK.md). If any required guide is missing, report its path and stop before dispatch. Apply the current user request first, then project taste, then global visual defaults. Carry the concrete choices and exceptions into the brief for A and B. Keep the proposals independent. Record the musical cue, this film's variation and repetition to avoid when combining direction. For common graphics, pass the complete cue list to defineGraphics at module load before registerRoot, including cues inside later Sequences. Use [visual QA](style/VISUAL_QA.md) before review and after changes. Put neutral questions and output conditions in the cut's review.md. Never expand a worker's packet or give reviewers direction files.

For a new edit, adapt the installed skill’s `references/brief.md` into `work/ensemble-flow/<run-id>/brief.md`. A short request activates the same defaults as a full brief. Accept natural language instrument–credit pairs in any order. Preserve supplied spelling and literal GUEST. Resolve missing or ambiguous pairs and unsupported display names before assigning credits under style/TYPOGRAPHY.md. Never import a previous lineup. On resume keep the Run’s approved brief unless the user changes it.

Before dispatching A, C records this session’s credits, all numbered input MP4s, authorized photos and their purpose, selection and visual decisions, reference inventory and cache eligibility from the playbook, output and exceptions. Resolve any omissions before dispatch. Default to one chronological long-form YouTube film with original sound and copy-ready song starts. C checks the cut before independent review by D (viewing) and E (timing and framing), then follows the installed skill’s `references/finish.md` for revisions and delivery. Check `chapters.txt` against the selected master’s timeline, one timestamp and title per line, starting at 00:00. Label a separate opening when needed. Report unresolved serious defects as blockers.

## Project skill bindings

<!-- ensemble-flow: require-bindings -->

Ensemble Flow requires [style/SKILL_BINDINGS.md](style/SKILL_BINDINGS.md) and the installed global ensemble-flow with role-aware dispatch. Stop before production if either is unavailable. C reads common and coordinator before preparing the brief and applies them throughout editing and delivery. Workers receive common and their role section inside the packet. Never open the full routing file as a worker. Follow-up packets carry only restricted follow-up guidance.

Use [the overlay contract](style/OVERLAYS.md) in C. Keep the default Remotion workflow. B-2 requires the user to review the rendered result and explicitly approve expansion. Preserve input/, references/ and earlier cuts. Let the performance determine shot lengths and effect choices. Reference weights never set screen time.

## Korean dialogue and captions

A can use `mlx-whisper` to locate speech. C can reuse authorized cues or transcribe a retained exchange when the wording matters. Skip transcription for instrumental passages. Use `watch` with `--engine local --no-whisper` for frames only when the packet permits temporary files.

From the project root, set `WAV` to the analysis clip and `DEST` to an authorized output directory. The command uses Metal and the cached MLX Whisper Large V3 model. If either is unavailable, report the limitation and get permission before switching engines.

```sh
HF_HUB_OFFLINE=1 .venv/bin/mlx_whisper "$WAV" \
  --model mlx-community/whisper-large-v3-mlx --language ko \
  --output-format json --output-dir "$DEST"
```

Check the words against the recording. Music and silence can produce false transcripts. Use `yt-edit` only within confirmed dialogue. A gap in speech can contain a solo or a musical rest.

A adds the clip offset to recover source time and shares only relevant cues. C maps retained speech through the current cut's `timeline.tsv` and converts it to Remotion `Caption[]` JSON in final milliseconds. Keep editorial comments and instrument titles distinct from spoken words.

## Shared runtime and rendering

Use the installed global skill at ~/.agents/skills/ensemble-flow/. Use tracked remotion/src/graphics/, style/presets/blue_jazz.py and style/overlay.py for production. Reserve work/ for Run data and version-specific compositions. Use installed Google Chrome only. If unavailable, direct the user to https://www.google.com/chrome/ and pause. Prepare dependencies before production.

Run commands from the project root. Use `.venv/bin/python` for Python scripts. Only during pre-Run setup, C may restore missing dependencies with `uv sync --locked` for Python 3.12 and `npm --prefix remotion ci` for Remotion. If setup cannot finish, pause before starting. During a Run, no role installs dependencies.

Preview a source with `SOURCE=02.MP4 npm --prefix remotion run studio`. The default is the lowest numbered MP4 in `input/`. Use `staticFile('02.MP4')` to load it. Read the selected file's name, dimensions, frame rate and frame count from `JSON.parse(process.env.REMOTION_SOURCE!)`.

Before a new Run read the installed SKILL.md, scripts/dispatch.sh and references/finish.md offline. Require role-scoped dispatch with eight unique nonempty project sections, restricted follow, recover-start and recover-follow (or documented equivalents), locked cut paths and impact-based review. Report missing capabilities and pause before Run creation. Finish active Runs before an explicit `bash scripts/install-ensemble-flow.sh` update. Never compare version numbers or fetch during production. Resume only under the original Run contract. Reconcile owner, brief, packet, receipts and locked cut first. If incompatible, stop at the last known successful step and identify the required backup.

For a new cut C sets R to the absolute Run path. Set V to v01, v02 or v03. Allocate a fresh attempt (a01, a02, ...). Stop on any creation error. Never reuse a partial attempt or modify a locked cut.

```sh
run_id=$(basename "$R")
V=v01
attempt=a01
A="$R/cut/$V/attempts/$attempt"
mkdir -p "$R/cut/$V/attempts" && mkdir "$A" && mkdir "$A/media" "$A/remotion" "$A/renders"
```

Follow [production and lock](style/VISUAL_QA.md#production-and-lock) for all used sources before Studio. Keep the composition and its imports in the attempt, starting at `$A/remotion/index.ts`. Use staticFile with the exact staged filename. Choose the registered Composition id as composition. SOURCE, if set, must name a staged file.

```sh
RUN_ID="$run_id" CUT="$V" ATTEMPT="$attempt" npm --prefix remotion run studio
RUN_ID="$run_id" CUT="$V" ATTEMPT="$attempt" npm --prefix remotion run render -- "$composition"
```

Inspect the selected composition in Studio. Require render exit 0 and a new `$A/renders/picture.mp4`. Assemble original audio and lock the five outputs before review. Only legacy Runs that began without ATTEMPT retain the cut-level remotion/index.ts, input/ and renders/picture.mp4 layout.
