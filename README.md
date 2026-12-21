![Ensemble Me — 더블베이스, 드럼, 기타, 피아노가 함께 연주하는 재즈 음반 표지](docs/ensemble-me.png)

# Ensemble Me

Ensemble Me는 고정 카메라 한 대로 촬영한 재즈 합주를 원음과 연주 속도를 유지하며 편집하는 작업 공간입니다. Orca에서 `/ensemble-flow`를 실행하면 한 편의 영상과 곡별 시작 시각을 담은 챕터 파일을 만듭니다.

## Ensemble Flow v0.2.1 아키텍처

![전역 스킬과 프로젝트 배정표를 바탕으로 C가 제작을 지휘하고 각 세션에 작업 지침을 전달합니다.](docs/architecture.svg)

[크게 보기](docs/architecture.svg) · [HTML 원본](docs/architecture.html) · [설치 및 업데이트](#새-mac에서-환경-준비하기)

## 제작 가이드

- [제작 흐름과 모델 배정](docs/workflow.md)에서 분석부터 납품까지 단계별 담당 모델, Effort, 산출물과 재검수 조건을 확인하세요.
- [모델별 역할과 스킬 활용법](docs/models-and-skills.md)에서는 같은 합주 장면을 두고 각 세션이 어떤 스킬을 왜 선택하는지 설명합니다.
- [영상 연출과 스타일](docs/visual-direction.md)에서는 연주자의 눈맞춤과 악기의 응답에 맞춰 구도, 색감, 자막을 정하는 방법을 소개합니다.

## 새 합주 영상 편집하기

1. Orca에서 이 프로젝트를 열고 `input/`에 촬영 순서대로 `01.MP4`, `02.MP4`처럼 번호를 붙인 원본을 넣습니다. 확장자는 대소문자를 구분하지 않습니다.
2. `references/`에 제작 프롬프트에서 지정한 영상을 넣습니다. 촬영분마다 달라지는 연주자 이름, 크레딧, 원하는 연출은 프롬프트에 적습니다.
3. 프로젝트 루트에서 Codex의 `gpt-6.3-astra` 모델과 `xhigh` Effort를 선택하고 같은 세션에서 아래 형식으로 제작 요청을 입력합니다. 한 번의 제작 작업을 **Run**이라고 부릅니다.

```text
/ensemble-flow

[기존 영상 제작 프롬프트 전문]
```

완성된 영상 `master.mp4`와 YouTube 설명란에 넣을 곡별 시작 시각 `chapters.txt`는 `output/ensemble-flow/<run-id>/`에 저장합니다. 영상과 작업 기록은 로컬에 보관하며 YouTube에 자동으로 게시하지 않습니다.

작업을 이어가려면 기존 Run ID를 알려 주세요. `work/ensemble-flow/<run-id>/`에 보관한 기록과 편집본을 사용합니다.

## 새 Mac에서 환경 준비하기

[전역 ensemble-flow v0.2.1](https://github.com/soom-kang/ensemble-flow/tree/e815eb69b5d4c738b5df6f5634783007bdbe0c2f)은 별도 저장소에서 관리합니다. 이 프로젝트에는 [스킬 27개](.agents/skills/)와 [역할별 배정표](style/SKILL_BINDINGS.md)가 들어 있습니다. 처음 설치하거나 업데이트할 때 두 저장소에 Git HTTPS로 접근할 수 있어야 합니다.

### 전역 스킬 설치

처음 설치할 때는 터미널에서 다음 명령을 실행합니다. 이미 복제했다면 저장소 루트에서 마지막 줄만 실행하세요.

```sh
git clone https://github.com/soom-kang/ensemble-me.git
cd ensemble-me
bash scripts/install-ensemble-flow.sh
```

[설치 스크립트](scripts/install-ensemble-flow.sh)는 전역 저장소의 지정 커밋 `e815eb6`을 임시 폴더에 받아 `~/.agents/skills/ensemble-flow/`에 설치합니다. 기존 설치본은 `~/.agents/backups/` 아래에 보관하고 위치를 출력합니다. 로컬 수정은 자동으로 합치지 않습니다. 교체 중 오류가 발생하면 설치 경로가 비어 있을 때 기존 설치본을 복원합니다. 동시에 두 번 실행하지 마세요.

### 전역 스킬 업데이트

진행 중인 제작을 마친 뒤 저장소의 `main` 브랜치에서 실행합니다.

```sh
git pull --ff-only && bash scripts/install-ensemble-flow.sh
```

`git pull`만 실행하면 프로젝트 파일과 설치할 버전 정보만 갱신됩니다. 설치까지 마친 뒤 Orca에서 새 세션을 열어 주세요. 같은 계정의 다른 프로젝트에서도 이 전역 설치본을 사용합니다.

### Orca와 영상 도구 준비

Orca의 `orca-cli`와 `orchestration` 가이드, [세션별 모델](docs/workflow.md#한-모델이-두-번-등장하는-이유)의 사용 권한은 별도로 준비합니다.

Apple Silicon Mac의 기준 환경은 Python 3.12와 uv, Node.js 26.15.1과 npm, FFmpeg 6.1 이상과 같은 배포판의 FFprobe입니다. Orca에서도 실행 파일을 찾도록 PATH를 설정하세요.

[Google Chrome](https://www.google.com/chrome/)을 설치해 `/Applications` 또는 `~/Applications`에 넣으세요. Remotion은 시스템 폴더를 먼저 찾습니다. Chrome이 없으면 설치 안내와 함께 중단합니다. Mac 간 렌더링 차이를 줄이려면 Chrome 버전과 사용 글꼴도 맞추세요.

프로젝트 루트에서 의존성을 설치합니다.

```sh
uv sync --locked
npm --prefix remotion ci
mkdir -p input references
```

### 다른 Mac에서 스킬 사용하기

[프로젝트 스킬](.agents/skills/)과 [Claude용 상대 링크](.claude/skills/)는 그대로 사용합니다. [OpenMontage 스킬 5개](docs/models-and-skills.md#openmontage-기반-프로젝트-스킬-5개)도 원문과 함께 포함돼 있습니다. 필요한 실행 도구와 모델은 제작 전에 준비하세요. 제작 중에는 패키지를 설치하거나 외부로 미디어를 전송하지 않습니다.

- **Remotion**은 위의 `npm --prefix remotion ci`로 준비합니다.
- **HyperFrames**는 B-1 특수 그래픽에만 필요합니다. Bun 전역 설치 명령은 `bun add -g hyperframes@0.10.58`입니다. npm을 쓰면 `npm install -g hyperframes@0.10.58`을 실행합니다. [실행기](.agents/skills/hyperframes/scripts/plugin-cli.mjs)는 Bun을 먼저 찾고 npm 전역 설치를 찾습니다. 지정 버전이 없거나 오프라인 실행이 어려우면 Remotion을 사용합니다. Registry는 캐시된 정보만 읽습니다.
- **watch**는 FFmpeg와 yt-dlp를 준비하고 [초기 설정](.agents/skills/watch/SKILL.md)에서 local을 고릅니다. 제작 중에는 `--engine local --no-whisper`로 실행합니다. 사용할 수 없으면 직접 프레임을 살핍니다.
- **object-separation**은 [설치 안내](.agents/skills/object-separation/SKILL.md)에 따라 별도 가상환경과 SAM 2 모델을 미리 준비합니다. 모델이 없으면 그래픽을 옮기거나 생략합니다.
- **taste-distillation**은 프로젝트 Python 환경에서 오프라인으로만 사용합니다. **OpenChatCut**은 사용자가 요청하고 로컬 편집기를 준비한 경우에만 연결합니다.
- **rea-video**로 정밀 분석할 때는 [설치 안내](.agents/skills/rea-video/references/setup.md)에 따라 CLI를 별도로 준비합니다. CLI 없이도 기존 관찰 도구로 분석할 수 있습니다.

[Shotcraft 구현 색인](docs/shotcraft.md)에서 **10개 분류의 카드 124개와 스타일 150개**를 살펴보고 해당 TSX 소스를 바로 열 수 있습니다. 저장소를 복제하면 공통 컴포넌트와 배치 정보도 함께 받습니다. 선택한 효과만 현재 컷에 옮겨 사용합니다. C는 [150개 스타일 Manifest](style/shotcraft-manifest.json)에서 구현 경로와 함께 옮길 파일을 찾습니다. 잔상 효과용 `@remotion/motion-blur@4.0.550`은 위 설치 명령에 포함됩니다. [컷별 이미지](docs/shotcraft.md#컷별-이미지-경로)는 원본과 분리해 관리합니다.

[설치 기록](skills-lock.json)은 원본 출처와 버전을 가리킵니다. 폐기된 효과, 회귀 테스트, 데모 영상·음원, 화면 캡처와 독립 작업대는 제외했습니다.

원본을 미리 보려면 `SOURCE=02.MP4 npm --prefix remotion run studio`를 실행합니다. `SOURCE`를 생략하면 번호가 가장 작은 원본을 엽니다.

한국어 대화가 필요한 경우 Metal과 `mlx-community/whisper-large-v3-mlx` 모델의 로컬 캐시를 준비합니다. 모델 가중치는 `uv sync`로 설치되지 않습니다.

Hugging Face CLI가 있다면 제작 전에 `hf download mlx-community/whisper-large-v3-mlx`로 모델을 받습니다. Orca에서도 같은 캐시를 사용하세요. 모델이 없으면 전사할 수 없는 구간을 알리고 엔진을 바꾸기 전에 승인을 받습니다.

## 기존 Run과 캐시를 옮길 때

Git에는 `input/`, `references/`, `work/`, `output/`이 포함되지 않습니다. 새 편집에는 원본과 레퍼런스를 별도로 복사하세요. 관찰 내용을 재사용하려면 `work/ensemble-flow/_refs/`와 연결된 근거 파일도 옮기고 상대 경로와 수정 시각을 보존하세요. 캐시 조건이 달라지면 해당 자료를 다시 분석합니다.

기존 작업을 보관하려면 해당 Run의 작업 폴더와 납품 폴더까지 함께 복사하세요. 복사만으로 Orca의 원래 C 세션, 작업 배정 기록과 절대 경로가 복원되지는 않습니다. 기존 Run을 이어갈 때는 원래 Mac에서 같은 세션과 작업 공간을 사용하는 것이 안전합니다.

## 결과물 확인

사용자가 완성된 영상을 직접 보고 들으며 투명 그래픽의 가장자리, 원음과 손동작의 동기화, 프레임률이 달라지는 구간의 움직임을 확인합니다. 이 프로젝트에서는 검증·테스트 코드를 작성하거나 실행하지 않습니다.

[첫 편집본 점검 기준](docs/visual-direction.md#첫-편집본을-볼-때) · [특수 그래픽 적용 범위](style/OVERLAYS.md)
