# Ensemble Me 제작실 구현 계획

2026-12-22 · 첫 작품까지 완료, 푸시와 릴리스는 사용자 결정 전 · [설계](../specs/2026-12-22-ensemble-workshop-design.md)

**목표:** AI 감독이 720p 미리보기로 빠르게 만들고 고친 뒤, 사용자가 승인하면 같은 내용을 1080p로 한 번 렌더한다.

**구조:** `workshop/`의 C++ 엔진이 원본을 읽어 카메라, 화면 칸, 색, 인물 마스크, 투명 그래픽을 한 번에 합성한다. 곡마다 계획 파일과 영상 파일을 하나씩 둔다. `/ensemble-flow`는 감독 한 명이 처음부터 끝까지 만드는 흐름으로 바꾼다.

**사용 기술:** 설치된 clang++(C++20), ffmpeg-full의 libav, librsvg, Swift와 Apple Vision, Python 3.12, React와 esbuild, Remotion과 Chrome. 새로 설치하지 않는다.

## 공통 조건

- 저장소는 `ensemble-me`(EM)와 `../ensemble-flow`(EF)다. 각각 `feat/workshop` 브랜치에서 작업한다.
- 작업 단위로 로컬 커밋한다. **푸시, 릴리스, GitHub 설치는 하지 않는다.** 이 계획과 관계없는 미커밋 변경(`.agents/skills/`, `skills-lock.json`)은 커밋하지 않는다.
- 테스트와 검증 스크립트를 만들지 않는다. 각 작업의 **확인**은 실제 결과물을 만들고 눈으로 보는 것이다.
- `input/`, `references/`, `work/ensemble-flow/<run>/`, `output/`의 기존 파일은 읽기만 한다.
- 개발용 결과물은 `work/workshop-dev/`에 만든다. Git에서 이미 제외된다. **작업 1~5의 1080p 렌더는 이 폴더에서만 하며 사용자 승인이 필요 없다.** 납품하지 않고, 실제 작품의 승인 기록과 섞지 않는다.
- 작업마다 걸린 렌더 시간을 `work/workshop-dev/timing.md`에 적는다.
- **멈춤** 표시가 있는 곳에서는 사용자의 답을 받은 뒤 진행한다.

## 작업 순서

```text
0 준비 → 1 엔진 → 2 그래픽 ┐
              ├ 3 인물 분리 ├→ 5 미리보기·승인·최종본 → 6 지침 → 7 역할 → 8 첫 곡 [멈춤]
              └ 4 음악 지도 ┘        → 9 전편 미리보기 [멈춤, 반복] → 10 1080p 최종본 → 11 정리
```

2, 3, 4는 작업 1의 계획 형식이 정해지면 나란히 진행할 수 있다. 다만 작업 2의 확인에는 작업 4의 `map measure` 결과가 필요하다.

---

## 작업 0. 준비

**파일:** `scripts/prepare-grade.py`, 설계 문서, 이 계획

- [ ] 두 저장소에서 `feat/workshop` 브랜치를 만든다. 미커밋 변경은 그대로 따라온다.
- [ ] `prepare-grade.py`의 색 정보 수정과 `AGENTS.md`의 `--force-new` 수정을 각각 별도 커밋으로 남긴다. 나중에 삭제하거나 다시 쓰더라도 Git에서 찾을 수 있다.
- [ ] 설계 문서와 이 계획을 커밋한다.

**확인:** `git status`에 이 계획과 관계없는 편집 스킬 변경만 남는다.

## 작업 1. 한 곡을 렌더하는 엔진

**만들 파일**

| 파일 | 역할 |
|---|---|
| `workshop/workshop.py` | 유일한 명령. `still`, `render`, `assemble`, `map`, `cutout`, `bake`, `approve` |
| `workshop/engine/film.cpp` | 디코드, 프레임 선택, 합성 순서, VideoToolbox 인코드 |
| `workshop/engine/plan.h` | 계획 파일 읽기, 1920×1080 기준 좌표를 출력 크기로 변환 |
| `workshop/engine/camera.h` | 여러 단계의 이동과 확대. rev.3의 `rect`, `move`를 일반화 |
| `workshop/engine/panels.h` | 다각형 칸, 테두리, 순차 등장 |
| `workshop/engine/grade.h` | rev.3 `blue.h`의 색 표와 입자. 강도와 색을 바꿀 수 있게 함 |
| `workshop/engine/look.h` | 영화별 효과가 연결되는 자리. 기본은 아무 효과 없음 |
| `workshop/engine/sound.py` | rev.1 `cut/v01/sound.py`의 원음 추출과 파일 접점 이음 |
| `workshop/README.md` | 명령, 계획 형식, 예시. 한 쪽 분량 |

**계획 형식.** 시간은 곡 시작부터의 초, 좌표는 1920×1080 기준이다. 엔진이 가장 가까운 59.94fps 프레임으로 맞춘다.

```json
{
  "song": "S001", "title": "Autumn Leaves",
  "parts": [{"file": "input/01.MP4", "firstFrame": 6288, "lastFrame": 29044}],
  "fade": {"in": 0.12, "out": 0.18},
  "shots": [
    {"at": 0, "fps": 24, "grade": {"name": "blue", "strength": 1},
     "view": [{"t": 0, "box": [0, 0, 1920, 1080]},
              {"t": 6.2, "box": [0, 120, 960, 540], "ease": "inOut"}]},
    {"at": 12.4, "fps": 60, "transition": {"dur": 0.4, "kind": "tear"}, "panels": [
      {"shape": [{"t": 12.4, "points": [[0, 0], [900, 0], [760, 1080], [0, 1080]]},
                 {"t": 15, "points": [[0, 0], [1920, 0], [1920, 1080], [0, 1080]], "ease": "out"}],
       "opens": 12.4,
       "border": {"color": "#081835", "width": 14},
       "view": [{"t": 12.4, "box": [0, 120, 760, 855]}], "grade": {"name": "blue", "strength": 1}}
    ]}
  ],
  "layers": [
    {"src": "gfx/title", "at": 2.1, "end": 6.4, "fps": 24, "depth": "front"},
    {"src": "gfx/solo", "at": 70, "end": 76, "fps": 24, "depth": "behind", "who": "trumpet"}
  ],
  "look": {"file": "look.h", "params": {}}
}
```

샷은 다음 샷이 시작될 때까지 이어진다. `transition`이 있으면 샷이 시작된 뒤 `dur` 동안 앞 샷도 함께 합성하고, 앞 샷은 마지막 구도를 유지한다. 두 화면 모두 같은 순간의 원본을 쓰므로 싱크는 바뀌지 않는다. `kind`는 `look.h`의 `transition`에 전달한다. 칸의 `shape`는 시각별 모양 사이를 이어 변형한다. `lastFrame`은 포함하지 않는다. 모르는 항목은 오류로 막지 않고 `look.h`에 그대로 전달한다. 시간 역전, 원본 범위 초과, 없는 파일만 오류로 처리한다.

**영화별 효과의 연결점.** 곡 폴더에 `look.h`가 있으면 기본 파일 대신 컴파일한다. 함수마다 현재 화면, 원본, 마스크, 곡 시각, 이번 프레임까지의 타격, `params`, 출력 비율을 받는다.

```cpp
void beforeGraphics(Frame& canvas, const Scene& s);  // 색 보정 뒤, 그래픽 앞
void afterGraphics(Frame& canvas, const Scene& s);   // 그래픽까지 합친 뒤
bool transition(Frame& canvas, const Frame& from, const Frame& to, const Scene& s);
```

**명령**

```bash
.venv/bin/python workshop/workshop.py render <곡 폴더> --size 720 --from 60 --to 75
```

`--size`는 360, 720, 1080이며 기본은 720이다. `--from`, `--to`를 빼면 한 곡을 모두 만든다. `still`은 같은 엔진으로 `--at 12.4`의 한 장 또는 `--strip 12.4:13.4:12`의 연속 화면 묶음을 JPEG로 만든다.

**단계**

- [ ] rev.3의 `picture.cpp`, `live.h`, `blue.h`를 위 파일로 나눠 옮긴다. 고정 프레임 수, 패널 10개와 이동 84개 조건, 특정 시각의 예외, 고정된 원형 화면 위치를 없앤다.
- [ ] 출력은 59.94fps 고정으로 한다. 샷의 fps가 24나 30이면 표시할 원본 프레임을 정하고 합성은 한 번만 한 뒤 같은 화면을 반복 인코드한다.
- [ ] 모든 크기를 1920×1080 기준값에 출력 비율을 곱해 계산한다. 입자와 망점은 고정된 기준 좌표에서 만들어 해상도와 관계없이 같은 자리에 나오게 한다.
- [ ] 원음은 `sound.py`로 48kHz에서 추출한다. 음량은 바꾸지 않는다. S006과 S011은 파일이 나뉜 지점에서 영상 시각을 기준으로 잇는다. 첫 파일의 영상이 소리보다 약 0.13초 먼저 끝나므로 단순히 이어 붙이면 싱크가 밀린다.
- [ ] 곡마다 조립용 무음 영상과 WAV를 보관하고, 바로 볼 수 있는 소리 포함 파일을 따로 만든다.
- [ ] 완성 파일은 임시 이름으로 만들고 내장 확인(프레임 수, 시각 간격, 색 정보, 영상과 소리 길이)이 끝난 뒤 이름을 바꾼다.
- [ ] 곡마다 값을 두 개 계산한다. **내용 값**은 계획, 그래픽 소스, `look.h`, 이 파일들이 불러오는 모든 파일, 음악 지도, 마스크, 글꼴, 엔진 소스, 원본의 크기와 수정 시각을 묶은 값이다. **렌더 값**은 내용 값에 출력 크기와 구간을 더한 값이다. 승인 비교에는 내용 값을, 완성 파일 재사용에는 렌더 값을 쓴다. 일부 구간만 렌더한 파일은 완성 곡으로 쓰지 않는다.
- [ ] rev.3의 `songs.json`, `shots.json`, `panels.dat`, `glides.dat`에서 S001을 새 계획 형식으로 옮겨 `work/workshop-dev/S001/`에 둔다.

**확인**

- S001을 360, 720, 1080으로 각각 렌더하고 시간을 적는다. 목표는 720p 2분 이내다.
- 같은 시각 6곳에서 새 1080p와 rev.3을 나란히 놓고 화질과 색을 본다. 새 720p와 1080p의 구도가 같은지도 본다.
- S006의 파일 접점(곡 시작 후 약 2분 30초) 앞뒤 10초를 만들어 드럼 타격과 소리가 맞는지 본다.
- Opus와 Astra의 작업 세션에서 `render`가 하드웨어 인코더로 동작하는지 확인한다. 안 되면 원인과 실행 위치를 정한다.

**멈춤(문제가 있을 때만):** 720p 한 곡이 4분을 넘거나 1080p 화질이 rev.3보다 눈에 띄게 떨어지면 비교 화면을 보여 주고 방향을 묻는다.

## 작업 2. 그래픽 재료

**만들 파일:** `workshop/materials/{bake.tsx,time.ts,retro.tsx,tube.tsx,comic.tsx,remotion.config.ts}`, `workshop/materials/README.md`

**넘겨받는 값.** 모든 재료는 같은 값을 받는다. 타격과 박자는 `bake`가 음악 지도에서 해당 구간만 골라 넣는다.

```ts
type Cue = {
  t: number; dur: number;             // 초
  hits: {t: number; who?: string; strength: number}[];
  beats: number[];
  props: Record<string, unknown>;     // 감독이 자유롭게 정하는 값
};
```

- [ ] rev.3의 `Blue.tsx`, `Tube.tsx`, `Room.tsx`에서 그래픽 12종(`G T E R A S L title fan credit aside mast`)을 `retro.tsx`와 `tube.tsx`로 옮긴다. 특정 곡의 문구와 번호별 크기 표를 `props`로 바꾼다.
- [ ] 타격에 반응하는 `pulse`, `accent`와 가까운 타격을 찾는 `hit`(`cut/rev02-v01/arrange.py`)을 `time.ts`로 옮긴다.
- [ ] `comic.tsx`에 망점, 거친 잉크 선, 속도선, 말풍선 모양, 칸 테두리, 표지 제목을 만든다. 글자를 획과 조각으로 나눠 늘리고 찌그러뜨리는 키네틱 타이포도 넣는다.
- [ ] `bake`는 곡 폴더의 `gfx/*.tsx`를 esbuild로 묶고 필요한 프레임만 SVG로 만든다. 불러온 파일과 넘겨받은 값(타격, 박자, `props`, 시각)이 모두 같을 때만 다시 만들지 않는다. SVG는 모든 크기에서 함께 쓴다.
- [ ] SVG로 어려운 재료는 `"engine": "chrome"`으로 표시한다. `bake`가 Remotion과 설치된 Chrome으로 해당 구간의 투명 PNG를 만든다. PNG는 크기별로 따로 저장해 720p 그래픽이 최종본에 섞이지 않게 한다. 기존 `remotion.config.ts`는 이전 Run 폴더에만 맞춰져 있으므로 `workshop/materials/remotion.config.ts`를 따로 만들고, 곡 폴더에서도 `remotion/node_modules`를 찾게 한다. 브라우저를 내려받지 않는다.
- [ ] 문자, 색, 모양, 개수를 제한하는 검사를 넣지 않는다.

**확인:** 작업 4의 `map measure`를 S001에 먼저 실행해 타격 자료를 만든다. S001의 30초 구간에 제목, 타격에 반응하는 글자, 만화 칸, Chrome 그래픽을 하나씩 넣어 720p로 렌더하고 연속 화면으로 본다. 이 구간은 재료 확인용이며 첫 곡의 연출로 쓰지 않는다.

## 작업 3. 인물 분리

**만들 파일:** `workshop/cutout/cutout.swift`, `workshop/engine/mask.h`

- [ ] Apple Vision의 `VNGeneratePersonInstanceMaskRequest`로 인물을 나눈다. 카메라가 고정되어 있으므로 연주자별 화면 영역으로 이름을 정한다. 영역은 `players.json`에서 읽는다.
- [ ] 먼저 `work/workshop-dev/players.json`을 만든다. 출처는 rev.1의 `work/ensemble-flow/<run>/analysis/index.md`에 있는 “Room, Lineup, Occlusions, Safe Crops & Negative Space” 절이다. 원본 영상이 같으므로 13개 연주에 그대로 쓸 수 있다. 1920×1080 기준 가로 범위는 트럼펫 20~560, 베이스 870~1220, 드럼 1400~1860이다. 트럼펫 연주자는 S004에서만 앉아 있다. 드럼 뒤 거울(가로 1360~1860, 세로 345~615)에 비친 얼굴은 연주자로 세지 않는다. 그 문서의 트럼펫 연주자 이름은 옛 표기이므로 옮기지 않는다.
- [ ] `layers`에 `behind`가 있는 구간만 원본 해상도로 분리한다. 마스크는 원본 파일과 프레임 번호로 저장해 미리보기와 최종본이 함께 쓴다.
- [ ] 엔진은 마스크에 영상과 같은 이동과 확대를 적용하고, 그래픽 위에 연주자를 다시 얹는다. 경계는 출력 비율에 맞춰 부드럽게 하고 앞뒤 프레임으로 떨림을 줄인다.
- [ ] 마스크가 비었거나 다른 연주자와 섞인 프레임을 목록으로 출력한다. 감독은 그래픽을 앞에 놓거나 연출을 바꾼다.

**확인:** Opus와 Astra의 작업 세션에서 `cutout`과 Chrome `bake`가 모두 동작하는지 본다. 한쪽만 안 되면 첫 곡 비교가 불공정해지므로 작업 8 전에 해결한다. 관악기, 베이스, 드럼 단독 화면을 각각 5초씩 만들어 악기, 심벌, 거울, 마이크 스탠드 경계를 1080p `still`로 본다. 쓸 수 있는 구도와 피할 구도를 `workshop/README.md`에 적고, 초당 처리 프레임 수를 기록한다.

품질이 부족하면 이 기능을 선택 사항으로 두고 다음 작업을 계속한다. SAM 2 설치는 사용자가 따로 승인할 때만 검토한다.

## 작업 4. 음악 지도

**만들 파일:** `workshop/music/map.py`, EF `references/ears.md`

**결과:** `<run>/music/S001.json`

```json
{
  "song": "S001", "title": {"text": "Autumn Leaves", "basis": "heard", "at": 88.2},
  "form": [{"at": 0, "end": 62.4, "part": "head-in", "lead": ["trumpet"], "basis": "heard"}],
  "beats": [0.41, 0.93], "hits": [{"t": 12.42, "who": "drums", "strength": 0.8, "basis": "measured"}],
  "energy": {"step": 0.1, "all": [], "trumpet": [], "bass": [], "drums": []},
  "moments": [{"at": 71.3, "end": 73, "who": "bass", "what": "솔로를 넘기며 웃음", "basis": "seen"}]
}
```

`part`는 `head-in`, `solo`, `trade`, `head-out`, `ending` 등을 쓰며 새 이름도 허용한다. `basis`는 `heard`, `seen`, `measured`, `inferred` 중 하나다. 예시의 숫자는 형식 설명용이다.

- [ ] `map prepare`는 곡별 원음을 짧은 MP3로 나눈다. 앞뒤를 조금 겹쳐 경계를 놓치지 않게 한다.
- [ ] `map measure`는 `analyze-beatgrid.py`의 박자와 타격, `direction/measure.py`의 대역 에너지를 합친다. 드럼, 베이스, 관악기 대역에서 타격과 세기를 따로 구한다. 여러 악기가 겹쳐 구분하기 어려운 타격에는 이름을 붙이지 않는다.
- [ ] 귀 담당이 MP3를 전부 듣고 `form`, `title`, `moments`를 채운다. 들은 범위를 파일에 적는다. 듣지 못하면 Astra가 전곡을 대신 듣는다. 둘 다 듣지 못하면 작업을 멈추고 사용자에게 알린다.

**확인:** 새 배정 방식은 작업 7에서 만들므로 여기서는 귀 담당을 `ears.md` 내용으로 직접 한 번 배정한다. S001의 구간과 곡명이 rev.1에서 직접 들은 기록(`analysis/S001.tsv`)과 맞는지 비교한다. 다르면 해당 시각을 다시 듣는다.

## 작업 5. 전편 미리보기, 승인, 최종본

**바꿀 파일:** `workshop/workshop.py`

- [ ] `assemble --size 720`은 바뀐 곡만 렌더한다. rev.3처럼 곡별 **무음 영상**만 길이를 지정해 다시 압축하지 않고 잇는다. 소리는 곡별 WAV를 이어 전편을 한 번만 AAC로 압축한다. AAC 파일을 곡마다 이으면 접점마다 작은 틈이 생겨 싱크가 밀린다. 곡의 소리 위치는 전편의 누적 프레임으로 계산한다. 곡마다 인코더 설정을 같게 한다. 곡은 동시에 2개씩 렌더하고, 측정해서 더 빠르면 늘린다.
- [ ] 결과는 새 `previews/pNN/`에 `film.mp4`, `chapters.txt`, `inputs.json`(곡별 내용 값과 곡 순서), `timing.json`으로 저장하고 이후 수정하지 않는다. 전편 720p는 약 2GB로 예상한다.
- [ ] `approve pNN --quote "사용자의 말"`은 사용자가 전편을 승인했을 때만 진행 담당이 실행한다. 승인한 `inputs.json`을 그 작품 폴더의 `approval.json`에 기록한다.
- [ ] 개발 확인에는 `approve pNN --dev`를 쓴다. `work/workshop-dev/` 안에서만 동작하고 `approval.json`에 `"purpose": "development"`를 남긴다. 실제 작품의 `assemble --final`은 이 기록을 승인으로 인정하지 않는다.
- [ ] 실제 작품에서 1080p 영상은 `assemble --final`로만 만든다. 그 전에 1080p로 확인할 때는 `still`을 쓴다.
- [ ] `assemble --final`은 `approval.json`과 현재 상태에서 **곡 목록, 곡 순서, 곡별 내용 값**을 비교한다. 출력 크기는 비교하지 않는다. 모두 같으면 1080p로 렌더한다. 하나라도 다르면 바뀐 곡이나 순서를 알리고 시작하지 않는다. 이때는 새 미리보기로 다시 승인받는다. 예외는 아래의 해상도 결함 수정뿐이다.
- [ ] **해상도 결함 수정.** 720p에서는 보이지 않고 1080p에서만 보이는 결함을 고칠 때 쓴다.
  1. 가능하면 해당 곡 폴더 안에서 고친다. 엔진을 고치면 모든 곡의 내용 값이 바뀌어 모든 곡이 아래 비교 대상이 된다.
  2. 내용 값이 바뀐 곡을 720p로 다시 렌더한다. 진행 담당이 고친 장면과 다른 두 곳 이상을 승인한 미리보기와 나란히 본다.
  3. 같아 보이면 `approve --fix S003 --reason "고친 내용" --compared 12.4,80.1,143`으로 새 내용 값, 이유, 비교한 시각을 `approval.json`에 덧붙인다. `assemble --final`은 이렇게 기록한 값도 승인된 것으로 보고 바뀐 곡만 다시 렌더한다. 최종본을 전달할 때 사용자에게 알린다.
  4. 달라 보이거나 판단하기 어려우면 새 미리보기를 만들어 다시 승인받는다.
- [ ] 진행 상황을 곡 단위로 출력한다. 중단하면 끝난 곡을 보존하고 남은 곡부터 다시 한다.
- [ ] 시작 전에 필요한 디스크 공간을 계산한다. 부족하면 멈추고 필요한 크기와 정리 후보를 알린다.

**확인:** rev.3의 13곡 계획을 모두 변환할 필요는 없다. S001, S002, S006 세 곡으로 720p 조립, 한 곡 수정 후 재조립, `approve --dev`, 1080p 최종본을 `work/workshop-dev/`에서 차례로 만든다. 승인 뒤 곡 순서를 바꾸면 최종 렌더가 시작되지 않는지도 본다. 결과로 전편 시간을 추정해 30분 목표와 비교한다.

**멈춤(문제가 있을 때만):** 추정한 전편 미리보기가 45분을 넘으면 원인과 줄일 방법을 보여 주고 묻는다. 720p에서 360p로 낮추는 것은 마지막 방법으로 쓴다.

## 작업 6. 지침 줄이기

**파일:** EM `AGENTS.md`, 새 `style/DIRECTION.md`, `style/VISUAL_QA.md`, `README.md`

- [ ] `DIRECTION.md`에 설계 7절의 방향을 감독에게 말하듯 쓴다. 연출에 관한 사용자 의견을 원문 그대로, 날짜와 함께 옮긴다. 작업 방식이나 구조에 관한 부분은 뺀다. 출처에서 찾지 못한 말은 요약하거나 지어내지 말고 “원문 확인 필요”로 남긴다.
- [ ] rev.3에서 좋았던 점과 “곡마다 같은 장치가 같은 순서로 반복된다”는 검수 지적을 함께 적는다.
- [ ] `AGENTS.md`를 여섯 가지 고정 규칙, 명령, 역할, 폴더 구조로 줄인다. `require-bindings` 표시와 GitHub 설치 안내는 뺀다. 테스트를 만들지 않는 조건은 유지한다.
- [ ] `VISUAL_QA.md`를 관객용 한 쪽으로 줄인다. 결함 목록과 “가장 밋밋한 세 곳과 더 과감한 대안”을 요청한다. 반복 횟수나 여백에 대한 감점 기준은 넣지 않는다.
- [ ] `STYLE_GUIDE.md`, `EDITING_FOUNDATION.md`, `TYPOGRAPHY.md`, `MOOD_AND_FEEL.md`, `HUMOR_AND_PERSONALITY.md`, `SKILL_BINDINGS.md`, `OVERLAYS.md`를 `git rm`으로 삭제한다. 먼저 이름 표기와 HyperFrames 무전송 조건을 새 문서로 옮긴다.
- [ ] README의 구조, 시작 방법, 미리보기 승인 방식을 짧게 고친다. `docs/`의 안내와 도식은 전편 납품 뒤 별도 작업으로 넘기고, README에 이전 구조 설명임을 표시한다.

**확인:** `wc -w AGENTS.md style/DIRECTION.md style/VISUAL_QA.md`로 약 1,500단어인지 본다. `REFERENCE_PLAYBOOK.md`는 선택 자료이고 사용자 의견 원문은 줄일 수 없으므로 합계에서 뺀다. 삭제한 파일을 가리키는 링크가 없는지 찾는다.

## 작업 7. `/ensemble-flow` 역할 바꾸기

**파일:** EF `SKILL.md`, `scripts/dispatch.sh`, `references/`, `README.md`

- [ ] `references/`를 `brief.md`, `ears.md`, `director.md`, `audience.md`, `deliver.md`, `ingest.md`로 다시 쓴다. `opus.md`, `astra.md`, `edit.md`, `creative.md`, `editorial.md`, `analysis.md`, `finish.md`는 삭제한다.
- [ ] `director.md`는 권한을 먼저 쓴다. 계획, 그래픽, `look.h`를 자유롭게 만들고 직접 렌더하고 화면을 보며 고친다. 고정 규칙 여섯 가지와 결과 위치만 요구한다. 샷 수, 그래픽 수, 효과 종류는 지정하지 않는다.
- [ ] `audience.md`에는 미리보기, 챕터, 연속 화면 묶음만 준다. 콘셉트와 제작 기록은 보여 주지 않는다.
- [ ] `dispatch.sh`의 역할을 아래처럼 바꾼다. 기존의 경로 확인, 접수 기록, 재시도, 복구 동작은 유지하고 `SKILL_BINDINGS.md`를 읽는 부분은 없앤다.

| 명령 | 모델과 effort | 시점 |
|---|---|---|
| `ingest` | gemini-helium medium | 요청할 때만 |
| `ears` | gemini-4-neon high | 시작할 때 |
| `trial first`, `trial second` | 무작위 순서의 Opus 5.6 xhigh와 Astra xhigh | 첫 작품에서만. 첫 번째가 끝난 뒤 두 번째를 시작 |
| `director opus` 또는 `director astra` | 고른 모델 xhigh | 비교 제작이 없는 다음 작품 |
| `audience` | 감독과 다른 모델, high | 전편 미리보기 뒤 한 번 |
| `follow` | 기존 세션 | 의견 전달, 전편 제작, 수정 |

- [ ] `trial`은 처음 실행할 때 제작 순서를 무작위로 정해 `first-song/order.txt`에 적는다. 재시도와 복구에서는 다시 뽑지 않는다. 작업 폴더는 `first-song/a`, `b`로 나눈다. 둘 다 끝난 뒤 `1.mp4`, `2.mp4`를 무작위로 붙인다. 실행 순서와 번호가 이어지지 않으므로 Orca 화면에서 어느 모델이 먼저 일했는지 보여도 제작자를 알 수 없다. 파일 정보에도 모델 이름을 남기지 않는다.
- [ ] 비교 제작 요청문에는 상대 폴더와 `order.txt`를 읽지 말 것, `workshop/`을 고치지 말고 자기 폴더에 복사해 바꿀 것, 렌더를 포함해 1시간이 지나면 마지막 완성본을 제출하고 완성본이 없으면 미완성으로 알릴 것을 적는다.
- [ ] `SKILL.md`에 설계 6.2의 여덟 단계와 세 번의 사용자 확인(첫 곡, 전편, 최종본)을 적는다. **전편 승인은 1080p 렌더 승인을 포함한다.** 다시 묻지 않고 최종 렌더를 시작한다. 버전은 2.0.0으로 올린다.
- [ ] EF의 전역 문서에는 출연자 이름과 프로젝트 경로를 넣지 않는다.
- [ ] `bash ../ensemble-flow/scripts/install.sh`로 로컬에 설치한다. 출력된 백업 경로를 기록한다. 설치 전에 진행 중인 Run이 없는지 확인한다.

**확인:** 설치된 `SKILL.md`의 버전이 2.0.0이고 저장소와 내용이 같다. `trial`과 `audience`가 만드는 요청문을 실행 없이 출력해 읽는다. 이를 위해 `dispatch.sh`에 `--print` 옵션을 둔다.

## 작업 8. 첫 곡 비교 제작

- [ ] 새 Run을 만든다. 작업 3의 `players.json`을 복사하고 brief에 출처를 적는다. 연주자 이름과 악기는 사용자가 정정한 표기를 반영한다. 곡명은 rev.1에서 들은 제목을 귀 담당이 다시 확인한다.
- [ ] 귀 담당이 13개 연주의 음악 지도를 만든다.
- [ ] 진행 담당이 HEAD IN, 여러 솔로, HEAD OUT이 모두 있는 곡을 고른다.
- [ ] `trial first`가 끝난 뒤 `trial second`를 시작한다. 두 번 모두 같은 커밋의 `workshop/`을 쓴다. 각각 렌더를 포함해 1시간이다. 감독은 360p로 자주 확인하고 720p 완성본을 낸다.
- [ ] 둘 다 끝나면 번호를 무작위로 붙여 `first-song/1.mp4`, `2.mp4`를 사용자에게 보여 준다. 제작자는 밝히지 않는다.

**멈춤:** 사용자가 하나를 고르거나 의견을 줄 때까지 기다린다. 둘 다 마음에 들지 않으면 작업 9로 넘어가지 않는다.

- [ ] 고른 뒤 제작자를 공개하고 의견을 `DIRECTION.md`에 원문으로 남긴다.
- [x] 새 엔진이 쓰인 것을 확인했으므로 `scripts/prepare-grade.py`, `style/presets/`, `style/overlay.py`, `remotion/src/graphics/`를 `git rm`으로 삭제한다.
  - 2026-12-22 첫 작품을 마친 뒤 사용자의 요청으로 지웠다. OpenMontage 스킬 다섯 개의 설명도 옛 역할(B, C) 대신 감독이 골라 읽는 참고 글로 고쳤다.

## 작업 9. 전편 미리보기

- [ ] 고른 감독이 첫 곡에 의견을 반영하고 나머지 곡을 만든다. 곡을 시작할 때마다 `concept.md`에서 앞 곡과 무엇을 다르게 할지 정한다.
- [ ] 720p 전편을 `previews/p01/`에 만든다. 실제 시간을 30분 목표와 비교한다.
- [ ] 관객이 한 번 검수한다. 감독은 결함을 고치고, 밋밋한 곳의 대안을 채택할지 정해 이유를 적는다. 고친 곡만 다시 렌더해 `p02`를 만든다.

**멈춤:** `p02`의 경로, 챕터, 바뀐 곡, 알고 있는 한계를 전달하고 사용자의 의견을 기다린다. 승인하면 바로 1080p로 렌더한다는 점도 함께 알린다. 의견이 있으면 해당 곡만 고쳐 다음 번호로 다시 보여 준다. 사용자가 승인할 때까지 반복한다. 승인인지 분명하지 않으면 묻는다.

## 작업 10. 1080p 최종본

- [ ] 사용자가 전편을 승인하면 그 말을 `approve`에 넣고 바로 `assemble --final`을 실행한다. 1080p 렌더 여부를 따로 묻지 않는다.
- [ ] 진행 담당이 곡마다 세 곳 이상을 골라 최종본과 승인한 미리보기의 같은 시각을 나란히 본다. 작은 글자, 인물 경계, 크게 확대한 화면을 포함한다.
- [ ] 해상도 때문에 생긴 결함만 작업 5의 “해상도 결함 수정” 절차로 고친다. 연출을 바꿔야 하면 사용자에게 먼저 묻는다.
- [ ] `output/ensemble-flow/<run-id>/`에 `master.mp4`와 `chapters.txt`를 둔다. 챕터는 `00:00`부터 시작한다.

**멈춤:** 사용자가 최종본을 rev.3과 비교하고 완료 여부를 정한다. 게시하지 않는다.

## 작업 11. 정리

- [x] 감독이 다음 작품에 쓸 만한 재료와 효과를 제안하고, 사용자가 고른 것만 `workshop/`에 옮긴다. 사용자가 남길 재료가 없다고 정하면 그 결정을 기록하고 이 단계를 완료로 본다.
  - 2026-12-22 사용자가 고른 네 가지: 오려 내기 보정(`mend`), 그림에 매단 실사 창과 소리에 눌리는 스프링(`rig`), 회전 날개와 물결 전환(`turns.h`). 그래픽 순간을 모아 보는 `still --layers`도 함께 넣었다.
- [x] 미리보기, 수정, 최종본의 실제 시간을 README의 예상 시간으로 바꾼다.
- [ ] 전체 변경을 요약하고 푸시와 릴리스 여부를 사용자에게 묻는다. `docs/`의 안내와 도식 갱신은 별도 작업으로 제안한다.
  - 2026-12-22 `docs/`의 안내와 도식을 새 구조로 다시 썼다. 스킬 배정표, 옛 구조도, Shotcraft 색인은 사용자의 확인을 받아 지웠다. 푸시와 릴리스는 아직 정하지 않았다.

## 위험과 대응

| 위험 | 확인 시점 | 대응 |
|---|---|---|
| 인물 분리나 Chrome 그래픽이 느리다 | 작업 2, 3, 5 | 필요한 구간만 만들고 마스크를 재사용한다. SVG로 바꿀 수 있는 것은 바꾼다. |
| Opus나 Astra 세션에서 하드웨어 인코더를 쓸 수 없다 | 작업 1 | 원인을 확인하고 권한 범위 안에서 실행 위치를 정한다. 막힌 설정을 우회하지 않는다. |
| 미리보기와 1080p의 느낌이 다르다 | 작업 1, 5, 10 | 모든 크기를 같은 기준 좌표에서 계산하고, 감독이 1080p `still`로 미리 본다. |
| 긴 작업에서 감독의 콘셉트가 흐려진다 | 작업 9 | `concept.md`를 곡마다 갱신하고 새 세션도 이 파일부터 읽는다. |
| 디스크가 부족하다 | 작업 5, 9, 10 | 렌더 전에 계산하고 멈춘다. 휴지통의 rev.4를 비울지는 사용자가 정한다. |
