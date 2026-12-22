![Ensemble Me jazz rehearsal album cover](docs/ensemble-me.png)

# Ensemble Me

**English** · [한국어](docs/README.ko.md) · [v1.1.3 release](https://github.com/soom-kang/ensemble-me/releases/tag/v1.1.3) · [Mac setup](#set-up-a-mac) · [MIT](LICENSE)

**Ensemble Me v1.1.3 is an AI editing harness for rehearsal videos.** It turns a single fixed-camera recording into a film and a chapter list. A glance between players can hold a wide shot. A drum reply can bring both hands into a split screen. The edit preserves the original sound and performance speed.

Use it in Orca with the global [ensemble-flow skill](https://github.com/soom-kang/ensemble-flow). The skill assigns models and sequences the work. Ensemble Me supplies the editing rules, 27 project skills and local rendering tools.

**On this page** · [System architecture](#system-architecture) · [Production guides](#production-guides) · [Start an edit](#start-an-edit) · [Set up a Mac](#set-up-a-mac)

## System architecture

The global skill sets the order, models and effort. This project’s [role bindings](style/SKILL_BINDINGS.md) decide which skills each role may read. C follows both, sends work through the skill’s `dispatch.sh` and renders the film locally.

![C reads the global skill and project bindings, dispatches A, B, D and E, renders locally and delivers after up to three cuts. H joins only on request.](docs/architecture.svg)

[HTML](docs/architecture.html) · [SVG](docs/architecture.svg) · [PNG](docs/architecture.png) · [Session map](docs/workflow.md#session-map)

B and D both use `claude-opus-5-6`. Their jobs and effort differ.

| Session | Effort | Job |
|---|---|---|
| B | `xhigh` | Proposes the story, then flags omissions once before rendering |
| D | `high` | Reviews the locked cut in a fresh session without the proposals |

These assignments apply to new Runs. Resume an existing Run under its original Run contract.

## Production guides

| Guide | What it covers | Diagram |
|---|---|---|
| [Architecture and role bindings](style/SKILL_BINDINGS.md) | How the global skill uses this project | [SVG](docs/architecture.svg) · [HTML](docs/architecture.html) · [PNG](docs/architecture.png) |
| [Workflow](docs/workflow.md) | Models, effort, handoffs and revisions | [SVG](docs/workflow.svg) · [HTML](docs/workflow.html) |
| [Models and skills](docs/models-and-skills.md) | When each role can use a skill and why | [SVG](docs/models-and-skills.svg) · [HTML](docs/models-and-skills.html) |
| [Visual direction](docs/visual-direction.md) | Framing, cuts, color and captions in a live exchange | [SVG](docs/visual-direction.svg) · [HTML](docs/visual-direction.html) |
| [Shotcraft](docs/shotcraft.md) | Source links for 124 cards and 150 styles | [SVG](docs/shotcraft.svg) · [HTML](docs/shotcraft.html) |

**Production instructions** · [Session rules](AGENTS.md) · [Style guide](style/STYLE_GUIDE.md) · [Reference playbook](style/REFERENCE_PLAYBOOK.md) · [Visual review](style/VISUAL_QA.md) · [Overlay contract (Korean)](style/OVERLAYS.md)

## Start an edit

1. After [setup](#set-up-a-mac), open this project in Orca. Put original recordings in `input/` in shooting order, such as `01.MP4` and `02.mp4`. Put reference videos in `references/`. The [playbook](style/REFERENCE_PLAYBOOK.md) covers all seven defaults and reuse of valid observations.
2. Select Codex `gpt-6.3-astra` with `xhigh` effort at the project root. Give today’s instruments and credits. Add any exceptions to the project defaults.

```text
$ensemble-flow Edit today’s session with double bass (GUEST), drums (GUEST) and piano (GUEST).
```

One edit is a **Run**. Look in `output/ensemble-flow/<run-id>/` for `master.mp4` and `chapters.txt` with song starts for YouTube. Nothing is published automatically. To resume, give the original session the Run ID. It uses the records and cuts under `work/ensemble-flow/<run-id>/`.

## Set up a Mac

### Install or update the global skill

Initial setup needs Git HTTPS access to both private repositories. Skill updates only need access to ensemble-flow. If you already have the project, run only the last command from its root.

```sh
git clone https://github.com/soom-kang/ensemble-me.git
cd ensemble-me
bash scripts/install-ensemble-flow.sh
```

The [installer](scripts/install-ensemble-flow.sh) selects the latest official `main` commit once per invocation into a temporary directory and installs the global skill at `~/.agents/skills/ensemble-flow/`. It prints the backup location under `~/.agents/backups/`. Local changes stay in the backup. If replacement fails and the destination is empty, the installer restores the previous copy. Run one installation at a time.

Finish all active Runs before updating. Run from the project root.

```sh
bash scripts/install-ensemble-flow.sh
```

No project pull is required. Selected main identifies the checkout. Wait for Installed main and exit 0 before starting a fresh Orca session. The shared installation applies to all projects. Never run installers concurrently. If the lock persists, first confirm no installer is running. Remove only the empty ~/.agents/ensemble-flow-install.lock directory. On incompatibility pause, preserve the current installation separately and restore the identified backup to the empty destination. Stop if its identity is unclear. New Runs check installed capabilities offline.

### Prepare the runtime

Arrange access to Orca, its `orca-cli` and `orchestration` guides, and the [assigned models](docs/workflow.md#session-map). The reference environment uses Apple Silicon, Python 3.12 with uv, Node.js 26.15.1 with npm, and FFmpeg 6.1 or later with matching FFprobe. Make these tools available on Orca’s PATH.

Install [Google Chrome](https://www.google.com/chrome/) in `/Applications` or `~/Applications`. Remotion looks in that order and stops with installation instructions if Chrome is missing. Match Chrome and font versions across Macs.

```sh
uv sync --locked
npm --prefix remotion ci
mkdir -p input references
```

Preview with `SOURCE=02.MP4 npm --prefix remotion run studio`. Omit `SOURCE` for the lowest numbered recording.

### Choose optional tools

The [project skills](.agents/skills/) and [Claude links](.claude/skills/) travel with the clone, including the [five OpenMontage guides](docs/models-and-skills.md#five-openmontage-skills). Prepare tools before production. Keep media local and do not install packages during a Run.

- **HyperFrames** is optional for B-1 overlays. Use `bun add -g hyperframes@0.10.58` or `npm install -g hyperframes@0.10.58`. The [launcher](.agents/skills/hyperframes/scripts/plugin-cli.mjs) looks for Bun first, then npm. Use only cached registry data. Fall back to Remotion if the pinned version or offline operation is unavailable.
- **watch** needs FFmpeg and yt-dlp. Choose local in [setup](.agents/skills/watch/SKILL.md) and use `--engine local --no-whisper`. Otherwise inspect frames directly.
- **object-separation** needs a [separate environment and cached SAM 2 model](.agents/skills/object-separation/SKILL.md). Without it, reposition or omit the graphic.
- **taste-distillation** runs offline in the project Python environment. Connect OpenChatCut only for a requested local editor session. For detailed reference analysis, [prepare rea-video](.agents/skills/rea-video/references/setup.md) or use local observations.
- **Korean speech** needs Metal and cached MLX Whisper weights. Before production, run `hf download mlx-community/whisper-large-v3-mlx` with the Hugging Face CLI and share that cache with Orca. The uv install excludes weights. Report gaps and ask before changing engines.
- **Shotcraft** includes shared components, layout data and a [style manifest](style/shotcraft-manifest.json). Remotion installation includes `@remotion/motion-blur@4.0.550`. Copy only the chosen sources and supply [cut-specific images](docs/shotcraft.md#images-for-one-cut). Preview media and upstream test suites are excluded.

The bundled skills support the [assigned production steps](style/SKILL_BINDINGS.md). Upstream tests, benchmarks, fuzzing, evaluation suites and standalone verification tools such as `verify.py`, `eval.mjs` and `validate-plan.mjs` are excluded. For `music-to-video`, use only the local beat analyzer. The upstream storyboard workflow requires tools outside this distribution.

## Move a project or review a cut

Git excludes `input/`, `references/`, `work/` and `output/`. Transfer footage and references separately. To reuse observations, preserve `work/ensemble-flow/_refs/`, its evidence, relative paths and modification times. Changed references need fresh analysis. Archive both the work and delivery directories for a Run. Copying does not restore Orca sessions, dispatch history or absolute paths. Resume on the original Mac in the original session and workspace where possible.

Watch and listen to the delivered film around overlays and frame rate changes. Look for dark edges, hand and sound drift, and uneven motion. The editor decides whether to accept the result. Do not write or run test or verification code here.

## Design and review archive

These records preserve earlier decisions in their original languages. Use the production guides above for current instructions.

- B-1 overlays · [Proposal](docs/reviews/b1-proposal.md) · [Cold review](docs/reviews/b1-cold-review.md)
- Production guides · [Design](docs/superpowers/specs/2026-12-21-ensemble-guides-design.md) · [Plan](docs/superpowers/plans/2026-12-21-ensemble-guides.md)
- Visual style · [Design](docs/superpowers/specs/2026-12-21-ensemble-style-design.md) · [Plan](docs/superpowers/plans/2026-12-21-ensemble-style.md)
- v1.0.0 · [Design](docs/superpowers/specs/2026-12-21-ensemble-release-design.md) · [Plan](docs/superpowers/plans/2026-12-21-ensemble-release.md)

## License

The [MIT License](LICENSE) covers original Ensemble Me code and documentation. Third-party skills, dependencies and media retain their own terms. See [skill sources](skills-lock.json), [FFmpeg skill license](.agents/skills/ffmpeg-skill/LICENSE), [Shotcraft license](.agents/skills/video-shotcraft/LICENSE) and [attribution](.agents/skills/video-shotcraft/references/shots/ATTRIBUTION.md).

The five [OpenMontage guides](docs/models-and-skills.md#five-openmontage-skills) include reference files from [OpenMontage](https://github.com/OpenMontageInc/OpenMontage). Those files retain the [upstream license](https://github.com/OpenMontageInc/OpenMontage/blob/main/LICENSE).
