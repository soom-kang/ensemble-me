# 특수 그래픽을 합성하는 기준

B-1과 B-2는 렌더링 범위를 나타낸다. 연출 세션 B와는 별개다. [독립 리뷰](../docs/reviews/b1-cold-review.md)는 초안의 이해 가능성을 평가했다. 아래 기준은 그 지적을 반영한 개정안이다.

## B-1 · 투명 레이어만 허용

C가 컷과 원음, 최종 타임라인을 관리한다. Remotion을 기본으로 사용한다. 복잡한 글자 움직임이나 특수 오버레이에 한해 HyperFrames의 로컬 HTML 장면을 검토한다. 같은 효과를 두 번 합성하지 않는다.

1. H(Gemini Helium)는 요청 시 원본만 분류한다. A(Gemini 4 Neon)는 [캐시 조건](REFERENCE_PLAYBOOK.md)을 충족하지 못할 때 허용된 레퍼런스의 샷과 레이어를 조사한다. 로컬 rea-video 역분석 도구를 쓸 수 있으면 결과를 직접 프레임과 대조한다. 없으면 watch와 taste-distillation으로 확인한 범위만 analysis/references.md에 남긴다. 재제작과 외부 VLM은 사용하지 않는다.
2. B(Opus)는 반응을 보여 줄 순간과 비울 구간을 정한다. C(Astra)는 독립적으로 구도와 움직임을 정한다. video-shotcraft에서는 [Manifest](shotcraft-manifest.json)에서 카드와 스타일을 함께 찾아 선택한 구현과 관련 파일만, hyperframes-registry에서는 캐시된 효과 정보만 참고한다. 전체 홍보 영상 제작 절차를 시작하지 않는다.
3. C가 direction/edit.tsv의 origin에 음악 단서, 효과 출처, 엔진, 대안과 선택 이유를 적고 B가 누락을 한 번 확인한다. 화면 분할은 같은 시각의 원본을 사용한다. 예를 들어 드럼 응답에는 type-rhythm-sync의 글자 굵기 변화를 참고하되 실제 타격 시각을 쓴다.
4. C는 remotion-studio로 미리 보고 remotion-render로 구간 직전·시작·최대 변화·끝·직후를 확인한다. 기존 Remotion 설정을 유지한다. Blue Jazz 색보정 후 그래픽을 합성한다. media-use는 허가된 로컬 처리에 한정하며 LUT를 중복 적용하지 않는다.
5. C가 원음과 최종 화면을 결합하고 [자체 점검](VISUAL_QA.md)을 마친다. D(Opus)는 시선과 밀도, E(Astra)는 가림과 동기화를 각각 고정된 후보본으로 검수한다. 검수자에게 연출안이나 이 문서를 넘기지 않는다.

OpenMontage에서 선별한 원칙은 아래와 같다. 원문 파일이나 OpenMontage 설치 없이 적용한다.

| 참고 문서 | 적용 기준 |
|---|---|
| cinematic.md | B와 C는 감정 표현을 시선, 크롭, 유지할 프레이즈로 구체화한다. |
| video-editing.md | B는 대화와 음악적 쉼을 구분한다. 무음 길이로 연주를 자르지 않는다. |
| enhancement-strategy.md | B와 C는 시선을 방해하는 반복을 줄인다. 손과 얼굴을 피해 배치한다. |
| animation-pipeline.md | C는 등장 간격과 감속을 실제 연주 시각에 맞춘다. 전체를 30fps로 바꾸지 않는다. |
| color-grading.md | C는 보정 전후의 피부와 금관, 암부를 비교하고 합성한 글자의 대비를 확인한다. |

## 엔진 사이의 전달 규칙

HyperFrames 0.10.58은 [프로젝트 실행기](../.agents/skills/hyperframes/scripts/plugin-cli.mjs)를 통해 Bun 전역 설치본, npm 전역 설치본 순으로 찾는다. 실행기는 render만 허용하며 자동 업데이트 확인과 사용 기록 전송을 끈다. 네트워크 격리는 별도로 확보한다.

HyperFrames에는 로컬 그래픽 코드와 허용된 글꼴, 상대 시각만 제공한다. 영상과 음원, 외부 통신, 사용 기록 전송, 자동 설치, 별도 작업 배정은 제외한다. 실행 환경이 없거나 이 조건을 확보할 수 없으면 기존 Remotion으로 전환한다.

C는 현재 시도의 `renders/` 아래 새 폴더에 출력한다. 최종 화면과 같은 크기의 straight alpha RGBA PNG를 0부터 연속 번호로 정렬한다. RGB는 투명도를 곱하기 전의 색이다. 시간 원점은 레이어 시작이다. 출력 이름이 다르면 원본을 유지한 채 번호순으로 대응시킨다. 무음 레이어의 fps는 양의 유리수다.

[overlay.py](overlay.py)의 Layer에 파일 목록, 화면 크기, 시작·종료 초, fps를 전달한다. 시각은 Fraction을 사용한다. 최종 화면의 각 표시 시각 t에 대해 [start, end) 안에서만 floor((t-start) × fps) 번호를 사용한다. 원본과 동일한 시각의 화면에 합성하고 PTS를 유지한다. 레이어를 사용할 수 없으면 Remotion으로 전환하고 변경 사항을 알린다.

## B-2 · 장면별 엔진 선택

사용자가 B-1 영상에서 투명 그래픽의 배경과 가장자리, 실제 연주와 원음의 일치, 프레임률 전환 전후의 움직임을 직접 확인한다. C는 해당 장면의 재생 시각과 사용한 엔진을 전달한다. 검증 코드나 시험 영상을 만들지 않는다.

사용자가 결과를 확인하고 확장을 명시적으로 승인할 때까지 B-2는 보류한다. 확장 후에도 원음과 시간표는 C가 관리한다. 실사 프레임을 새 엔진에 제공하려면 범위를 정해 별도 허가를 받는다.

## 시도별 합성

새 제작에서는 [시도별 보정과 확정 절차](VISUAL_QA.md#production-and-lock)를 따른다. 원본을 한 번 보정하고 crop과 split을 적용한 뒤 그래픽을 얹는다. B-1에서 별도 합성할 때는 같은 보정 화면을 BT.709 제한 범위에서 RGB로 변환하고 실제 표시 시각(초, Fraction)과 함께 Layer.composite(base, pts)에 전달한다. 같은 레이어를 Remotion과 외부 합성에서 중복 적용하지 않는다. B-2는 사용자의 직접 시청과 명시적 승인 후에만 허용한다.
