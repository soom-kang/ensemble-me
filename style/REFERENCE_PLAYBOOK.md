# Directing a single-camera performance

The timestamps below belong to the reference videos. Look for the corresponding musical gesture in the new performance before choosing a shot or placing a graphic.

| Reference and time | What happens on screen | How to adapt it to one camera |
| --- | --- | --- |
| Feels Like Forever · `M-Og8FKeBaI` · 00:05–02:18 | Voice and keys appear first. Each new part fills an empty panel. The completed layout holds. | Reveal a synchronized crop with each entrance. After the last reveal, leave time to see the players exchange glances. Use two panels if the view is obstructed. |
| Give Me Something · `MGH41AsjUp8` · 00:57–01:51, 02:45–03:39 | The camera picks out individual rhythm players over a repeated riff. | As the bass settles into the figure, drift toward the drums and pull back on the last hit. A digital crop cannot move behind an obstruction. |
| LAX · `NzxW8nxgENA` · 00:51–01:02, 01:31, 02:48 | The camera moves as letters stretch around the frame on a sustained syllable. | Rotate a phrase on a blank wall for the length of a horn note. Clear it on the breath. Shrink the ring if it crosses a player's hands. |
| Time Traveler · `yhtcG79kPNw` · 00:12–00:15, 02:51, 03:22 | Narrow pixel labels and horizontal arrows identify players. Brief cheers and symbols respond to expressions. | After a real glance, place a short English aside beside the face. Clear it before the next entrance. Let the live exchange set the pace rather than copying the multicamera cut rate. |

## Default reference coverage

Unless the user specifies a selection, C lists every local reference video in `references/` in the brief with ID and path. The current seven are below. Preserve the global relative weights as creative influence only. Leave supporting references and new additions unweighted. Never allocate seconds or distribute a remainder.

| Reference | ID | Influence |
|---|---|---|
| The Consouls | eu13tcc_nRs | 30 |
| LAX | NzxW8nxgENA | 5 |
| Time Traveler (KNOWER) | yhtcG79kPNw | 20 |
| Feels Like Forever | M-Og8FKeBaI | 15 |
| Give Me Something | MGH41AsjUp8 | 10 |
| Phenom | DGwQZrDNLO8 | Supporting |
| music genre： video game 2 | P3MBQciFeHo | Supporting |

Use the filename’s bracketed video ID. For a missing or ambiguous ID, identify the source by relative path, analyze it fresh and keep it out of the shared cache until resolved. Account for the full selected inventory, including additions.

## Cut questions

For shot selection follow the [editing foundation](EDITING_FOUNDATION.md) regardless of global influence. KNOWER leads cutting even though The Consouls carries more overall weight. These questions guide observation. A records supported before/after framing, timestamps, musical triggers and evidence in the Run’s `analysis/references.md`. Flag missing evidence rather than inferring an example from the requested style.

- KNOWER — What moves attention between an individual’s hands, face and another player’s reaction?
- Feels Like Forever — Which entrance opens a panel? Where does attention settle again, and does the layout change?
- The Consouls — When does the full arrangement clarify sightlines or a cue that tighter shots miss?
- Give Me Something — Does a riff or accent motivate a wider view? What draws us back to an individual?

## What to look for

Weights describe overall influence. Keep the five values as given (80% total), without normalization. A low weight never caps the use of a technique.

- The Consouls — How does attention pass from the soloist to the whole group? Follow [ensemble coverage](EDITING_FOUNDATION.md).
- LAX — Compare camera travel with letter stretch, rebound and release. Use it as the primary guide for [sustained type](TYPOGRAPHY.md).
- KNOWER — Track framing in tight spaces, glyph style, placement, distance to the subject, arrow direction and entry and exit relative to cuts. Separate [the joke](HUMOR_AND_PERSONALITY.md) from [its design](TYPOGRAPHY.md).
- Feels Like Forever — Observe panel order, negative space and unhurried holds. Compare warmth and shadow detail with LAX and Give Me Something for [the grade](MOOD_AND_FEEL.md).
- Give Me Something — Track the moving crop and the rhythm section across repeated riffs for [shot direction](EDITING_FOUNDATION.md).

- Phenom and music genre： video game 2 — For each, which observed visual change responds to the music, and could it work with one fixed angle? Record limits if none applies.

Use this exact analysis purpose across lineups unless the requested analysis changes:

> Identify how a musical handoff, reaction or release motivates framing, timing, type, color and sound in a single-camera jazz film.

Pass A the inventory, purpose, cache path and eligible IDs. For fresh analysis consider story, shot selection, pacing, dialogue continuity, transitions, typography, sound design, grade and atmosphere. Ask for the strongest one or two observed techniques per video, with timestamps, evidence, musical triggers, adaptations and limits. Keep creative choices separate from cached observations.

## Check the evidence before reuse

1. C locates the video by ID in `references/`. Reuse an entry from `work/ensemble-flow/_refs/references.md` only if the ID, relative path, size in bytes, UTC modification time and analysis purpose all match and the supporting evidence is still available.
2. For valid entries with unanswered questions, A retains the observations and checks only the missing details in relevant authorized passages. A freshly analyzes uncached, changed or unsupported entries from authorized footage. If a reference is missing, mark the observation unverified and base the decision on the current performance.
3. After A returns, C accounts for every selected ID in `R/analysis/references.md` as reused (flag any supplemented details), freshly analyzed or unverified with a reason. For each cacheable entry retain a heading with the unique ID, project-relative path, byte size, UTC modification time, exact purpose and supporting evidence paths in both the analysis and shared cache. Resolve unexplained gaps before direction. Recheck uncertain matches, including missing evidence. C merges supported observations by unique ID into the shared cache after A returns, retaining valid details when supplementing an entry, preserving unrelated entries and excluding session credits.
4. Use the observations to direct the edit. Keep reference video and audio out of the finished film.

These notes draw on `analysis/references.md` and `direction/rev03-direction.md` from `run_2005dd9c1e91`. In *Room for Three* rev.3, pixel asides stood apart from bold serif titles, framing followed individual players, and color and rhythm tied the shots together. New edits can use those ideas without access to the old Run.
