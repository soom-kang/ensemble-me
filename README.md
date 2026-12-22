![Ensemble Me jazz rehearsal album cover](docs/ensemble-me.png)

# Ensemble Me

**English** · [한국어](docs/README.ko.md) · [Install Ensemble Flow](#install-ensemble-flow) · [Set up a Mac](#set-up-a-mac) · [MIT](LICENSE)

**Ensemble Me is a workshop where an AI director turns a fixed-camera jazz rehearsal into a comic-book music film.** The director decides the camera, panels, type, color and motion graphics. The workshop makes each idea quick to try, watch and change. The original sound and performance speed stay untouched.

Use it in Orca with the global [ensemble-flow skill](https://github.com/soom-kang/ensemble-flow) 2.0 or later.

## How a film is made

1. **Listen.** One model hears every song and writes a music map: form, who leads or answers, held notes, laughs.
2. **First song.** The director finishes one song. **You watch it** before anything else is made.
3. **Whole film at 720p.** The director makes the remaining songs, each its own way. A fresh viewer reports defects and the three flattest places.
4. **You watch the whole film.** Only the songs you comment on are made again.
5. **1080p master.** Your approval starts it. It refuses to render anything you have not approved.

The first film made this way starts with two versions of the same song by two directors, without names. The one you choose directs the film.

**Guides** · [How a film is made](docs/workflow.md) · [How a picture is built](docs/visual-direction.md)

### Getting to know Ensemble Me

Follow a short guitar reply 42 seconds into a fictional sextet’s first song. Start with any chapter.

**Part 1 · The workshop and the team**

1. [How can you see all six players and still miss the exchange?](docs/guide/01-purpose.md)
2. [How does a guitar phrase at 42 seconds become a shot?](docs/guide/02-architecture.md)
3. [Four AI roles. Who makes the call?](docs/guide/03-ai-team.md)

**Part 2 · From listening to directing**

4. [Did B really play that guitar line?](docs/guide/04-music-map.md)
5. [What changes when a trio becomes a sextet?](docs/guide/05-ensemble.md)
6. [Where do close-ups come from with just one camera?](docs/guide/06-workshop.md)
7. [Stay with the singer or cut to the guitar?](docs/guide/07-direction.md)

**Part 3 · Review and delivery**

8. [Something looks off. What should I tell the director?](docs/guide/08-quality.md)
9. [How does a lineup become a finished film?](docs/guide/09-journey.md)

### Project files

| Where | What |
|---|---|
| [AGENTS.md](AGENTS.md) | Six fixed rules, roles and commands |
| [style/DIRECTION.md](style/DIRECTION.md) | What the user wants, in the user's own words |
| [workshop/](workshop/README.md) | Render engine, music map, player cutouts and preview commands |
| [workshop/materials/](workshop/materials/README.md) | Starting points for type, comic and retro graphics |
| [style/REFERENCE_PLAYBOOK.md](style/REFERENCE_PLAYBOOK.md) | Optional notes on the reference videos |
| [style/VISUAL_QA.md](style/VISUAL_QA.md) | One page for the first viewer |

## Install Ensemble Flow

With Git and Node.js (including npm and npx) installed, run this command in a terminal before starting a film. If you already have the skill, finish active Runs and back up `~/.agents/skills/ensemble-flow/` first.

```sh
npx skills add soom-kang/ensemble-flow -g -a codex
```

Choose **Yes** to install the skill globally for Codex. You can decline the optional `find-skills` offer. Run `npx skills list -g -a codex` and look for `ensemble-flow`. See the [installation guide](https://github.com/soom-kang/ensemble-flow/blob/main/docs/setup.md) for updates and troubleshooting.

The skill and this project are separate copies on your Mac, and updating one does not update the other. New films need both to state support for `Ensemble format 2`: `SKILL.md` in the installed skill and [workshop/README.md](workshop/README.md) here.

The video tools are separate. [Set up your Mac](#set-up-a-mac) before opening a new Codex session in Orca.

## Start a film

1. Open this project in Orca. Put the recordings in `input/` in shooting order, such as `01.MP4` and `02.MP4`, and reference videos in `references/`.
2. Start Codex `gpt-6.3-astra` at `xhigh` in the project root. Say who played and what each person played or sang.

```text
$ensemble-flow Edit today's session. A sang and played guitar, B played guitar and GUEST played alto sax.
```

Plain sentences are enough. One person can have several instruments, and several people can play the same one. Names and instruments are kept as you write them, including `GUEST`. If you know that someone sat out a song or swapped places, add it. You are asked only when a name or instrument is unclear, or when the recording does not settle who took part in a song.

The finished `master.mp4` and `chapters.txt` arrive in `output/ensemble-flow/<run-id>/`. Nothing is published automatically. To resume, give the original session the Run ID.

## Set up a Mac

The workshop runs on Apple Silicon. It needs the Xcode command line tools, FFmpeg with its development files (Homebrew `ffmpeg-full`), `pkg-config`, librsvg and cairo, Python 3.12 with uv, Node.js with npm and an installed [Google Chrome](https://www.google.com/chrome/). It was built and used on macOS 26.7 with FFmpeg 9.1. Other versions have not been tried.

```sh
git clone https://github.com/soom-kang/ensemble-me.git
cd ensemble-me
uv sync --locked
npm --prefix remotion ci
mkdir -p input references
```

If you haven't already, [install Ensemble Flow](#install-ensemble-flow). No tools are installed during production.

**Optional tools** · Korean speech needs the cached `mlx-community/whisper-large-v3-mlx` model. HyperFrames 0.10.58 can draw silent transparent graphics. The [bundled skills](.agents/skills/) are there for the director to choose from.

Git excludes `input/`, `references/`, `work/` and `output/`. Copy them separately when moving to another Mac.

## Earlier versions

The v1.1.3 guides and diagrams are kept at the [v1.1.3 tag](https://github.com/soom-kang/ensemble-me/tree/v1.1.3/docs). The reasons for the change are in the [design](docs/superpowers/specs/2026-12-22-ensemble-workshop-design.md) and the [plan](docs/superpowers/plans/2026-12-22-ensemble-workshop.md) (Korean). Older [reviews](docs/reviews/) and [plans](docs/superpowers/) record past decisions and are not instructions.

## License

The [MIT License](LICENSE) covers original Ensemble Me code and documentation. Third-party skills, dependencies and media retain their own terms. See [skill sources](skills-lock.json), [FFmpeg skill license](.agents/skills/ffmpeg-skill/LICENSE), [Shotcraft license](.agents/skills/video-shotcraft/LICENSE) and [attribution](.agents/skills/video-shotcraft/references/shots/ATTRIBUTION.md). The guides taken from [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) retain the [upstream license](https://github.com/OpenMontageInc/OpenMontage/blob/main/LICENSE). They are in five skills: [animation-pipeline](.agents/skills/openmontage-animation-pipeline/SKILL.md), [cinematic](.agents/skills/openmontage-cinematic/SKILL.md), [color-grading](.agents/skills/openmontage-color-grading/SKILL.md), [enhancement-strategy](.agents/skills/openmontage-enhancement-strategy/SKILL.md) and [video-editing](.agents/skills/openmontage-video-editing/SKILL.md).
