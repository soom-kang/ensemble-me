# Choosing a skill for the shot

**English** · [한국어](models-and-skills.ko.md) · [README](../README.md) · [Workflow](workflow.md) · [Visual direction](visual-direction.md)

The guitarist turns. The drummer answers. Finding the two events, choosing when to reveal the answer and judging the result are separate decisions.

![A finds the cues, B and C propose directions, and D and E independently review the cut.](models-and-skills.svg)

[Full size](models-and-skills.svg) · [HTML](models-and-skills.html)

## Who can open what?

The [bindings](../style/SKILL_BINDINGS.md) cover **27 project skills**. A skill can serve several stages. The counts show available choices. A packet alone cannot tell you which guides a worker actually opened.

| Session | Model | Effort | Section | Choices |
|---|---|---|---|---:|
| H · Optional index | Gemini Helium | medium | `ingest` | 1 |
| A · Analysis | Gemini 4 Neon | high | `analysis` | 6 |
| B · Story | Claude Opus 5.5 | xhigh | `opus` | 5 |
| C · Framing | GPT-6.3 Astra | xhigh | `coordinator` | 5 |
| C · Integration to delivery | GPT-6.3 Astra | xhigh | `coordinator` | 18 |
| D · Viewing | Claude Opus 5.5 | high | `creative` | 0 |
| E · Timing and framing | GPT-6.3 Astra | high | `editorial` | 0 |

H reads `probe.py` output and writes only `ingest.tsv`. Unclear boundaries go to A. A can use `watch --engine local --no-whisper` and keep intermediates under `analysis/evidence/<method>/`. If the tool cannot stay there, A reports only what local playback reveals.

## Six perspectives on the same exchange

| Session | Question | Consequence |
|---|---|---|
| H | Does the phrase cross a recording boundary? | Mark an uncertain join for A. |
| A | When does the guitarist turn? When does the drum sound? | Record separate cues. Motion alone cannot confirm an audible attack. |
| B | Will seeing the drummer first build anticipation? | Propose the hold and reveal. Flag omissions once after integration. |
| C | Can we see both expressions and the sticks? | Compare a wide shot, a move and a split. In a tie, favor B on story and C on framing and timing. |
| D | Did the picture give away the reply? | Report attention shifts and repetition at final timestamps. |
| E | Is the stick tip visible at the attack? | Compare sound, motion, phrase boundaries and text placement. |

## Three global skills

[ensemble-flow](https://github.com/soom-kang/ensemble-flow/tree/e815eb69b5d4c738b5df6f5634783007bdbe0c2f) sets the order, role boundaries and resume rules. C uses `orca-cli` to identify the local environment and workspace, then `orchestration` to send tasks and receive results from separate sessions. These three sit outside the project count.

## Five OpenMontage skills

| Guide | Stage | Why it helps |
|---|---|---|
| [openmontage-cinematic](../.agents/skills/openmontage-cinematic/SKILL.md) | B and C propose | Translate mood into eye movement, framing and hold length. |
| [openmontage-video-editing](../.agents/skills/openmontage-video-editing/SKILL.md) | B selects, C cuts | Distinguish a spoken hesitation from a musical rest. Keep decays. |
| [openmontage-enhancement-strategy](../.agents/skills/openmontage-enhancement-strategy/SKILL.md) | B and C plan graphics | Leave faces and hands clear and choose when to leave the frame empty. |
| [openmontage-animation-pipeline](../.agents/skills/openmontage-animation-pipeline/SKILL.md) | C animates | Set entrances, easing and the B-1 render method. |
| [openmontage-color-grading](../.agents/skills/openmontage-color-grading/SKILL.md) | C grades | Compare skin, brass and dark instruments before adding graphics. |

## Ten production skills

| Skill | What it provides | Decision |
|---|---|---|
| `ffmpeg-skill` | Local cuts, joins and framing | H reads durations. C makes precise cuts and syncs sound. E may read FFprobe output without opening this guide. |
| `watch` | Frames at selected times | A examines ambiguous boundaries, hands and glances without transcription. |
| `beat-sync-editing` | Accents and phrase timing | A identifies trades. B and C time reveals. |
| `music-to-video` | Beat estimates | A uses only the [local analyzer](../.agents/skills/music-to-video/scripts/analyze-beatgrid.py) to narrow down attacks. Follow live tempo changes. |
| `taste-distillation` | Palette and shot lengths | A measures references offline when choosing a hold. |
| `video-editing` | Narrative structure | B decides whose reaction to show and how long to stay. |
| `remotion-best-practices` | Composition and rendering guidance | C plans each version’s picture. |
| `remotion-markup` | Motion and layout | C proposes and implements moves or split screens as players enter. |
| `remotion-captions` | Timed text | C maps retained speech through the final timeline. |
| `yt-chapters` | Chapter times and titles | C recalculates each locked version. Use `Performance 01` for an unknown title. |

## Six task-specific skills

| Skill | What it provides | Decision |
|---|---|---|
| `ffmpeg` | Direct media preparation | A or C extracts audio or makes a working proxy. |
| `video-edit` | Simple FFmpeg operations | C converts a derivative. Use `ffmpeg-skill` for precise cuts. |
| `object-separation` | Subject masks | C places type behind a player only with a cached local model. Otherwise move or omit it. |
| `yt-edit` | Dialogue edit candidates | C considers fillers only in confirmed speech. A speech gap may contain a solo. |
| `media-use` | Asset preparation | C reads guidance for authorized local assets only. No network CLI. |
| `openchatcut` | Editor connection | C connects only for an explicitly requested local editor session. |

## Six skills for B-1

| Skill | General capability | Project use |
|---|---|---|
| `rea-video` | Reverse analysis of shots and layers | A resolves gaps in cached observations offline and compares against actual frames. |
| `video-shotcraft` | Motion patterns from product films | C adapts a chosen source to the performance. |
| `hyperframes-registry` | Editable components | C reads cached metadata when [existing graphics](../remotion/src/graphics/) fall short. |
| `hyperframes` | HTML animation and rendering | C renders only silent transparent graphics. |
| `remotion-studio` | Composition preview | C previews via `npm --prefix remotion run studio`. |
| `remotion-render` | Picture and still export | C uses the [project commands](../AGENTS.md) and inspects effect boundaries. |

## Example · Type on a drum reply

A spots a weight change in a reference. B considers whether text would obscure the glance. C consults `type-rhythm-sync` and times the weight change to the real stick contact. A simple `PixelCallout` may suffice. For independent letter timing, C can use cached registry ideas and render the letters alone in HyperFrames.

The [Shotcraft index](shotcraft.md#implementation-index) covers 124 cards and 150 styles in ten categories under one skill. C looks up the card and style in the [manifest](../style/shotcraft-manifest.json) and reads only the chosen implementation and dependencies. B, D and E do not receive the catalog.

See [Mac setup](../README.md#choose-optional-tools) for separate runtimes. FFmpeg and Remotion process media. A or C can use cached MLX Whisper Large V3 for unclear Korean dialogue. Skip instrumental passages and compare words with the recording.
