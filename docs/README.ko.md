![재즈 합주 음반 표지](ensemble-me.png)

# Ensemble Me

[English](../README.md) · **한국어** · [Ensemble Flow 설치](#ensemble-flow-설치하기) · [Mac 준비](#mac-준비하기) · [MIT](../LICENSE)

**Ensemble Me는 AI 감독이 고정 카메라로 찍은 재즈 합주를 코믹북 같은 음악 영화로 만드는 제작실입니다.** 카메라와 화면 칸, 글자, 색, 모션그래픽은 감독이 정합니다. 제작실은 떠오른 연출을 바로 시도하고, 보고, 고칠 수 있게 합니다. 촬영 원본과 연주 속도·음정을 보존합니다. 첫 곡에서 원음과 AI 보정본을 들어 보고 화면과 소리를 따로 고를 수 있습니다.

이 문서는 **Ensemble Me 2.2.0 후보판**과 Orca에 설치한 같은 버전의 전역 스킬 [Ensemble Flow](https://github.com/soom-kang/ensemble-flow)를 기준으로 합니다.

**자세한 안내** · [제작 흐름](workflow.ko.md) · [믹싱과 마스터링](guide/10-mixing-mastering.ko.md) · [장면을 만드는 방법](visual-direction.ko.md)

## 영화는 이렇게 만들어집니다

1. **전곡 듣기.** ‘귀’가 모든 곡의 원음을 듣고 주선율과 반주, 서로 주고받는 순간을 음악 지도에 적습니다.
2. **첫 곡의 영상과 소리 선택.** 감독을 정하지 않았다면 같은 소리를 쓴 익명 영상 두 편을 보고, 정했다면 한 편을 봅니다. 소리는 음량을 맞춘 원음과 보정본을 X/Y로 비교하거나 원음 유지를 확인합니다.
3. **720p 전편 제작.** 선택한 감독이 나머지 곡을 만듭니다. 보정을 골랐다면 귀가 곡마다 믹싱하고 제작실이 전편 음량을 맞춥니다. 처음 보는 관객이 조립한 전편을 한 번 점검합니다.
4. **전편의 화면과 소리 승인.** 의견을 주면 해당 부분을 고쳐 새 전편을 보여 줍니다. 화면과 소리를 함께 승인하면 1080p 렌더링을 시작합니다.
5. **최종본 확인.** 제작실이 승인한 AAC를 그대로 복사하고 패킷과 재생 시점을 대조합니다. 완성 여부는 사용자가 정합니다.

### 처음 읽는 Ensemble Me

가상 6인조의 첫 곡, 42초에 들린 짧은 기타 소리를 따라갑니다. 궁금한 편부터 읽어도 됩니다.

**1부 · 제작실과 AI 팀**

1. [여섯 명이 다 보이는데, 왜 주고받는 순간은 놓칠까?](guide/01-purpose.ko.md)
2. [42초의 기타 소리는 어떤 파일을 거쳐 화면이 될까?](guide/02-architecture.ko.md)
3. [AI 넷이 의견을 내면, 결정은 누가 할까?](guide/03-ai-team.ko.md)

**2부 · 음악 분석과 장면 연출**

4. [방금 그 기타, 정말 B가 쳤을까?](guide/04-music-map.ko.md)
5. [트리오가 6인조가 되면 무엇부터 다시 확인할까?](guide/05-ensemble.ko.md)
6. [카메라는 한 대인데, 가까운 화면은 어디서 나올까?](guide/06-workshop.ko.md)
7. [노래하는 A에 머물까, 답하는 기타를 보여 줄까?](guide/07-direction.ko.md)

**3부 · 검수와 완성**

8. [“여기 좀 이상해요” 다음에 무슨 말을 하면 될까?](guide/08-quality.ko.md)
9. [명단 한 장은 어떻게 영상 한 편이 될까?](guide/09-journey.ko.md)
10. [믹싱과 마스터링으로 기타 응답과 반주를 함께 살리려면?](guide/10-mixing-mastering.ko.md)

### 프로젝트 파일

| 위치 | 내용 |
|---|---|
| [AGENTS.md](../AGENTS.md) | 고정 규칙 여섯 가지, 역할, 명령 |
| [style/DIRECTION.md](../style/DIRECTION.md) | 사용자가 원하는 것을 사용자의 말로 적은 글 |
| [workshop/](../workshop/README.md) | 렌더 엔진, 음악 지도, 인물 분리, 미리보기 명령 |
| [workshop/AUDIO.md](../workshop/AUDIO.md) | 음향 설치, 믹스 설정, 청취와 납품 명령 |
| [workshop/materials/](../workshop/materials/README.md) | 글자, 만화, 레트로 그래픽의 출발점 |
| [style/REFERENCE_PLAYBOOK.md](../style/REFERENCE_PLAYBOOK.md) | 레퍼런스 영상에 관한 메모. 원할 때 읽습니다. |
| [style/VISUAL_QA.md](../style/VISUAL_QA.md) | 처음 보는 관객을 위한 한 쪽 안내 |

## Ensemble Flow 설치하기

이미 같은 버전의 2.2.0 후보판이 있다면 그대로 두고 아래에서 두 사본을 대조하세요. 공개 버전을 설치하려면 Git과 Node.js(npm, npx 포함)를 준비하고 제작 전에 다음 명령을 실행합니다. 기존 설치본을 교체할 때는 진행 중인 Run을 모두 마치고 `~/.agents/skills/ensemble-flow/`를 먼저 백업하세요.

```sh
npx skills add soom-kang/ensemble-flow -g -a codex
```

설치 여부를 물으면 **Yes**를 선택하세요. 현재 계정의 모든 프로젝트에서 Codex로 사용할 수 있습니다. 선택 사항인 `find-skills`는 설치하지 않아도 됩니다. `npx skills list -g -a codex`를 실행해 목록에 `ensemble-flow`가 있는지 확인하세요. 업데이트와 문제 해결 방법은 [설치 가이드](https://github.com/soom-kang/ensemble-flow/blob/main/docs/setup.ko.md)에 있습니다.

공개 설치 명령은 배포된 버전을 가져옵니다. 스킬과 프로젝트는 따로 업데이트됩니다. [Mac 준비](#mac-준비하기)를 마친 뒤 **영상 프로젝트 루트**에서 확인하세요.

```sh
bash "$HOME/.agents/skills/ensemble-flow/scripts/dispatch.sh" --identity
.venv/bin/python workshop/workshop.py audio --help
```

이번 후보판은 두 버전이 모두 `2.2.0`이어야 합니다. 설치한 스킬의 `SKILL.md`와 프로젝트의 [workshop/README.md](../workshop/README.md)에서 `Ensemble format 2`와 `Ensemble audio 1`을, 명령 출력에서 음향 지원 표기를 확인하세요. 명령이 없거나 표기가 다르면 새 Run을 시작하기 전에 두 사본을 맞춥니다. 이전 Run은 시작할 때의 버전으로 마칩니다.

## 영화 시작하기

1. Orca에서 이 프로젝트를 엽니다. 녹화 파일을 촬영 순서대로 `01.MP4`, `02.MP4`처럼 `input/`에 넣고, 레퍼런스 영상은 `references/`에 넣습니다.
2. 프로젝트 루트에서 Codex `gpt-6.3-astra`를 `xhigh`로 시작하고 연주자별 이름과 담당 악기를 알려 줍니다.

```text
$ensemble-flow 오늘 합주를 편집해줘. A가 보컬과 기타, B가 기타, GUEST가 알토 색소폰을 맡았어.
```

평소 말하듯 적으면 됩니다. 한 사람이 여러 악기를 맡아도 되고, 여러 사람이 같은 악기를 맡아도 됩니다. 이름과 악기는 `GUEST`까지 적어 준 표기 그대로 씁니다. 곡별로 빠지거나 교대한 사람을 알고 있으면 함께 적어 주세요. 이름이나 악기, 곡별 참여자가 불분명하면 진행 담당이 해당 내용을 확인합니다.

완성된 `master.mp4`와 `chapters.txt`는 `output/ensemble-flow/<run-id>/`에 저장됩니다. 다시 납품할 때는 새 `rNN/` 하위 폴더에 저장합니다. 자동으로 게시하지 않습니다. 이어서 작업하려면 처음 시작한 세션에 Run ID를 알려 주세요.

## Mac 준비하기

제작실은 Apple Silicon에서 실행합니다. 다음 도구가 필요합니다.

- Xcode command line tools
- 개발용 파일이 포함된 FFmpeg(Homebrew `ffmpeg-full`)와 `pkg-config`, librsvg, cairo
- Python 3.12와 uv
- Node.js와 npm
- 설치된 [Google Chrome](https://www.google.com/chrome/)

macOS 26.7과 FFmpeg 9.1에서 만들고 사용했습니다. 다른 버전에서는 실행해 보지 않았습니다.

```sh
git clone https://github.com/soom-kang/ensemble-me.git
cd ensemble-me
uv sync --locked --inexact
npm --prefix remotion ci
mkdir -p input references
```

보정하려면 제작 전 [음향 설치와 청취 절차](../workshop/AUDIO.md)에 따라 `audio` 의존성과 Demucs 모델을 준비하세요. Studio에서 참조 비교를 할 때만 `reference`도 추가합니다. 원음만 쓸 때는 선택 의존성과 분리 가중치를 생략할 수 있습니다.

아직 전역 스킬을 설치하지 않았다면 [Ensemble Flow 설치하기](#ensemble-flow-설치하기)를 따라 하세요. 제작 중에는 도구를 설치하지 않습니다.

**선택 도구** · 한국어 대사를 받아 적으려면 캐시된 `mlx-community/whisper-large-v3-mlx` 모델이 필요합니다. HyperFrames 0.10.58로 소리 없는 투명 그래픽을 그릴 수 있습니다. [함께 들어 있는 스킬](../.agents/skills/)은 감독이 필요할 때 골라 씁니다.

`input/`, `references/`, `work/`, `output/`은 Git에 포함되지 않습니다. 다른 Mac으로 옮길 때 따로 복사하세요.

## 이전 버전과 설계 기록

v1.1.3의 안내와 도식은 [v1.1.3 태그](https://github.com/soom-kang/ensemble-me/tree/v1.1.3/docs)에 있습니다. 구조를 바꾼 이유는 [설계](superpowers/specs/2026-12-22-ensemble-workshop-design.md)와 [계획](superpowers/plans/2026-12-22-ensemble-workshop.md)에, 그 전의 기록은 [reviews/](reviews/)와 [superpowers/](superpowers/)에 있습니다. 기록은 당시의 판단이며 지금의 작업 지침이 아닙니다.

## 라이선스

Ensemble Me 자체 코드와 문서에는 [MIT 라이선스](../LICENSE)를 적용합니다. 외부 스킬과 의존성, 미디어에는 각각의 조건이 적용됩니다. [스킬 출처](../skills-lock.json), [FFmpeg 스킬 라이선스](../.agents/skills/ffmpeg-skill/LICENSE), [Shotcraft 라이선스](../.agents/skills/video-shotcraft/LICENSE)와 [저작자 표시](../.agents/skills/video-shotcraft/references/shots/ATTRIBUTION.md)를 확인하세요.

[OpenMontage](https://github.com/OpenMontageInc/OpenMontage)에서 가져온 참고 원문에는 [원본 라이선스](https://github.com/OpenMontageInc/OpenMontage/blob/main/LICENSE)가 적용됩니다. 원문은 다음 스킬 다섯 개에 들어 있습니다: [animation-pipeline](../.agents/skills/openmontage-animation-pipeline/SKILL.md), [cinematic](../.agents/skills/openmontage-cinematic/SKILL.md), [color-grading](../.agents/skills/openmontage-color-grading/SKILL.md), [enhancement-strategy](../.agents/skills/openmontage-enhancement-strategy/SKILL.md), [video-editing](../.agents/skills/openmontage-video-editing/SKILL.md).
