# First-cut review and local checks

Run the commands from the project root. Use the existing Python 3.12 environment with NumPy, FFmpeg, FFprobe, Node.js, `remotion/node_modules` and a local Chrome installation. Both the source preview and the graphics examples require at least one numbered MP4 in `input/`. These checks do not start a production Run.

## Blue Jazz

```sh
D=$(mktemp -d)
.venv/bin/python style/presets/blue_jazz.py input/01.MP4 "$D/blue.mp4" --start 10 --duration 1 --strength 1
.venv/bin/python -B -m unittest discover -s style/presets
```

Start time and duration are in seconds and default to 0 and 1 respectively. Strength 0 preserves the original samples. The default strength of 1 applies the base Emulsion luma and chroma transforms. The preset omits position-specific corrections, grain and vignetting.

The CLI creates a silent, lossless H.264 preview at a constant frame rate. Keep clips short to limit disk usage. The command refuses to overwrite an existing output.

For a production cut, use [blue_jazz.py](presets/blue_jazz.py) before compositing graphics.

1. Pass the first video stream from FFprobe to `validate(stream)`. The preset requires even dimensions, 8-bit planar `yuv420p`, `tv` range and `bt709` for the color matrix, transfer function and primaries.
2. Stop if any required field is missing or incompatible. C checks the camera settings and asks the user if the evidence is inconclusive. Never overwrite tags to make the check pass.
3. Create one `BlueJazz(strength)` instance. Pass each frame to `apply(frame, width, height)` as contiguous bytes in Y, U, V plane order without padding. Composite graphics over the returned bytes. The caller must preserve presentation timestamps and original audio.

## Transparent graphics

Run this example with both `RUN_ID` and `CUT` unset.

```sh
remotion/node_modules/.bin/tsc --noEmit -p remotion/tsconfig.json
D=$(mktemp -d)
mkdir "$D/empty"
(cd remotion && node_modules/.bin/remotion render src/graphics/example.tsx StyleExample "$D/ink.mov" \
  --codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le \
  --public-dir="$D/empty" --concurrency=3)
```

The [example](../remotion/src/graphics/example.tsx) checks invalid time ranges and boundaries, then renders a six-second transparent layer at 960×540 and 24 fps. For a real cut, put the following TSX in `work/ensemble-flow/<run-id>/cut/<version>/remotion/` and call `registerRoot(Root)` directly in that cut's `index.ts`.

```tsx
import {defineGraphics, PixelCallout, CircularType} from '../../../../../../remotion/src/graphics';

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

Pass the complete cue list to `defineGraphics` at module scope before `registerRoot`. If validation fails, use the one-based cue number and start time in milliseconds to locate the error. A component used only inside a lazy-loaded Sequence may otherwise go unchecked until it mounts.

- **Placement.** Set `x` and `y` to the center of the lettering as fractions of the frame from 0 to 1. Specify `size` in pixels. Check the rendered edges for clipping.
- **Timing.** Times are in milliseconds relative to the current Remotion Sequence. The end is exclusive. A negative start, equal endpoints or a reversed interval raises an error. The first instant is transparent. Fade in over the shorter of 1/7 of the duration and 120 ms. Fade out over the shorter of 1/6 of the duration and 150 ms. Scale follows the fade. Rotation spans the full cue.
- **PixelCallout.** The default is mint with a left-pointing arrow. Letters render in uppercase. Use digits and supported symbols from the [glyph table](../remotion/src/graphics/glyphs.ts).
- **CircularType.** The default is gold with 60 degrees of rotation. The font stack is Rockwell, Georgia, then generic serif. Check the width and edges after font substitution. Do not download fonts.
- **Mixed frame rates.** Select the layer frame that corresponds to each output timestamp. A fixed-rate overlay can limit fast motion. Render a separate layer at a higher frame rate when needed.

## Test a temporary cut

```sh
.venv/bin/python style/check_graphics.py
```

The [graphics check](check_graphics.py) creates a temporary directory under `work/ensemble-flow/`. It verifies that an unsupported pixel character at minute 55 stops registration before an output file appears. It then renders the valid example through the same `v01` entry point and uses FFprobe to decode three frames. [checks.ts](../remotion/src/graphics/checks.ts) tests cue boundaries, short and long fades, and glyph support.

The script removes its temporary cut on success or exception. If it fails, inspect the log, fix the first error and rerun the same command.

## Verify timing

```sh
.venv/bin/python style/check_vfr.py
```

The synthetic three-second test checks all 114 presentation timestamps across 24/30/60 fps sections, stream starts and durations, and three paired flashes and audio pulses. The delayed sample **must fail** in the final section with a 25 ms offset.

C checks the actual cut separately. Use FFprobe to inspect frame intervals, rate changes and the end of the cut. Compare them with the source. Hold delivery if drift accumulates or sync error exceeds one frame at the local output rate. Correct the issue and check again.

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
