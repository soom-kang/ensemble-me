![재즈 합주 음반 표지](ensemble-me.png)

# Ensemble Me

[English](../README.md) · **한국어** · [v1.1.3 릴리즈](https://github.com/soom-kang/ensemble-me/releases/tag/v1.1.3) · [설치와 업데이트](#새-mac에서-환경-준비하기) · [MIT](../LICENSE)

**Ensemble Me v1.1.3은 AI로 합주 영상을 편집하는 하네스입니다.** 고정 카메라 한 대로 촬영한 재즈 합주에서 연주자의 눈맞춤과 악기 간 응답을 찾아 구도와 컷을 정합니다. 연주 속도와 원음은 그대로 유지합니다.

Orca에서 전역 스킬 [ensemble-flow](https://github.com/soom-kang/ensemble-flow)와 함께 사용합니다. 전역 스킬은 모델과 작업 순서를 정하고, Ensemble Me는 스킬 27개의 사용 조건과 연출 기준, 렌더링 환경을 제공합니다.

**이 문서에서** · [시스템 아키텍처](#시스템-아키텍처) · [제작 가이드](#제작-가이드) · [편집 시작](#새-합주-영상-편집하기) · [Mac 준비](#새-mac에서-환경-준비하기)

## 시스템 아키텍처

전역 스킬은 작업 순서와 세션별 모델, Effort를 정합니다. 이 프로젝트의 [스킬 배정표](../style/SKILL_BINDINGS.md)는 역할마다 읽을 수 있는 스킬을 정합니다. C는 두 지침에 따라 전역 스킬의 `dispatch.sh`로 작업을 배정하고 영상을 로컬에서 렌더링합니다.

![C가 전역 스킬과 프로젝트 배정표를 읽고 A, B, D, E에 작업을 맡깁니다. 로컬에서 렌더링하고 최대 v03까지 수정한 뒤 납품합니다. H는 요청할 때만 참여합니다.](architecture.ko.svg)

[HTML](architecture.ko.html) · [SVG](architecture.ko.svg) · [PNG](architecture.ko.png) · [세션 배정표](workflow.ko.md#한-모델이-두-번-등장하는-이유)

B와 D는 모두 `claude-opus-5-6`을 사용합니다. 맡은 일과 Effort는 다릅니다.

| 세션 | Effort | 맡은 일 |
|---|---|---|
| B | `xhigh` | 이야기를 제안하고, 렌더링 전에 빠진 아이디어를 한 번 짚습니다. |
| D | `high` | 새 세션에서 연출안을 보지 않고 확정한 편집본을 검토합니다. |

이 배정은 새 Run부터 적용합니다. 기존 Run을 재개할 때는 처음 정한 Run 계약을 그대로 따릅니다.

## 제작 가이드

| 문서 | 무엇을 볼 수 있나요? | 다이어그램 |
|---|---|---|
| [아키텍처](../style/SKILL_BINDINGS.md) | 전역 스킬과 프로젝트의 역할 | [SVG](architecture.ko.svg) · [HTML](architecture.ko.html) · [PNG](architecture.ko.png) |
| [제작 흐름](workflow.ko.md) | 모델과 Effort, 단계별 산출물, 재검수 | [SVG](workflow.ko.svg) · [HTML](workflow.ko.html) |
| [모델과 스킬](models-and-skills.ko.md) | 각 세션이 스킬을 선택하는 기준 | [SVG](models-and-skills.ko.svg) · [HTML](models-and-skills.ko.html) |
| [영상 연출](visual-direction.ko.md) | 구도, 컷, 색감과 자막을 고르는 사례 | [SVG](visual-direction.ko.svg) · [HTML](visual-direction.ko.html) |
| [Shotcraft](shotcraft.ko.md) | 카드 124개와 스타일 150개의 구현 소스 | [SVG](shotcraft.ko.svg) · [HTML](shotcraft.ko.html) |

**제작 지침 원문** · [세션별 작업 규칙](../AGENTS.md) · [스타일 가이드](../style/STYLE_GUIDE.md) · [레퍼런스 활용법](../style/REFERENCE_PLAYBOOK.md) · [화면 점검표](../style/VISUAL_QA.md) · [그래픽 합성](../style/OVERLAYS.md)

## 새 합주 영상 편집하기

1. Orca에서 이 프로젝트를 열고 `input/`에 촬영 순서대로 `01.MP4`, `02.MP4`처럼 번호를 붙인 원본을 넣습니다. 확장자는 대소문자를 구분하지 않습니다.
2. `references/`에 레퍼런스 영상을 넣습니다. 기본 7개를 포함해 모든 영상을 분석하며 [재사용 기준](../style/REFERENCE_PLAYBOOK.md)을 충족하는 분석 결과는 다시 사용합니다. 오늘의 악기와 연주자 이름을 적고 이번에 바꿀 조건만 덧붙이세요.
3. 프로젝트 루트에서 Codex의 `gpt-6.3-astra` 모델과 `xhigh` Effort를 선택하고 같은 세션에서 아래 형식으로 제작 요청을 입력합니다. 한 번의 제작 작업을 **Run**이라고 부릅니다.

```text
$ensemble-flow 오늘 연주자는 더블 베이스 (GUEST), 드럼 (GUEST), 피아노 (GUEST)야. 편집 진행해줘.
```

완성된 영상 `master.mp4`와 YouTube 설명란에 넣을 곡별 시작 시각 `chapters.txt`는 `output/ensemble-flow/<run-id>/`에 저장합니다. 영상과 작업 기록은 로컬에 보관하며 YouTube에 자동으로 게시하지 않습니다.

작업을 이어가려면 기존 Run ID를 알려 주세요. `work/ensemble-flow/<run-id>/`에 보관한 기록과 편집본을 사용합니다.

## 새 Mac에서 환경 준비하기

[전역 ensemble-flow](https://github.com/soom-kang/ensemble-flow)은 별도 저장소에서 관리합니다. 이 프로젝트에는 [스킬 27개](../.agents/skills/)와 [역할별 배정표](../style/SKILL_BINDINGS.md)가 들어 있습니다. 처음 두 저장소를 받을 때는 양쪽의 Git HTTPS 접근 권한이 필요합니다. 이후 전역 스킬 업데이트에는 ensemble-flow 저장소 접근만 필요합니다.

### 전역 스킬 설치

처음 설치할 때는 터미널에서 다음 명령을 실행합니다. 이미 복제했다면 저장소 루트에서 마지막 줄만 실행하세요.

```sh
git clone https://github.com/soom-kang/ensemble-me.git
cd ensemble-me
bash scripts/install-ensemble-flow.sh
```

[설치 스크립트](../scripts/install-ensemble-flow.sh)는 전역 저장소의 설치 시점의 최신 `main` 커밋을 임시 폴더에 받아 `~/.agents/skills/ensemble-flow/`에 설치합니다. 기존 설치본은 `~/.agents/backups/` 아래에 보관하고 위치를 출력합니다. 로컬 수정은 자동으로 합치지 않습니다. 교체 중 오류가 발생하면 설치 경로가 비어 있을 때 기존 설치본을 복원합니다. 동시에 두 번 실행하지 마세요.

### 전역 스킬 업데이트

진행 중인 모든 제작을 마친 뒤 프로젝트 루트에서 실행합니다.

```sh
bash scripts/install-ensemble-flow.sh
```

프로젝트를 pull할 필요가 없습니다. Selected main은 선택한 커밋입니다. Installed main과 종료 코드 0을 확인하세요. 잠금이 남으면 설치가 모두 종료됐는지 확인하고 빈 ~/.agents/ensemble-flow-install.lock 폴더만 제거하세요. 호환 문제가 있으면 현재 설치를 별도로 보존하고 확인한 백업을 빈 설치 경로에 복원하세요. 출처가 불명확하면 중단하세요. 새 Run은 설치된 기능을 오프라인으로 확인합니다. 설치까지 마친 뒤 Orca에서 새 세션을 열어 주세요. 같은 계정의 다른 프로젝트에서도 이 전역 설치본을 사용합니다.

### Orca와 영상 도구 준비

Orca의 `orca-cli`와 `orchestration` 가이드, [세션별 모델](workflow.ko.md#한-모델이-두-번-등장하는-이유)의 사용 권한은 별도로 준비합니다.

Apple Silicon Mac의 기준 환경은 Python 3.12와 uv, Node.js 26.15.1과 npm, FFmpeg 6.1 이상과 같은 배포판의 FFprobe입니다. Orca에서도 실행 파일을 찾도록 PATH를 설정하세요.

[Google Chrome](https://www.google.com/chrome/)을 설치해 `/Applications` 또는 `~/Applications`에 넣으세요. Remotion은 시스템 폴더를 먼저 찾습니다. Chrome이 없으면 설치 안내와 함께 중단합니다. Mac 간 렌더링 차이를 줄이려면 Chrome 버전과 사용 글꼴도 맞추세요.

프로젝트 루트에서 의존성을 설치합니다.

```sh
uv sync --locked
npm --prefix remotion ci
mkdir -p input references
```

### 다른 Mac에서 스킬 사용하기

[프로젝트 스킬](../.agents/skills/)과 [Claude용 상대 링크](../.claude/skills/)는 그대로 사용합니다. [OpenMontage 스킬 5개](models-and-skills.ko.md#openmontage-기반-프로젝트-스킬-5개)도 원문과 함께 포함돼 있습니다. 필요한 실행 도구와 모델은 제작 전에 준비하세요. 제작 중에는 패키지를 설치하거나 외부로 미디어를 전송하지 않습니다.

- **Remotion**은 위의 `npm --prefix remotion ci`로 준비합니다.
- **HyperFrames**는 B-1 특수 그래픽에만 필요합니다. Bun 전역 설치 명령은 `bun add -g hyperframes@0.10.58`입니다. npm을 쓰면 `npm install -g hyperframes@0.10.58`을 실행합니다. [실행기](../.agents/skills/hyperframes/scripts/plugin-cli.mjs)는 Bun을 먼저 찾고 npm 전역 설치를 찾습니다. 지정 버전이 없거나 오프라인 실행이 어려우면 Remotion을 사용합니다. Registry는 캐시된 정보만 읽습니다.
- **watch**는 FFmpeg와 yt-dlp를 준비하고 [초기 설정](../.agents/skills/watch/SKILL.md)에서 local을 고릅니다. 제작 중에는 `--engine local --no-whisper`로 실행합니다. 사용할 수 없으면 직접 프레임을 살핍니다.
- **object-separation**은 [설치 안내](../.agents/skills/object-separation/SKILL.md)에 따라 별도 가상환경과 SAM 2 모델을 미리 준비합니다. 모델이 없으면 그래픽을 옮기거나 생략합니다.
- **taste-distillation**은 프로젝트 Python 환경에서 오프라인으로만 사용합니다. **OpenChatCut**은 사용자가 요청하고 로컬 편집기를 준비한 경우에만 연결합니다.
- **rea-video**로 정밀 분석할 때는 [설치 안내](../.agents/skills/rea-video/references/setup.md)에 따라 CLI를 별도로 준비합니다. CLI 없이도 기존 관찰 도구로 분석할 수 있습니다.

[Shotcraft 구현 색인](shotcraft.ko.md)에서 **10개 분류의 카드 124개와 스타일 150개**를 살펴보고 해당 TSX 소스를 바로 열 수 있습니다. 저장소를 복제하면 공통 컴포넌트와 배치 정보도 함께 받습니다. 선택한 효과만 현재 컷에 옮겨 사용합니다. C는 [150개 스타일 Manifest](../style/shotcraft-manifest.json)에서 구현 경로와 함께 옮길 파일을 찾습니다. 잔상 효과용 `@remotion/motion-blur@4.0.550`은 위 설치 명령에 포함됩니다. [컷별 이미지](shotcraft.ko.md#컷별-이미지-경로)는 원본과 분리해 관리합니다.

[설치 기록](../skills-lock.json)은 원본 출처와 버전을 가리킵니다. 폐기된 효과, 회귀 테스트, 데모 영상·음원, 화면 캡처와 독립 작업대는 제외했습니다.

원본을 미리 보려면 `SOURCE=02.MP4 npm --prefix remotion run studio`를 실행합니다. `SOURCE`를 생략하면 번호가 가장 작은 원본을 엽니다.

한국어 대화가 필요한 경우 Metal과 `mlx-community/whisper-large-v3-mlx` 모델의 로컬 캐시를 준비합니다. 모델 가중치는 `uv sync`로 설치되지 않습니다.

Hugging Face CLI가 있다면 제작 전에 `hf download mlx-community/whisper-large-v3-mlx`로 모델을 받습니다. Orca에서도 같은 캐시를 사용하세요. 모델이 없으면 전사할 수 없는 구간을 알리고 엔진을 바꾸기 전에 승인을 받습니다.

[역할별 제작 단계](../style/SKILL_BINDINGS.md)에 맞춰 외부 스킬의 테스트, 벤치마크, 퍼징, 평가 도구와 별도 검증 스크립트(`verify.py`, `eval.mjs`, `validate-plan.mjs`)를 제외했습니다. `music-to-video`에서는 로컬 박자 분석기만 사용하세요. 원본 스킬의 스토리보드 제작 절차에는 이 배포본에서 제외한 도구가 필요합니다.

## 기존 Run과 캐시를 옮길 때

Git에는 `input/`, `references/`, `work/`, `output/`이 포함되지 않습니다. 새 편집에는 원본과 레퍼런스를 별도로 복사하세요. 관찰 내용을 재사용하려면 `work/ensemble-flow/_refs/`와 연결된 근거 파일도 옮기고 상대 경로와 수정 시각을 보존하세요. 캐시 조건이 달라지면 해당 자료를 다시 분석합니다.

기존 작업을 보관하려면 해당 Run의 작업 폴더와 납품 폴더까지 함께 복사하세요. 복사만으로 Orca의 원래 C 세션, 작업 배정 기록과 절대 경로가 복원되지는 않습니다. 기존 Run을 이어갈 때는 원래 Mac에서 같은 세션과 작업 공간을 사용하는 것이 안전합니다.

## 결과물 확인

사용자가 완성된 영상을 직접 보고 들으며 투명 그래픽의 가장자리, 원음과 손동작의 동기화, 프레임률이 달라지는 구간의 움직임을 확인합니다. 이 프로젝트에서는 검증·테스트 코드를 작성하거나 실행하지 않습니다.

[첫 편집본 점검 기준](visual-direction.ko.md#첫-편집본을-볼-때) · [특수 그래픽 적용 범위](../style/OVERLAYS.md)

## 설계와 리뷰 기록

아래 기록은 당시의 판단을 담고 있습니다. 현재 작업에는 위 제작 가이드를 따르세요.

- 특수 그래픽 B-1 · [초안](reviews/b1-proposal.md) · [독립 리뷰](reviews/b1-cold-review.md)
- 제작 가이드 · [설계](superpowers/specs/2026-12-21-ensemble-guides-design.md) · [계획](superpowers/plans/2026-12-21-ensemble-guides.md)
- 연출 스타일 · [설계](superpowers/specs/2026-12-21-ensemble-style-design.md) · [계획](superpowers/plans/2026-12-21-ensemble-style.md)
- v1.0.0 · [설계](superpowers/specs/2026-12-21-ensemble-release-design.md) · [계획](superpowers/plans/2026-12-21-ensemble-release.md)

## 라이선스

Ensemble Me 자체 코드와 문서에는 [MIT 라이선스](../LICENSE)를 적용합니다. 외부 스킬과 의존성, 미디어에는 각 원저작자의 조건이 적용됩니다. [외부 스킬 출처](../skills-lock.json) · [FFmpeg 스킬 라이선스](../.agents/skills/ffmpeg-skill/LICENSE) · [Shotcraft 라이선스](../.agents/skills/video-shotcraft/LICENSE) · [Shotcraft 저작자 표시](../.agents/skills/video-shotcraft/references/shots/ATTRIBUTION.md)

[OpenMontage 기반 스킬 5개](models-and-skills.ko.md#openmontage-기반-프로젝트-스킬-5개)에 포함된 [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) 참고 원문에는 [원본 라이선스](https://github.com/OpenMontageInc/OpenMontage/blob/main/LICENSE)가 적용됩니다.
