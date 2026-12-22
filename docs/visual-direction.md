# How a picture is built

**English** · [한국어](visual-direction.ko.md) · [README](../README.md) · [How a film is made](workflow.md)

A rehearsal shot with one fixed camera becomes a film where American animation and comic books meet modern motion graphics and music-video editing. **The director decides the framing, color, type and density for each song.** This guide shows what the director can use. It is not a list to follow. What the user wants is in [style/DIRECTION.md](../style/DIRECTION.md), in the user's own words (Korean).

![From the original frame, the camera chooses what to show, panels divide and color it, large type goes behind the player, the cut-out player returns on top and a sound effect lands in front. The director tries one frame, a short passage and then a whole song.](visual-direction.svg)

[Full size](visual-direction.svg) · [PNG](visual-direction.png) · [HTML](visual-direction.html)

## How does one picture stack up?

The director writes the times and pictures of each song in one plan file, `plan.json`. The engine composites them in this order.

| Order | In the plan | What it can do |
|---|---|---|
| 1. Camera | `view` | Choose a part of the original frame and move across it by panning, zooming or rotating. |
| 2. Panels and color | `panels`, `grade` | Open polygon panels one by one and change their shape. Each panel can have its own framing and color. |
| 3. Graphics behind | `depth: behind` in `layers` | Put large words or drawings behind a player. |
| 4. Player | `who` in `layers` | Lay the cut-out player back over those graphics. |
| 5. Graphics in front | `layers` | Sound effects, speech balloons and titles at the very front. |

Camera shake, new colors and transitions, and comic lines or halftone dots over the whole picture are written as code in the song's `look.h`. Anything the engine lacks is added the same way. Every field is in the [workshop guide](../workshop/README.md#계획-파일) (Korean).

Live picture always shows the same instant as the sound. The sound and its speed never change, and stills are used only as graphics that read as print.

## How does it follow the music?

The music map written by the ears holds the form, the striking moments, the beats and the hits of each instrument with their times. The director connects them to graphics and camera.

- **One for each hit** · `onHits` hands out letters or pieces to the drum hits, one at a time.
- **As strong as the sound** · `accent` and `s.pulse("drums")` make type grow or the camera shake more on a harder hit.
- **An answer to a moment** · A panel opens or a joke lands on a stop or laugh in the map, or on a glance found in the picture.

HEAD IN and HEAD OUT show the energy of the whole band. A SOLO shows one person's face, hands and instrument. How they are shown changes with the song. The director asks one question of each: **what can be seen only in this song?**

## Try it, watch it, change it

A short passage takes seconds to see again, so a bold idea can be tried and thrown away. Put `.venv/bin/python workshop/workshop.py` before each command.

| Question | Command | Time |
|---|---|---|
| Does this moment look right? | `still <song folder> --at 12.4` | 1–5 s |
| Does the type jump on the hit? | `still <song folder> --strip 12.4:13.4:12` | 1–5 s |
| Does a graphic cover a face in the next cut? | `still <song folder> --layers` | About 30 s per song |
| How does it play with the sound? | `render <song folder> --size 360 --from 60 --to 75` | 3–5 s |
| Does the whole song hold together? | `render <song folder>` | About 1–2 min |

Previews and the master come from the same plan and differ only in size. Small type and the edges of a player can be checked early with `still --size 1080`.

## Type behind a player

Players are cut out with the person segmentation built into macOS. It looks for people, so a thin tube of an instrument may break or an object behind it may stick to the player.

1. Run `cutout <song folder> --at 3 4.5` to see the original and the cut-out side by side, enlarged.
2. Repair a small defect in the plan's `mend` by marking the lines to keep and the areas to remove. The repair follows the instrument as it moves.
3. If it cannot be repaired, put the graphic in front of the player or choose another idea.

List everyone who should stand in front of the type in `who`. Anyone left out is covered. The framings that work for each player are in the [cutout notes](../workshop/README.md#인물-분리) (Korean).

## Materials are a starting point

The [materials](../workshop/materials/README.md) include type, comic and retro graphics, television lettering, moving windows, whole-picture effects and transitions. Use one as it is, copy it into the film folder and change it, or ignore it and draw something new. **Making graphics that are not in the materials is the default.**

When a film is finished the director suggests materials worth keeping, and only the ones the user chooses stay in `workshop/`.

For more ideas, look through the [reference notes](../style/REFERENCE_PLAYBOOK.md), the [Shotcraft list](../style/shotcraft-manifest.json) and the [installed skills](../.agents/skills/). Pictures and sound from the references never go into the film.
