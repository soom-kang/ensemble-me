# 합주 영상 한 편이 완성되기까지

[English](workflow.md) · **한국어** · [README](README.ko.md) · [모델과 스킬](models-and-skills.ko.md) · [영상 연출과 스타일](visual-direction.ko.md)

고정 카메라로 찍은 합주에서 기타가 연주를 마치고 드럼이 응답합니다. 두 사람의 눈맞춤을 조금 더 보여 줄까요? 드러머의 손으로 바로 옮겨 갈까요? Ensemble Flow에서는 **A가 그 순간을 찾고, B와 C가 각자 연출을 제안합니다. C가 편집하면 D와 E가 처음 보는 관객의 입장에서 확인합니다.**

![요청 시 H가 원본을 분류하고, A의 분석을 바탕으로 B와 C가 독립적으로 연출을 제안합니다. C가 두 안을 통합해 편집한 뒤 D와 E의 검수를 거쳐 납품합니다.](workflow.ko.svg)

[크게 보기](workflow.ko.svg) · [HTML 원본](workflow.ko.html)

## 작업 지침은 어떻게 전달되나요?

[전역 스킬 설치 및 업데이트](README.ko.md#새-mac에서-환경-준비하기) · [아키텍처 그림](architecture.ko.svg)

별도 저장소의 [전역 스킬 원본](https://github.com/soom-kang/ensemble-flow/tree/main/)을 설치하면 C는 설치된 폴더에서 [역할별 지침](https://github.com/soom-kang/ensemble-flow/tree/main/references/)과 [배포 스크립트](https://github.com/soom-kang/ensemble-flow/blob/main/scripts/dispatch.sh)를 찾습니다. 실행 위치는 영상 프로젝트 루트입니다. Run 경로와 현재 프로젝트가 다르면 스크립트가 작업을 보내기 전에 중단합니다.

전역 `ensemble-flow`가 모델과 Effort, 작업 순서를 정합니다. 프로젝트의 [스킬 배정표](../style/SKILL_BINDINGS.md)는 각 역할이 어떤 판단을 내릴 때 어떤 스킬을 읽을지 정합니다. 작업에 필요한 지침과 읽거나 쓸 수 있는 파일을 묶은 문서를 **작업 패킷**이라고 부릅니다.

1. C는 프로젝트 루트에서 세션과 모델을 확인하고 배정표의 `common`과 `coordinator`를 읽습니다. 배정표가 없거나 여덟 구역 중 하나라도 빠지거나 중복되거나 비어 있으면 작업을 멈춥니다.
2. 전역 `scripts/dispatch.sh`는 각 작업 패킷에 공통 제한과 해당 역할의 지침만 덧붙입니다. H는 `ingest`, A는 `analysis`, B는 `opus`를 받습니다.
3. C가 후보본을 확정하면 D와 E는 각각 `creative`와 `editorial` 지침을 받습니다. 두 지침을 모두 불러온 뒤 병렬로 검수를 요청합니다. 두 사람은 같은 후보본에서 살펴볼 구간을 직접 고릅니다.

[스킬 27개의 사용 조건](models-and-skills.ko.md)과 [B-1 그래픽 합성 사례](visual-direction.ko.md#b-1으로-드럼-응답에-짧은-문구-넣기)는 각 가이드에서 확인할 수 있습니다.

## 한 모델이 두 번 등장하는 이유

한 편의 제작 작업을 Run이라고 부릅니다. 아래는 전역 `ensemble-flow`의 배정표입니다. Effort는 각 세션에 지정한 추론 강도입니다. C는 처음부터 납품까지 같은 세션을 유지합니다. H는 대량 분류를 요청할 때만 참여합니다.

| 세션 | 역할 | Orca Agent | Model ID | Effort |
|---|---|---|---|---|
| C | 제작 총괄, 연출, 편집, 납품 | Codex | `gpt-6.3-astra` | `xhigh` |
| H | 대량 촬영분 분류 | Antigravity | `gemini-helium` | `medium` |
| A | 연주와 레퍼런스 분석 | Antigravity | `gemini-4-neon` | `high` |
| B | 이야기 제안과 누락 검토 | Claude | `claude-opus-5-6` | `xhigh` |
| D | 시청 경험 검수 | Claude | `claude-opus-5-6` | `high` |
| E | 타이밍과 구도 검수 | Codex | `gpt-6.3-astra` | `high` |

B와 D는 Opus를, C와 E는 Astra를 씁니다. B는 `xhigh`로 이야기를 제안하고 렌더링 전에 누락을 한 번 짚습니다. D는 `high`로 확정한 편집본의 검수 자료만 봅니다. D와 E는 각각 새 세션에서 같은 편집본을 검토합니다. 연출 의도를 미리 알면 화면에서 놓친 단서를 머릿속으로 채울 수 있기 때문입니다. 두 검수자는 같은 작업 공간을 쓰지만 지시에 따라 연출안과 상대방의 보고서를 열지 않습니다.

이 표는 영상을 만드는 Run에만 적용합니다. 세션이 어떻게 연결되는지는 [시스템 아키텍처](README.ko.md#시스템-아키텍처)에서 확인하세요.

## 단계마다 무엇을 넘기나요?

[제작 요청](README.ko.md#새-합주-영상-편집하기)을 보내면 작업 파일이 `work/ensemble-flow/<run-id>/`에 쌓입니다. 아래 경로는 이 폴더를 기준으로 합니다. 각 세션은 판단에 필요한 스킬만 골라 씁니다.

| 단계 | 담당과 작업 | 대표 스킬과 도구 | 다음 단계에 넘기는 파일 |
|---|---|---|---|
| 01 준비 | C가 원본, 크레딧, 연출 요청과 출력 조건을 정리합니다. | `ensemble-flow`, `orca-cli`, `orchestration` | `brief.md` |
| 01 선택 | H가 연주와 대화의 경계를 표시합니다. 요청했다면 H가 끝난 뒤 A가 시작합니다. | `ffmpeg-skill` | `ingest.tsv` |
| 02 분석 | A가 곡별로 주도 악기, 응답, 시선과 가림을 기록하고 레퍼런스를 확인합니다. | `watch`, `beat-sync-editing`, `music-to-video`, `taste-distillation`, MLX Whisper | `analysis/index.md`, `analysis/S001.tsv` 등, `analysis/references.md` |
| 03 독립 연출 | B가 누구의 반응을 언제 보여 줄지 제안합니다. | `video-editing`, `beat-sync-editing` | `direction/opus.md` |
| 03 독립 연출 | C가 [Manifest](../style/shotcraft-manifest.json)로 카드와 스타일을 찾아 구도와 움직임을 고르고 자신의 안을 저장한 뒤 B의 안을 읽습니다. | `beat-sync-editing`, `remotion-markup`, `video-shotcraft` | `direction/astra.md` |
| 04 통합 | C가 중심 콘셉트를 고르고 채택한 카드·스타일과 구현 파일명, 엔진, 대안을 `origin`에 적습니다. B가 한 번만 검토해 빠진 아이디어를 최대 세 개 짚으면 C가 반영 여부를 기록합니다. | `ensemble-flow` | `direction/edit.tsv`, `direction/objections.md` |
| 04 편집 | C가 화면을 자르고 그래픽과 자막을 얹은 뒤 원음에 맞춥니다. | `ffmpeg-skill`, `remotion-best-practices`, `remotion-markup`, `remotion-captions` | `cut/v01/`의 `candidate.mp4`, `timeline.tsv`, `review.md`, `frames/`, `chapters.txt` |
| 05 독립 검수 | D가 집중이 흐트러지는 지점과 반복 효과를 찾습니다. | 지정된 검수 자료만 사용 | `review/v01/creative.md` |
| 05 독립 검수 | E가 프레이즈 끝, 손과 악기의 가림, 챕터 시작을 확인합니다. | 필요 시 FFprobe로 시각 확인 | `review/v01/editorial.md` |
| 06 납품 | C가 수정한 버전의 영상과 곡 시작 시각을 맞춥니다. | FFmpeg, Remotion, `yt-chapters` | `master.mp4`, `chapters.txt` |

## 후속 요청과 재시도는 어떻게 다른가요?

**후속 요청**은 성공한 작업에 질문을 더하는 절차입니다. C는 해당 역할의 최근 성공한 Dispatch ID로 요청을 보냅니다. 패킷에는 `common`과 `follow`가 붙습니다. B는 제작 요청서와 자신의 제안, 통합 편집표만 보고 누락을 한 번 짚습니다. D와 E는 지정된 수정 구간만 다시 봅니다. 모두 스킬 파일은 열지 않습니다.

**재시도**는 실패가 확인된 작업에만 적용합니다. C는 Run과 작업, 모델, Effort가 일치하고 기존 패킷도 여전히 유효한지 확인합니다. 원인을 해결한 뒤 Orca가 허용할 때 한 번만 같은 작업을 다시 요청합니다. 이미 성공한 작업은 그대로 둡니다.

실행 요청 기록만으로 작업 완료를 판단할 수 없습니다. C는 해당 작업의 `worker_done` 성공을 확인한 뒤 결과를 사용합니다.

## 수정하면 누가 다시 보나요?

C는 두 보고서의 지적을 완성본 시각별로 모읍니다. 예를 들어 드럼의 첫 타격이 잘렸다면 `timeline.tsv`에서 원본 위치를 찾아 확인합니다. 한 사람만 발견해도 근거가 명확하면 고칩니다. 이전 버전은 보존합니다.

- E는 가림, 구도, 움직임, 가독성, 색 연속성, 타이밍, 챕터와 싱크를 확인합니다. D는 호흡, 유머, 반응과 연출 시점을 확인합니다. 영향이 겹치거나 불분명하면 두 사람이 참여합니다.
- C는 매번 직접 확인합니다. 의미와 길이, 배치가 같은 오탈자만 독립 재검수를 생략할 수 있으며 그 사실을 알립니다.

각 렌더링은 `cut/<V>/attempts/<attempt>/`에 보존하고 [한 시도를 확정](../style/VISUAL_QA.md#production-and-lock)한 뒤 검수합니다. C가 작업 미생성 또는 미전송을 입증한 경우에만 전역 지침에 따라 해당 역할이나 키를 한 번 복구합니다(`recover-start`, `recover-follow`). 불명확하면 중단합니다.

기본 수정은 `v03`에서 마칩니다. 중대한 결함이 남으면 후보 파일과 문제를 알리고 마스터 확정을 보류합니다. 확정본은 `output/ensemble-flow/<run-id>/`에 저장합니다. 온라인 게시까지 자동으로 진행하지 않습니다.
