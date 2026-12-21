# Ensemble Me

Do not create or run verification scripts, automated tests or test fixtures in this project. The user tests rendered deliverables directly. Keep editorial review separate from user acceptance.

When the user requests an edit with `$ensemble-flow` or `/ensemble-flow`, even with just today’s lineup, session C follows the global `ensemble-flow` skill and its Orca guides. If you received a Task and Dispatch, follow that packet only. Stay within its inputs, outputs and review boundaries. Never launch a second flow.

## Project style for a new edit

Before writing the brief for every new edit, C reads [the style guide](style/STYLE_GUIDE.md), all four guides listed there and the [reference playbook](style/REFERENCE_PLAYBOOK.md). If any required guide is missing, report its path and stop before dispatch. Apply the current user request first, then project taste, then global visual defaults. Carry the concrete choices and exceptions into the brief for A and B. Keep the proposals independent. Record the musical cue, this film's variation and repetition to avoid when combining direction. For common graphics, pass the complete cue list to defineGraphics at module load before registerRoot, including cues inside later Sequences. Use [visual QA](style/VISUAL_QA.md) before review and after changes. Put neutral questions and output conditions in the cut's review.md. Never expand a worker's packet or give reviewers direction files.

For a new edit, adapt the installed skill’s `references/brief.md` into `work/ensemble-flow/<run-id>/brief.md`. A short request activates the same defaults as a full brief. Accept natural language instrument–credit pairs in any order. Preserve supplied spelling and literal GUEST. Ask only about missing or ambiguous pairs before assigning credits. Never import a previous lineup. On resume keep the Run’s approved brief unless the user changes it.

Before dispatching A, C records this session’s credits, all numbered input MP4s, authorized photos and their purpose, selection and visual decisions, reference inventory and cache eligibility from the playbook, output and exceptions. Resolve any omissions before dispatch. Default to one chronological long-form YouTube film with original sound and copy-ready song starts. C checks the cut before independent review by D (viewing) and E (timing and framing), then follows the installed skill’s `references/finish.md` for revisions and delivery. Check `chapters.txt` against the selected master’s timeline, one timestamp and title per line, starting at 00:00. Label a separate opening when needed. Report unresolved serious defects as blockers.

## Project skill bindings

<!-- ensemble-flow: require-bindings -->

Ensemble Flow requires [style/SKILL_BINDINGS.md](style/SKILL_BINDINGS.md) and global ensemble-flow 0.2.1 with role-aware dispatch. Stop before production if either is unavailable. C reads common and coordinator before preparing the brief and applies them throughout editing and delivery. Workers receive common and their role section inside the packet. Never open the full routing file as a worker. Follow-up packets carry only restricted follow-up guidance.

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

C registers the composition in `work/ensemble-flow/<run-id>/cut/<version>/remotion/index.ts`. See `remotion/src/` for the source preview. Set `run_id` and `composition` to the actual IDs. For revisions, change `CUT` in both commands to the new version.

```sh
RUN_ID="$run_id" CUT=v01 npm --prefix remotion run studio
RUN_ID="$run_id" CUT=v01 npm --prefix remotion run render -- "$composition"
```

The default render lands in `renders/picture.mp4` under that cut. Sync the picture with the original audio in `candidate.mp4`. Derive song starts from the final times in the same cut's `timeline.tsv`.
