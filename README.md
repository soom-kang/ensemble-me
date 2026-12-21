![Ensemble Me — 더블베이스, 드럼, 기타, 피아노가 함께 연주하는 재즈 음반 표지](docs/ensemble-me.png)

# Ensemble Me

Ensemble Me는 고정 카메라 한 대로 촬영한 재즈 합주를 원음과 연주 속도를 유지하며 편집하는 작업 공간입니다. Orca에서 `/ensemble-flow`를 실행하면 한 편의 영상과 곡별 시작 시각을 담은 챕터 파일을 만듭니다.

## Ensemble Flow v0.2.0 아키텍처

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

저장소에는 [전역 ensemble-flow v0.2.0](global-skills/ensemble-flow/SKILL.md), [프로젝트 스킬 27개](.agents/skills/), [역할별 배정표](style/SKILL_BINDINGS.md)가 들어 있습니다. 기존 Mac에서 파일을 따로 옮길 필요가 없습니다.

### 전역 스킬 설치

처음 설치할 때는 터미널에서 다음 명령을 실행합니다. 이미 복제했다면 저장소 루트에서 마지막 줄만 실행하세요.

```sh
git clone https://github.com/soom-kang/ensemble-me.git
cd ensemble-me
bash scripts/install-ensemble-flow.sh
```

[설치 스크립트](scripts/install-ensemble-flow.sh)는 `global-skills/ensemble-flow/` 전체를 `~/.agents/skills/ensemble-flow/`에 복사합니다. 기존 설치본이 있으면 먼저 `~/.agents/backups/` 아래 별도 폴더로 옮기고 경로를 출력합니다. 로컬 수정 사항은 자동으로 합치지 않습니다.

### 전역 스킬 업데이트

진행 중인 제작을 마친 뒤 저장소의 `main` 브랜치에서 실행합니다.

```sh
git pull --ff-only && bash scripts/install-ensemble-flow.sh
```

`git pull`만 실행하면 저장소 사본과 프로젝트 스킬만 갱신됩니다. 설치까지 마친 뒤 Orca에서 새 세션을 열어 주세요. 같은 계정의 다른 프로젝트에서도 이 전역 설치본을 사용합니다.

### Orca와 영상 도구 준비

Orca의 `orca-cli`와 `orchestration` 가이드, [세션별 모델](docs/workflow.md#한-모델이-두-번-등장하는-이유)의 사용 권한은 별도로 준비합니다.

Apple Silicon Mac에서 FFmpeg와 FFprobe, uv, Node.js와 npm을 준비한 뒤 프로젝트 루트에서 실행합니다.

```sh
uv sync --locked
npm --prefix remotion ci
mkdir -p input references
```

### 다른 Mac에서 스킬 사용하기

[프로젝트 스킬](.agents/skills/)과 [Claude용 상대 링크](.claude/skills/)는 그대로 사용합니다. [OpenMontage 스킬 5개](docs/models-and-skills.md#openmontage-기반-프로젝트-스킬-5개)도 원문과 함께 포함돼 있습니다. 필요한 실행 도구와 모델은 제작 전에 준비하세요. 제작 중에는 패키지를 설치하거나 외부로 미디어를 전송하지 않습니다.

- **Remotion**은 위의 `npm --prefix remotion ci`로 준비합니다.
- **HyperFrames**의 B-1 작업 환경에 맞추려면 새 Mac에서 `npm install -g hyperframes@0.10.58`로 CLI를 준비합니다. 스킬의 실행 래퍼는 별도로 npm 캐시를 사용합니다. 같은 버전을 지정하려면 `export HYPERFRAMES_STANDALONE_CLI_VERSION=0.10.58`을 설정합니다. 오프라인에서 필요한 패키지나 Registry 자료가 없으면 Remotion을 사용합니다.
- **rea-video**로 정밀 분석할 때는 [설치 안내](.agents/skills/rea-video/references/setup.md)에 따라 CLI를 별도로 준비합니다. CLI 없이도 기존 관찰 도구로 분석할 수 있습니다.

[설치 기록](skills-lock.json)은 원본 스킬의 출처와 버전을 가리킵니다. 저장소에는 [Shotcraft 효과 카드](.agents/skills/video-shotcraft/references/shots/)와 카탈로그, B-1 예시인 `type-rhythm-sync`의 TSX 소스와 공통 구성 요소를 포함합니다. 다른 카드의 구현 소스와 독립 작업대는 필요할 때 설치 기록에 적힌 버전에서 별도로 준비하세요. 외부 테스트 코드와 데모 영상·음원은 제외했습니다.

원본을 미리 보려면 `SOURCE=02.MP4 npm --prefix remotion run studio`를 실행합니다. `SOURCE`를 생략하면 번호가 가장 작은 원본을 엽니다.

한국어 대화가 필요한 경우 Metal과 `mlx-community/whisper-large-v3-mlx` 모델의 로컬 캐시를 준비합니다. 모델 가중치는 `uv sync`로 설치되지 않습니다.

## 결과물 확인

사용자가 완성된 영상을 직접 보고 들으며 투명 그래픽의 가장자리, 원음과 손동작의 동기화, 프레임률이 달라지는 구간의 움직임을 확인합니다. 이 프로젝트에서는 검증·테스트 코드를 작성하거나 실행하지 않습니다.

[첫 편집본 점검 기준](docs/visual-direction.md#첫-편집본을-볼-때) · [특수 그래픽 적용 범위](style/OVERLAYS.md)
