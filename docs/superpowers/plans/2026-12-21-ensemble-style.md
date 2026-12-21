# Ensemble style implementation plan

> For agentic workers use superpowers:subagent-driven-development or superpowers:executing-plans.

**Goal** Reuse a musical visual language across new cuts while preserving variation.
**Architecture** Project instructions direct C to a local playbook. The color stage and transparent graphics remain independent of previous Runs.
**Tech Stack** Existing Python 3.12, FFmpeg, Remotion and TypeScript.
**Spec** [Approved design](../specs/2026-12-21-ensemble-style-design.md)

## Global constraints
Keep source files, old cuts and global skills untouched. No dependency changes, publication or commits. Keep media tests in fresh local directories.

### 1. Color
- [x] Write style/presets/test_blue_jazz.py covering identity, reference values and rejection before implementing blue_jazz.py.
- [x] Implement BT.709 limited yuv420p video processing with strength 0..1. Verify test and real clip.

### 2. Graphics
- [x] Exercise timing boundaries, invalid input and framing in a test composition.
- [x] Extract PixelCallout and CircularType into remotion/src/graphics. Typecheck and render local examples.

### 3. Timing
- [x] Check timestamp intervals, duration and sync for a short mixed rate clip and a failing case.
- [x] Provide style/check_vfr.py as an independent reproducible FFmpeg example.

### 4. Direction
- [x] Link AGENTS.md and README.md to style/STYLE_GUIDE.md, REFERENCE_PLAYBOOK.md and VISUAL_QA.md. Walk through brief and review examples.
- [x] Verify paths, tests, examples and final diff against the approved spec.

## Local verification · 2026-12-21

- Six preset tests passed. On input/01.MP4 at 10–11 s the 59 decoded frames matched source at zero and the original base C++ tables at full strength.
- TypeScript and the 144-frame transparent example passed. Verified alpha bounds and inactive frames. Tested a separate temporary v01 entry using registerRoot directly in index.ts and rendered frames 30–32.
- Sampled solo and response at source seconds 294–297 and 738–741. Cropped the solo to leave space for the circle and aligned the arrow to the drummer. The local proof at work/style-proof/retro.mp4 has six seconds of video and audio at 24 fps. It is not an edit decision or a distribution master.
- Synthetic VFR timestamps and marker tests passed including a deliberately delayed negative control. The brief and review examples were checked against C's handoff boundaries. A real new production, editorial listening and viewer acceptance remain untested.
