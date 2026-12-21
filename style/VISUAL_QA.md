# First-cut review

The user tests the rendered deliverable directly. Do not create or run test or verification code.

Production includes reading media metadata with FFprobe, the preset’s built-in input checks and direct playback inspection of timing and sync. Do not create or run separate verification scripts, tests or fixtures. Use the [Run context](STYLE_GUIDE.md#run-context) for paths. Keep C’s review decisions with final-cut timestamps in the matching cue’s edit.tsv origin. Leave independent reports intact.

## C · before review and after changes

Compare the cut with the brief, R/analysis/<songId>.tsv and the current cut’s timeline.tsv (C only). Does the opening earn its time? Can we follow each solo, the accompaniment and both sides of each trade without losing the phrase or sync? Which shot carries the emotion, and where does a repeated move distract? Identify one choice specific to each tune and how the reference ideas changed to fit this performance. Compare with earlier films only when authorized and available. Keep these direction checks in C. Share neutral questions only.

Read this guide before independent review and after changes. Sample the opening, middle and end of each tune. Find runs where graphics disappear after titles. If the music gives no reason, rework those passages. Otherwise note the cue and reason in edit.tsv origin. Check English text, visible gestures, symbol rendering, original sync and [output cadence](EDITING_FOUNDATION.md#cadence-and-delivery). Disclose unobserved passages.

### Shot review by C

Before independent review and after changes, inspect every full and group shot with its neighboring cuts, including brief repeats. Follow the [shot definitions and records](EDITING_FOUNDATION.md#record-the-decision). Respect explicit Run exceptions. Could the picture enter later or leave earlier without losing the gesture? Trim the view at either end while preserving the performance. Replace it with a single or synchronized split if that conveys the same information. Rework habitual returns to the same wide even when individually short. Update the corresponding edit decisions.

Check splits for matching instants, readable hands, eye continuity and a natural return to the lead. No tune needs a prescribed mix. Identify any unchecked ranges and keep editorial reasoning private. D and E receive only neutral questions and authorized review material.

The preview and transparent example commands below are for use outside a Run. During production use the actual source and fresh directories under `R/cut/<V>/attempts/<attempt>/work/<method>/` instead of system temporary paths. Keep outputs under the attempt’s `renders/` directory.

## Blue Jazz

Once compatibility is established, compare the same frame untreated and at strengths 0.5 and 1. Favor 1 for a visible retro shift. Step down to 0.5 if skin turns gray or brass or dark instruments lose detail. If that still fails, retain the original and record why in edit.tsv origin. Check continuity between tunes.

```sh
D=$(mktemp -d)
.venv/bin/python style/presets/blue_jazz.py input/01.MP4 "$D/blue.mp4" --start 10 --duration 1 --strength 1
```

Start time and duration are in seconds and default to 0 and 1 respectively. Strength 0 preserves the original samples. The default strength of 1 applies the base Emulsion luma and chroma transforms. The preset omits position-specific corrections, grain and vignetting.

The CLI creates a silent, lossless H.264 preview at a constant frame rate. Keep clips short to limit disk usage. The command refuses to overwrite an existing output.

For a production cut, use [blue_jazz.py](presets/blue_jazz.py) before compositing graphics.

1. Pass the first video stream from FFprobe to `validate(stream)`. The preset requires even dimensions, 8-bit planar `yuv420p`, `tv` range and `bt709` for the color matrix, transfer function and primaries.
2. Stop if any required field is missing or incompatible. C checks the camera settings and asks the user if the evidence is inconclusive. Never overwrite tags to make the check pass.
3. Create one `BlueJazz(strength)` instance. Pass each frame to `apply(frame, width, height)` as contiguous bytes in Y, U, V plane order without padding. Composite graphics over the returned bytes. The caller must preserve presentation timestamps and original audio.

## Transparent graphics

Run this example with `RUN_ID`, `CUT` and `ATTEMPT` unset.

```sh
D=$(mktemp -d)
mkdir "$D/empty"
(cd remotion && node_modules/.bin/remotion render src/graphics/example.tsx StyleExample "$D/ink.mov" \
  --codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le \
  --public-dir="$D/empty" --concurrency=3)
```

The [example](../remotion/src/graphics/example.tsx) renders a six-second transparent layer at 960×540 and 24 fps. For a real cut, use the cut’s Root to register the composition at the selected picture dimensions and output cadence, with duration derived from the cut timeline. Follow the [project render commands](../AGENTS.md#shared-runtime-and-rendering). The following fragment defines the graphics layer only. Put the following TSX in `work/ensemble-flow/<run-id>/cut/<version>/attempts/<attempt>/remotion/` and call `registerRoot(Root)` directly in that attempt's `index.ts`. Only a legacy cut without attempts uses six parent traversals instead of eight.

```tsx
import {defineGraphics, PixelCallout, CircularType} from '../../../../../../../../remotion/src/graphics';

const cues = defineGraphics([
  {kind: 'circle', text: 'LOW END • LOW END • ', x: 0.23, y: 0.37, size: 34,
    startMs: 250, endMs: 2750, rotation: 95},
  {kind: 'pixel', text: 'YOUR TURN!', x: 0.45, y: 0.45, size: 40,
    color: '#ffe46e', startMs: 3250, endMs: 5500, direction: 'right'},
]);

export const Marks = () => <>{cues.map((cue, i) => cue.kind === 'pixel'
  ? <PixelCallout key={i} {...cue} />
  : <CircularType key={i} {...cue} />)}</>;
```

### Check every cue before rendering

Pass the complete cue list to `defineGraphics` at module scope before `registerRoot`. If validation fails, use the one-based index in the complete list to find the owning Sequence, then check its local start time. Keep Sequence names beside the entries when local times repeat. A component used only inside a lazy-loaded Sequence may otherwise go unchecked until it mounts.

- **Placement.** Set `x` and `y` to the center of the lettering as fractions of the frame from 0 to 1. Specify `size` in pixels. Check the rendered edges for clipping.
- **Timing.** Times are in milliseconds relative to the current Remotion Sequence. The end is exclusive. A negative start, equal endpoints or a reversed interval raises an error. The first instant is transparent. Fade in over the shorter of 1/7 of the duration and 120 ms. Fade out over the shorter of 1/6 of the duration and 150 ms. Scale follows the fade. Rotation spans the full cue.
- **PixelCallout.** The default is mint with a left-pointing arrow. Letters render in uppercase. Use digits and supported symbols from the [glyph table](../remotion/src/graphics/glyphs.ts).
- **CircularType.** The default is gold with 60 degrees of rotation. The font stack is Rockwell, Georgia, then generic serif. Check the width and edges after font substitution. Do not download fonts.
- **Mixed frame rates.** Select the layer frame that corresponds to each output timestamp. A fixed-rate overlay can limit fast motion. Render a separate layer at a higher frame rate when needed.

## Prepare an independent review

In `review.md`, supply the actual resolution, frame rates by section and song start times. Adapt these neutral prompts.

> All on-screen text should be in English. Preserve the original audio. See the table below for output settings and song starts.
>
> D, where does your attention shift naturally, and where do you lose the thread? How do long wide shots and repeated effects affect your attention?
>
> E, can you see the faces, hands, instruments and lettering clearly? Check phrase boundaries and chapter starts.
>
> Both reviewers, cite final-cut timestamps and evidence. Identify anything you could not see or hear.

C shares only materials allowed by each packet. Keep the direction notes and the other reviewer's comments private. For each final-cut timestamp, record the observation, why the shot stayed or changed, the recheck result and anything still unverified.

Check for abrupt color shifts between tunes. Look beyond the opening for individual shots and graphics. Ask what musical event justifies each repeated effect. At the first screening, ask the user whether the choices feel fresh and hold their attention.

## Production and lock

Use the attempt directory A from [AGENTS.md](../AGENTS.md) for new Runs. Preserve the original contract for existing Runs. Only C stages and locks outputs.

1. List only brief-authorized numbered recordings needed for this attempt. Reserve 12,000,000 bytes per second of each complete source (80 Mbit/s plus 20%) and additional space for picture, candidate, confirmed copies and other assets. Estimate using FFprobe durations and available storage on the attempt volume. Stop on insufficient space and report the required space and path. Keep earlier attempts.
2. Choose strength from the comparisons above. Run the production command for each used original, matching filename and case. For example:

```sh
.venv/bin/python scripts/prepare-grade.py input/01.MP4 "$A/media/01.MP4" --strength 1
```

3. Require exit 0 and Prepared for every source. Record strength, fps, frame count and videoMinusAudioSec in direction/edit.tsv origin. The silent full-length intermediate starts at zero. Nonzero exit blocks rendering. Investigate missing metadata, cadence, space or encoding errors before another attempt. Never retag, force VFR to CFR or fall back to ungraded originals. Stage only additional authorized stills as regular files. Use this media for both Studio and render. Compare skin, brass, shadows and graphic contrast directly. Use fresh attempts on quality loss.
4. Render as in AGENTS.md. Keep the 24 fps default. For 60000/1001 inspect actual FFmpeg arguments and output PTS. SOURCE selects metadata for one recording, not proof of composition cadence. At 180000 ticks/s expect 3003 ticks per frame. If unsupported, return to 24 fps and inspect sync. Do not change speed.
5. Build timeline.tsv in the attempt using half-open integer millisecond ranges. Map each retained passage once in playback order. Overlapping reactions never duplicate audio. Use the original first audio stream. Convert source boundaries relative to first video PTS to seconds from the first audio sample using sourceMs/1000 + videoMinusAudioSec. Check coverage including internal gaps. Report missing ranges and pause for user direction. Preserve recorded silence. Never pad or move audio to hide missing coverage.
6. For each boundary use floor(seconds × sample_rate + 0.5), sharing the same rounded sample at adjacent cuts. Apply FFmpeg atrim start_sample/end_sample and asetpts=PTS-STARTPTS, then concat in playback order. Map only picture video (copy) and joined original sound (AAC) into a fresh candidate.mp4 with -n. Never normalize, retime or use -shortest. Listen and inspect the opening, joins, song endings and last frame. Unresolved sync blocks locking.
7. In the same attempt write chapters.txt with one timestamp and title per line from final song starts rounded down to seconds. Start at 00:00, identify a separate opening when needed and number unknown titles Performance 01 onward. Create frames/ contact sheets named by final start ms, covering transitions and long holds. In review.md link only relative frames/ paths. Include the neutral questions above and every cue, transition and long hold inline with columns cueId, finalInMs, finalOutMs, form, lead, response, status, limits. Distinguish split rows by start. Use retained or omitted and leave omitted times blank. Keep timeline, attempts, brief, authorship, directions, other reports and preferred samples private.
8. After each change repeat C's review above. Record the attempt, times, decision, recheck and limits in R/direction/edit.tsv origin. Before copying, record the selected attempt and copy start there. Copy candidate.mp4, timeline.tsv, chapters.txt, frames/ and review.md from that one attempt into the cut root without replacement. After interruption require the same source record and direct comparison of existing items. Fill only missing items. Stop on mismatch, unknown origin or an existing lock. When complete, write the marker last.

```sh
(set -C; printf '%s\n' "$attempt" > "$R/cut/$V/selected-attempt.txt")
```

9. Only request review when marker and all five items agree. Freeze the cut and reports. Start both reviewers once for v01. On later versions ask E for occlusion, framing, motion, type, grade continuity, sync, chapters or timing, D for reactions, pacing, humor or reveals, both for overlapping or uncertain impact. Only a typo preserving meaning, length and layout can skip both. Disclose skipped coverage. Include adjacent cuts and all affected tunes for global grading. Use restricted follow packets with neutral questions. Finish requested reviews even at v03. Withhold the master for serious defects. Otherwise copy the selected candidate as master.mp4 with matching chapters.txt to a fresh output/ensemble-flow/<run-id>/ and disclose limits. User acceptance follows direct viewing. Do not publish.
