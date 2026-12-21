# Find a Shotcraft effect

**English** · [한국어](shotcraft.ko.md) · [README](../README.md) · [Models and skills](models-and-skills.md) · [Visual direction](visual-direction.md)

C can choose from **124 cards and 150 styles across ten categories** in the [catalog](../.agents/skills/video-shotcraft/gallery/api/library.json). Select a card for direction or an implementation for its source. Preview URLs are upstream metadata. The project excludes demo footage and sound.

![Locate the cue, select a style, split a single frame and keep the original sound](shotcraft.svg)

[Full size](shotcraft.svg) · [HTML](shotcraft.html)

## Adapt one effect

1. Match both `card` and `style` in the [manifest](../style/shotcraft-manifest.json). For instance, `panel-grid-moves` plus `comic-panel-split` selects `ComicPanelSplit.tsx`. Use the card for intent and the manifest for paths.
2. Copy only `source` and `imports` relative to `root` into the cut’s `remotion/shotcraft/` directory. Preserve paths such as `demos/rhythm/panel-grid-moves/` and `demos/_fixtures/` so `../../_fixtures/Look` still resolves. For `crash-zoom-punch`, `CrashZoomReal` rebounds and the `alternate`, `CrashImpactReal`, stops hard.
3. Replace product screens and copy with authorized rehearsal material. Convert the example’s 30 fps frame counts to seconds and retime the motion to the live phrase. Preserve original audio and playback speed.
4. Build the picture in Remotion. With [B-1](visual-direction.md#type-on-the-first-hit), HyperFrames may recreate only the chosen movement as a silent transparent overlay. Log card, style, file, cue, engine and fallback in the `origin` field of `direction/edit.tsv`.

These sources are not registered automatically. Do not fetch media or packages during production. See [provenance](../skills-lock.json), [license](../.agents/skills/video-shotcraft/LICENSE) and [card attribution](../.agents/skills/video-shotcraft/references/shots/ATTRIBUTION.md).

## Effect requirements

Read `needs` for each selected style.

- **Motion blur** marks four implementations using `@remotion/motion-blur@4.0.550`. Install before production with `npm --prefix remotion ci`. To omit blur, remove both the `CameraMotionBlur` wrapper and import from your copy.
- **Type** needs spacing and line breaks tuned to the actual font and language. `FontWeightPump` requires a variable weight axis.
- **Image** marks a screenshot dependency. [Layout coordinates](../.agents/skills/video-shotcraft/demos/_textures/live-layout.json) assume 1920 px width. Original screenshots are excluded.

### Images for one cut

`staticFile()` reads from the current attempt’s `media/` (legacy preview uses `input/`). Keep that folder untouched. Put authorized images in `cut/<V>/attempts/<attempt>/remotion/assets/`. In that cut’s `remotion/index.ts`, use `import stage from './assets/stage.png'` and pass the URL to the scene. Adjust relative paths in nested files.

- Use imported URLs directly for ordinary images and CSS backgrounds. Map dynamic names to imported URLs.
- Pass `src={{ imported: stage }}` to [PageCam2D](../.agents/skills/video-shotcraft/demos/_fixtures/PageCam2D.tsx). A string still goes through `staticFile()`. Replace nested calls as well.
- Ignore upstream `template/src/aifl/` paths. To flash after `type-and-filter`, import [FlashCut](../.agents/skills/video-shotcraft/assets/lib/FlashCut.tsx) from `shot-transitions/flash-cut` separately and place it at the transition.

| Scene | Original image dimensions in pixels |
|---|---|
| Cards, zooms and transitions | `projects-full.png`, `projects-empty.png` 3840×3492 · `card4-hires.png` 1432×1248 |
| Grid and wall | `card1.png` 714×576 · `card2.png` 716×576 · cards 3, 5, 6, 8, 9 at 714×624 · cards 4, 7, 10 at 716×624 |
| List and detail | `papers-full.png` 3840×2978 · `paper1.png` through `paper5.png` odd 2208×450, even 2208×448 · `detail-full.png` 3840×2344 |
| Document and outro | `wbr-full.png` 3840×2160 · `nav.png` 3840×122 · `float-search.png` 2032×88 · `float-stats.png` 630×112 |

## Implementation index

One card can contain several styles or components. For example, `shot-transitions` includes `FlashCut`, `WhipBrakeReal` and `PortalWipeV2`.

### camera

| Card | Implementation | Requirements |
|---|---|---|
| [basic-3d-scene](../.agents/skills/video-shotcraft/references/shots/camera/basic-3d-scene.md) | [Basic3DScene](../.agents/skills/video-shotcraft/demos/camera/basic-3d-scene/Basic3DScene.tsx) | — |
| [crash-zoom-punch](../.agents/skills/video-shotcraft/references/shots/camera/crash-zoom-punch.md) | [CrashImpactReal](../.agents/skills/video-shotcraft/demos/camera/crash-zoom-punch/CrashImpactReal.tsx) · [CrashZoomReal](../.agents/skills/video-shotcraft/demos/camera/crash-zoom-punch/CrashZoomReal.tsx) | CrashImpactReal image · CrashZoomReal image |
| [cursor-flyover](../.agents/skills/video-shotcraft/references/shots/camera/cursor-flyover.md) | [CursorFlyover](../.agents/skills/video-shotcraft/demos/camera/cursor-flyover/CursorFlyover.tsx) | — |
| [depth-layer-moves](../.agents/skills/video-shotcraft/references/shots/camera/depth-layer-moves.md) | [MultiplaneReal](../.agents/skills/video-shotcraft/demos/camera/depth-layer-moves/MultiplaneReal.tsx) | MultiplaneReal image |
| [graze-face-tour](../.agents/skills/video-shotcraft/references/shots/camera/graze-face-tour.md) | [GrazeFaceTour](../.agents/skills/video-shotcraft/demos/camera/graze-face-tour/GrazeFaceTour.tsx) | — |
| [overhead-camera-moves](../.agents/skills/video-shotcraft/references/shots/camera/overhead-camera-moves.md) | [OverheadTabletopDrop](../.agents/skills/video-shotcraft/demos/camera/overhead-camera-moves/OverheadTabletopDrop.tsx) · [TiltReveal](../.agents/skills/video-shotcraft/demos/camera/overhead-camera-moves/TiltReveal.tsx) | — |
| [space-camera-moves](../.agents/skills/video-shotcraft/references/shots/camera/space-camera-moves.md) | [DroneDiveLanding](../.agents/skills/video-shotcraft/demos/camera/space-camera-moves/DroneDiveLanding.tsx) · [ExplodedView](../.agents/skills/video-shotcraft/demos/camera/space-camera-moves/ExplodedView.tsx) | DroneDiveLanding motion blur |
| [steep-tilt-glide](../.agents/skills/video-shotcraft/references/shots/camera/steep-tilt-glide.md) | [SteepTiltGlide](../.agents/skills/video-shotcraft/demos/camera/steep-tilt-glide/SteepTiltGlide.tsx) | — |
| [tension-camera-moves](../.agents/skills/video-shotcraft/references/shots/camera/tension-camera-moves.md) | [BulletTimeFreezeOrbit](../.agents/skills/video-shotcraft/demos/camera/tension-camera-moves/BulletTimeFreezeOrbit.tsx) · [PullBackIsolation](../.agents/skills/video-shotcraft/demos/camera/tension-camera-moves/PullBackIsolation.tsx) | — |
| [terminal-3d](../.agents/skills/video-shotcraft/references/shots/camera/terminal-3d.md) | [Terminal3D](../.agents/skills/video-shotcraft/demos/camera/terminal-3d/Terminal3D.tsx) | — |

### data

| Card | Implementation | Requirements |
|---|---|---|
| [before-after-slider-scrub](../.agents/skills/video-shotcraft/references/shots/data/before-after-slider-scrub.md) | [BeforeAfterSliderScrub](../.agents/skills/video-shotcraft/demos/data/before-after-slider-scrub/BeforeAfterSliderScrub.tsx) | — |
| [chart-live-moves](../.agents/skills/video-shotcraft/references/shots/data/chart-live-moves.md) | [AxisRescaleShockV2](../.agents/skills/video-shotcraft/demos/data/chart-live-moves/AxisRescaleShockV2.tsx) · [OscilloscopeStreamV2](../.agents/skills/video-shotcraft/demos/data/chart-live-moves/OscilloscopeStreamV2.tsx) · [UnitDotSwarmRegroupV2](../.agents/skills/video-shotcraft/demos/data/chart-live-moves/UnitDotSwarmRegroupV2.tsx) | — |
| [gauge-readout-moves](../.agents/skills/video-shotcraft/references/shots/data/gauge-readout-moves.md) | [NeedleSweepSelftest](../.agents/skills/video-shotcraft/demos/data/gauge-readout-moves/NeedleSweepSelftest.tsx) · [TapeScrollFixedPointer](../.agents/skills/video-shotcraft/demos/data/gauge-readout-moves/TapeScrollFixedPointer.tsx) | — |
| [scroll-brake-moves](../.agents/skills/video-shotcraft/references/shots/data/scroll-brake-moves.md) | [BrakeReticleLock](../.agents/skills/video-shotcraft/demos/data/scroll-brake-moves/BrakeReticleLock.tsx) · [ChangelogScrollBrake](../.agents/skills/video-shotcraft/demos/data/scroll-brake-moves/ChangelogScrollBrake.tsx) | — |
| [timeline-travel](../.agents/skills/video-shotcraft/references/shots/data/timeline-travel.md) | [TimelineTravel](../.agents/skills/video-shotcraft/demos/data/timeline-travel/TimelineTravel.tsx) | — |

### effects

| Card | Implementation | Requirements |
|---|---|---|
| [assemble-then-type-flyin](../.agents/skills/video-shotcraft/references/shots/effects/assemble-then-type-flyin.md) | [AssembleThenTypeFlyin](../.agents/skills/video-shotcraft/demos/effects/assemble-then-type-flyin/AssembleThenTypeFlyin.tsx) | — |
| [aurora-bloom-bg-flip](../.agents/skills/video-shotcraft/references/shots/effects/aurora-bloom-bg-flip.md) | [AuroraBloomBgFlip](../.agents/skills/video-shotcraft/demos/effects/aurora-bloom-bg-flip/AuroraBloomBgFlip.tsx) | — |
| [brand-frame-snap](../.agents/skills/video-shotcraft/references/shots/effects/brand-frame-snap.md) | [BrandFrameSnap](../.agents/skills/video-shotcraft/demos/effects/brand-frame-snap/BrandFrameSnap.tsx) | — |
| [fui-hud-moves](../.agents/skills/video-shotcraft/references/shots/effects/fui-hud-moves.md) | [ReticleLockOn](../.agents/skills/video-shotcraft/demos/effects/fui-hud-moves/ReticleLockOn.tsx) | — |
| [glow-flyline-moves](../.agents/skills/video-shotcraft/references/shots/effects/glow-flyline-moves.md) | [FlylineArc](../.agents/skills/video-shotcraft/demos/effects/glow-flyline-moves/FlylineArc.tsx) · [GlowOrbAmbient](../.agents/skills/video-shotcraft/demos/effects/glow-flyline-moves/GlowOrbAmbient.tsx) · [OrbFlylineRelay](../.agents/skills/video-shotcraft/demos/effects/glow-flyline-moves/OrbFlylineRelay.tsx) | — |
| [icon-performance-moves](../.agents/skills/video-shotcraft/references/shots/effects/icon-performance-moves.md) | [AttentionBounce](../.agents/skills/video-shotcraft/demos/effects/icon-performance-moves/AttentionBounce.tsx) | — |
| [impact-feedback](../.agents/skills/video-shotcraft/references/shots/effects/impact-feedback.md) | [AnimeImpact](../.agents/skills/video-shotcraft/demos/effects/impact-feedback/AnimeImpact.tsx) · [HitCounter](../.agents/skills/video-shotcraft/demos/effects/impact-feedback/HitCounter.tsx) | — |
| [light-play-moves](../.agents/skills/video-shotcraft/references/shots/effects/light-play-moves.md) | [SheenSweepRetry](../.agents/skills/video-shotcraft/demos/effects/light-play-moves/SheenSweepRetry.tsx) · [SpotlightSweepReveal](../.agents/skills/video-shotcraft/demos/effects/light-play-moves/SpotlightSweepReveal.tsx) | — |
| [radial-ripple-phone-chips](../.agents/skills/video-shotcraft/references/shots/effects/radial-ripple-phone-chips.md) | [RadialRipplePhoneChips](../.agents/skills/video-shotcraft/demos/effects/radial-ripple-phone-chips/RadialRipplePhoneChips.tsx) | — |
| [riso-print-hits](../.agents/skills/video-shotcraft/references/shots/effects/riso-print-hits.md) | [RisoMisregistrationHit](../.agents/skills/video-shotcraft/demos/effects/riso-print-hits/RisoMisregistrationHit.tsx) | — |
| [scan-bracket-sweep](../.agents/skills/video-shotcraft/references/shots/effects/scan-bracket-sweep.md) | [ScanBracketSweep](../.agents/skills/video-shotcraft/demos/effects/scan-bracket-sweep/ScanBracketSweep.tsx) | — |
| [scanline-annotate-focus](../.agents/skills/video-shotcraft/references/shots/effects/scanline-annotate-focus.md) | [ScanlineAnnotateFocus](../.agents/skills/video-shotcraft/demos/effects/scanline-annotate-focus/ScanlineAnnotateFocus.tsx) | — |
| [scanline-assemble-flyin](../.agents/skills/video-shotcraft/references/shots/effects/scanline-assemble-flyin.md) | [ScanlineAssembleFlyin](../.agents/skills/video-shotcraft/demos/effects/scanline-assemble-flyin/ScanlineAssembleFlyin.tsx) | — |
| [slam-entrance-moves](../.agents/skills/video-shotcraft/references/shots/effects/slam-entrance-moves.md) | [ImpactBurstKit](../.agents/skills/video-shotcraft/demos/effects/slam-entrance-moves/ImpactBurstKit.tsx) · [KanadaPerspectiveSnap](../.agents/skills/video-shotcraft/demos/effects/slam-entrance-moves/KanadaPerspectiveSnap.tsx) · [ScoreSlam](../.agents/skills/video-shotcraft/demos/effects/slam-entrance-moves/ScoreSlam.tsx) | — |
| [spotlight-sweep-moves](../.agents/skills/video-shotcraft/references/shots/effects/spotlight-sweep-moves.md) | [CornerSpotlightReveal](../.agents/skills/video-shotcraft/demos/effects/spotlight-sweep-moves/CornerSpotlightReveal.tsx) · [GlowWakeSleepPanel](../.agents/skills/video-shotcraft/demos/effects/spotlight-sweep-moves/GlowWakeSleepPanel.tsx) · [SlideSpotlightPan](../.agents/skills/video-shotcraft/demos/effects/spotlight-sweep-moves/SlideSpotlightPan.tsx) | — |

### interaction

| Card | Implementation | Requirements |
|---|---|---|
| [autolayout-gap-dial](../.agents/skills/video-shotcraft/references/shots/interaction/autolayout-gap-dial.md) | [AutolayoutGapDial](../.agents/skills/video-shotcraft/demos/interaction/autolayout-gap-dial/AutolayoutGapDial.tsx) | — |
| [canvas-materialize-moves](../.agents/skills/video-shotcraft/references/shots/interaction/canvas-materialize-moves.md) | [DiagramCascadeBuild](../.agents/skills/video-shotcraft/demos/interaction/canvas-materialize-moves/DiagramCascadeBuild.tsx) · [PanelToCanvasMaterialize](../.agents/skills/video-shotcraft/demos/interaction/canvas-materialize-moves/PanelToCanvasMaterialize.tsx) | — |
| [chip-grid-single-select-blackout](../.agents/skills/video-shotcraft/references/shots/interaction/chip-grid-single-select-blackout.md) | [ChipGridSingleSelectBlackout](../.agents/skills/video-shotcraft/demos/interaction/chip-grid-single-select-blackout/ChipGridSingleSelectBlackout.tsx) | — |
| [collab-cursor-moves](../.agents/skills/video-shotcraft/references/shots/interaction/collab-cursor-moves.md) | [CursorCastEnsemble](../.agents/skills/video-shotcraft/demos/interaction/collab-cursor-moves/CursorCastEnsemble.tsx) | — |
| [glass-pill-dictation-typing](../.agents/skills/video-shotcraft/references/shots/interaction/glass-pill-dictation-typing.md) | [GlassPillDictationTyping](../.agents/skills/video-shotcraft/demos/interaction/glass-pill-dictation-typing/GlassPillDictationTyping.tsx) | — |
| [hashtag-to-pill-materialize](../.agents/skills/video-shotcraft/references/shots/interaction/hashtag-to-pill-materialize.md) | [HashtagToPillMaterialize](../.agents/skills/video-shotcraft/demos/interaction/hashtag-to-pill-materialize/HashtagToPillMaterialize.tsx) | — |
| [picker-carousel-feature-cycle](../.agents/skills/video-shotcraft/references/shots/interaction/picker-carousel-feature-cycle.md) | [PickerCarouselFeatureCycle](../.agents/skills/video-shotcraft/demos/interaction/picker-carousel-feature-cycle/PickerCarouselFeatureCycle.tsx) | — |
| [segmented-thumb-hero](../.agents/skills/video-shotcraft/references/shots/interaction/segmented-thumb-hero.md) | [SegmentedThumbHero](../.agents/skills/video-shotcraft/demos/interaction/segmented-thumb-hero/SegmentedThumbHero.tsx) | — |
| [theme-switch-moves](../.agents/skills/video-shotcraft/references/shots/interaction/theme-switch-moves.md) | [PaletteThemeRipple](../.agents/skills/video-shotcraft/demos/interaction/theme-switch-moves/PaletteThemeRipple.tsx) · [ThemeSweepToggle](../.agents/skills/video-shotcraft/demos/interaction/theme-switch-moves/ThemeSweepToggle.tsx) | — |
| [type-and-filter](../.agents/skills/video-shotcraft/references/shots/interaction/type-and-filter.md) | [TypeAndFilter](../.agents/skills/video-shotcraft/demos/interaction/type-and-filter/TypeAndFilter.tsx) | TypeAndFilter image |
| [voice-waveform-live](../.agents/skills/video-shotcraft/references/shots/interaction/voice-waveform-live.md) | [VoiceWaveformLive](../.agents/skills/video-shotcraft/demos/interaction/voice-waveform-live/VoiceWaveformLive.tsx) | — |

### opening

| Card | Implementation | Requirements |
|---|---|---|
| [brand-ink-open](../.agents/skills/video-shotcraft/references/shots/opening/brand-ink-open.md) | [BrandInkOpen](../.agents/skills/video-shotcraft/demos/typography/brand-ink-open/BrandInkOpen.tsx) | — |
| [crane-rise-reveal](../.agents/skills/video-shotcraft/references/shots/opening/crane-rise-reveal.md) | [CraneRiseReveal](../.agents/skills/video-shotcraft/demos/opening/crane-rise-reveal/CraneRiseReveal.tsx) | CraneRiseReveal motion blur |
| [dataviz-landscape-open](../.agents/skills/video-shotcraft/references/shots/opening/dataviz-landscape-open.md) | [DatavizLandscapeOpen](../.agents/skills/video-shotcraft/demos/opening/dataviz-landscape-open/DatavizLandscapeOpen.tsx) | — |
| [fracture](../.agents/skills/video-shotcraft/references/shots/opening/fracture.md) | [Fracture](../.agents/skills/video-shotcraft/demos/opening/fracture/Fracture.tsx) | Fracture motion blur |
| [icon-field-colorize](../.agents/skills/video-shotcraft/references/shots/opening/icon-field-colorize.md) | [IconFieldColorize](../.agents/skills/video-shotcraft/demos/opening/icon-field-colorize/IconFieldColorize.tsx) | — |
| [letterspace-materialize](../.agents/skills/video-shotcraft/references/shots/opening/letterspace-materialize.md) | [LetterspaceMaterialize](../.agents/skills/video-shotcraft/demos/opening/letterspace-materialize/LetterspaceMaterialize.tsx) | — |
| [magician-card-flourish](../.agents/skills/video-shotcraft/references/shots/opening/magician-card-flourish.md) | [MagicianCardFlourish](../.agents/skills/video-shotcraft/demos/opening/magician-card-flourish/MagicianCardFlourish.tsx) | MagicianCardFlourish motion blur |
| [orbit-ring-title-open](../.agents/skills/video-shotcraft/references/shots/opening/orbit-ring-title-open.md) | [OrbitRingTitleOpen](../.agents/skills/video-shotcraft/demos/opening/orbit-ring-title-open/OrbitRingTitleOpen.tsx) | — |
| [spotlight-hero-card](../.agents/skills/video-shotcraft/references/shots/opening/spotlight-hero-card.md) | [SpotlightHeroCard](../.agents/skills/video-shotcraft/demos/opening/spotlight-hero-card/SpotlightHeroCard.tsx) | SpotlightHeroCard image |
| [stroke-segment-build](../.agents/skills/video-shotcraft/references/shots/opening/stroke-segment-build.md) | [StrokeSegmentBuild](../.agents/skills/video-shotcraft/demos/opening/stroke-segment-build/StrokeSegmentBuild.tsx) | — |
| [text-as-mask](../.agents/skills/video-shotcraft/references/shots/opening/text-as-mask.md) | [TextAsMask](../.agents/skills/video-shotcraft/demos/opening/text-as-mask/TextAsMask.tsx) | — |

### outro

| Card | Implementation | Requirements |
|---|---|---|
| [grain-dissolve](../.agents/skills/video-shotcraft/references/shots/outro/grain-dissolve.md) | [GrainDissolve](../.agents/skills/video-shotcraft/demos/outro/grain-dissolve/GrainDissolve.tsx) | — |
| [logo-shrink-wordmark-lockup](../.agents/skills/video-shotcraft/references/shots/outro/logo-shrink-wordmark-lockup.md) | [LogoShrinkWordmarkLockup](../.agents/skills/video-shotcraft/demos/outro/logo-shrink-wordmark-lockup/LogoShrinkWordmarkLockup.tsx) | — |
| [neon-triple-marquee](../.agents/skills/video-shotcraft/references/shots/outro/neon-triple-marquee.md) | [NeonTripleMarquee](../.agents/skills/video-shotcraft/demos/outro/neon-triple-marquee/NeonTripleMarquee.tsx) | — |
| [outro-group-photo-launch](../.agents/skills/video-shotcraft/references/shots/outro/outro-group-photo-launch.md) | [OutroGroupPhotoLaunch](../.agents/skills/video-shotcraft/demos/outro/outro-group-photo-launch/OutroGroupPhotoLaunch.tsx) | OutroGroupPhotoLaunch image |
| [ui-strip-away-outro](../.agents/skills/video-shotcraft/references/shots/outro/ui-strip-away-outro.md) | [UiStripAwayOutro](../.agents/skills/video-shotcraft/demos/outro/ui-strip-away-outro/UiStripAwayOutro.tsx) | — |
| [ui-to-brand-morph](../.agents/skills/video-shotcraft/references/shots/outro/ui-to-brand-morph.md) | [IconFlipBloomLogo](../.agents/skills/video-shotcraft/demos/outro/ui-to-brand-morph/IconFlipBloomLogo.tsx) · [InputMorphsIntoLogo](../.agents/skills/video-shotcraft/demos/outro/ui-to-brand-morph/InputMorphsIntoLogo.tsx) | — |

### rhythm

| Card | Implementation | Requirements |
|---|---|---|
| [beat-cut-moves](../.agents/skills/video-shotcraft/references/shots/rhythm/beat-cut-moves.md) | [PaparazziFlash](../.agents/skills/video-shotcraft/demos/rhythm/beat-cut-moves/PaparazziFlash.tsx) | — |
| [beat-step-list-theme-cycle](../.agents/skills/video-shotcraft/references/shots/rhythm/beat-step-list-theme-cycle.md) | [BeatStepListThemeCycle](../.agents/skills/video-shotcraft/demos/rhythm/beat-step-list-theme-cycle/BeatStepListThemeCycle.tsx) | — |
| [panel-grid-moves](../.agents/skills/video-shotcraft/references/shots/rhythm/panel-grid-moves.md) | [ComicPanelSplit](../.agents/skills/video-shotcraft/demos/rhythm/panel-grid-moves/ComicPanelSplit.tsx) | — |
| [quad-split-parallel-scenes](../.agents/skills/video-shotcraft/references/shots/rhythm/quad-split-parallel-scenes.md) | [QuadSplitParallelScenes](../.agents/skills/video-shotcraft/demos/rhythm/quad-split-parallel-scenes/QuadSplitParallelScenes.tsx) | — |
| [rhythm-interrupt-moves](../.agents/skills/video-shotcraft/references/shots/rhythm/rhythm-interrupt-moves.md) | [JumpCutPunchIn](../.agents/skills/video-shotcraft/demos/rhythm/rhythm-interrupt-moves/JumpCutPunchIn.tsx) | — |
| [sakuga-timing-shift](../.agents/skills/video-shotcraft/references/shots/rhythm/sakuga-timing-shift.md) | [SakugaTimingShift](../.agents/skills/video-shotcraft/demos/rhythm/sakuga-timing-shift/SakugaTimingShift.tsx) | — |
| [speed-ramp-freeze](../.agents/skills/video-shotcraft/references/shots/rhythm/speed-ramp-freeze.md) | [FreezeAnnotateReal](../.agents/skills/video-shotcraft/demos/rhythm/speed-ramp-freeze/FreezeAnnotateReal.tsx) | FreezeAnnotateReal image |
| [trailer-grammar-moves](../.agents/skills/video-shotcraft/references/shots/rhythm/trailer-grammar-moves.md) | [TrailerBumper](../.agents/skills/video-shotcraft/demos/rhythm/trailer-grammar-moves/TrailerBumper.tsx) | — |

### transition

| Card | Implementation | Requirements |
|---|---|---|
| [bottom-push-stack-wipe](../.agents/skills/video-shotcraft/references/shots/transition/bottom-push-stack-wipe.md) | [BottomPushStackWipe](../.agents/skills/video-shotcraft/demos/transition/bottom-push-stack-wipe/BottomPushStackWipe.tsx) | — |
| [card-flip-reveal](../.agents/skills/video-shotcraft/references/shots/transition/card-flip-reveal.md) | [CardFlipReveal](../.agents/skills/video-shotcraft/demos/transition/card-flip-reveal/CardFlipReveal.tsx) | — |
| [card-flock-tumble](../.agents/skills/video-shotcraft/references/shots/transition/card-flock-tumble.md) | [CardFlockTumble](../.agents/skills/video-shotcraft/demos/transition/card-flock-tumble/CardFlockTumble.tsx) | — |
| [circle-match-iris](../.agents/skills/video-shotcraft/references/shots/transition/circle-match-iris.md) | [CircleMatchIris](../.agents/skills/video-shotcraft/demos/transition/circle-match-iris/CircleMatchIris.tsx) | — |
| [gradient-transition](../.agents/skills/video-shotcraft/references/shots/transition/gradient-transition.md) | [GradientTransition](../.agents/skills/video-shotcraft/demos/transition/gradient-transition/GradientTransition.tsx) | — |
| [line-carry-transition](../.agents/skills/video-shotcraft/references/shots/transition/line-carry-transition.md) | [LineCarryTransition](../.agents/skills/video-shotcraft/demos/transition/line-carry-transition/LineCarryTransition.tsx) | — |
| [mosaic-reframe](../.agents/skills/video-shotcraft/references/shots/transition/mosaic-reframe.md) | [MosaicReframe](../.agents/skills/video-shotcraft/demos/transition/mosaic-reframe/MosaicReframe.tsx) | — |
| [page-turn-transitions](../.agents/skills/video-shotcraft/references/shots/transition/page-turn-transitions.md) | [BarnDoorSplit](../.agents/skills/video-shotcraft/demos/transition/page-turn-transitions/BarnDoorSplit.tsx) | — |
| [print-texture-transitions](../.agents/skills/video-shotcraft/references/shots/transition/print-texture-transitions.md) | [InkBleedReveal](../.agents/skills/video-shotcraft/demos/transition/print-texture-transitions/InkBleedReveal.tsx) | — |
| [shot-transitions](../.agents/skills/video-shotcraft/references/shots/transition/shot-transitions.md) | [FlashCut](../.agents/skills/video-shotcraft/assets/lib/FlashCut.tsx) · [PortalWipeV2](../.agents/skills/video-shotcraft/demos/transition/shot-transitions/PortalWipeV2.tsx) · [WhipBrakeReal](../.agents/skills/video-shotcraft/demos/transition/shot-transitions/WhipBrakeReal.tsx) | WhipBrakeReal image |
| [tear-streak-transitions](../.agents/skills/video-shotcraft/references/shots/transition/tear-streak-transitions.md) | [GlitchDisplace](../.agents/skills/video-shotcraft/demos/transition/tear-streak-transitions/GlitchDisplace.tsx) | — |
| [transition-hidden-cut](../.agents/skills/video-shotcraft/references/shots/transition/transition-hidden-cut.md) | [InvisibleCut](../.agents/skills/video-shotcraft/demos/transition/transition-hidden-cut/InvisibleCut.tsx) · [LightLeakBurn](../.agents/skills/video-shotcraft/demos/transition/transition-hidden-cut/LightLeakBurn.tsx) · [VersusSlam](../.agents/skills/video-shotcraft/demos/transition/transition-hidden-cut/VersusSlam.tsx) | — |
| [transition-travel](../.agents/skills/video-shotcraft/references/shots/transition/transition-travel.md) | [LetterformZoom](../.agents/skills/video-shotcraft/demos/transition/transition-travel/LetterformZoom.tsx) | — |
| [white-flash-logo-simplify-cut](../.agents/skills/video-shotcraft/references/shots/transition/white-flash-logo-simplify-cut.md) | [WhiteFlashLogoSimplifyCut](../.agents/skills/video-shotcraft/demos/transition/white-flash-logo-simplify-cut/WhiteFlashLogoSimplifyCut.tsx) | — |
| [wipe-transitions](../.agents/skills/video-shotcraft/references/shots/transition/wipe-transitions.md) | [BlindsSlice](../.agents/skills/video-shotcraft/demos/transition/wipe-transitions/BlindsSlice.tsx) | — |

### typography

| Card | Implementation | Requirements |
|---|---|---|
| [blur-slide](../.agents/skills/video-shotcraft/references/shots/typography/blur-slide.md) | [BlurSlide](../.agents/skills/video-shotcraft/demos/typography/blur-slide/BlurSlide.tsx) | — |
| [brace-expand](../.agents/skills/video-shotcraft/references/shots/typography/brace-expand.md) | [BraceExpand](../.agents/skills/video-shotcraft/demos/typography/brace-expand/BraceExpand.tsx) | — |
| [countdown-arc-scatter](../.agents/skills/video-shotcraft/references/shots/typography/countdown-arc-scatter.md) | [CountdownArcScatter](../.agents/skills/video-shotcraft/demos/typography/countdown-arc-scatter/CountdownArcScatter.tsx) | — |
| [document-typewriter-reveal](../.agents/skills/video-shotcraft/references/shots/typography/document-typewriter-reveal.md) | [DocumentTypewriterReveal](../.agents/skills/video-shotcraft/demos/ui-entrance/document-typewriter-reveal/DocumentTypewriterReveal.tsx) | DocumentTypewriterReveal image |
| [flying-words](../.agents/skills/video-shotcraft/references/shots/typography/flying-words.md) | [FlyingWords](../.agents/skills/video-shotcraft/demos/typography/flying-words/FlyingWords.tsx) | — |
| [glitch-cycle](../.agents/skills/video-shotcraft/references/shots/typography/glitch-cycle.md) | [GlitchCycle](../.agents/skills/video-shotcraft/demos/typography/glitch-cycle/GlitchCycle.tsx) | — |
| [gradient-word-sweep](../.agents/skills/video-shotcraft/references/shots/typography/gradient-word-sweep.md) | [GradientWordSweep](../.agents/skills/video-shotcraft/demos/typography/gradient-word-sweep/GradientWordSweep.tsx) | — |
| [lead-word-zoom-assemble](../.agents/skills/video-shotcraft/references/shots/typography/lead-word-zoom-assemble.md) | [LeadWordZoomAssemble](../.agents/skills/video-shotcraft/demos/typography/lead-word-zoom-assemble/LeadWordZoomAssemble.tsx) | — |
| [marker-underline-title](../.agents/skills/video-shotcraft/references/shots/typography/marker-underline-title.md) | [MarkerUnderlineTitle](../.agents/skills/video-shotcraft/demos/typography/marker-underline-title/MarkerUnderlineTitle.tsx) | — |
| [outline-word-fill](../.agents/skills/video-shotcraft/references/shots/typography/outline-word-fill.md) | [OutlineWordFill](../.agents/skills/video-shotcraft/demos/typography/outline-word-fill/OutlineWordFill.tsx) | — |
| [paper-title-card](../.agents/skills/video-shotcraft/references/shots/typography/paper-title-card.md) | [PaperTitleCard](../.agents/skills/video-shotcraft/demos/typography/paper-title-card/PaperTitleCard.tsx) | — |
| [pill-chip-slot-cycle-handled](../.agents/skills/video-shotcraft/references/shots/typography/pill-chip-slot-cycle-handled.md) | [PillChipSlotCycleHandled](../.agents/skills/video-shotcraft/demos/typography/pill-chip-slot-cycle-handled/PillChipSlotCycleHandled.tsx) | — |
| [pill-slot-cycle](../.agents/skills/video-shotcraft/references/shots/typography/pill-slot-cycle.md) | [PillSlotCycle](../.agents/skills/video-shotcraft/demos/typography/pill-slot-cycle/PillSlotCycle.tsx) | — |
| [text-column-converge](../.agents/skills/video-shotcraft/references/shots/typography/text-column-converge.md) | [TextColumnConverge](../.agents/skills/video-shotcraft/demos/typography/text-column-converge/TextColumnConverge.tsx) | — |
| [title-demote-to-label](../.agents/skills/video-shotcraft/references/shots/typography/title-demote-to-label.md) | [TitleDemoteToLabel](../.agents/skills/video-shotcraft/demos/typography/title-demote-to-label/TitleDemoteToLabel.tsx) | — |
| [type-assembly-moves](../.agents/skills/video-shotcraft/references/shots/typography/type-assembly-moves.md) | [LetterformDriftAssembly](../.agents/skills/video-shotcraft/demos/typography/type-assembly-moves/LetterformDriftAssembly.tsx) · [SplitTextStagger](../.agents/skills/video-shotcraft/demos/typography/type-assembly-moves/SplitTextStagger.tsx) · [TextOnPath](../.agents/skills/video-shotcraft/demos/typography/type-assembly-moves/TextOnPath.tsx) | — |
| [type-entrance-moves](../.agents/skills/video-shotcraft/references/shots/typography/type-entrance-moves.md) | [LetterDropPhysics](../.agents/skills/video-shotcraft/demos/typography/type-entrance-moves/LetterDropPhysics.tsx) | — |
| [type-rhythm-sync](../.agents/skills/video-shotcraft/references/shots/typography/type-rhythm-sync.md) | [FontWeightPump](../.agents/skills/video-shotcraft/demos/typography/type-rhythm-sync/FontWeightPump.tsx) · [KaraokeFillSync](../.agents/skills/video-shotcraft/demos/typography/type-rhythm-sync/KaraokeFillSync.tsx) | — |
| [typewriter-moves](../.agents/skills/video-shotcraft/references/shots/typography/typewriter-moves.md) | [TypewriterErrorRetype](../.agents/skills/video-shotcraft/demos/typography/typewriter-moves/TypewriterErrorRetype.tsx) | — |
| [vertical-word-roll-blur-cycle](../.agents/skills/video-shotcraft/references/shots/typography/vertical-word-roll-blur-cycle.md) | [VerticalWordRollBlurCycle](../.agents/skills/video-shotcraft/demos/typography/vertical-word-roll-blur-cycle/VerticalWordRollBlurCycle.tsx) | — |
| [word-relay-filmstrip](../.agents/skills/video-shotcraft/references/shots/typography/word-relay-filmstrip.md) | [WordRelayFilmstrip](../.agents/skills/video-shotcraft/demos/typography/word-relay-filmstrip/WordRelayFilmstrip.tsx) | — |
| [word-relay-geometry](../.agents/skills/video-shotcraft/references/shots/typography/word-relay-geometry.md) | [WordRelayGeometry](../.agents/skills/video-shotcraft/demos/typography/word-relay-geometry/WordRelayGeometry.tsx) | — |

### ui-entrance

| Card | Implementation | Requirements |
|---|---|---|
| [avatar-bracket-carousel](../.agents/skills/video-shotcraft/references/shots/ui-entrance/avatar-bracket-carousel.md) | [AvatarBracketCarousel](../.agents/skills/video-shotcraft/demos/ui-entrance/avatar-bracket-carousel/AvatarBracketCarousel.tsx) | — |
| [bezier-source-converge-merge](../.agents/skills/video-shotcraft/references/shots/ui-entrance/bezier-source-converge-merge.md) | [BezierSourceConvergeMerge](../.agents/skills/video-shotcraft/demos/ui-entrance/bezier-source-converge-merge/BezierSourceConvergeMerge.tsx) | — |
| [card-stack](../.agents/skills/video-shotcraft/references/shots/ui-entrance/card-stack.md) | [CardStack](../.agents/skills/video-shotcraft/demos/ui-entrance/card-stack/CardStack.tsx) | — |
| [carousel-3d](../.agents/skills/video-shotcraft/references/shots/ui-entrance/carousel-3d.md) | [Carousel3D](../.agents/skills/video-shotcraft/demos/ui-entrance/carousel-3d/Carousel3D.tsx) | — |
| [cloner-depth-echo](../.agents/skills/video-shotcraft/references/shots/ui-entrance/cloner-depth-echo.md) | [ClonerDepthEcho](../.agents/skills/video-shotcraft/demos/ui-entrance/cloner-depth-echo/ClonerDepthEcho.tsx) | — |
| [deck-deal-flyin](../.agents/skills/video-shotcraft/references/shots/ui-entrance/deck-deal-flyin.md) | [DeckDealFlyin](../.agents/skills/video-shotcraft/demos/ui-entrance/deck-deal-flyin/DeckDealFlyin.tsx) | DeckDealFlyin image |
| [doc-park-left-pill-deal](../.agents/skills/video-shotcraft/references/shots/ui-entrance/doc-park-left-pill-deal.md) | [DocParkLeftPillDeal](../.agents/skills/video-shotcraft/demos/ui-entrance/doc-park-left-pill-deal/DocParkLeftPillDeal.tsx) | — |
| [draw-svg-trace](../.agents/skills/video-shotcraft/references/shots/ui-entrance/draw-svg-trace.md) | [DrawSvgTrace](../.agents/skills/video-shotcraft/demos/ui-entrance/draw-svg-trace/DrawSvgTrace.tsx) | — |
| [element-body-moves](../.agents/skills/video-shotcraft/references/shots/ui-entrance/element-body-moves.md) | [ContactShadowLift](../.agents/skills/video-shotcraft/demos/ui-entrance/element-body-moves/ContactShadowLift.tsx) | — |
| [integration-hub-map](../.agents/skills/video-shotcraft/references/shots/ui-entrance/integration-hub-map.md) | [IntegrationHubMap](../.agents/skills/video-shotcraft/demos/ui-entrance/integration-hub-map/IntegrationHubMap.tsx) | — |
| [list-reveal](../.agents/skills/video-shotcraft/references/shots/ui-entrance/list-reveal.md) | [ListReveal](../.agents/skills/video-shotcraft/demos/ui-entrance/list-reveal/ListReveal.tsx) | — |
| [list-stack-press](../.agents/skills/video-shotcraft/references/shots/ui-entrance/list-stack-press.md) | [ListStackPress](../.agents/skills/video-shotcraft/demos/ui-entrance/list-stack-press/ListStackPress.tsx) | ListStackPress image |
| [neon-frame-forerun](../.agents/skills/video-shotcraft/references/shots/ui-entrance/neon-frame-forerun.md) | [NeonFrameForerun](../.agents/skills/video-shotcraft/demos/ui-entrance/neon-frame-forerun/NeonFrameForerun.tsx) | — |
| [neon-frame-orbit-drop](../.agents/skills/video-shotcraft/references/shots/ui-entrance/neon-frame-orbit-drop.md) | [NeonFrameForerunOrbit](../.agents/skills/video-shotcraft/demos/ui-entrance/neon-frame-orbit-drop/NeonFrameForerunOrbit.tsx) | — |
| [page-waterfall-wall](../.agents/skills/video-shotcraft/references/shots/ui-entrance/page-waterfall-wall.md) | [PageWaterfallWall](../.agents/skills/video-shotcraft/demos/ui-entrance/page-waterfall-wall/PageWaterfallWall.tsx) · [VerticalTicker](../.agents/skills/video-shotcraft/demos/ui-entrance/page-waterfall-wall/VerticalTicker.tsx) | PageWaterfallWall image |
| [product-card-progressive-assemble](../.agents/skills/video-shotcraft/references/shots/ui-entrance/product-card-progressive-assemble.md) | [ProductCardProgressiveAssemble](../.agents/skills/video-shotcraft/demos/ui-entrance/product-card-progressive-assemble/ProductCardProgressiveAssemble.tsx) | — |
| [radial-wave](../.agents/skills/video-shotcraft/references/shots/ui-entrance/radial-wave.md) | [RadialWave](../.agents/skills/video-shotcraft/demos/ui-entrance/radial-wave/RadialWave.tsx) | — |
| [research-card-stack-scroll](../.agents/skills/video-shotcraft/references/shots/ui-entrance/research-card-stack-scroll.md) | [ResearchCardStackScroll](../.agents/skills/video-shotcraft/demos/ui-entrance/research-card-stack-scroll/ResearchCardStackScroll.tsx) | — |
| [row-embed](../.agents/skills/video-shotcraft/references/shots/ui-entrance/row-embed.md) | [RowEmbed](../.agents/skills/video-shotcraft/demos/ui-entrance/row-embed/RowEmbed.tsx) | RowEmbed image |
| [value-stagger-gradient](../.agents/skills/video-shotcraft/references/shots/ui-entrance/value-stagger-gradient.md) | [ValueStaggerGradient](../.agents/skills/video-shotcraft/demos/ui-entrance/value-stagger-gradient/ValueStaggerGradient.tsx) | — |
| [wall-reveal-moves](../.agents/skills/video-shotcraft/references/shots/ui-entrance/wall-reveal-moves.md) | [BentoLightUp](../.agents/skills/video-shotcraft/demos/ui-entrance/wall-reveal-moves/BentoLightUp.tsx) · [WireframeDrawOn](../.agents/skills/video-shotcraft/demos/ui-entrance/wall-reveal-moves/WireframeDrawOn.tsx) | — |
