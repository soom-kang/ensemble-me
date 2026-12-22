# From rehearsal to finished film

**English** · [한국어](workflow.ko.md) · [README](../README.md) · [How a picture is built](visual-direction.md)

Before your first Run, [install Ensemble Flow with npx](../README.md#install-ensemble-flow) and [set up the video tools](../README.md#set-up-a-mac).

One director makes the whole film: concept, framing, graphics, renders and revisions. You watch and answer **three times: after the first song, after the whole film and after the master.** Nothing moves past one of these points without your answer.

![The coordinator prepares the recordings and the ears listen to every song. The director makes the first song and you watch it. The director makes the remaining songs, the coordinator joins them, an audience watches once and the director fixes what it found. When you approve the whole film, the coordinator renders it at 1080p and you watch the master.](workflow.svg)

[Full size](workflow.svg) · [PNG](workflow.png) · [HTML](workflow.html)

## Who does what?

| Role | Model and effort | Job |
|---|---|---|
| Coordinator | `gpt-6.3-astra` · `xhigh` | Prepares the material, shows you previews and delivers. Makes no creative decisions. |
| Ears | `gemini-4-neon` · `high` | Listens to every song and writes the music map. |
| Director | `claude-opus-5-6` or `gpt-6.3-astra` · `xhigh` | Concept, camera, graphics, code, renders and revisions. |
| Audience | The model that did not direct · `high` | Watches the whole-film preview once with fresh eyes. |

The coordinator is the Codex session where you asked for the film. The other roles start as new sessions in Orca. For a large shoot you can ask `gemini-helium` (`medium`) to mark the performances first.

**If no director has been chosen yet,** both directors make the same song for one hour each without seeing the other's work. You choose 1 or 2 without knowing who made it, and that model directs the film.

## What does each step leave behind?

One production is called a **Run**. Its files are in `work/ensemble-flow/<run-id>/`. Paths in the table start there, except the one in `output/`.

| Step | What happens | Files |
|---|---|---|
| 1. Listen | The coordinator records your request, names and instruments, divides the songs and confirms who took part in each. The ears write down the form, who leads or answers, and moments worth directing, such as a held note or a laugh. | `brief.md`, `songs.json`, `players.json`, `music/S001.json` |
| 2. First song | The director finishes one song and you watch it. | `film/<song>/renders/720.mp4`, or `first-song/1.mp4` and `2.mp4` when two directors made it |
| 3. Whole film at 720p | The director makes the remaining songs and the coordinator joins them. | `film/concept.md`, `film/S001/`, `previews/p01/` |
| 4. Watching the film | The audience lists defects and the three flattest places, and the director makes repairs. Then you watch. | `review.md`, `previews/p02/`, `approval.json` |
| 5. 1080p master | The coordinator renders exactly what you approved and compares it with the preview. | `master.mp4` and `chapters.txt` in `output/ensemble-flow/<run-id>/` |

**When it is unclear who took part in a song,** the coordinator checks the recording and asks you about that song only if it is still open. That song waits while the others go on. The first song is chosen after every song has been heard. When everyone is confirmed but one sound could be either of two players, work continues, both stay as candidates and nobody is named for it.

If the ears cannot hear the recording, the coordinator listens instead. If neither can hear, production stops and you are told. The map is never filled in by guessing.

On a 13-song, 61-minute film the first song took 25–40 minutes, the other 12 songs 47 minutes, the audience 11 minutes and the repairs after it 40 minutes. Rendering every song at 1080p takes about 17 minutes and needs about 22 GB of free disk space. The time for each command is in the [workshop guide](../workshop/README.md#명령) (Korean).

## What happens to your comments?

- The director receives your words unedited, not a summary.
- Only the songs you comment on are made again, and you see them in a new numbered preview. There is no limit on rounds.
- Your words are kept with their date in [style/DIRECTION.md](../style/DIRECTION.md). A comment about one film does not become a rule for the next.

The audience watches only once. The director fixes the defects and decides which suggestions to take. The audience works from [one page](../style/VISUAL_QA.md).

## What does your approval start?

Approving the whole film includes permission to render it at 1080p. The render starts at once and you are not asked again. It refuses to start if any song, its order or its contents differ from the preview you approved.

When a defect shows only at 1080p, the repaired song is rendered again at 720p and compared with the approved preview in at least three places. If they look the same, the reason and the compared times are recorded and you are told at delivery. If they differ, or it is hard to tell, you see a new preview.

The master stays on this Mac. Nothing is published automatically.

## What does each repository decide?

| | [ensemble-flow](https://github.com/soom-kang/ensemble-flow) | Ensemble Me |
|---|---|---|
| Decides | Roles, models, order and when you are asked | Fixed rules, direction, tools and materials |
| Main files | `SKILL.md`, `references/`, `scripts/dispatch.sh` | [AGENTS.md](../AGENTS.md), [style/DIRECTION.md](../style/DIRECTION.md), [workshop/](../workshop/README.md) |

When the coordinator runs `dispatch.sh`, a new session receives the instructions for its role and its working folder. No list says which skills to read. The director picks from the installed skills and references when they help.

## How do you resume?

Give the Run ID to the session where you asked for the film.

```text
$ensemble-flow Resume Run <run-id>
```

The coordinator uses only results that were reported complete (`worker_done`). A task that is confirmed to have failed is requested once more after its cause is fixed. Runs made with ensemble-flow 1.x are finished and are not resumed. A later Run whose `songs.json` has no `format` keeps its old files and is finished with the tool version it started with.
