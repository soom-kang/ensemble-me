# 합주 영상 한 편이 완성되기까지

[README](../README.md) · [모델과 스킬](models-and-skills.md) · [영상 연출과 스타일](visual-direction.md)

고정 카메라로 찍은 합주에서 기타가 연주를 마치고 드럼이 응답합니다. 두 사람의 눈맞춤을 조금 더 보여 줄까요? 드러머의 손으로 바로 옮겨 갈까요? Ensemble Flow에서는 **A가 그 순간을 찾고, B와 C가 각자 연출을 제안합니다. C가 편집하면 D와 E가 처음 보는 관객의 입장에서 확인합니다.**

![요청 시 H가 원본을 분류하고, A의 분석을 바탕으로 B와 C가 독립적으로 연출을 제안합니다. C가 두 안을 통합해 편집한 뒤 D와 E의 검수를 거쳐 납품합니다.](workflow.svg)

[크게 보기](workflow.svg) · [HTML 원본](workflow.html)

## B-1에서 달라지는 작업

**C는 Remotion으로 기본 화면을 만들고, 복잡한 글자 움직임이나 특수 효과에만 HyperFrames를 선택합니다.** B-1은 그래픽을 합성하는 방식의 이름입니다. 연출을 맡은 세션 B와는 구분합니다.

1. A는 기존 분석으로 설명하기 어려운 레퍼런스 장면을 골라 `rea-video`로 전환과 그래픽을 살핍니다. 도구를 쓸 수 없으면 직접 확인한 범위만 기록합니다.
2. B는 반응을 보여 줄 순간과 화면을 비워 둘 구간을 제안합니다. C는 `video-shotcraft`의 개별 카드와 데모를 참고해 독립적으로 구도를 정합니다.
3. C는 두 안을 합치고 `direction/edit.tsv`의 `origin`에 음악적 계기, 효과 출처, 엔진과 대안을 남깁니다. 필요하면 `hyperframes-registry`의 로컬 캐시에서 효과를 찾습니다.
4. C는 색보정한 화면에 무음 투명 레이어를 얹습니다. HyperFrames에는 원본 영상과 음원을 넘기지 않습니다. 레이어를 쓸 수 없다면 Remotion으로 전환하고 변경 사항을 알립니다.
5. C는 `remotion-studio`로 미리 보고 `remotion-render`로 화면을 출력합니다. FFmpeg로 원음을 결합한 뒤 D와 E에게 같은 후보본을 전달합니다.

D와 E의 독립 검수 후 C는 사용한 엔진과 효과가 나온 재생 시각을 사용자에게 전달합니다. **사용자가 완성본을 직접 확인하고 별도로 승인할 때까지 장면 전체의 엔진을 고르는 B-2는 보류합니다.** [B-1 합성 기준](../style/OVERLAYS.md)

## OpenMontage 스킬은 언제 쓰나요?

B와 C는 A가 찾은 같은 연주 장면을 보고 각자 연출안을 만듭니다. **B는 누구의 반응을 남길지, C는 그 반응을 어떻게 보여 줄지 정합니다.** 두 안을 합친 뒤에는 C가 컷의 경계와 그래픽의 움직임, 색감을 결정합니다.

| 단계 | 담당 | 사용하는 스킬과 기록할 내용 |
|---|---|---|
| 03 이야기 제안 | B · Opus | `openmontage-cinematic`으로 주목할 반응을 고릅니다. `openmontage-video-editing`으로 남길 쉼을, `openmontage-enhancement-strategy`로 글자를 띄우지 않을 순간을 정해 `opus.md`에 적습니다. |
| 03 구도 제안 | C · Astra | `openmontage-cinematic`으로 시선의 이동을 설계하고 `openmontage-enhancement-strategy`로 손과 얼굴을 피할 위치를 정합니다. `astra.md`를 저장한 뒤 B의 제안을 읽습니다. |
| 04 통합 편집 | C · Astra | `openmontage-video-editing`으로 컷 경계를 정하고 `openmontage-animation-pipeline`으로 효과의 시각과 엔진을 고릅니다. `openmontage-color-grading`으로 화면을 보정한 뒤 그래픽을 합성합니다. 선택한 이유는 `edit.tsv`에 남깁니다. |

D와 E는 [다섯 스킬의 연출 지침](models-and-skills.md#openmontage-기반-프로젝트-스킬-5개)을 전달받지 않습니다. 두 사람은 같은 후보본을 보고 각자 발견한 문제를 완성본 시각과 함께 기록합니다.

## 한 모델이 두 번 등장하는 이유

한 편의 제작 작업을 Run이라고 부릅니다. 아래는 전역 `ensemble-flow` v0.1.0의 배정표입니다. Effort는 각 세션에 지정한 추론 강도입니다. C는 처음부터 납품까지 같은 세션을 유지합니다. H는 대량 분류를 요청할 때만 참여합니다.

| 세션 | 역할 | Orca Agent | Model ID | Effort |
|---|---|---|---|---|
| C | 제작 총괄, 연출, 편집, 납품 | Codex | `gpt-6.3-astra` | `xhigh` |
| H | 대량 촬영분 분류 | Antigravity | `gemini-helium` | `medium` |
| A | 연주와 레퍼런스 분석 | Antigravity | `gemini-4-neon` | `high` |
| B | 이야기 제안과 누락 검토 | Claude | `claude-opus-5-5` | `xhigh` |
| D | 시청 경험 검수 | Claude | `claude-opus-5-5` | `high` |
| E | 타이밍과 구도 검수 | Codex | `gpt-6.3-astra` | `high` |

B와 D는 Opus를, C와 E는 Astra를 씁니다. D와 E는 각각 새 세션에서 같은 편집본을 검토합니다. 연출 의도를 미리 알면 화면에서 놓친 단서를 머릿속으로 채울 수 있기 때문입니다. 두 검수자는 같은 작업 공간을 쓰지만 지시에 따라 연출안과 상대방의 보고서를 열지 않습니다.

## 단계마다 무엇을 넘기나요?

[제작 요청](../README.md#새-합주-영상-편집하기)을 보내면 작업 파일이 `work/ensemble-flow/<run-id>/`에 쌓입니다. 아래 경로는 이 폴더를 기준으로 합니다. 각 세션은 판단에 필요한 스킬만 골라 씁니다.

| 단계 | 담당과 작업 | 스킬과 도구 | 다음 단계에 넘기는 파일 |
|---|---|---|---|
| 01 준비 | C가 원본, 크레딧, 연출 요청과 출력 조건을 정리합니다. | `ensemble-flow`, `orca-cli`, `orchestration` | `brief.md` |
| 01 선택 | H가 연주와 대화의 경계를 표시합니다. 요청했다면 H가 끝난 뒤 A가 시작합니다. | `ffmpeg-skill`, `watch` | `ingest.tsv` |
| 02 분석 | A가 곡별로 주도 악기, 응답, 시선과 가림을 기록하고 레퍼런스를 확인합니다. | `watch`, `beat-sync-editing`, `music-to-video`, `taste-distillation`, MLX Whisper | `analysis/index.md`, `analysis/S001.tsv` 등, `analysis/references.md` |
| 03 독립 연출 | B가 누구의 반응을 언제 보여 줄지 제안합니다. | `video-editing`, `beat-sync-editing` | `direction/opus.md` |
| 03 독립 연출 | C가 구도와 움직임을 정하고 자신의 안을 저장한 뒤 B의 안을 읽습니다. | `beat-sync-editing`, `remotion-markup` | `direction/astra.md` |
| 04 통합 | C가 중심 콘셉트를 고릅니다. B가 한 번만 검토해 빠진 아이디어를 최대 세 개 짚으면 C가 반영 여부를 기록합니다. | `ensemble-flow` | `direction/edit.tsv`, `direction/objections.md` |
| 04 편집 | C가 화면을 자르고 그래픽과 자막을 얹은 뒤 원음에 맞춥니다. | `ffmpeg-skill`, `remotion-best-practices`, `remotion-markup`, `remotion-captions` | `cut/v01/`의 `candidate.mp4`, `timeline.tsv`, `review.md`, `frames/`, `chapters.txt` |
| 05 독립 검수 | D가 집중이 흐트러지는 지점과 반복 효과를 찾습니다. | `video-editing` | `review/v01/creative.md` |
| 05 독립 검수 | E가 프레이즈 끝, 손과 악기의 가림, 챕터 시작을 확인합니다. | `beat-sync-editing`, `ffmpeg-skill` | `review/v01/editorial.md` |
| 06 납품 | C가 수정한 버전의 영상과 곡 시작 시각을 맞춥니다. | FFmpeg, Remotion, `yt-chapters` | `master.mp4`, `chapters.txt` |

## 수정하면 누가 다시 보나요?

C는 두 보고서의 지적을 완성본 시각별로 모읍니다. 예를 들어 드럼의 첫 타격이 잘렸다면 `timeline.tsv`에서 원본 위치를 찾아 확인합니다. 한 사람만 발견해도 근거가 명확하면 고칩니다. 이전 버전은 보존합니다.

- 타임라인이나 음악과 컷의 관계가 달라졌다면 E가 해당 구간을 다시 확인합니다.
- 같은 수정이 장면의 호흡이나 반응을 드러내는 시점에도 영향을 주면 D도 참여합니다.
- 둘 다 그대로라면 재검수를 생략할 수 있습니다. C는 납품할 때 생략한 범위를 알립니다.

기본 수정은 `v03`에서 마칩니다. 중대한 결함이 남으면 후보 파일과 문제를 알리고 마스터 확정을 보류합니다. 확정본은 `output/ensemble-flow/<run-id>/`에 저장합니다. 온라인 게시까지 자동으로 진행하지 않습니다.
