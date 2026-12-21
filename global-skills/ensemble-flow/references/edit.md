# C · Combine the proposals and render

## Choose one concept

Read both saved proposals. Choose the concept that best sustains the music across the film. That concept governs the story and scene order. Borrow individual cues only when they support it. For equally suitable treatments, favor B's subject and narrative intent and C's framing and precise timing. Preserve musical continuity and visibility across either choice.

Write `R/direction/edit.tsv`. Start with a comment naming the chosen concept, motifs and reason. Use tab-separated columns `cueId action crop motion text timing origin`. Record significant omissions and adaptations in origin. If an effect is impractical, keep its intent through the closest workable alternative.

## Consult B once

Unless the user waived B, write `R/packets/opus-omissions.md`. Use the follow procedure in SKILL.md with key `opus-omissions` and B's Dispatch. Limit inputs to the brief, B's proposal and edit.tsv. Request up to three lost ideas or “none” in `R/direction/objections.md`. Wait for successful completion. Record each decision in origin before rendering.

## Render the current version

Use FFmpeg and suitable existing project tools such as `work/pipeline/{beats,motion,render,assemble}.py` or `work/remotion/`. Ignore previous projects' song order and automatic LAX preset. The brief's LAX typography remains available. If a required tool is missing, identify it and pause.

Start at v01. For each version V, write these files under `R/cut/V/`.

- `candidate.mp4` contains the complete edit with synchronized original sound.
- `timeline.tsv` uses tab-separated columns `cueId sourceId inMs outMs finalInMs finalOutMs`. Use integer milliseconds in half-open intervals. For a split cue, repeat its original cueId on each retained piece in final order. Identify a piece by cueId and finalInMs. Overlapping reaction cues describe the same footage without replaying it.
- `chapters.txt` starts at 00:00 on the final clock. List the intro separately when present. Use Performance 01 and similar labels for unknown titles. If three sections of at least ten seconds each would require false divisions, deliver timestamps and disclose the limitation.
- `frames/` holds shared contact sheets named by final start time in milliseconds. Include transitions and samples of sustained shots.
- `review.md` links only the current sheets, states neutral viewing questions and output conditions inline and maps every key cue from A to final times with form, lead and response. Label omitted cues and evidence gaps. Exclude the production brief, skill files, authorship, proposals, direction, other reports and preferred samples.
