# Shotcraft 효과 찾기

[English](shotcraft.md) · **한국어** · [README](README.ko.md) · [모델과 스킬](models-and-skills.ko.md) · [연출 사례](visual-direction.ko.md)

C는 [카탈로그](../.agents/skills/video-shotcraft/gallery/api/library.json)의 **10개 분류, 124개 카드, 150개 스타일**에서 장면에 맞는 움직임을 고릅니다. 아래 표에서 카드명을 누르면 연출 원칙이, 구현명을 누르면 원본 코드가 열립니다. 카탈로그의 미리보기 URL은 원본 메타데이터입니다. 영상과 음원은 저장소에 없습니다.

![합주 단서에서 카드를 고르고 실제 연주에 맞춰 구도를 바꾸는 과정](shotcraft.ko.svg)

[크게 보기](shotcraft.ko.svg) · [HTML 원본](shotcraft.ko.html)

## 선택한 효과를 옮기는 순서

1. C는 [Manifest](../style/shotcraft-manifest.json)에서 `card`와 `style`을 함께 찾습니다. 예를 들어 `panel-grid-moves`의 `comic-panel-split`은 `ComicPanelSplit.tsx`를 사용합니다. 카드 설명은 연출 의도를 읽을 때 쓰고 파일 위치는 Manifest를 따릅니다.
2. `root`를 기준으로 `source`와 `imports`에 적힌 파일만 현재 컷의 `remotion/shotcraft/` 아래에 같은 폴더 구조로 옮깁니다. 예를 들어 `demos/rhythm/panel-grid-moves/`와 `demos/_fixtures/`를 유지하면 `../../_fixtures/Look`을 그대로 쓸 수 있습니다. `crash-zoom-punch`는 반동이 있는 `CrashZoomReal`을 기본으로, 강하게 멈추는 `CrashImpactReal`을 `alternate`로 지정했습니다.
3. 제품 화면과 문구를 허용된 합주 소재로 바꿉니다. 원본의 30fps 기준 프레임 수는 초로 환산하고 실제 프레이즈에 맞춥니다. 원음과 재생 속도를 유지합니다.
4. 기본 화면은 Remotion에서 구현합니다. [B-1](../style/OVERLAYS.md)에서 HyperFrames를 선택하면 필요한 움직임만 무음 투명 그래픽으로 다시 만듭니다. `direction/edit.tsv`의 `origin`에 카드/스타일, 선택한 파일명, 음악적 단서, 엔진과 대안을 남깁니다.

이 소스 모음은 Remotion에 자동 등록되지 않습니다. 제작 중 패키지나 미디어를 내려받지 않습니다. 원본 출처는 [설치 기록](../skills-lock.json), [라이선스](../.agents/skills/video-shotcraft/LICENSE), [카드별 출처](../.agents/skills/video-shotcraft/references/shots/ATTRIBUTION.md)에 남아 있습니다.

## 효과별 준비 사항

`needs`는 이미지 교체, 가변 글꼴, 잔상 패키지처럼 선택한 효과에서 따로 고려할 항목입니다. 아래 표의 ‘잔상’은 패키지를 사용하는 구현을 표시합니다.

- **잔상** 효과 4개에 필요한 `@remotion/motion-blur@4.0.550`은 프로젝트 의존성에 포함됩니다. 제작 전에 `npm --prefix remotion ci`로 설치합니다. 잔상을 생략할 때는 복사본에서 `CameraMotionBlur` 래퍼와 해당 import를 함께 제거합니다.
- **글자 너비와 위치**는 실제 글꼴로 다시 잡습니다. `FontWeightPump`는 굵기가 연속으로 변하는 가변 글꼴이 필요합니다. 한글로 바꾸면 글자별 간격과 줄바꿈도 조정합니다.
- **화면 캡처**를 참조하는 구현에는 아래 표에 ‘이미지’ 표시를 붙였습니다. [배치 좌표](../.agents/skills/video-shotcraft/demos/_textures/live-layout.json)는 1920px 너비 기준입니다. 원본 PNG는 포함하지 않습니다.

### 컷별 이미지 경로

`staticFile()`은 현재 시도의 `media/`에서 읽습니다. 기존 미리보기에서는 `input/`을 사용합니다. 원본 폴더는 그대로 두고 허용된 이미지를 `cut/<V>/attempts/<attempt>/remotion/assets/`에 둡니다. 예를 들어 같은 컷의 `remotion/index.ts`에서 `import stage from './assets/stage.png'`로 가져온 URL을 장면에 전달합니다. 다른 폴더에서 가져올 때는 상대 경로를 맞춥니다.

- 일반 이미지와 CSS 배경은 가져온 URL을 직접 씁니다. 파일명이 동적으로 바뀌면 이름별로 가져온 URL을 매핑합니다.
- [PageCam2D](../.agents/skills/video-shotcraft/demos/_fixtures/PageCam2D.tsx)는 `src={{ imported: stage }}`로 받습니다. 문자열을 넘기면 기존처럼 `staticFile()`을 사용합니다. 하위 요소의 `staticFile()`도 각각 교체합니다.
- 원본 카드에 나오는 `template/src/aifl/`은 사용하지 않습니다. `type-and-filter` 뒤에 플래시를 넣으려면 `shot-transitions/flash-cut`의 [FlashCut](../.agents/skills/video-shotcraft/assets/lib/FlashCut.tsx)을 별도로 가져와 전환 시점에 배치합니다.

| 장면 | 원본 이미지 이름과 크기(px) |
|---|---|
| 카드 배열·확대·전환 | `projects-full.png`, `projects-empty.png` 3840×3492 · `card4-hires.png` 1432×1248 |
| 그리드·벽면 스크롤 | `card1.png` 714×576 · `card2.png` 716×576 · 카드 3·5·6·8·9는 714×624 · 카드 4·7·10은 716×624 |
| 목록·상세 화면 | `papers-full.png` 3840×2978 · `paper1.png`부터 `paper5.png`까지 홀수 2208×450, 짝수 2208×448 · `detail-full.png` 3840×2344 |
| 문서·마지막 장면 | `wbr-full.png` 3840×2160 · `nav.png` 3840×122 · `float-search.png` 2032×88 · `float-stats.png` 630×112 |

## 카드별 구현 색인

한 카드가 여러 스타일이나 구성 요소를 포함할 수 있습니다. 예를 들어 `shot-transitions`의 세 가지 전환은 플래시, 급정지 이동, 창을 통한 전환입니다. 각각 `FlashCut`, `WhipBrakeReal`, `PortalWipeV2`에서 찾습니다.

### 카메라 이동과 구도 · camera

| 카드 | 구현 소스 | 사용 조건 |
|---|---|---|
| [basic-3d-scene](../.agents/skills/video-shotcraft/references/shots/camera/basic-3d-scene.md) | [Basic3DScene](../.agents/skills/video-shotcraft/demos/camera/basic-3d-scene/Basic3DScene.tsx) | — |
| [crash-zoom-punch](../.agents/skills/video-shotcraft/references/shots/camera/crash-zoom-punch.md) | [CrashImpactReal](../.agents/skills/video-shotcraft/demos/camera/crash-zoom-punch/CrashImpactReal.tsx) · [CrashZoomReal](../.agents/skills/video-shotcraft/demos/camera/crash-zoom-punch/CrashZoomReal.tsx) | CrashImpactReal 이미지 · CrashZoomReal 이미지 |
| [cursor-flyover](../.agents/skills/video-shotcraft/references/shots/camera/cursor-flyover.md) | [CursorFlyover](../.agents/skills/video-shotcraft/demos/camera/cursor-flyover/CursorFlyover.tsx) | — |
| [depth-layer-moves](../.agents/skills/video-shotcraft/references/shots/camera/depth-layer-moves.md) | [MultiplaneReal](../.agents/skills/video-shotcraft/demos/camera/depth-layer-moves/MultiplaneReal.tsx) | MultiplaneReal 이미지 |
| [graze-face-tour](../.agents/skills/video-shotcraft/references/shots/camera/graze-face-tour.md) | [GrazeFaceTour](../.agents/skills/video-shotcraft/demos/camera/graze-face-tour/GrazeFaceTour.tsx) | — |
| [overhead-camera-moves](../.agents/skills/video-shotcraft/references/shots/camera/overhead-camera-moves.md) | [OverheadTabletopDrop](../.agents/skills/video-shotcraft/demos/camera/overhead-camera-moves/OverheadTabletopDrop.tsx) · [TiltReveal](../.agents/skills/video-shotcraft/demos/camera/overhead-camera-moves/TiltReveal.tsx) | — |
| [space-camera-moves](../.agents/skills/video-shotcraft/references/shots/camera/space-camera-moves.md) | [DroneDiveLanding](../.agents/skills/video-shotcraft/demos/camera/space-camera-moves/DroneDiveLanding.tsx) · [ExplodedView](../.agents/skills/video-shotcraft/demos/camera/space-camera-moves/ExplodedView.tsx) | DroneDiveLanding 잔상 |
| [steep-tilt-glide](../.agents/skills/video-shotcraft/references/shots/camera/steep-tilt-glide.md) | [SteepTiltGlide](../.agents/skills/video-shotcraft/demos/camera/steep-tilt-glide/SteepTiltGlide.tsx) | — |
| [tension-camera-moves](../.agents/skills/video-shotcraft/references/shots/camera/tension-camera-moves.md) | [BulletTimeFreezeOrbit](../.agents/skills/video-shotcraft/demos/camera/tension-camera-moves/BulletTimeFreezeOrbit.tsx) · [PullBackIsolation](../.agents/skills/video-shotcraft/demos/camera/tension-camera-moves/PullBackIsolation.tsx) | — |
| [terminal-3d](../.agents/skills/video-shotcraft/references/shots/camera/terminal-3d.md) | [Terminal3D](../.agents/skills/video-shotcraft/demos/camera/terminal-3d/Terminal3D.tsx) | — |

### 수치와 정보 표시 · data

| 카드 | 구현 소스 | 사용 조건 |
|---|---|---|
| [before-after-slider-scrub](../.agents/skills/video-shotcraft/references/shots/data/before-after-slider-scrub.md) | [BeforeAfterSliderScrub](../.agents/skills/video-shotcraft/demos/data/before-after-slider-scrub/BeforeAfterSliderScrub.tsx) | — |
| [chart-live-moves](../.agents/skills/video-shotcraft/references/shots/data/chart-live-moves.md) | [AxisRescaleShockV2](../.agents/skills/video-shotcraft/demos/data/chart-live-moves/AxisRescaleShockV2.tsx) · [OscilloscopeStreamV2](../.agents/skills/video-shotcraft/demos/data/chart-live-moves/OscilloscopeStreamV2.tsx) · [UnitDotSwarmRegroupV2](../.agents/skills/video-shotcraft/demos/data/chart-live-moves/UnitDotSwarmRegroupV2.tsx) | — |
| [gauge-readout-moves](../.agents/skills/video-shotcraft/references/shots/data/gauge-readout-moves.md) | [NeedleSweepSelftest](../.agents/skills/video-shotcraft/demos/data/gauge-readout-moves/NeedleSweepSelftest.tsx) · [TapeScrollFixedPointer](../.agents/skills/video-shotcraft/demos/data/gauge-readout-moves/TapeScrollFixedPointer.tsx) | — |
| [scroll-brake-moves](../.agents/skills/video-shotcraft/references/shots/data/scroll-brake-moves.md) | [BrakeReticleLock](../.agents/skills/video-shotcraft/demos/data/scroll-brake-moves/BrakeReticleLock.tsx) · [ChangelogScrollBrake](../.agents/skills/video-shotcraft/demos/data/scroll-brake-moves/ChangelogScrollBrake.tsx) | — |
| [timeline-travel](../.agents/skills/video-shotcraft/references/shots/data/timeline-travel.md) | [TimelineTravel](../.agents/skills/video-shotcraft/demos/data/timeline-travel/TimelineTravel.tsx) | — |

### 빛과 강조 효과 · effects

| 카드 | 구현 소스 | 사용 조건 |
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

### 동작과 반응 · interaction

| 카드 | 구현 소스 | 사용 조건 |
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
| [type-and-filter](../.agents/skills/video-shotcraft/references/shots/interaction/type-and-filter.md) | [TypeAndFilter](../.agents/skills/video-shotcraft/demos/interaction/type-and-filter/TypeAndFilter.tsx) | TypeAndFilter 이미지 |
| [voice-waveform-live](../.agents/skills/video-shotcraft/references/shots/interaction/voice-waveform-live.md) | [VoiceWaveformLive](../.agents/skills/video-shotcraft/demos/interaction/voice-waveform-live/VoiceWaveformLive.tsx) | — |

### 오프닝 · opening

| 카드 | 구현 소스 | 사용 조건 |
|---|---|---|
| [brand-ink-open](../.agents/skills/video-shotcraft/references/shots/opening/brand-ink-open.md) | [BrandInkOpen](../.agents/skills/video-shotcraft/demos/typography/brand-ink-open/BrandInkOpen.tsx) | — |
| [crane-rise-reveal](../.agents/skills/video-shotcraft/references/shots/opening/crane-rise-reveal.md) | [CraneRiseReveal](../.agents/skills/video-shotcraft/demos/opening/crane-rise-reveal/CraneRiseReveal.tsx) | CraneRiseReveal 잔상 |
| [dataviz-landscape-open](../.agents/skills/video-shotcraft/references/shots/opening/dataviz-landscape-open.md) | [DatavizLandscapeOpen](../.agents/skills/video-shotcraft/demos/opening/dataviz-landscape-open/DatavizLandscapeOpen.tsx) | — |
| [fracture](../.agents/skills/video-shotcraft/references/shots/opening/fracture.md) | [Fracture](../.agents/skills/video-shotcraft/demos/opening/fracture/Fracture.tsx) | Fracture 잔상 |
| [icon-field-colorize](../.agents/skills/video-shotcraft/references/shots/opening/icon-field-colorize.md) | [IconFieldColorize](../.agents/skills/video-shotcraft/demos/opening/icon-field-colorize/IconFieldColorize.tsx) | — |
| [letterspace-materialize](../.agents/skills/video-shotcraft/references/shots/opening/letterspace-materialize.md) | [LetterspaceMaterialize](../.agents/skills/video-shotcraft/demos/opening/letterspace-materialize/LetterspaceMaterialize.tsx) | — |
| [magician-card-flourish](../.agents/skills/video-shotcraft/references/shots/opening/magician-card-flourish.md) | [MagicianCardFlourish](../.agents/skills/video-shotcraft/demos/opening/magician-card-flourish/MagicianCardFlourish.tsx) | MagicianCardFlourish 잔상 |
| [orbit-ring-title-open](../.agents/skills/video-shotcraft/references/shots/opening/orbit-ring-title-open.md) | [OrbitRingTitleOpen](../.agents/skills/video-shotcraft/demos/opening/orbit-ring-title-open/OrbitRingTitleOpen.tsx) | — |
| [spotlight-hero-card](../.agents/skills/video-shotcraft/references/shots/opening/spotlight-hero-card.md) | [SpotlightHeroCard](../.agents/skills/video-shotcraft/demos/opening/spotlight-hero-card/SpotlightHeroCard.tsx) | SpotlightHeroCard 이미지 |
| [stroke-segment-build](../.agents/skills/video-shotcraft/references/shots/opening/stroke-segment-build.md) | [StrokeSegmentBuild](../.agents/skills/video-shotcraft/demos/opening/stroke-segment-build/StrokeSegmentBuild.tsx) | — |
| [text-as-mask](../.agents/skills/video-shotcraft/references/shots/opening/text-as-mask.md) | [TextAsMask](../.agents/skills/video-shotcraft/demos/opening/text-as-mask/TextAsMask.tsx) | — |

### 엔딩 · outro

| 카드 | 구현 소스 | 사용 조건 |
|---|---|---|
| [grain-dissolve](../.agents/skills/video-shotcraft/references/shots/outro/grain-dissolve.md) | [GrainDissolve](../.agents/skills/video-shotcraft/demos/outro/grain-dissolve/GrainDissolve.tsx) | — |
| [logo-shrink-wordmark-lockup](../.agents/skills/video-shotcraft/references/shots/outro/logo-shrink-wordmark-lockup.md) | [LogoShrinkWordmarkLockup](../.agents/skills/video-shotcraft/demos/outro/logo-shrink-wordmark-lockup/LogoShrinkWordmarkLockup.tsx) | — |
| [neon-triple-marquee](../.agents/skills/video-shotcraft/references/shots/outro/neon-triple-marquee.md) | [NeonTripleMarquee](../.agents/skills/video-shotcraft/demos/outro/neon-triple-marquee/NeonTripleMarquee.tsx) | — |
| [outro-group-photo-launch](../.agents/skills/video-shotcraft/references/shots/outro/outro-group-photo-launch.md) | [OutroGroupPhotoLaunch](../.agents/skills/video-shotcraft/demos/outro/outro-group-photo-launch/OutroGroupPhotoLaunch.tsx) | OutroGroupPhotoLaunch 이미지 |
| [ui-strip-away-outro](../.agents/skills/video-shotcraft/references/shots/outro/ui-strip-away-outro.md) | [UiStripAwayOutro](../.agents/skills/video-shotcraft/demos/outro/ui-strip-away-outro/UiStripAwayOutro.tsx) | — |
| [ui-to-brand-morph](../.agents/skills/video-shotcraft/references/shots/outro/ui-to-brand-morph.md) | [IconFlipBloomLogo](../.agents/skills/video-shotcraft/demos/outro/ui-to-brand-morph/IconFlipBloomLogo.tsx) · [InputMorphsIntoLogo](../.agents/skills/video-shotcraft/demos/outro/ui-to-brand-morph/InputMorphsIntoLogo.tsx) | — |

### 박자와 화면 분할 · rhythm

| 카드 | 구현 소스 | 사용 조건 |
|---|---|---|
| [beat-cut-moves](../.agents/skills/video-shotcraft/references/shots/rhythm/beat-cut-moves.md) | [PaparazziFlash](../.agents/skills/video-shotcraft/demos/rhythm/beat-cut-moves/PaparazziFlash.tsx) | — |
| [beat-step-list-theme-cycle](../.agents/skills/video-shotcraft/references/shots/rhythm/beat-step-list-theme-cycle.md) | [BeatStepListThemeCycle](../.agents/skills/video-shotcraft/demos/rhythm/beat-step-list-theme-cycle/BeatStepListThemeCycle.tsx) | — |
| [panel-grid-moves](../.agents/skills/video-shotcraft/references/shots/rhythm/panel-grid-moves.md) | [ComicPanelSplit](../.agents/skills/video-shotcraft/demos/rhythm/panel-grid-moves/ComicPanelSplit.tsx) | — |
| [quad-split-parallel-scenes](../.agents/skills/video-shotcraft/references/shots/rhythm/quad-split-parallel-scenes.md) | [QuadSplitParallelScenes](../.agents/skills/video-shotcraft/demos/rhythm/quad-split-parallel-scenes/QuadSplitParallelScenes.tsx) | — |
| [rhythm-interrupt-moves](../.agents/skills/video-shotcraft/references/shots/rhythm/rhythm-interrupt-moves.md) | [JumpCutPunchIn](../.agents/skills/video-shotcraft/demos/rhythm/rhythm-interrupt-moves/JumpCutPunchIn.tsx) | — |
| [sakuga-timing-shift](../.agents/skills/video-shotcraft/references/shots/rhythm/sakuga-timing-shift.md) | [SakugaTimingShift](../.agents/skills/video-shotcraft/demos/rhythm/sakuga-timing-shift/SakugaTimingShift.tsx) | — |
| [speed-ramp-freeze](../.agents/skills/video-shotcraft/references/shots/rhythm/speed-ramp-freeze.md) | [FreezeAnnotateReal](../.agents/skills/video-shotcraft/demos/rhythm/speed-ramp-freeze/FreezeAnnotateReal.tsx) | FreezeAnnotateReal 이미지 |
| [trailer-grammar-moves](../.agents/skills/video-shotcraft/references/shots/rhythm/trailer-grammar-moves.md) | [TrailerBumper](../.agents/skills/video-shotcraft/demos/rhythm/trailer-grammar-moves/TrailerBumper.tsx) | — |

### 장면 전환 · transition

| 카드 | 구현 소스 | 사용 조건 |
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
| [shot-transitions](../.agents/skills/video-shotcraft/references/shots/transition/shot-transitions.md) | [FlashCut](../.agents/skills/video-shotcraft/assets/lib/FlashCut.tsx) · [PortalWipeV2](../.agents/skills/video-shotcraft/demos/transition/shot-transitions/PortalWipeV2.tsx) · [WhipBrakeReal](../.agents/skills/video-shotcraft/demos/transition/shot-transitions/WhipBrakeReal.tsx) | WhipBrakeReal 이미지 |
| [tear-streak-transitions](../.agents/skills/video-shotcraft/references/shots/transition/tear-streak-transitions.md) | [GlitchDisplace](../.agents/skills/video-shotcraft/demos/transition/tear-streak-transitions/GlitchDisplace.tsx) | — |
| [transition-hidden-cut](../.agents/skills/video-shotcraft/references/shots/transition/transition-hidden-cut.md) | [InvisibleCut](../.agents/skills/video-shotcraft/demos/transition/transition-hidden-cut/InvisibleCut.tsx) · [LightLeakBurn](../.agents/skills/video-shotcraft/demos/transition/transition-hidden-cut/LightLeakBurn.tsx) · [VersusSlam](../.agents/skills/video-shotcraft/demos/transition/transition-hidden-cut/VersusSlam.tsx) | — |
| [transition-travel](../.agents/skills/video-shotcraft/references/shots/transition/transition-travel.md) | [LetterformZoom](../.agents/skills/video-shotcraft/demos/transition/transition-travel/LetterformZoom.tsx) | — |
| [white-flash-logo-simplify-cut](../.agents/skills/video-shotcraft/references/shots/transition/white-flash-logo-simplify-cut.md) | [WhiteFlashLogoSimplifyCut](../.agents/skills/video-shotcraft/demos/transition/white-flash-logo-simplify-cut/WhiteFlashLogoSimplifyCut.tsx) | — |
| [wipe-transitions](../.agents/skills/video-shotcraft/references/shots/transition/wipe-transitions.md) | [BlindsSlice](../.agents/skills/video-shotcraft/demos/transition/wipe-transitions/BlindsSlice.tsx) | — |

### 글자 움직임 · typography

| 카드 | 구현 소스 | 사용 조건 |
|---|---|---|
| [blur-slide](../.agents/skills/video-shotcraft/references/shots/typography/blur-slide.md) | [BlurSlide](../.agents/skills/video-shotcraft/demos/typography/blur-slide/BlurSlide.tsx) | — |
| [brace-expand](../.agents/skills/video-shotcraft/references/shots/typography/brace-expand.md) | [BraceExpand](../.agents/skills/video-shotcraft/demos/typography/brace-expand/BraceExpand.tsx) | — |
| [countdown-arc-scatter](../.agents/skills/video-shotcraft/references/shots/typography/countdown-arc-scatter.md) | [CountdownArcScatter](../.agents/skills/video-shotcraft/demos/typography/countdown-arc-scatter/CountdownArcScatter.tsx) | — |
| [document-typewriter-reveal](../.agents/skills/video-shotcraft/references/shots/typography/document-typewriter-reveal.md) | [DocumentTypewriterReveal](../.agents/skills/video-shotcraft/demos/ui-entrance/document-typewriter-reveal/DocumentTypewriterReveal.tsx) | DocumentTypewriterReveal 이미지 |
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

### 요소의 등장과 배치 · ui-entrance

| 카드 | 구현 소스 | 사용 조건 |
|---|---|---|
| [avatar-bracket-carousel](../.agents/skills/video-shotcraft/references/shots/ui-entrance/avatar-bracket-carousel.md) | [AvatarBracketCarousel](../.agents/skills/video-shotcraft/demos/ui-entrance/avatar-bracket-carousel/AvatarBracketCarousel.tsx) | — |
| [bezier-source-converge-merge](../.agents/skills/video-shotcraft/references/shots/ui-entrance/bezier-source-converge-merge.md) | [BezierSourceConvergeMerge](../.agents/skills/video-shotcraft/demos/ui-entrance/bezier-source-converge-merge/BezierSourceConvergeMerge.tsx) | — |
| [card-stack](../.agents/skills/video-shotcraft/references/shots/ui-entrance/card-stack.md) | [CardStack](../.agents/skills/video-shotcraft/demos/ui-entrance/card-stack/CardStack.tsx) | — |
| [carousel-3d](../.agents/skills/video-shotcraft/references/shots/ui-entrance/carousel-3d.md) | [Carousel3D](../.agents/skills/video-shotcraft/demos/ui-entrance/carousel-3d/Carousel3D.tsx) | — |
| [cloner-depth-echo](../.agents/skills/video-shotcraft/references/shots/ui-entrance/cloner-depth-echo.md) | [ClonerDepthEcho](../.agents/skills/video-shotcraft/demos/ui-entrance/cloner-depth-echo/ClonerDepthEcho.tsx) | — |
| [deck-deal-flyin](../.agents/skills/video-shotcraft/references/shots/ui-entrance/deck-deal-flyin.md) | [DeckDealFlyin](../.agents/skills/video-shotcraft/demos/ui-entrance/deck-deal-flyin/DeckDealFlyin.tsx) | DeckDealFlyin 이미지 |
| [doc-park-left-pill-deal](../.agents/skills/video-shotcraft/references/shots/ui-entrance/doc-park-left-pill-deal.md) | [DocParkLeftPillDeal](../.agents/skills/video-shotcraft/demos/ui-entrance/doc-park-left-pill-deal/DocParkLeftPillDeal.tsx) | — |
| [draw-svg-trace](../.agents/skills/video-shotcraft/references/shots/ui-entrance/draw-svg-trace.md) | [DrawSvgTrace](../.agents/skills/video-shotcraft/demos/ui-entrance/draw-svg-trace/DrawSvgTrace.tsx) | — |
| [element-body-moves](../.agents/skills/video-shotcraft/references/shots/ui-entrance/element-body-moves.md) | [ContactShadowLift](../.agents/skills/video-shotcraft/demos/ui-entrance/element-body-moves/ContactShadowLift.tsx) | — |
| [integration-hub-map](../.agents/skills/video-shotcraft/references/shots/ui-entrance/integration-hub-map.md) | [IntegrationHubMap](../.agents/skills/video-shotcraft/demos/ui-entrance/integration-hub-map/IntegrationHubMap.tsx) | — |
| [list-reveal](../.agents/skills/video-shotcraft/references/shots/ui-entrance/list-reveal.md) | [ListReveal](../.agents/skills/video-shotcraft/demos/ui-entrance/list-reveal/ListReveal.tsx) | — |
| [list-stack-press](../.agents/skills/video-shotcraft/references/shots/ui-entrance/list-stack-press.md) | [ListStackPress](../.agents/skills/video-shotcraft/demos/ui-entrance/list-stack-press/ListStackPress.tsx) | ListStackPress 이미지 |
| [neon-frame-forerun](../.agents/skills/video-shotcraft/references/shots/ui-entrance/neon-frame-forerun.md) | [NeonFrameForerun](../.agents/skills/video-shotcraft/demos/ui-entrance/neon-frame-forerun/NeonFrameForerun.tsx) | — |
| [neon-frame-orbit-drop](../.agents/skills/video-shotcraft/references/shots/ui-entrance/neon-frame-orbit-drop.md) | [NeonFrameForerunOrbit](../.agents/skills/video-shotcraft/demos/ui-entrance/neon-frame-orbit-drop/NeonFrameForerunOrbit.tsx) | — |
| [page-waterfall-wall](../.agents/skills/video-shotcraft/references/shots/ui-entrance/page-waterfall-wall.md) | [PageWaterfallWall](../.agents/skills/video-shotcraft/demos/ui-entrance/page-waterfall-wall/PageWaterfallWall.tsx) · [VerticalTicker](../.agents/skills/video-shotcraft/demos/ui-entrance/page-waterfall-wall/VerticalTicker.tsx) | PageWaterfallWall 이미지 |
| [product-card-progressive-assemble](../.agents/skills/video-shotcraft/references/shots/ui-entrance/product-card-progressive-assemble.md) | [ProductCardProgressiveAssemble](../.agents/skills/video-shotcraft/demos/ui-entrance/product-card-progressive-assemble/ProductCardProgressiveAssemble.tsx) | — |
| [radial-wave](../.agents/skills/video-shotcraft/references/shots/ui-entrance/radial-wave.md) | [RadialWave](../.agents/skills/video-shotcraft/demos/ui-entrance/radial-wave/RadialWave.tsx) | — |
| [research-card-stack-scroll](../.agents/skills/video-shotcraft/references/shots/ui-entrance/research-card-stack-scroll.md) | [ResearchCardStackScroll](../.agents/skills/video-shotcraft/demos/ui-entrance/research-card-stack-scroll/ResearchCardStackScroll.tsx) | — |
| [row-embed](../.agents/skills/video-shotcraft/references/shots/ui-entrance/row-embed.md) | [RowEmbed](../.agents/skills/video-shotcraft/demos/ui-entrance/row-embed/RowEmbed.tsx) | RowEmbed 이미지 |
| [value-stagger-gradient](../.agents/skills/video-shotcraft/references/shots/ui-entrance/value-stagger-gradient.md) | [ValueStaggerGradient](../.agents/skills/video-shotcraft/demos/ui-entrance/value-stagger-gradient/ValueStaggerGradient.tsx) | — |
| [wall-reveal-moves](../.agents/skills/video-shotcraft/references/shots/ui-entrance/wall-reveal-moves.md) | [BentoLightUp](../.agents/skills/video-shotcraft/demos/ui-entrance/wall-reveal-moves/BentoLightUp.tsx) · [WireframeDrawOn](../.agents/skills/video-shotcraft/demos/ui-entrance/wall-reveal-moves/WireframeDrawOn.tsx) | — |
