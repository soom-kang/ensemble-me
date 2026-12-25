# Four AI roles. Who makes the call?

**English** · [한국어](03-ai-team.ko.md) · [Contents](../../README.md#getting-to-know-ensemble-me)

*In our fictional sextet, A sings and plays guitar. B also plays guitar.*

Two cuts of the first song appear on your screen, labeled 1 and 2. One stays with A’s voice. The other splits the screen as the guitar comes in. Both cuts use the same soundtrack. When a mix is available, you [compare X and Y separately](10-mixing-mastering.md). The coordinator reveals the directors after recording both choices and handing over the film.

## How the team divides the work

![The coordinator exchanges recordings, maps, finished songs and notes with the ears, director, audience and you.](figures/02-team.svg)

[Full size](figures/02-team.svg) · [HTML](figures/src/02-team.html)

| Role | Model | Effort | Job |
|---|---|---|---|
| Coordinator | Astra 6.3 | xhigh | Prepares the material, assembles the film and brings decisions to you |
| Ears | Gemini 4 Neon | high | Maps the originals, then prepares and listens to each requested mix |
| Director | Opus 5.6 or Astra 6.3 | xhigh | Designs, renders and revises the shots |
| Audience | A different model family from the director | high | Watches the assembled film once |

Effort controls how much reasoning the model uses for its task.

At 42 seconds the ears can hear a guitar answer but can’t tell which player made the sound. The director can look at the hands. Keeping those observations separate lets you trace how the team reached a decision.

## If you haven’t chosen a director

The two candidates work on the same song, one after the other, without seeing each other’s cut. The director you choose makes the rest of the film.

If neither cut works, production pauses while you and the team discuss why. You don’t have to settle for the less disappointing one. If you already have a director, you see just one version.

## Why the audience watches once

After dozens of passes, an awkward cut can start to look familiar. A model from the other family sees the whole film for the first time. The director fixes defects and decides which creative suggestions to take.

That completes the audience review. Later revisions focus on the songs you mention, leaving the ones you liked alone.

## When you watch

You supply names and instruments at the start. The coordinator sorts out who plays on each song. Then you watch **the first song, the whole film at 720p and the 1080p master**. Approving picture and sound together starts the final render. You decide whether the master is finished.

---

[Previous · Architecture](02-architecture.md) | [Contents](../../README.md#getting-to-know-ensemble-me) | [Next · Music map](04-music-map.md)
