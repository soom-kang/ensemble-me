![Ensemble Me jazz rehearsal album cover](docs/ensemble-me.png)

# Ensemble Me

**English** · [한국어](docs/README.ko.md) · [Install Ensemble Flow](#install-ensemble-flow) · [Set up a Mac](#set-up-a-mac) · [MIT](LICENSE)

**Ensemble Me is a workshop where an AI director turns a fixed-camera jazz rehearsal into a comic-book music film.** The director decides the camera, panels, type, color and motion graphics. The workshop makes each idea quick to try, watch and change. Camera files and performance timing stay intact. On compatible new Runs you can compare the original with a local, AI-assisted mix and choose the sound independently from the picture.

This guide covers the **2.2.0 candidate** of Ensemble Me with the matching global [Ensemble Flow](https://github.com/soom-kang/ensemble-flow) skill in Orca.

**Guides** · [How a film is made](docs/workflow.md) · [Mixing and mastering](docs/guide/10-mixing-mastering.md) · [How a picture is built](docs/visual-direction.md)

## How a film is made

1. **Listen.** The ears map every original, following the lead, the backing and the exchanges between them.
2. **Choose picture and sound separately.** With no director chosen, you see two anonymous cuts of the first song with the same soundtrack. Otherwise you see one. Compare the original and a mix as loudness-matched X/Y excerpts, or confirm original sound.
3. **Assemble the 720p film.** The chosen director makes the remaining songs. With mixing selected, the ears work song by song and the workshop sets one gain for the film. A fresh viewer reviews the assembled film once.
4. **Approve picture and sound together.** Comment on any passage to get a revised preview. Your approval starts the 1080p render.
5. **Check the master.** The workshop copies the approved AAC and checks its packets and timing. You decide whether the film is finished.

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
10. [Mixing and mastering a rehearsal recorded on one camera](docs/guide/10-mixing-mastering.md)

### Project files

| Where | What |
|---|---|
| [AGENTS.md](AGENTS.md) | Six fixed rules, roles and commands |
| [style/DIRECTION.md](style/DIRECTION.md) | What the user wants, in the user's own words |
| [workshop/](workshop/README.md) | Render engine, music map, player cutouts and preview commands |
| [workshop/AUDIO.md](workshop/AUDIO.md) | Audio setup, mix settings, listening and delivery commands (Korean) |
| [workshop/materials/](workshop/materials/README.md) | Starting points for type, comic and retro graphics |
| [style/REFERENCE_PLAYBOOK.md](style/REFERENCE_PLAYBOOK.md) | Optional notes on the reference videos |
| [style/VISUAL_QA.md](style/VISUAL_QA.md) | One page for the first viewer |

## Install Ensemble Flow

If you already have the matching 2.2.0 candidate, keep it and check the two copies below. For the public version, install Git and Node.js (including npm and npx) and run the following command before production. Before replacing an existing installation, finish active Runs and back up `~/.agents/skills/ensemble-flow/`.

```sh
npx skills add soom-kang/ensemble-flow -g -a codex
```

Choose **Yes** to install the skill globally for Codex. You can decline the optional `find-skills` offer. Run `npx skills list -g -a codex` and look for `ensemble-flow`. See the [installation guide](https://github.com/soom-kang/ensemble-flow/blob/main/docs/setup.md) for updates and troubleshooting.

The public installer follows the published version. The skill and project update separately. After [Mac setup](#set-up-a-mac), run these commands from the **video project root**.

```sh
bash "$HOME/.agents/skills/ensemble-flow/scripts/dispatch.sh" --identity
.venv/bin/python workshop/workshop.py audio --help
```

For this candidate, check that both versions read `2.2.0`. Look for `Ensemble format 2` and `Ensemble audio 1` in the installed `SKILL.md` and [workshop/README.md](workshop/README.md), and the audio marker in the command output. A missing command or mismatch means the copies need attention before a new Run. Resume older Runs with the versions they started with.

## Start a film

1. Open this project in Orca. Put the recordings in `input/` in shooting order, such as `01.MP4` and `02.MP4`, and reference videos in `references/`.
2. Start Codex `gpt-6.3-astra` at `xhigh` in the project root. Say who played and what each person played or sang.

```text
$ensemble-flow Edit today's session. A sang and played guitar, B played guitar and GUEST played alto sax.
```

Plain sentences are enough. One person can have several instruments, and several people can play the same one. Names and instruments are kept as you write them, including `GUEST`. If you know that someone sat out a song or swapped places, add it. The coordinator checks any unclear names, instruments or participation with you.

The finished `master.mp4` and `chapters.txt` arrive in `output/ensemble-flow/<run-id>/`. Revised deliveries go in a new `rNN/` subfolder. Nothing is published automatically. To resume, give the original session the Run ID.

## Set up a Mac

The workshop runs on Apple Silicon. It needs the Xcode command line tools, FFmpeg with its development files (Homebrew `ffmpeg-full`), `pkg-config`, librsvg and cairo, Python 3.12 with uv, Node.js with npm and an installed [Google Chrome](https://www.google.com/chrome/). It was built and used on macOS 26.7 with FFmpeg 9.1. Other versions have not been tried.

```sh
git clone https://github.com/soom-kang/ensemble-me.git
cd ensemble-me
uv sync --locked --inexact
npm --prefix remotion ci
mkdir -p input references
```

For mixing, follow [audio setup](workshop/AUDIO.md) before starting a Run. Prepare the `audio` extra and local Demucs weights. Only studio reference matching needs the `reference` extra too. The optional audio and reference dependencies have separate licensing terms. In original mode you can skip both extras and the separation weights.

If you haven't already, [install Ensemble Flow](#install-ensemble-flow). No tools are installed during production.

**Optional tools** · Korean speech needs the cached `mlx-community/whisper-large-v3-mlx` model. HyperFrames 0.10.58 can draw silent transparent graphics. The [bundled skills](.agents/skills/) are there for the director to choose from.

Git excludes `input/`, `references/`, `work/` and `output/`. Copy them separately when moving to another Mac.

## Earlier versions

The v1.1.3 guides and diagrams are kept at the [v1.1.3 tag](https://github.com/soom-kang/ensemble-me/tree/v1.1.3/docs). The reasons for the change are in the [design](docs/superpowers/specs/2026-12-22-ensemble-workshop-design.md) and the [plan](docs/superpowers/plans/2026-12-22-ensemble-workshop.md) (Korean). Older [reviews](docs/reviews/) and [plans](docs/superpowers/) record past decisions and are not instructions.

## License

The [MIT License](LICENSE) covers original Ensemble Me code and documentation. Third-party skills, dependencies and media retain their own terms. See [skill sources](skills-lock.json), [FFmpeg skill license](.agents/skills/ffmpeg-skill/LICENSE), [Shotcraft license](.agents/skills/video-shotcraft/LICENSE) and [attribution](.agents/skills/video-shotcraft/references/shots/ATTRIBUTION.md). The guides taken from [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) retain the [upstream license](https://github.com/OpenMontageInc/OpenMontage/blob/main/LICENSE). They are in five skills: [animation-pipeline](.agents/skills/openmontage-animation-pipeline/SKILL.md), [cinematic](.agents/skills/openmontage-cinematic/SKILL.md), [color-grading](.agents/skills/openmontage-color-grading/SKILL.md), [enhancement-strategy](.agents/skills/openmontage-enhancement-strategy/SKILL.md) and [video-editing](.agents/skills/openmontage-video-editing/SKILL.md).
