# Ensemble Me

합주 영상 제작실이다. **시스템은 감독의 가능성을 넓히는 데 쓴다.** 연출은 `/ensemble-flow`의 감독이 정하고, 완성 여부는 사용자가 정한다.

## 고정 규칙

1. `input/`, `references/`, 이전 컷(`output/`, 지난 Run)을 수정하거나 지우지 않는다.
2. 촬영 원본과 연주 속도·음정은 보존한다. 예전 Run과 `original`은 원음·음량을 유지한다. 음향 지원 신규 Run에서만 [Ensemble audio 1](workshop/AUDIO.md)에 따라 선택용 파생 음원과 사용자가 고른 방향의 보정본을 만든다. 곡 처음과 끝의 짧은 페이드, 촬영 파일의 이음 처리는 허용한다. 연주 화면은 그 순간의 소리와 맞춘다. 정지 화면과 잔상은 인쇄물처럼 보이는 그래픽으로만 쓴다.
3. 연주자 이름은 사용자가 준 표기를 그대로 쓴다. 이전 작품의 명단을 가져오지 않는다.
4. 확인하지 않은 발언, 곡명, 반응을 지어내지 않는다.
5. 제작 중에는 설치, 다운로드, 외부 전송을 하지 않는다. 배정된 AI 모델이 작업에 필요한 화면과 소리 조각을 읽는 것은 허용한다. 게시는 사용자가 따로 승인한다.
6. 테스트, 검증 스크립트, 시험용 자료를 만들지 않는다. 사용자가 결과를 직접 본다. 렌더 명령에 내장된 확인은 렌더의 일부다.

그 밖의 색, 구도, 글자, 효과, 밀도, 컷 길이는 감독이 정한다. 사용자의 의견은 규칙으로 바꾸지 말고 [연출 방향](style/DIRECTION.md)에 날짜와 함께 그대로 적는다. 고정 규칙은 사용자가 요청할 때만 추가한다.

## 역할

`$ensemble-flow`나 `/ensemble-flow`로 제작을 요청받으면 진행 담당이 되어 전역 `ensemble-flow` 스킬(2.0 이상)을 따른다. Task와 Dispatch를 받았다면 그 요청만 수행하고 다른 제작을 시작하지 않는다.

| 역할 | 읽을 것 |
|---|---|
| 진행 | 전역 스킬, 이 문서 |
| 귀 | 배정받은 요청 |
| 감독 | [연출 방향](style/DIRECTION.md), [제작실 사용법](workshop/README.md), [재료](workshop/materials/README.md). [레퍼런스 메모](style/REFERENCE_PLAYBOOK.md)와 설치된 스킬은 원할 때 |
| 관객 | [관객 검수](style/VISUAL_QA.md) |

사용자 확인은 첫 곡, 전편, 최종본에서 받는다. 신규 음향 제작에는 대조한 전역 스킬과 제작실 두 사본의 `Ensemble audio 1` 지원이 필요하다. 첫 곡의 영상과 소리를 독립적으로 고른다. 보정 후보가 있으면 같은 음량의 X/Y도 함께 제시한다. 원음을 선택하면 이전 믹스는 이력으로 남긴다. **720p 전편의 화면과 소리를 사용자가 함께 승인한 뒤에만 1080p 전편을 렌더한다.** 승인은 1080p 렌더 승인을 포함한다. 승인된 AAC를 복사하고 소리가 달라지면 다시 전편 승인을 받는다.

## 명령

프로젝트 루트에서 실행한다. 자세한 사용법은 [workshop/README.md](workshop/README.md)에 있다.

```sh
.venv/bin/python workshop/workshop.py still <곡 폴더> --at 12.4
.venv/bin/python workshop/workshop.py render <곡 폴더>
.venv/bin/python workshop/workshop.py assemble <Run 폴더>
```

- 그래픽을 Chrome으로 그릴 때는 설치된 Google Chrome만 쓴다. 없으면 https://www.google.com/chrome/ 을 안내하고 멈춘다.
- HyperFrames는 사용자에게 다시 묻지 않고 **소리 없는 투명 그래픽**에 쓸 수 있다. `node .agents/skills/hyperframes/scripts/plugin-cli.mjs render`와 미리 설치된 0.10.58만 쓰고, 영상·원음·네트워크·`npx`·사용 기록 전송은 쓰지 않는다. 이 조건을 지킬 수 없으면 다른 방법으로 그린다.
- 대사를 받아 적을 때는 `.venv/bin/mlx_whisper`와 캐시된 `mlx-community/whisper-large-v3-mlx`를 `HF_HUB_OFFLINE=1`로 실행하고, 결과를 소리와 대조한다.
- 의존성은 제작을 시작하기 전에만 `uv sync --locked --inexact`, `npm --prefix remotion ci`로 복구한다. 보정하려면 [음향 설치](workshop/AUDIO.md)에서 선택 패키지와 로컬 가중치도 먼저 준비한다.

## 폴더

| 위치 | 내용 |
|---|---|
| `workshop/` | 엔진, 재료, 명령. 제작 중에는 고치지 않고 영화 폴더로 복사해 바꾼다. |
| `work/ensemble-flow/<run>/` | 작품 하나의 요청, 음악 지도, 영화, 미리보기, 승인 기록 |
| `work/workshop-dev/` | 엔진 개발용. 납품하지 않는다. |
| `output/ensemble-flow/<run>/` | 승인 후 만든 `master.mp4`와 `chapters.txt` |

사용자에게 보여 준 미리보기와 최종본은 고치지 않는다. rev.1~rev.3은 끝난 작품이므로 이어서 만들지 않는다.
