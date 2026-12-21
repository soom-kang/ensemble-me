# Let the performance guide the frame

**English** · [한국어](visual-direction.ko.md) · [README](../README.md) · [Workflow](workflow.md) · [Models and skills](models-and-skills.md)

The guitarist holds a note and looks at the drummer. A punch-in now would lose the exchange. **Hold both faces until the glance ends, then follow the sticks on the reply.** Another take of the same song may have no glance at all.

![From the glance to an overlay on the first hit, followed by review](visual-direction.svg)

[Full size](visual-direction.svg) · [HTML](visual-direction.html)

## Set the direction

1. C reads the [style guide](../style/STYLE_GUIDE.md) and [reference playbook](../style/REFERENCE_PLAYBOOK.md). Apply the request first, then project taste, then global defaults. Record exceptions in `brief.md`. Preserve approved choices on resume.
2. B and C independently respond to A’s observations. C compares the proposals and records the cue, variation for this song and repetition to avoid in `direction/edit.tsv`.
3. C uses the [visual checklist](../style/VISUAL_QA.md) before review and after changes. Give D and E neutral questions and output conditions in `review.md`.

## Four ways to use one camera

The times below belong to the references. Find an equivalent gesture in the actual performance.

| Reference | Cue | Single-camera adaptation |
|---|---|---|
| *Feels Like Forever* · 00:05–02:18 | Players enter one at a time. | Reveal simultaneous crops in sequence. Reduce to two panels or move within one frame if hands become too small. |
| *Give Me Something* · 00:57–01:51 | The bass repeats a riff. | Drift from bass to drums and widen on the last hit. A crop cannot recover a hidden hand. |
| *LAX* · 00:51–01:02 | A horn sustains a note. | Rotate circular type on an empty wall. Shrink it clear of hands and remove it on the breath. |
| *Time Traveler* · 00:12–00:15 | A glance precedes a reply. | Flash pixel type and an arrow beside the expression. Clear them before the next entrance. |

Keep reference footage and audio out of the film. Reuse observations only when video ID, relative path, size, UTC modification time and analysis purpose match and the evidence survives. Disclose unavailable references and work from observed performance cues.

## A split screen for the reply

![Hold the glance, show simultaneous guitar and drum crops, then return to the ensemble.](shotcraft.svg)

[Full size](shotcraft.svg) · [HTML](shotcraft.html) · [Source index](shotcraft.md)

C looks up `panel-grid-moves` and `comic-panel-split` together in the [manifest](../style/shotcraft-manifest.json). The [card](../.agents/skills/video-shotcraft/references/shots/rhythm/panel-grid-moves.md) leads to [ComicPanelSplit](../.agents/skills/video-shotcraft/demos/rhythm/panel-grid-moves/ComicPanelSplit.tsx). Reduce its three successive panels to two. Show both hands while the guitar decay overlaps the first drum hit. Stay wide if hands are hidden or too small.

## Type on the first hit

The [five OpenMontage skills](models-and-skills.md#five-openmontage-skills) address five decisions in this shot.

| Moment | Guide | Direction |
|---|---|---|
| Eye contact | `openmontage-cinematic` | B keeps the reaction. C frames both faces. |
| Guitar decay | `openmontage-video-editing` | B leaves the rest. C protects the tail and the attack. |
| Text placement | `openmontage-enhancement-strategy` | B leaves the glance clear. C finds empty wall beyond the stick path. |
| Drum reply | `openmontage-animation-pipeline` | C shows `YOUR TURN!` on the first hit and removes it before the next entrance. |
| Before compositing | `openmontage-color-grading` | C compares skin and cymbal color. Reduce the grade if cymbal texture disappears. |

Use Remotion’s `PixelCallout` for a short label and arrow or `CircularType` on a sustained note. For staggered letters, consult Shotcraft or cached registry metadata. Move, delay or omit a distracting label.

C records the cue, skills, effect source, engine, alternative and rationale in `direction/edit.tsv` under `origin`. Put masks and proxies in fresh `cut/<V>/work/<method>/` paths and renders under that version’s `renders/`. Skip methods that overwrite existing work.

[Prepare Chrome and optional HyperFrames 0.10.58](../README.md#choose-optional-tools) before production. B-1 passes only local graphics code, authorized fonts and layer-relative time to HyperFrames. It returns a silent, transparent straight-alpha PNG sequence at a fixed rate, starting at zero. C retains picture and sound. Use Remotion if offline isolation or telemetry suppression is uncertain.

Grade once before graphics. Do not stack LUTs. For each final presentation time `t` in `[start,end)`, take overlay frame `floor((t-start)*fps)`. Keep original timing and sound across frame rate changes. See the [overlay contract in Korean](../style/OVERLAYS.md).

## Watch the first cut

| Focus | What to look for |
|---|---|
| Sound | Listen from the pickup through the final decay. Keep rests, levels and speed. |
| Hands and faces | Show fingers, sticks and valves. Widen when reactions matter. |
| Blue Jazz | Compare the original frame with strengths 0.5 and 1. Keep cool shadows without gray skin or lost brass and dark wood texture. |
| Frame rate | Start at 24 fps. Consider 30 for moves or 60 for fast hands when supported. Keep 60000/1001 for suitable 59.94 footage. Never interpolate. |
| Words | Distinguish editorial text from speech. Translate confirmed Korean dialogue into English and omit uncertain words. |

Stop and establish capture settings if [Blue Jazz](../style/presets/blue_jazz.py) cannot identify the source color information. Pass every shared cue, including later sequences, to `defineGraphics` at module load before `registerRoot`.

## Use review notes

C links only current frame sheets and includes final timestamps and output conditions. Withhold the brief, proposals and suggested samples. Ask D where attention shifted or wandered. Ask E whether the stick was visible at contact and whether each chapter begins with the music. Both report final timestamps and any gaps in coverage.

Move an arrow that covers a hand. If transition timing changes, follow the [revision rules](workflow.md#who-reviews-a-revision). Carry a choice into project defaults only when it generalizes and the user agrees.

Watch from before each effect until after it clears. Check for dark fringes, audible hits that miss the stick and motion that stutters at a rate change. The user evaluates the film directly. B-2 requires separate approval.
