# How does a guitar phrase at 42 seconds become a shot?

**English** · [한국어](02-architecture.ko.md) · [Contents](../../README.md#getting-to-know-ensemble-me)

*In our fictional sextet, A sings and plays guitar. B also plays guitar.*

The director opens the first song’s folder. The music map says “42 seconds, guitar, short reply.” The player field is empty. Two candidates are listed. The director goes straight to that point in the recording to see whether both players’ hands are visible.

## Two names, two jobs

**Ensemble Flow** is the global skill you call with `$ensemble-flow` in Orca. It tells the AI team who does what, in what order and when to wait for you. **Ensemble Me** is the workspace and the tools the team uses to crop the frame, cut players out of the background and render the film.

![You send the brief and lineup to Ensemble Flow. The team uses the Ensemble Me workshop to map the music, plan shots and composite the picture. You review previews before the final render.](figures/01-overview.svg)

[Full size](figures/01-overview.svg) · [HTML](figures/src/01-overview.html)

The skill and this repository update separately. Before starting a new film, [check both copies](../../README.md#install-ensemble-flow) for `Ensemble format 2` for lineups and `Ensemble audio 1` for sound choices.

## Four files tell the story

| File | What it tells the director at 42 seconds |
|---|---|
| `songs.json` | Who plays on this song? |
| `players.json` | What does each person play, and where are they in the frame? |
| `music/S001.json` | What did the team hear, and when? |
| `plan.json` | What should the viewer see? |

The first three files hold observations, including open questions. The last one records the director’s choices. If the shot credits the wrong player, check the evidence. If the frame just feels cramped, the director can change the plan.

Sound choices live separately in `audio/session.json`. When [mixing](10-mixing-mastering.md), the ears record which phrases to adjust and why in `audio/S001/mix.json`. A clearer guitar reply leaves the candidate players on the original map intact.

The workshop uses that plan to composite the picture over the footage. The preview and master use the same plan at different resolutions. A mistaken identification can survive both renders, which is why someone still has to watch.

## Where the originals live

Recordings in `input/` and reference material in `references/` stay untouched. One production is called a Run. Its records and previews live in `work/ensemble-flow/<run>/` and the finished files in `output/ensemble-flow/<run>/`. Each Run has its own ID in place of `<run>`. You can discard a shot and start over without losing the original take.

---

[Previous · Purpose](01-purpose.md) | [Contents](../../README.md#getting-to-know-ensemble-me) | [Next · AI team](03-ai-team.md)
