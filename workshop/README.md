# 합주 제작실

원본 영상에 카메라, 화면 분할, 색, 인물 분리, 그래픽을 한 번에 합성한다. 곡마다 폴더 하나, 계획 파일 하나, 영상 하나를 둔다. 이 문서는 **할 수 있는 일**을 설명한다. 무엇을 얼마나 쓸지는 감독이 정한다.

## 명령

프로젝트 루트에서 실행한다. 아래의 `w`는 `.venv/bin/python workshop/workshop.py`를 줄인 것이다. 셸을 새로 열 때마다 `w() { .venv/bin/python workshop/workshop.py "$@"; }`를 한 번 실행하거나 전체 명령을 쓴다.

| 명령 | 하는 일 | 걸리는 시간 |
|---|---|---|
| `w still <곡 폴더> --at 12.4 [--size 1080]` | 완성 화면 한 장. `--at`에 시각을 여러 개 쓰면 한 장에 모은다 | 1~5초 |
| `w still <곡 폴더> --strip 12.4:13.4:12` | 연속 화면 묶음. 움직임과 타격 싱크를 볼 때 쓴다 | 1~5초 |
| `w still <곡 폴더> --layers [이름] [--from 60 --to 90]` | 그래픽마다 나온 직후, 한가운데, 사라지기 직전과 그 사이에 바뀐 컷을 모아 본다. 글자가 다음 컷에서 얼굴을 가리는 곳을 찾을 때 쓴다 | 한 곡 약 30초. 마스크를 처음 만들 때는 더 걸린다 |
| `w cutout <곡 폴더> --at 3 4.5 [--who trumpet] [--box X Y W H]` | 원본과 오려 낸 결과를 나란히 확대해 본다. 눈금은 원본 좌표다 | 1~3초 |
| `w render <곡 폴더> --size 360 --from 60 --to 75` | 소리가 있는 구간 영상 | 3~5초 |
| `w render <곡 폴더>` | 한 곡 전체 720p. `renders/720.mp4` | 곡당 약 1~2분 |
| `w bake <곡 폴더>` / `w cutout <곡 폴더>` | 그래픽 / 인물 마스크만 미리 만든다. `render`와 `still`이 알아서 하므로 꼭 필요하지는 않다 | 마스크는 초당 약 45장 |
| `w map prepare <작품 폴더>` / `w map measure <작품 폴더>` | 듣기용 MP3 / 박자·타격·악기별 세기 | 곡당 약 12초 |
| `w assemble <작품 폴더>` | 바뀐 곡만 렌더해 전편 미리보기를 새 `previews/pNN/`에 만든다 | 곡을 모두 렌더해 두었으면 약 1분 |
| `w approve <작품 폴더> pNN --quote "…"` | 사용자가 전편을 승인했을 때만 진행 담당이 실행한다 | |
| `w assemble <작품 폴더> --final` | 승인한 내용 그대로 1080p 최종본 | 전곡 약 17분, 한 곡만 바뀌면 약 2분 30초 |

**Codex 세션.** 기본 보안 구역에서는 인물 분리와 Chrome이 막힌다. `workshop.py`의 `still`, `render`, `bake`, `cutout`은 처음부터 Codex의 승인 요청(`require_escalated`)으로 실행한다. 거절되면 다른 길로 돌아가지 말고, 인물 앞에 놓는 SVG 그래픽으로 바꾸거나 진행 담당에게 묻는다.

전편 시간은 13곡 61분짜리 작품에서 잰 값이다. 같은 작품에서 AI가 제작한 시간은 첫 곡 25~40분, 나머지 12곡 47분, 관객 검수 11분, 검수 뒤 수정 40분이었다. 1080p 최종본을 만들려면 디스크 여유가 약 22GB 필요하다. 한 곡만 다시 만들 때도 같다.

바뀌지 않은 곡, 그래픽, 마스크는 다시 만들지 않는다. 미리보기와 최종본은 같은 계획에서 나오며 크기만 다르다.

## 작품 폴더

```text
<작품>/songs.json       곡 목록과 원본 프레임. film.json의 {"songs": [...]}로 순서를 바꾼다
<작품>/players.json     연주자 위치와 자를 범위
<작품>/music/S001.json  음악 지도
<작품>/film/concept.md  영화의 콘셉트
<작품>/film/S001/       plan.json, gfx/, look.h, renders/, stills/
```

## 계획 파일

시간은 **곡 시작부터의 초**, 좌표는 **1920×1080 기준**이다. 모르는 항목은 막지 않고 `look.h`에 그대로 전달한다.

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
     "paper": "#fbeecb",
     "panels": [
       {"shape": [{"t": 12.4, "points": [[0,0],[900,0],[760,1080],[0,1080]]},
                  {"t": 15, "points": [[0,0],[1920,0],[1920,1080],[0,1080]], "ease": "out"}],
        "opens": 12.4, "rough": 5, "border": {"color": "#081835", "width": 14},
        "view": [{"t": 12.4, "box": [0, 120, 760, 855]}], "grade": {"name": "duo", "dark": "#0b1026", "light": "#ffd23f"}}]}
  ],
  "layers": [
    {"src": "gfx/title", "at": 2.1, "end": 6.4},
    {"src": "@workshop/comic", "name": "Boom", "at": 30, "end": 31.5, "props": {"text": "CRASH!"}},
    {"src": "gfx/solo", "at": 70, "end": 76, "depth": "behind", "who": "trumpet"}
  ],
  "cutout": [{"at": 90, "end": 96, "who": "bass"}],
  "look": {"params": {}}
}
```

- **샷**은 다음 샷까지 이어진다. `fps`는 24, 30, 60 등으로 샷마다 움직임의 느낌을 정한다. 출력은 항상 59.94fps다. `still: 시각`을 넣으면 그 순간의 정지 화면을 쓴다. 연주 화면은 늘 소리와 같은 순간을 보여 주므로 싱크는 맞는다.
- **view**는 카메라다. `box`는 `[x, y, 너비, 높이]`, `ease`는 `inOut`(기본), `linear`, `in`, `out`, `snap`, `back`, `hold`. 상자는 출력 칸의 비율에 맞게 가운데만 남기고 잘리므로, 칸보다 납작한 상자는 너비로 계산한 것보다 더 확대된다. 전체 화면에서는 `[x, y, 960, 540]`이 2배 확대다. 원본 밖으로 나간 상자는 안쪽으로 밀린다.
- **panels**는 다각형 칸이다. `shape`가 시각별 모양 사이를 변형한다. `opens`, `closes`로 하나씩 켜고 끈다. `closed`를 넣으면 열리기 전에도 그 색으로 보인다. 칸마다 `view`, `grade`, `still`이 따로 있다.
- **transition**의 `kind`: `slide`, `wipe`, `tear`, `iris`, `dissolve`. `angle`, `center`, `edge`, `color`, `ease`를 쓴다. 다른 전환은 `look.h`에서 만든다.
- **grade**의 `name`: `blue`(기본), `blue-skin`, `duo`(`dark`, `light`, `levels`, `keep`, `contrast`), `none`. `strength`, `grain`, `vignette`는 0~1 이상.
- **layers**는 그래픽이다. `depth: behind`와 `who`를 쓰면 연주자 뒤로 들어간다. `"who": ["trumpet", "bass"]`처럼 여럿을 적을 수 있다. 적지 않은 사람은 그래픽에 가려진다. `opacity`, `blend: multiply|screen`, `fps`(기본 24)도 있다.
- **cutout**은 `look.h`에서 `s.mask("bass")`를 쓸 구간이다. `behind` 층은 따로 적지 않아도 된다.
- **mend**는 오려 낸 인물을 고친다. [인물 분리](#인물-분리)를 본다.

## 그래픽

`gfx/*.tsx`에 React로 SVG를 그린다. 시각, 타격, 박자가 [Cue](materials/time.ts)로 들어온다. [재료 설명](materials/README.md)을 본다. SVG로 어려운 것(캔버스, WebGL, CSS)은 층에 `"engine": "chrome"`을 넣는다. PNG나 SVG 파일, 번호가 붙은 그림 폴더도 `src`로 쓸 수 있다.

## 화면 전체 효과

곡 폴더에 `look.h`를 두면 [기본 파일](engine/look.h) 대신 컴파일한다. `camera`, `tone`, `beforeGraphics`, `afterGraphics`, `transition`을 고칠 수 있고, [scene.h](engine/scene.h)의 타격 세기 `s.pulse("drums")`, 악기 세기 `s.energy("bass")`, 인물 마스크 `s.mask("trumpet")`, `eachPixel`을 쓴다. [looks.h](materials/looks.h)에 만화 선, 망점, 색점, 색 어긋남, 번짐, 스티커 테두리, 배경만 바꾸기가 있다. [turns.h](materials/turns.h)에는 회전 날개와 물결 모양으로 번지는 전환이 있다. 전환은 그래픽 아래에서 일어나므로, 화면을 덮는 그래픽이 있으면 전환이 가려진다.

```cpp
#pragma once
#include "looks.h"
inline void camera(Box& b, int panel, const Scene& s) { looks::jolt(b, s.pulse("drums") * .3, s.frame); }
inline bool tone(const string& name, const Json& grade, ToneFn& f) { return false; }
inline void beforeGraphics(Frame& c, const Scene& s) { if (s.t > 90 && s.t < 96) looks::sticker(c, s.mask("bass")); }
inline void afterGraphics(Frame& c, const Scene& s) {}
inline bool transition(Frame& c, const Frame& from, const Frame& to, const Scene& s) { return false; }
```

화면은 프레임마다 따로 계산한다. 앞 프레임의 결과를 저장해 쓰면 미리보기, `still`, 최종본이 달라진다. 무작위 값은 `s.frame`이나 `s.shot`으로 만든다.

## 인물 분리

`players.json`의 `cut`은 연주자와 악기를 감싸는 좁은 상자 목록 `[x, y, 너비, 높이]`다. 좁을수록 악기까지 정확히 잡는다. 이 방에서 확인한 값은 아래와 같다.

| 연주자 | 상자 | 잘되는 것 | 피할 것 |
|---|---|---|---|
| 트럼펫 | `[0,100,600,980]`, `[20,150,560,440]` | 전신, 상반신, 악기 관 사이 | 악기 관 안쪽이 가끔 반투명해진다. 입과 악기 사이의 가는 관이 끊기거나 뒤의 주황색 앰프가 붙을 때가 있다. 앉아서 연주하면 악기 위치도 달라진다 |
| 베이스 | `[820,280,330,640]` | 전신과 악기, 마이크 스탠드까지 함께 | 팔과 악기 사이로 배경이 조금 남는다 |
| 드럼 | `[1560,420,300,260]` | 상반신, 스틱, 가까운 심벌 | 드럼 세트 전체. 상자를 왼쪽으로 넓히면 거울 속 두 사람이 잡힌다 |

곡마다 자리가 다르면 `plan.json`의 `"players": {"trumpet": {"cut": [...]}}`로 바꾼다. 마스크 넓이가 갑자기 달라진 시각은 만들 때 알려 준다. 가는 관이 사라지는 것처럼 작은 변화는 알리지 못하므로 `cutout --at`으로 직접 본다.

**잘못 오려진 곳 고치기.** 계획의 `mend`에 살릴 선과 지울 영역을 적으면 악기의 움직임을 따라가며 마스크를 고친다. 화면에는 늘 그 순간의 원본이 보인다. 순서는 이렇다.

1. `w cutout <곡 폴더> --at 3 --box 90 480 480 260`으로 결함을 확대하고, 눈금에서 원본 좌표를 읽는다.
2. 따라갈 무늬(`track`), 지울 곳(`erase`), 더할 곳(`add`)을 적는다. 악기의 부위가 서로 다르게 움직이면 무늬를 나눈다.
3. 같은 명령에 구간의 처음, 중간, 끝 시각을 넣어 다시 본다. 원본 위에 무늬는 하늘색, 더한 곳은 노란색, 지운 곳은 빨간색으로 그려진다.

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
