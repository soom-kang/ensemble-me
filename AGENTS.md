# Ensemble Me

Do not create or run verification scripts, automated tests or test fixtures in this project. The user tests rendered deliverables directly. Keep editorial review separate from user acceptance.

When the user invokes `/ensemble-flow` with the original production prompt, session C follows the global `ensemble-flow` skill and its Orca guides. If you received a Task and Dispatch, follow that packet only. Stay within its inputs, outputs and review boundaries. Never launch a second flow.

## Project style for a new edit

C reads [the style guide](style/STYLE_GUIDE.md) and [reference playbook](style/REFERENCE_PLAYBOOK.md) before writing the brief. Apply the current user request first, then project taste, then global visual defaults. Carry the concrete choices and exceptions into the brief for A and B. Keep the proposals independent. Record the musical cue, this film's variation and repetition to avoid when combining direction. For common graphics, pass the complete cue list to defineGraphics at module load before registerRoot, including cues inside later Sequences. Use [visual QA](style/VISUAL_QA.md) before review and after changes. Put neutral questions and output conditions in the cut's review.md. Never expand a worker's packet or give reviewers direction files.

## Choose skills as you work

Find your session and current task below. Treat the skill names in the prompt as options. Open `.agents/skills/<name>/SKILL.md` when it helps you make a specific decision. Follow only the references needed for that decision. Skip the rest, even if another session used them.

When preparing the brief or a follow-up, C can include a short tip from the relevant row if a worker needs it. Keep reviewer instructions neutral and leave the full skill list out of handoffs.

| Session | When to reach for a skill |
| --- | --- |
| H · Index on request | Use `ffmpeg-skill` to inspect source durations and `watch` for visual evidence when a boundary is unclear. Mark uncertain spans for A. Write only `ingest.tsv`. |
| A · Analyze performances | Use `watch` to locate gestures and exchanges. Consult `beat-sync-editing` when mapping phrases or trades. If you need precise attack times, use the local analyzer in `music-to-video`. Use MLX Whisper for unclear speech. |
| A · Study references | Reuse eligible observations identified by C. Use `taste-distillation` offline when a decision needs measured color or shot lengths. Record the musical trigger, timestamp and a way to adapt the idea to one camera. |
| B · Propose the story | Start with the brief and A's evidence. Consult `video-editing` for story structure or `beat-sync-editing` for the timing of a reveal. Keep C's proposal closed. On the omissions pass, use only the follow-up packet. |
| C · Direct | Use `beat-sync-editing` to explore how framing can follow a lead change. Consult `remotion-markup` if an idea needs a specific technique. Save your proposal before reading B's. Combine the proposals in `direction/edit.tsv`. |
| C · Edit and deliver | Use `ffmpeg-skill` for cuts, sync and assembly. Open `remotion-best-practices` for composition or rendering, `remotion-markup` for motion and effects, and `remotion-captions` for timed text. Consult `yt-chapters` for chapter rules after the cut is locked. |
| D · Review the viewing experience | Watch the cut independently. Consult `video-editing` if a hold, joke or repeated effect changes how the performance feels. Explain the impact at the final timestamp. |
| E · Review timing and framing | Consult `beat-sync-editing` for phrase endings and handoffs. Use `ffmpeg-skill` for read-only timing checks if needed. Check hands, faces, instruments, type and chapter starts against the cut. |

D and E each use only the cut materials and links their packet permits. Write only your own report. Leave direction files and other reports closed. Flag anything you could not hear or see.

## OpenMontage · local guidance

Use these project skills at the indicated decisions, within the current packet. Read the matching SKILL.md first. The bundled references are background only. Do not run their commands or adopt their defaults. H and A keep their existing assignments.

| Decision | Skills and handoff |
| --- | --- |
| B · independent story | Use `openmontage-cinematic` for reactions, `openmontage-video-editing` for rests and phrasing, and `openmontage-enhancement-strategy` for moments to leave clear. Write only direction/opus.md. The omissions pass remains packet-only. |
| C · independent framing | Use `openmontage-cinematic` and `openmontage-enhancement-strategy` for eye trace and placement in direction/astra.md before opening B’s proposal. |
| C · combine and edit | Use `openmontage-video-editing` for cut boundaries, `openmontage-animation-pipeline` for B-1 timing and engine choice, and `openmontage-color-grading` before graphics. Record decisions in direction/edit.tsv without changing its columns. |

C puts neutral questions in the cut’s review.md. Ask D where attention shifts and whether repetition interrupts the phrase. Ask E whether hands, type, timing and color remain clear across transitions. Do not pass these skills, references or proposals to D or E. User acceptance stays separate.

## B-1 · Optional graphics

Use [the overlay contract](style/OVERLAYS.md) for A’s reference analysis, B and C’s independent direction and C’s implementation. C may use only local HyperFrames graphics as silent transparent layers under that contract. Keep Remotion as default and FFmpeg for assembly. Never invoke another production workflow. B-2 requires the user to review the rendered result and explicitly approve expansion. D and E stay within their packets.

## Let the performance guide the edit

A glance might call for a longer wide shot. A traded phrase might suggest alternating crops, a split screen or a single held frame. Choose freely from the evidence. Reference weights guide influence. They never set screen time or require an effect.

- For live tempo changes, follow the players. Use `.agents/skills/music-to-video/scripts/analyze-beatgrid.py` for timing hints only. Skip the HyperFrames music workflow and its worker dispatches.
- For direct FFmpeg work, choose `ffmpeg` for media preparation or `video-edit` for a simple cut or conversion. Skip overlapping guides when the wrapper covers the task.
- For text behind a player or a subject mask, consider `object-separation` on the affected passage. Use `media-use` only for an authorized local asset task and `openchatcut` only for a requested editor session.
- Keep media local. Preserve `input/`, `references/` and earlier cuts. Do not upload footage, send telemetry, publish, install optional engines or switch providers without permission.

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

Run commands from the project root. Use `.venv/bin/python` for Python scripts. Restore dependencies only when needed with `uv sync --locked` for Python 3.12 and `npm --prefix remotion ci` for Remotion.

Preview a source with `SOURCE=02.MP4 npm --prefix remotion run studio`. The default is the lowest numbered MP4 in `input/`. Use `staticFile('02.MP4')` to load it. Read the selected file's name, dimensions, frame rate and frame count from `JSON.parse(process.env.REMOTION_SOURCE!)`.

C registers the composition in `work/ensemble-flow/<run-id>/cut/<version>/remotion/index.ts`. See `remotion/src/` for the source preview. Set `run_id` and `composition` to the actual IDs. For revisions, change `CUT` in both commands to the new version.

```sh
RUN_ID="$run_id" CUT=v01 npm --prefix remotion run studio
RUN_ID="$run_id" CUT=v01 npm --prefix remotion run render -- "$composition"
```

The default render lands in `renders/picture.mp4` under that cut. Sync the picture with the original audio in `candidate.mp4`. Derive song starts from the final times in the same cut's `timeline.tsv`.
