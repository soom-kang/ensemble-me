# Ensemble Me · Retro Jazz Session

Before every new brief, C reads all four guides and the [reference playbook](REFERENCE_PLAYBOOK.md). These defaults apply to new Runs even with just a lineup. On resume keep the existing Run’s brief even for unapproved cuts. Apply new defaults only where explicitly requested.

- [Editing foundation](EDITING_FOUNDATION.md) covers take selection, solos, framing, split screens and cadence.
- [Typography](TYPOGRAPHY.md) covers English lettering, motion and distribution.
- [Humor and personality](HUMOR_AND_PERSONALITY.md) covers the moment, target and voice of a comment.
- [Mood and feel](MOOD_AND_FEEL.md) covers the room’s atmosphere, color and pacing.

Resolve creative conflicts in this order. Keep compatible choices from every level. Preserve original audio, speed and packet boundaries throughout.

1. Explicit direction for this Run. If “no captions” is ambiguous, C asks whether it includes titles and editorial graphics.
2. Retro English lettering, KNOWER-led individual cuts and 24 fps base cadence.
3. Bold Blue Jazz, synchronized panels for entrances or overlapping replies and frequent kinetic graphics.
4. Overall reference influence and ensemble balance.
5. Global visual defaults.

## Run context

C coordinates and edits using the installed ensemble-flow references/brief.md as the global template. A analyzes sources and assigns cue IDs. B proposes direction independently of C. D reviews the viewing experience and E reviews timing and framing. Each worker follows only its assigned instructions and authorized inputs (packet).

R is `work/ensemble-flow/<run-id>`, V the cut version and songId A’s performance ID (such as S001). Find timeline.tsv and review.md in `R/cut/<V>/`. See [project instructions](../AGENTS.md) for setup and rendering.

## Find a different idea for each tune

Start with something A saw or heard in this take. Then consult the [reference playbook](REFERENCE_PLAYBOOK.md). B and C each develop a proposal before opening the other's. When combining them, C records the cue, the chosen variation and the repetition to avoid in the matching cueId row of `direction/edit.tsv` under `origin`.

| Musical cue | Variation for this take | Repetition to avoid |
| --- | --- | --- |
| The bass sustains its first note as the horn comes down. | Rotate LOW END on the empty wall and push in toward the bassist's hands. | Putting the instrument name in the same spot for every solo. |
| The drummer answers the previous phrase. | Send YOUR TURN! toward the drummer just as the reply starts. | Opening the same split screen for every answer. |

Use fresh techniques when the performance calls for them. Leave shot ratios and effect counts open. Write new cues instead of copying a previous film's wording and timestamps.

## Sample passage for `brief.md`

In the Run’s `brief.md` Editing item specify the default shot, split trigger, wide entry and return, and scoped exceptions (for example, a requested full view for one tune only). Before analysis, write one decision per area, its reference question and any exception. Leave source timing open until A supplies evidence.

> - Editing — Start with KNOWER singles at 24 fps. Add Feels Like Forever panels for overlapping answers. Where does a whole-band gesture require a brief wide, and when can we return to one player? Use The Consouls for layout and Give Me Something for timing.
> - Typography — Carry large English lettering beyond the opening. How does LAX release a held note?
> - Humor — Watch for a reply that earns an arrow. How long does KNOWER wait after the cut?
> - Mood — Keep Blue Jazz bold. Where does Feels Like Forever hold on a reaction?
> - Run exception — Keep the opening exchange clear of editorial text.

Add the lineup, source paths, credits, analysis purpose and any exceptions requested for this Run. Follow the [review checklist](VISUAL_QA.md). Carry feedback into the project defaults only when it applies across tunes and the user agrees.
