# From rehearsal to finished film

**English** · [한국어](workflow.ko.md) · [README](../README.md) · [How a picture is built](visual-direction.md)

Before your first Run, [match the installed skill to the workshop](../README.md#install-ensemble-flow) and [prepare your Mac](../README.md#set-up-a-mac). This guide covers the paired 2.2.0 candidates with `Ensemble format 2` and `Ensemble audio 1`.

Choose picture and sound separately on the **first song**, approve them together on the **720p film**, then decide whether the **1080p master** is finished. This diagram follows the picture edit. The [mixing and mastering guide](guide/10-mixing-mastering.md) illustrates the sound choices.

![After the originals are mapped, choose picture and sound separately on the first song. Approve them together after audience review and revisions to the assembled film, then check the 1080p master.](workflow.svg)

[Full size](workflow.svg) · [HTML](workflow.html)

## Who does what?

| Role | Model and effort | Job |
|---|---|---|
| Coordinator | `gpt-6.3-astra` · `xhigh` | Prepares the material, shows you previews and delivers. Makes no creative decisions. |
| Ears | `gemini-4-neon` · `high` | Maps the originals, then mixes and checks individual songs and joins in the same session. |
| Director | `claude-opus-5-6` or `gpt-6.3-astra` · `xhigh` | Concept, camera, graphics, code, renders and revisions. |
| Audience | The model that did not direct · `high` | Watches the whole-film preview once with fresh eyes. |

The coordinator is the Codex session where you asked for the film. The other roles start as new sessions in Orca. For a large shoot you can ask `gemini-helium` (`medium`) to mark the performances first.

**If you haven’t chosen a director**, both directors work on the same song in turn, with up to one hour each including rendering. Neither sees the other’s work. You see anonymous cuts 1 and 2 with a shared soundtrack. If you already have a director, you see one cut.

When a mix is available, listen to the matched X/Y excerpts separately. Reply with something like “Picture 2, sound X.” For original-only work, confirm the original. If you give one answer, the coordinator asks only for the other. Work on the remaining songs starts after both decisions and the director handoff.

## What does each step leave behind?

One production is called a **Run**. Its files are in `work/ensemble-flow/<run-id>/`. Paths in the table start there, except the one in `output/`.

| Step | What happens | Files |
|---|---|---|
| 1. Listen | The coordinator records both versions, paths and hashes, your request and the lineup. The ears map lead and backing on the originals. | `brief.md`, `songs.json`, `players.json`, `music/S001.json` |
| 2. First song | The coordinator freezes a shared AAC track before directing starts and records your picture and sound choices after you review the song. | `audio/session.json`, `audio/compare/rNN/common.m4a`, plus `X.wav` and `Y.wav` there for a mix comparison |
| 3. Whole film at 720p | The director makes the remaining songs. For enhancement, the ears mix and listen song by song and the workshop sets a common gain at assembly. | `film/S001/`, `audio/S001/` for mixing, `previews/pNN/film.mp4` and `inputs.json` |
| 4. Review | The audience watches once. The director revises the picture and the ears check audio changes and joins. You approve picture and sound together. | `review.md`, a new `previews/pNN/` for revisions, `approval.json` |
| 5. 1080p master | Copy the approved AAC and compare packets and timing. Check at least three picture moments per song. | `final.json`, plus `master.mp4` and `chapters.txt` under `output/ensemble-flow/<run-id>/` |

`S001` is an example song ID. The initial first-song files are `film/<song>/renders/720.mp4` for one director or `first-song/1.mp4` and `2.mp4` for two. Revisions and repeat deliveries can add an `rNN/` folder. Use the printed paths.

**When it is unclear who took part in a song,** the coordinator checks the recording and asks you about that song only if it is still open. That song waits while the others go on. The first song is chosen after every song has been heard. When everyone is confirmed but one sound could be either of two players, work continues, both stay as candidates and nobody is named for it.

For **music maps**, the coordinator can listen if the ears cannot. If neither can listen, work stops. An **enhanced mix** needs a successful completion report (`worker_done`) from the same ears and a listening record (`heard.json`) matching that mix’s hash. See [audio files and commands (Korean)](../workshop/AUDIO.md).

On an earlier 13-song, 61-minute film the first song took 25–40 minutes, the other 12 songs 47 minutes, the audience 11 minutes and the repairs 40 minutes. The 1080p render took about 17 minutes with about 22 GB of free disk space. Those figures exclude the new audio work. See [workshop timings (Korean)](../workshop/README.md#명령).

## What happens to your comments?

- Your exact words go to the director for picture changes and to the ears for audio changes.
- Only the songs you comment on are made again, and you see them in a new numbered preview. There is no limit on rounds.
- Your words are kept with their date in [style/DIRECTION.md](../style/DIRECTION.md). A comment about one film does not become a rule for the next.

The audience watches only once. The director fixes picture defects and decides which suggestions to take. The audience works from [one page](../style/VISUAL_QA.md).

## What does your approval start?

Approving the whole film includes permission to render it at 1080p. The render starts at once and you are not asked again. It refuses to start if any song, its order or its contents differ from the preview you approved.

**Every sound change requires a new whole-film approval.** If the AAC packets or playback timing differ, delivery stops. Restore an identical approved copy or submit a new preview.

The only exception is a presentation defect visible solely at 1080p. Render the repaired song again at 720p and compare the affected moment and at least two others with the approved picture. Record the times and reason and repeat final assembly only if direction, credits, lineup, boundaries, sync and audio all match. Any uncertainty sends the film back for approval.

The master stays on this Mac. Nothing is published automatically.

## What does each repository decide?

| | [ensemble-flow](https://github.com/soom-kang/ensemble-flow) | Ensemble Me |
|---|---|---|
| Decides | Roles, models, order and when you are asked | Fixed rules, direction, tools and materials |
| Main files | `SKILL.md`, `references/`, `scripts/dispatch.sh` | [AGENTS.md](../AGENTS.md), [style/DIRECTION.md](../style/DIRECTION.md), [workshop/](../workshop/README.md) |

When the coordinator runs `dispatch.sh`, a new session receives the instructions for its role and its working folder. The ears consult two listening guides during mixing. The director picks from the installed skills and references when they help.

## How do you resume?

Give the Run ID to the session where you asked for the film.

```text
$ensemble-flow Resume Run <run-id>
```

The coordinator uses only results that were reported complete (`worker_done`). A task that is confirmed to have failed is requested once more after its cause is fixed. Runs made with ensemble-flow 1.x are finished and are not resumed. Runs predating audio support keep their original versions and file formats. Resuming a new Run stops if versions, paths or hashes differ from `brief.md`.
