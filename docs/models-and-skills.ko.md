# 어떤 순간에 어떤 스킬을 쓰나요?

[English](models-and-skills.md) · **한국어** · [README](README.ko.md) · [제작 순서와 모델 배정표](workflow.ko.md) · [영상 연출과 스타일](visual-direction.ko.md)

드럼이 기타의 마지막 프레이즈에 답합니다. 눈맞춤이 있었는지 확인하려면 화면을 보고, 어디서 구도를 바꿀지 정하려면 소리를 들어야 합니다. **같은 장면을 다뤄도 세션마다 확인할 질문이 다릅니다.** 아래는 이 장면을 편집한다고 가정한 예입니다.

![Gemini가 연주 단서를 찾고 Opus와 Astra가 각각 이야기와 화면을 설계합니다. 새 세션은 같은 장면을 감상 흐름과 편집 정확성의 관점에서 검수합니다.](models-and-skills.ko.svg)

[크게 보기](models-and-skills.ko.svg) · [HTML 원본](models-and-skills.ko.html)

## 역할별로 어떤 지침을 받나요?

[배정표](../style/SKILL_BINDINGS.md)에 등록된 스킬은 27개입니다. 같은 스킬을 여러 단계에서 쓸 수 있습니다. 아래 숫자는 각 단계에서 선택할 수 있는 스킬 수입니다. 실제로 열어 본 횟수는 작업 패킷만으로 알 수 없습니다.

| 세션 | 모델 | Effort | 배정 구역 | 스킬 수 |
|---|---|---|---|---:|
| H · 요청 시 분류 | Gemini Helium | medium | `ingest` | 1 |
| A · 분석 | Gemini 4 Neon | high | `analysis` | 6 |
| B · 이야기 제안 | Claude Opus 5.5 | xhigh | `opus` | 5 |
| C · 구도 제안 | GPT-6.3 Astra | xhigh | `coordinator` | 5 |
| C · 통합부터 납품까지 | GPT-6.3 Astra | xhigh | `coordinator` | 18 |
| D · 시청 경험 검수 | Claude Opus 5.5 | high | `creative` | 0 |
| E · 타이밍과 구도 검수 | GPT-6.3 Astra | high | `editorial` | 0 |

H는 `probe.py`가 화면에 출력한 원본 정보만 읽고 분류 결과를 `ingest.tsv`에 씁니다. 경계가 모호하면 A에게 넘깁니다. A는 `watch --engine local --no-whisper`로 화면을 살피고 중간 파일을 `analysis/evidence/<method>/`에만 저장합니다. 저장 위치를 제한할 수 없다면 로컬 재생으로 확인한 범위만 기록합니다.

## 여섯 세션의 판단 기준

| 세션과 모델 | 이 장면에서 확인할 질문 | 판단이 바꾸는 것 |
|---|---|---|
| H · Gemini Helium | 촬영 파일이 바뀌는 곳에서 연주가 이어지나요? | 대량 분류를 요청했다면 경계가 불확실한 구간을 표시해 A가 확인하도록 합니다. |
| A · Gemini 4 Neon | 기타가 고개를 돌린 때와 드럼이 응답한 때는 언제인가요? | 두 시점을 따로 기록합니다. 소리를 확인할 수 없다면 동작만 보고 첫 타격을 확정하지 않습니다. |
| B · Claude Opus 5.5 | 드러머의 반응을 먼저 보여 주면 다음 소리가 더 기다려질까요? | 눈맞춤을 보여 줄 길이와 응답을 드러낼 순간을 제안합니다. 통합 후에는 빠진 아이디어를 짚습니다. |
| C · GPT-6.3 Astra | 한 화면에서 두 사람의 표정과 스틱이 모두 보이나요? | 넓은 화면 유지, 이동, 분할을 비교합니다. 두 제안이 비슷하게 적합하면 이야기에는 B의 의도, 구도와 타이밍에는 C의 제안을 우선합니다. |
| D · Claude Opus 5.5 | 화면이 먼저 움직여 응답의 재미가 줄었나요? | 시선이 자연스럽게 옮겨 가는지, 같은 효과가 반복되는지 완성본 시각과 함께 적습니다. |
| E · GPT-6.3 Astra | 첫 타격이 들릴 때 스틱 끝까지 보이나요? | 음과 동작, 프레이즈 경계, 글자와 손의 겹침을 확인합니다. |

## 작업을 연결하는 전역 스킬 3개

| 스킬 | 특징 | Ensemble Me에서 쓰는 이유 |
|---|---|---|
| `ensemble-flow` | 제작 순서와 세션별 입출력, 재개 규칙을 정합니다. | C가 처음부터 납품까지 같은 Run에서 연출안과 검수 버전을 관리합니다. |
| `orca-cli` | 로컬 Orca 환경과 작업 공간을 명령으로 다룹니다. | 준비 단계에서 C가 선택한 프로젝트와 실행 환경을 확인합니다. |
| `orchestration` | 작업을 별도 세션에 배정하고 질문과 결과를 돌려받습니다. | C가 분석과 검수를 맡기고 해당 작업의 성공을 확인한 뒤 결과를 사용합니다. |

## C가 Shotcraft에서 고르는 효과

[카드별 소스 색인](shotcraft.ko.md#카드별-구현-색인)에서 10개 분류의 카드 124개와 스타일 150개를 찾습니다. 카메라 이동과 화면 분할, 전환, 글자 움직임은 모두 같은 `video-shotcraft` 스킬에 속합니다. C는 [Manifest](../style/shotcraft-manifest.json)에서 카드와 스타일에 해당하는 구현 및 의존 파일만 읽고 B의 독립 제안과 D·E의 검수에는 카드 목록을 전달하지 않습니다.

### 드럼의 응답에 글자를 넣는다면

A가 레퍼런스에서 글자가 굵어졌다가 돌아오는 순간을 찾습니다. B는 이때 글자가 눈맞춤을 방해하지 않을지 판단합니다. C는 `video-shotcraft`의 `type-rhythm-sync` 카드와 TSX 예제를 보고 글자 굵기가 변하는 방식을 참고합니다. 데모의 고정 박자 대신 실제 스틱이 닿는 순간에 맞춥니다.

기존 `PixelCallout`으로 충분하면 C는 Remotion에서 마무리합니다. 여러 글자를 서로 다른 속도로 움직여야 한다면 `hyperframes-registry`에서 후보를 찾고 `hyperframes`로 글자만 렌더링할 수 있습니다. `media-use`는 허용된 로컬 소재 처리에 한해 사용합니다.

## OpenMontage 기반 프로젝트 스킬 5개

프로젝트 스킬은 기존 22개와 OpenMontage 기반 5개를 합쳐 **총 27개**입니다. 전역 스킬 3개 중 [ensemble-flow](https://github.com/soom-kang/ensemble-flow/blob/e815eb69b5d4c738b5df6f5634783007bdbe0c2f/SKILL.md)는 저장소에서 설치하고, `orca-cli`와 `orchestration`은 별도로 준비합니다.

B와 C는 아래 링크에서 합주 영상에 맞춘 `SKILL.md`를 읽습니다. 더 자세한 설명이 필요할 때만 같은 폴더의 `references/`에서 원문을 참고합니다. OpenMontage를 따로 설치할 필요는 없습니다.

| 스킬 | 담당과 적용 시점 | 합주에 적용하는 방법 |
|---|---|---|
| [openmontage-cinematic](../.agents/skills/openmontage-cinematic/SKILL.md) | B·C 연출 제안 | 분위기를 시선의 이동, 구도, 화면을 유지할 프레이즈로 설명합니다. |
| [openmontage-video-editing](../.agents/skills/openmontage-video-editing/SKILL.md) | B 장면 선택·C 컷 편집 | 대화의 군말과 연주 중의 쉼을 구별합니다. 침묵의 길이만으로 자르지 않습니다. |
| [openmontage-enhancement-strategy](../.agents/skills/openmontage-enhancement-strategy/SKILL.md) | B·C 그래픽 배치 | 표정과 손동작이 중요한 구간은 비워 두고 효과의 반복을 줄입니다. |
| [openmontage-animation-pipeline](../.agents/skills/openmontage-animation-pipeline/SKILL.md) | C 모션 구현 | 등장 간격과 감속을 실제 연주 시각에 맞춥니다. |
| [openmontage-color-grading](../.agents/skills/openmontage-color-grading/SKILL.md) | C 색보정 | 피부와 금관, 어두운 악기의 질감을 비교하고 보정 후 글자가 잘 읽히는지 봅니다. |

### 이름이 비슷한 스킬을 고르는 법

- **이야기와 컷** · 기존 `video-editing`으로 곡 전체의 이야기 구조를 잡습니다. 두 연주자 사이의 짧은 침묵을 남길지 결정할 때는 `openmontage-video-editing`을 씁니다.
- **표현과 구현** · `openmontage-animation-pipeline`으로 글자가 움직일 시각과 엔진을 고릅니다. C가 선택한 방식에 따라 Remotion이나 HyperFrames로 구현합니다.
- **보정과 합성** · `openmontage-color-grading`으로 보정 강도를 정합니다. C는 Blue Jazz를 적용한 화면 위에 글자를 얹습니다.

D와 E는 스킬 파일과 연출 자료를 열지 않습니다. D는 관객의 시선이 어디로 향하는지, E는 연주 동작과 화면이 맞는지 독립적으로 살핍니다.

## 기존 영상 제작 스킬 22개

[세션별 선택 기준](../style/SKILL_BINDINGS.md)과 각 스킬의 `SKILL.md`를 대조했습니다. 아래 분류는 현재 로컬 설치와 사용 지침을 보여 줍니다. 다른 Mac에서도 저장소에 포함된 스킬을 사용할 수 있습니다. [환경 준비 안내](README.ko.md#다른-mac에서-스킬-사용하기)에서 별도로 설치할 CLI를 확인하세요. 개별 Run에서 실제로 어떤 스킬을 열었는지는 이 목록만으로 확인할 수 없습니다.

### 제작 단계에 연결된 스킬 10개

| 스킬 | 특징 | 적용 단계와 이유 |
|---|---|---|
| `ffmpeg-skill` | 로컬 영상과 오디오의 구간 추출, 결합, 구도 조절을 안내합니다. | H는 길이를 확인하고 C는 컷과 원음을 맞춥니다. E는 스킬을 열지 않고 필요할 때 FFprobe로 시각을 확인합니다. |
| `watch` | 영상에서 시점별 프레임을 추출해 살펴봅니다. | H가 표시한 불명확한 경계와 연주자의 눈맞춤, 손동작을 A가 확인합니다. 화면만 볼 때는 로컬 모드에서 음성 인식을 끕니다. |
| `beat-sync-editing` | 음악의 강세와 프레이즈에 맞춰 전환을 설계합니다. | A는 주고받는 구간을 찾고 B와 C는 반응을 보여 줄 때를 정합니다. |
| `music-to-video` | 음악을 분석해 영상 배치에 쓸 박자 정보를 얻습니다. | A가 첫 타격의 위치를 좁힐 때 [로컬 분석기](../.agents/skills/music-to-video/scripts/analyze-beatgrid.py)만 씁니다. 재즈의 템포가 흔들리면 실제 연주를 따릅니다. |
| `taste-distillation` | 레퍼런스의 색감과 샷 길이를 측정합니다. | A가 화면을 얼마나 오래 유지할지 비교할 근거가 필요할 때 오프라인으로 씁니다. |
| `video-editing` | 장면 순서와 이야기의 호흡을 설계하고 검토합니다. | B가 반응을 드러낼 순서와 장면을 유지할 길이를 정합니다. |
| `remotion-best-practices` | Remotion 작업별로 필요한 구현 지침을 찾아줍니다. | C가 컷별 화면 구성과 렌더링 방법을 정할 때 참고합니다. |
| `remotion-markup` | 화면 요소와 움직임, 효과를 코드로 구성하는 방법을 다룹니다. | C가 연출을 제안하고 구현할 때 악기 합류에 맞춘 분할 화면이나 이동을 설계합니다. |
| `remotion-captions` | 시각 정보가 있는 자막을 표시하고 움직입니다. | C가 남긴 대사를 완성본 시각으로 옮겨 실제 발화와 자막이 함께 나오게 합니다. |
| `yt-chapters` | 구간별 시각과 제목을 챕터 형식에 맞춰 검토합니다. | C가 컷을 확정한 뒤 곡 시작을 다시 계산합니다. 곡명이 불명확하면 `Performance 01`처럼 표기합니다. |

### 특정 작업에서만 쓰는 스킬 6개

| 스킬 | 특징 | 적용 단계와 이유 |
|---|---|---|
| `ffmpeg` | 포맷 변환, 크기 조정, 오디오 추출을 다룹니다. | 분석이나 편집 전에 작업용 음원이나 작은 영상을 직접 만들 때 선택합니다. |
| `video-edit` | FFmpeg로 짧은 자르기, 이어 붙이기, 변환을 수행합니다. | C가 작업용 복사본을 간단히 변환할 때만 씁니다. 정밀한 컷은 `ffmpeg-skill`로 처리합니다. |
| `object-separation` | 배경에서 인물이나 손을 분리해 마스크를 만듭니다. | C가 글자를 연주자 뒤로 지나가게 할 때 캐시된 로컬 모델로 해당 구간만 처리합니다. 모델이 없으면 글자를 옮기거나 뺍니다. |
| `yt-edit` | 대화 전사에서 군말과 재시도 구간을 찾아 편집 후보를 만듭니다. | 확인된 대화 안에서만 검토합니다. 말이 없는 구간에도 솔로나 쉼표가 있을 수 있습니다. |
| `media-use` | 영상에 넣을 미디어 자산을 찾거나 준비합니다. | C가 허가된 로컬 자료를 준비할 때 지침만 참고합니다. 네트워크 CLI는 실행하지 않습니다. |
| `openchatcut` | 에이전트와 OpenChatCut 편집기를 연결합니다. | 사용자가 해당 편집기 세션을 요청할 때만 연결합니다. |

### B-1에서 필요할 때 선택하는 스킬 6개

[특수 그래픽 합성 기준](../style/OVERLAYS.md)에 따라 C가 화면과 원음을 관리합니다. Remotion을 기본으로 사용하며, 사용자가 렌더링 결과를 직접 확인합니다.

| 스킬 | 원래 기능 | 현재 프로젝트의 처리 방식 |
|---|---|---|
| `hyperframes` | HTML 기반 영상을 제작하고 렌더링합니다. | C가 특수 타이포그래피와 모션을 무음 투명 레이어로만 렌더합니다. |
| `hyperframes-registry` | 편집 가능한 HyperFrames 구성 요소를 제공합니다. | C가 [기존 그래픽](../remotion/src/graphics/)으로 어려운 효과를 로컬 캐시에서 찾습니다. |
| `rea-video` | 샷별로 촬영과 합성 등 제작 방식을 역으로 분석합니다. | A가 캐시로 확인하기 어려운 레퍼런스의 전환과 그래픽 레이어를 분석하고 직접 확인합니다. |
| `remotion-render` | 영상, 정지 이미지, 편집용 타임라인을 내보냅니다. | C는 [프로젝트의 render 명령](../remotion/package.json)으로 영상을 출력하고 효과 경계의 프레임을 확인합니다. |
| `remotion-studio` | Remotion 영상 미리보기를 안내합니다. | C가 `npm --prefix remotion run studio`로 미리 봅니다. |
| `video-shotcraft` | 웹 화면을 소재로 제품 소개 영상을 연출합니다. | C가 카드에 연결된 구현 소스에서 필요한 움직임만 골라 연주에 맞춥니다. |

**스킬과 실행 도구를 구분해 두면 편집 기록을 읽기 쉽습니다.** FFmpeg와 Remotion CLI는 실제 미디어를 처리합니다. MLX Whisper Large V3는 A나 C가 불명확한 한국어 대사를 찾을 때 쓰는 로컬 음성 인식 모델입니다. 기악 구간은 전사하지 않으며, 대사는 녹음과 대조한 뒤 사용합니다.
