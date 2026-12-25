# 합주 제작실

원본 영상에 카메라, 화면 분할, 색, 인물 분리, 그래픽을 한 번에 합성한다. 곡마다 폴더 하나, 계획 파일 하나, 영상 하나를 둔다. 이 문서는 **할 수 있는 일**을 설명한다. 무엇을 얼마나 쓸지는 감독이 정한다.

## 음향

**Ensemble audio 1**을 지원한다. 새 작품에서는 첫 곡에서 소리와 화면을 따로 고르고 전편에서 둘을 함께 승인한다. [음향 제작과 입력 형식](AUDIO.md)에 설치 범위, 악구별 조절법, 동결·승인·복구 순서가 있다. 음향 선언이 없는 예전 작품은 시작한 버전으로 마친다.

## 명령

프로젝트 루트에서 실행한다. 아래의 `w`는 `.venv/bin/python workshop/workshop.py`를 줄인 것이다. 셸을 새로 열 때마다 `w() { .venv/bin/python workshop/workshop.py "$@"; }`를 한 번 실행하거나 전체 명령을 쓴다.

| 명령 | 하는 일 | 걸리는 시간 |
|---|---|---|
| `w still <곡 폴더> --at 12.4 [--size 1080]` | 완성 화면 한 장. `--at`에 시각을 여러 개 쓰면 한 장에 모은다 | 1~5초 |
| `w still <곡 폴더> --strip 12.4:13.4:12` | 연속 화면 묶음. 움직임과 타격 싱크를 볼 때 쓴다 | 1~5초 |
| `w still <곡 폴더> --layers [이름] [--from 60 --to 90]` | 그래픽마다 나온 직후, 한가운데, 사라지기 직전과 그 사이에 바뀐 컷을 모아 본다. 글자가 다음 컷에서 얼굴을 가리는 곳을 찾을 때 쓴다 | 한 곡 약 30초. 마스크를 처음 만들 때는 더 걸린다 |
| `w cutout <곡 폴더> --at 3 4.5 [--who P01] [--box X Y W H]` | 원본과 오려 낸 결과를 나란히 확대해 본다. 눈금은 원본 좌표다 | 1~3초 |
| `w render <곡 폴더> --size 360 --from 60 --to 75` | 소리가 있는 구간 영상 | 3~5초 |
| `w render <곡 폴더>` | 한 곡 전체 720p. `renders/720.mp4` | 곡당 약 1~2분 |
| `w bake <곡 폴더>` / `w cutout <곡 폴더>` | 그래픽 / 인물 마스크만 미리 만든다. `render`와 `still`이 알아서 하므로 꼭 필요하지는 않다 | 마스크는 초당 약 45장 |
| `w map prepare <작품 폴더>` / `w map measure <작품 폴더>` | 듣기용 MP3 / 합주 전체의 박자·타격·세기. `--songs S001`로 곡을 고른다 | 곡당 약 12초 |
| `w audio status <작품 폴더>` | 진행 단계와 현재 선택 | |
| `w audio prepare <작품 폴더> --song S001` / `w audio mix <작품 폴더> --song S001` | 로컬 분리 / 악구별 보정과 청취본 | |
| `w audio compare <작품 폴더> --song S001` / `w audio trial <작품 폴더> --song S001 --video <영상>` | 첫 곡 소리 동결 / 720p 영상의 AAC 대조 | |
| `w assemble <작품 폴더>` | 바뀐 곡만 렌더해 전편 미리보기를 새 `previews/pNN/`에 만든다 | 곡을 모두 렌더해 두었으면 약 1분 |
| `w approve <작품 폴더> pNN --quote "…"` | 사용자가 전편을 승인했을 때만 진행 담당이 실행한다 | |
| `w assemble <작품 폴더> --final` | 승인한 내용 그대로 1080p 최종본 | 전곡 약 17분, 한 곡만 바뀌면 약 2분 30초 |

**Codex 세션.** 기본 보안 구역에서는 인물 분리와 Chrome이 막힌다. `workshop.py`의 `still`, `render`, `bake`, `cutout`은 처음부터 Codex의 승인 요청(`require_escalated`)으로 실행한다. 거절되면 다른 길로 돌아가지 말고, 인물 앞에 놓는 SVG 그래픽으로 바꾸거나 진행 담당에게 묻는다.

전편 시간은 13곡 61분짜리 작품에서 잰 값이다. 같은 작품에서 AI가 제작한 시간은 첫 곡 25~40분, 나머지 12곡 47분, 관객 검수 11분, 검수 뒤 수정 40분이었다. 1080p 최종본을 만들려면 디스크 여유가 약 22GB 필요하다. 한 곡만 다시 만들 때도 같다.

바뀌지 않은 곡, 그래픽, 마스크는 다시 만들지 않는다. 미리보기와 최종본은 같은 계획에서 나오며 크기만 다르다.

## 작품 폴더

```text
<작품>/songs.json       곡 목록과 원본 프레임, 곡별 참여자. film.json의 {"songs": [...]}로 순서를 바꾼다
<작품>/players.json     사람별 표기, 담당 악기, 위치와 자를 범위
<작품>/music/S001.json  음악 지도
<작품>/film/concept.md  영화의 콘셉트
<작품>/film/S001/       plan.json, gfx/, look.h, renders/, stills/
```

## 편성 형식

이 제작실은 **Ensemble format 2**를 지원한다. 새 작품의 `songs.json`, `players.json`, `music/*.json`, `plan.json`과 이를 쓰는 측정, 인물 분리, 그래픽, 렌더링에 적용한다. `songs.json`의 모든 곡에 `"format": 2`를 적는다. 어디에도 없으면 옛 형식으로 읽고, 일부에만 있으면 멈춘다. 옛 형식 작품은 고쳐 쓰지 않고 시작한 도구 버전으로 마친다.

**1. 사람과 참여자.** 사람마다 `P01` 같은 ID를 하나 준다. 악기나 이름이 같아도 다른 사람이면 ID가 다르고, 한 사람이 여러 악기를 맡아도 ID는 하나다. `label`과 `instruments`는 사용자가 준 표기 그대로다. ID는 화면에 쓰지 않는다.

```json
{
  "P01": {"label": "A", "instruments": ["Vocal", "Guitar"], "x": [160, 620], "cut": [[180, 170, 420, 880]]},
  "P02": {"label": "B", "instruments": ["Guitar"], "x": [760, 1180], "cut": [[780, 200, 380, 840]]},
  "P03": {"label": "GUEST", "instruments": ["Alto Sax"], "x": [1320, 1760], "cut": [[1340, 160, 400, 900]]}
}
```

`songs.json`의 `players`에는 그 곡에서 한 번이라도 연주하거나 노래한 사람을 모두 적는다. 전원이 확인되면 `lineupStatus`를 `confirmed`로, 한 명이라도 모르면 `pending`으로 둔다. `pending`인 곡은 측정까지만 하고 청취와 연출은 기다린다.

```json
[{"format": 2, "song": "S001", "title": "Autumn Leaves", "titleBasis": "given",
  "players": ["P01", "P02", "P03"], "lineupStatus": "confirmed",
  "parts": [{"file": "input/01.MP4", "firstFrame": 6288, "lastFrame": 29044}]}]
```

**2. 음악 지도.** `map measure`의 `beats`, `downbeats`, `hits`, `energy`는 합주 전체를 잰 값이며 누가 냈는지는 담지 않는다. 귀가 아래 항목을 더한다. 구간은 시작을 포함하고 끝은 뺀다. 아래는 측정값을 빼고 곡의 앞부분만 적은 **줄인 예**다.

```json
{
  "form": [{"at": 0, "end": 62.4, "part": "verse", "lead": ["P01"], "basis": "heard"}],
  "roles": [
    {"from": 0, "to": 62.4, "people": ["P01"], "instrument": "Vocal", "role": "lead", "motion": "sustain", "basis": "heard"},
    {"from": 0, "to": 62.4, "people": ["P01"], "instrument": "Guitar", "role": "support", "motion": "hit", "basis": "heard"}],
  "moments": [
    {"id": "M07", "at": 42, "end": 45.5, "who": ["P01"], "instrument": "Vocal", "what": "길게 끄는 마지막 음", "basis": "heard"},
    {"id": "M08", "at": 42, "end": 42.8, "who": [], "candidates": ["P01", "P02"], "instrument": "Guitar", "what": "짧은 응답", "basis": "heard"}],
  "meter": [{"from": 0, "to": 48, "trust": "bar"}, {"from": 48, "to": 62.4, "trust": "free"}],
  "listened": [[0, 379.6]]
}
```

- 순간마다 셋 중 하나로 적는다. 확인된 사람은 `who`에 모두 적는다. 여럿 중 누구인지 모르면 `who`를 비우고 `candidates`에 남긴다. 합주 전체가 함께 낸 순간은 `who`를 비우고 `"scope": "ensemble"`을 적는다. `roles`에서는 `who` 대신 `people`을 쓴다.
- 사람을 지목하는 근거(`basis`)는 들은 것(`heard`)과 화면에서 본 것(`seen`)뿐이다. `measured`나 `inferred`로는 지목하지 않는다. `cues`도 같다.
- `form`의 `lead`는 그 구간의 리드 행(`roles`)에서 확인된 사람의 목록이다. 없으면 `[]`로 두고, 둘이 다르면 `roles`에 맞춘다. 감독이 참고하는 값이며, 개인별 반응은 `moments`와 `cues`에서만 나온다.
- `instrument`에는 그 사람의 `instruments`에 있는 표기를 그대로 쓴다. 악기를 모르면 비운다.
- `meter`의 `trust`가 `bar`면 박과 첫 박, `beat`면 박만 쓴다. `free`이거나 기록이 없는 구간에서는 박을 쓰지 않는다. 측정이 틀린 구간은 `acceptedBeats`에 맞는 박을 모두 적어 대신하고, `bar`에서는 `acceptedDownbeats`로 첫 박을 정한다.
- `listened`에는 현재 원본과 `parts`의 소리에서 실제로 들은 구간을 적는다. 위 예는 곡 전체를 들었다는 뜻이다.

**3. 첫 계획.** 전곡 청취가 끝나고 첫 곡이 정해지면 그 곡 폴더에 `plan.json`을 만든다. `song`과 `parts`는 `songs.json`에서 옮긴다. 샷과 그래픽마다 보호할 사람(`who`)과 따를 소리(`follow`)를 따로 고른다. 화면을 보고 지도에서 빠진 연주자를 찾았다면 `cues`로 보완한다.

**4. 원본이나 구간이 바뀔 때.** 원본 파일이나 `parts`가 바뀐 곡은 아래 순서로 다시 맞춘다.

1. 진행 담당이 `songs.json`을 고치고 `w map prepare`와 `w map measure`를 `--songs S001`로 다시 실행한다. 듣기용 MP3와 `music/listen/index.json`, 측정값이 새로 생긴다. 전에 들은 내용은 `stale`로 옮겨지고 `listened`는 비워진다.
2. 귀가 새 목록의 MP3를 끝까지 듣고 지도를 다시 쓴 뒤 들은 구간을 `listened`에 적는다. `stale`은 옛 구간의 기록이므로 참고만 하고 그 시각은 다시 쓰지 않는다.
3. 감독이 `plan.json`의 `parts`를 `songs.json`과 똑같이 맞추고 샷, 그래픽, `cues` 등 모든 시각을 새 지도에 맞춘다. `targetMomentId`가 여전히 같은 소리를 가리키는지도 본다.

음악 지도가 없거나 `listened`가 비어 있을 때, 측정값이 옛 원본의 것이거나 두 `parts`가 다를 때는 렌더가 멈춘다. `listened`가 새 구간을 모두 덮는지, 시점 조정이 끝났는지는 직접 확인한다.

## 계획 파일

시간은 **곡 시작부터의 초**, 좌표는 **1920×1080 기준**이다. 모르는 항목은 막지 않고 `look.h`에 그대로 전달한다. 아래는 위 명단을 쓴 새 형식의 예다.

```json
{
  "song": "S001", "title": "Autumn Leaves", "fps": 24,
  "parts": [{"file": "input/01.MP4", "firstFrame": 6288, "lastFrame": 29044}],
  "fade": {"in": 0.12, "out": 0.18},
  "grade": {"name": "blue", "strength": 1},
  "shots": [
    {"at": 0, "view": [{"t": 0, "box": [0, 0, 1920, 1080]},
                       {"t": 6.2, "box": [0, 120, 960, 540], "ease": "inOut", "rot": -2}]},
    {"at": 12.4, "fps": 60, "transition": {"dur": 0.4, "kind": "tear", "angle": 20},
     "paper": "#fbeecb", "follow": {"who": "P02", "instrument": "Guitar"},
     "panels": [
       {"shape": [{"t": 12.4, "points": [[0,0],[900,0],[760,1080],[0,1080]]},
                  {"t": 15, "points": [[0,0],[1920,0],[1920,1080],[0,1080]], "ease": "out"}],
        "opens": 12.4, "rough": 5, "border": {"color": "#081835", "width": 14},
        "view": [{"t": 12.4, "box": [0, 120, 760, 855]}], "grade": {"name": "duo", "dark": "#0b1026", "light": "#ffd23f"}}]}
  ],
  "layers": [
    {"src": "gfx/title", "at": 2.1, "end": 6.4},
    {"src": "@workshop/tube", "name": "Credit", "at": 16, "end": 20, "credit": {"who": "P01", "instrument": "Guitar"}},
    {"src": "@workshop/comic", "name": "Boom", "at": 30, "end": 31.5, "props": {"text": "CRASH!"}},
    {"src": "gfx/solo", "at": 70, "end": 76, "depth": "behind", "who": "P03", "props": {"text": "BLOW"},
     "follow": {"who": "P03", "instrument": "Alto Sax", "mode": "sustain"}}
  ],
  "cues": [{"targetMomentId": "M08", "who": ["P02"], "candidates": [], "basis": "seen"}],
  "cutout": [{"at": 90, "end": 96, "who": "P01"}],
  "look": {"params": {}}
}
```

- **샷**은 다음 샷까지 이어진다. `fps`는 24, 30, 60 등으로 샷마다 움직임의 느낌을 정한다. 출력은 항상 59.94fps다. `still: 시각`을 넣으면 그 순간의 정지 화면을 쓴다. 연주 화면은 늘 소리와 같은 순간을 보여 주므로 싱크는 맞는다.
- **view**는 카메라다. `box`는 `[x, y, 너비, 높이]`, `ease`는 `inOut`(기본), `linear`, `in`, `out`, `snap`, `back`, `hold`. 상자는 출력 칸의 비율에 맞게 가운데만 남기고 잘리므로, 칸보다 납작한 상자는 너비로 계산한 것보다 더 확대된다. 전체 화면에서는 `[x, y, 960, 540]`이 2배 확대다. 원본 밖으로 나간 상자는 안쪽으로 밀린다.
- **panels**는 다각형 칸이다. `shape`가 시각별 모양 사이를 변형한다. `opens`, `closes`로 하나씩 켜고 끈다. `closed`를 넣으면 열리기 전에도 그 색으로 보인다. 칸마다 `view`, `grade`, `still`이 따로 있다.
- **transition**의 `kind`: `slide`, `wipe`, `tear`, `iris`, `dissolve`. `angle`, `center`, `edge`, `color`, `ease`를 쓴다. 다른 전환은 `look.h`에서 만든다.
- **grade**의 `name`: `blue`(기본), `blue-skin`, `duo`(`dark`, `light`, `levels`, `keep`, `contrast`), `none`. `strength`, `grain`, `vignette`는 0~1 이상.
- **layers**는 그래픽이다. `depth: behind`와 `who`를 쓰면 연주자 뒤로 들어간다. `"who": ["P01", "P03"]`처럼 여럿을 적을 수 있다. 적지 않은 사람은 그래픽에 가려진다. `opacity`, `blend: multiply|screen`, `fps`(기본 24)도 있다.
- **follow**는 샷이나 그래픽이 반응할 소리다. 화면에서 보호할 `who`와는 별개다. `follow.who`가 없으면 합주 전체에 반응한다. 이때 `hit`은 측정한 타격을, `sustain`과 `phrase`는 `end`가 있는 `"scope": "ensemble"` 순간을 쓴다. 한 사람의 ID만 적으면 그 사람으로 확인된 사건에, `instrument`도 적으면 둘 다 맞는 사건에만 반응한다. 맞는 사건이 없으면 움직이지 않으며 합주 전체의 타격으로 대신하지 않는다. `mode`는 `hit`(기본, 타격 뒤 잦아듦), `sustain`과 `phrase`(시작부터 끝까지 유지), `manual`(감독이 직접 연출)이다.
- **cues**는 이 곡에서만 쓰는 보완이다. `targetMomentId`로 지도의 순간 하나를 가리키면 적은 항목만 바뀐다. 위 예는 화면에서 손을 보고 `M08`을 P02로 확정하며, 같은 시각의 보컬 `M07`은 그대로 둔다. 새 순간은 `targetMomentId` 대신 새 `id`를 주고 `at`, `who`, `basis` 등을 적는다. 음악 지도는 고치지 않는다.
- **credits**는 이 곡에서 표기할 수 있는 사람의 ID 목록이다. 명단 확인과 승인 비교에 쓰며 화면에는 아무것도 그리지 않는다. 표기 층이 자동으로 생기지도 않는다. 적지 않으면 그 곡의 참여자다. 작품 전체 명단을 소개할 때만 `"creditScope": "ensemble"`을 함께 적어 다른 사람을 넣는다.
- **credit**은 내장 `@workshop/tube`의 `Credit` 층에 누구를 표기할지 정한다. 보호할 `who`나 따를 소리 `follow`와는 별개다. `credit.who`는 `credits`에 있는 ID여야 한다. `instrument`는 그 사람의 `instruments` 표기 그대로 적고, 빼면 역할이 나오지 않는다. 이름과 역할은 `players.json`에서 가져오므로 `props.name`이나 `props.role`에 직접 적지 않는다. 직접 그린 그래픽의 표기가 명단과 맞는지는 감독이 책임진다.
- **cutout**은 `look.h`에서 `s.mask("P01")`을 쓸 구간이다. `behind` 층은 따로 적지 않아도 된다.
- **mend**는 오려 낸 인물을 고친다. [인물 분리](#인물-분리)를 본다.

## 그래픽

`gfx/*.tsx`에 React로 SVG를 그린다. 시각, `follow`로 고른 반응, 확인된 박자가 [Cue](materials/time.ts)로 들어온다. [재료 설명](materials/README.md)을 본다. SVG로 어려운 것(캔버스, WebGL, CSS)은 층에 `"engine": "chrome"`을 넣는다. PNG나 SVG 파일, 번호가 붙은 그림 폴더도 `src`로 쓸 수 있다.

## 화면 전체 효과

곡 폴더에 `look.h`를 두면 [기본 파일](engine/look.h) 대신 컴파일한다. `camera`, `tone`, `beforeGraphics`, `afterGraphics`, `transition`을 고칠 수 있고, [scene.h](engine/scene.h)의 반응 세기 `s.pulse()`, 합주 전체의 소리 세기 `s.energy("all")`, 인물 마스크 `s.mask("P01")`, `eachPixel`을 쓴다. 괄호를 비운 `s.pulse()`와 `s.energy()`는 현재 샷의 `follow`를 따른다. 사람을 따르는 샷에서는 `s.energy()`도 음량이 아니라 `s.pulse()`와 같은 연출 곡선이다. 샷과 관계없이 합주를 따르려면 `"all"`을 적는다. 악기별 음량은 없다. `s.pulse("drums")`, `s.energy("bass")`처럼 악기 이름을 넣는 방식은 옛 형식 작품에만 쓴다. [looks.h](materials/looks.h)에 만화 선, 망점, 색점, 색 어긋남, 번짐, 스티커 테두리, 배경만 바꾸기가 있다. [turns.h](materials/turns.h)에는 회전 날개와 물결 모양으로 번지는 전환이 있다. 전환은 그래픽 아래에서 일어나므로, 화면을 덮는 그래픽이 있으면 전환이 가려진다.

```cpp
#pragma once
#include "looks.h"
inline void camera(Box& b, int panel, const Scene& s) { looks::jolt(b, s.pulse() * .3, s.frame); }
inline bool tone(const string& name, const Json& grade, ToneFn& f) { return false; }
inline void beforeGraphics(Frame& c, const Scene& s) { if (s.t > 90 && s.t < 96) looks::sticker(c, s.mask("P01")); }
inline void afterGraphics(Frame& c, const Scene& s) {}
inline bool transition(Frame& c, const Frame& from, const Frame& to, const Scene& s) { return false; }
```

화면은 프레임마다 따로 계산한다. 앞 프레임의 결과를 저장해 쓰면 미리보기, `still`, 최종본이 달라진다. 무작위 값은 `s.frame`이나 `s.shot`으로 만든다.

## 인물 분리

`players.json`의 `cut`은 연주자와 악기를 감싸는 좁은 상자 목록 `[x, y, 너비, 높이]`다. 좁을수록 악기까지 정확히 잡는다. 좌표는 촬영마다 새로 찾는다.

1. 이번 원본의 프레임에서 연주자와 악기가 움직이는 범위를 1920×1080 좌표로 읽어 `x`(가로 범위)와 `cut`에 적는다.
2. 첫 편집 계획이 생기면 그 사람을 `cutout`이나 `behind` 층에 적은 시각에서 `w cutout <곡 폴더> --at 3 4.5 --who P01`로 확대해 보고 상자를 다듬는다.
3. 옆 사람이 섞이면 좁은 상자 여러 개로 나누거나 `mend`로 고친다. 어려우면 두 사람을 함께 보호하거나 그래픽을 인물 앞에 놓는다. 보이지만 따로 오리기 어려운 사람은 `cut`을 비운다.

아래는 **옛 형식의 이전 작품**에서 확인한 값이다. 상자가 얼마나 좁은지 참고만 하고 새 촬영에 옮기지 않는다.

| 연주자 | 상자 | 잘되는 것 | 피할 것 |
|---|---|---|---|
| 트럼펫 | `[0,100,600,980]`, `[20,150,560,440]` | 전신, 상반신, 악기 관 사이 | 악기 관 안쪽이 가끔 반투명해진다. 입과 악기 사이의 가는 관이 끊기거나 뒤의 주황색 앰프가 붙을 때가 있다. 앉아서 연주하면 악기 위치도 달라진다 |
| 베이스 | `[820,280,330,640]` | 전신과 악기, 마이크 스탠드까지 함께 | 팔과 악기 사이로 배경이 조금 남는다 |
| 드럼 | `[1560,420,300,260]` | 상반신, 스틱, 가까운 심벌 | 드럼 세트 전체. 상자를 왼쪽으로 넓히면 거울 속 두 사람이 잡힌다 |

곡마다 자리가 다르면 `plan.json`의 `"players": {"P01": {"cut": [...]}}`로 바꾼다. 곡 안에서 옮기거나 교대하면 `spans`에 겹치지 않는 구간을 시간순으로 적는다. 구간의 값이 곡과 작품의 값보다 먼저다. 걸어가는 동안은 `cut`을 비우고 넓게 잡는다. 화면에 없으면 `"visible": false`로 둔다.

```json
"players": {"P03": {"spans": [{"from": 95, "to": 102, "cut": []},
                              {"from": 102, "to": 240, "x": [1200, 1620], "cut": [[1220, 180, 380, 860]]}]}}
```

마스크 넓이가 갑자기 달라진 시각은 만들 때 알려 준다. 가는 관이 사라지는 것처럼 작은 변화는 알리지 못하므로 `cutout --at`으로 직접 본다.

**잘못 오려진 곳 고치기.** 계획의 `mend`에 살릴 선과 지울 영역을 적으면 악기의 움직임을 따라가며 마스크를 고친다. 화면에는 늘 그 순간의 원본이 보인다. 순서는 이렇다.

1. `w cutout <곡 폴더> --at 3 --box 90 480 480 260`으로 결함을 확대하고, 눈금에서 원본 좌표를 읽는다.
2. 따라갈 무늬(`track`), 지울 곳(`erase`), 더할 곳(`add`)을 적는다. 악기의 부위가 서로 다르게 움직이면 무늬를 나눈다.
3. 같은 명령에 구간의 처음, 중간, 끝 시각을 넣어 다시 본다. 원본 위에 무늬는 하늘색, 더한 곳은 노란색, 지운 곳은 빨간색으로 그려진다.

아래는 옛 형식 작품의 트럼펫을 고친 예다. 새 형식에서는 `who`에 `P03` 같은 ID를 쓴다.

```json
"mend": [{
  "who": "trumpet", "at": 2.9, "end": 8.8, "ref": 2.9,
  "track": {"horn": {"line": [[245, 646], [222, 628], [219, 610], [225, 583], [253, 563], [288, 565]], "width": 5, "reach": 25},
            "tip": {"line": [[154, 562], [179, 568], [211, 578]], "width": 4, "reach": 7, "after": "horn"}},
  "erase": [{"area": [[350, 548], [420, 548], [446, 588], [430, 593], [400, 591], [350, 579]]}],
  "add": [{"line": [[156, 560], [190, 571], [224, 584]], "width": 7, "with": "tip"},
          {"line": [[332, 671], [347, 675], [368, 674], [380, 660], [381, 644], [367, 629]], "width": 6, "with": "horn"}]
}]
```

예시는 끊긴 관 두 곳을 살리고 벨 위에 붙은 앰프를 지운다. 항목의 뜻은 [mend.py](cutout/mend.py)의 첫머리에 있다. 손가락처럼 모양이 바뀌는 부분은 따라가지 못하므로, 구간을 나누거나 원래 마스크를 남긴다.
