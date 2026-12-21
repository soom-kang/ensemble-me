![Ensemble Me — 더블베이스, 드럼, 기타, 피아노가 함께 연주하는 재즈 음반 표지](docs/ensemble-me.png)

# Ensemble Me

Ensemble Me는 고정 카메라 한 대로 촬영한 재즈 합주를 원음과 연주 속도를 유지하며 편집하는 작업 공간입니다. Orca에서 전역 스킬 `/ensemble-flow`로 제작을 시작합니다.

## 제작 가이드

- [제작 흐름과 모델 배정](docs/workflow.md)에서 분석부터 납품까지 단계별 담당 모델, Effort, 산출물과 재검수 조건을 확인하세요.
- [모델별 역할과 스킬 활용법](docs/models-and-skills.md)에서는 같은 합주 장면을 두고 각 세션이 어떤 스킬을 왜 선택하는지 설명합니다.
- [영상 연출과 스타일](docs/visual-direction.md)에서는 연주자의 눈맞춤과 악기의 응답에 맞춰 구도, 색감, 자막을 정하는 방법을 소개합니다.

## 새 합주 영상 편집하기

1. Orca에서 이 프로젝트를 열고 `input/`에 촬영 순서대로 `01.MP4`, `02.MP4`처럼 번호를 붙인 원본을 넣습니다. 확장자는 대소문자를 구분하지 않습니다.
2. `references/`에 제작 프롬프트에서 지정한 영상을 넣습니다. 촬영분마다 달라지는 연주자 이름, 크레딧, 원하는 연출은 프롬프트에 적습니다.
3. 프로젝트 루트의 Codex 세션에서 아래 형식으로 제작 요청을 입력합니다. 한 번의 제작 작업을 **Run**이라고 부릅니다.

```text
/ensemble-flow

[기존 영상 제작 프롬프트 전문]
```

완성된 영상 `master.mp4`와 YouTube 설명란에 넣을 곡별 시작 시각 `chapters.txt`는 `output/ensemble-flow/<run-id>/`에 저장합니다. 영상과 작업 기록은 로컬에 보관하며 YouTube에 자동으로 게시하지 않습니다.

작업을 이어가려면 기존 Run ID를 알려 주세요. `work/ensemble-flow/<run-id>/`에 보관한 기록과 편집본을 사용합니다.

## 새 Mac에서 환경 준비하기

전역 스킬은 이 저장소와 별도로 설치합니다. `~/.agents/skills/ensemble-flow/SKILL.md`와 Orca의 `orca-cli`, `orchestration` 가이드, 각 세션에서 쓸 모델에 접근할 수 있어야 합니다. Apple Silicon Mac에서 FFmpeg와 FFprobe, uv, Node.js와 npm을 준비한 뒤 프로젝트 루트에서 실행합니다.

```sh
uv sync --locked
npm --prefix remotion ci
mkdir -p input references
```

세션별 작업 지침과 렌더링 명령은 [AGENTS.md](AGENTS.md)에 있습니다. 저장소에 포함된 [프로젝트 스킬](.agents/skills/)의 설치 출처는 [skills-lock.json](skills-lock.json)에서 확인할 수 있습니다.

원본을 미리 보려면 `SOURCE=02.MP4 npm --prefix remotion run studio`를 실행합니다. `SOURCE`를 생략하면 번호가 가장 작은 원본을 엽니다.

한국어 대화가 필요한 경우 Metal과 `mlx-community/whisper-large-v3-mlx` 모델의 로컬 캐시를 준비합니다. 모델 가중치는 `uv sync`로 설치되지 않습니다.

## 결과물 확인

사용자가 완성된 영상을 직접 보고 들으며 투명 그래픽의 가장자리, 원음과 손동작의 동기화, 프레임률이 달라지는 구간의 움직임을 확인합니다. 이 프로젝트에서는 검증·테스트 코드를 작성하거나 실행하지 않습니다.

[첫 편집본 점검 기준](docs/visual-direction.md#첫-편집본을-볼-때) · [특수 그래픽 적용 범위](style/OVERLAYS.md)
