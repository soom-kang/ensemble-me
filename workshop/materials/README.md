# 그래픽 재료

바로 쓰거나, 복사해서 고치거나, 무시하고 새로 그린다. 여기에 없는 그래픽을 만드는 것이 기본이다.

```tsx
// film/S001/gfx/solo.tsx
import {Letters} from '@workshop/type';
import {accent, back, onHits, type Cue} from '@workshop/time';
export default function Solo(c: Cue) {
  const text: string = c.props.text;                         // 문구는 계획의 props에서 받는다
  const at = onHits(c, text.length, {to: 2});                // 글자를 이 층의 follow가 고른 타격에 하나씩 맞춘다
  const when = (i: number) => at[i] ?? at.at(-1) ?? -1;      // 모자라면 마지막 타격에 함께, 하나도 없으면 처음부터 보인다
  return <Letters text={text} font="Impact" size={420} x={960} y={620}
    paint={{fill: '#ffd23f', depth: 28, side: '#ee4035', line: 12}}
    each={g => ({hide: c.t < when(g.i), sy: back((c.t - when(g.i)) / .16) * (1 + .3 * accent(c, {lag: g.i * .02}))})}/>;
}
```

좌표는 1920×1080, 시간 `c.t`는 그래픽이 시작된 뒤의 초다. 반환값은 `<g>`나 `<svg>`다. `Math.random` 대신 `rand(seed)`를 쓴다.

**음악 반응.** [새 형식](../README.md#편성-형식)에서는 계획의 `follow`가 누구의 어떤 소리를 따를지 정하고, 그 결과만 `c.hits`로 들어온다. 그래서 `accent`, `hit`, `onHits`에 `who`를 넘기지 않는다. `accent`는 `hit`이면 타격 뒤 잦아들고, `sustain`과 `phrase`면 `end`까지 유지된다. `c.hits`, `c.beats`, `c.downbeats`의 시각은 이미 그래픽 시작 기준이다. 곡 기준 시각은 `c.at`뿐이다. 확인되지 않은 박자는 비어 있고, 타격이 모자라면 `onHits`는 있는 시점만 돌려준다. `{who: 'drums'}`처럼 악기 이름으로 고르는 방식은 옛 형식 작품에만 쓴다.

| 파일 | 내용 |
|---|---|
| [time.ts](time.ts) | `accent`(반응 세기), `hit`(가까운 타격), `onHits`(조각을 타격에 배분), `beat`, `back`·`elastic`·`smooth`, `rand`·`wobble` |
| [type.tsx](type.tsx) | `Letters`(글자마다 이동·회전·늘림·`warp`), `envelope`(두 곡선 사이에 채우기), `Shatter`(조각), `Sliced`(가로 띠), `Ink`(외곽선·입체), `warp`·`linePath`·`setType`(글자 외곽선 직접 다루기) |
| [comic.tsx](comic.tsx) | `Boom`, `Balloon`, `Caption`, `Cover`, `SpeedLines`, `Rush`, `DotSweep`, `Snap`, `FlyThrough`, `Break`, `Window`, `BrushFrame`, 도구 `brush`·`torn`·`burst`·`Dots` |
| [retro.tsx](retro.tsx) | rev.3에서 쓴 `Marquee`, `Wave`, `Shout`, `Face`, `Records`, `Title`, `Fan`과 `Drop` |
| [tube.tsx](tube.tsx) | 텔레비전 글자 `TubeText`, `Credit`, `Pointer`, `Say`, `Mast` |
| [rig.py](rig.py), [rig.tsx](rig.tsx) | 실사 칸과 그림을 같은 움직임에 묶는다. 날아가는 그림에 뚫린 창, 소리에 눌리는 스프링. 호출 방법은 `rig.py` 첫머리에 있다. 계획을 만드는 스크립트에서 `rig.py`로 움직임을 정하고, 그림은 `Ride`(움직임)와 `Punch`(창 뚫기)로 감싼다 |
| [looks.h](looks.h) | 화면 전체 효과. 곡의 `look.h`에서 불러 쓴다 |
| [turns.h](turns.h) | 회전 날개(`fan`)와 물결(`ripple`) 전환. 곡의 `look.h`에서 불러 쓴다 |

계획에서 바로 쓸 때는 `{"src": "@workshop/comic", "name": "Boom", "props": {...}}`로 적는다. 바꿀 수 있는 `props`는 각 함수의 첫 줄에 있다. 곡명 같은 문구는 확인된 원문을 `props`로 넘긴다. 넘기지 않으면 그 글자는 나오지 않는다. `tube`의 글자판에 없는 글자나 소문자가 있으면 이름 전체를 SVG 글자로 그려 대소문자를 지킨다.

**연주자 표기.** 새 형식에서 `tube`의 `Credit`은 층의 `credit`이 가리킨 사람과 악기만 쓴다.

```json
{"src": "@workshop/tube", "name": "Credit", "at": 8, "end": 12,
 "credit": {"who": "P01", "instrument": "Guitar"}, "props": {"x": 1300, "y": 700, "width": 660, "dir": -1}}
```

- 화면에는 `players.json`의 `label`과 여기에 고른 `instrument`가 원문 그대로 나온다. `instrument`를 빼면 이름만 나온다.
- `credit.who`에는 그 곡의 참여자를 쓴다. 계획에 `credits`가 있으면 그 목록에 있는 사람만 쓸 수 있다. 다른 ID나 그 사람의 `instruments`에 없는 표기를 쓰면 곡과 층을 알리고 멈춘다.
- 화면에서 보호할 `who`, 따를 소리인 `follow`와는 별개다. 셋이 서로 달라도 되고, 하나를 적어도 나머지는 채워지지 않는다.
- `credit`이 없으면 아무것도 그리지 않는다. `credit` 없이 `props`에 `name`이나 `role`을 적으면 멈추고, 함께 적으면 `credit`만 쓴다. 옛 형식 작품은 그대로 `props`의 `name`과 `role`을 쓴다.
- 긴 이름과 악기는 각각 `width` 안에 들어가도록 줄어든다. 글자가 너무 작으면 `width`를 넓힌다.

직접 만든 그림에서 `Credit`을 감쌀 때도 계획의 그 층에 `credit`을 적고 `c`를 통째로 넘긴다. 글자를 새로 그릴 때는 `c.credit?.name`과 `c.credit?.role`을 쓴다.

```tsx
// film/S001/gfx/intro.tsx
import {Credit, type CreditCue} from '@workshop/tube';
export default function Intro(c: CreditCue) { return <g transform="rotate(-4 960 700)"><Credit {...c}/></g>; }
```

```tsx
// 둥근 창이 뚫린 채 날아가는 그림. 계획의 props는 rig.props(move, holes), 실사 칸은 rig.panels(move, holes, cells)
import {Punch, Ride} from '@workshop/rig';
import type {Cue} from '@workshop/time';
export default function Ship(c: Cue) {
  const r = c.props.rig;
  return <g>
    <Punch c={c} rigs={[r]}><rect width={1920} height={1080} fill="#0c2050"/><Ride c={c} rig={r}><Hull/></Ride></Punch>
    <Ride c={c} rig={r}>{r.holes.map((h, i) => <circle key={i} cx={h.x} cy={h.y} r={h.r + 5} fill="none" stroke="#ffca38" strokeWidth={14}/>)}</Ride>
  </g>;
}
```

글꼴 이름은 [fonts.json](fonts.json)에 있다. 이 Mac에 설치된 다른 글꼴은 작품 폴더나 곡 폴더의 `fonts.json`에 `{"이름": "PostScript 이름"}`으로 더한다(`fc-list : family postscriptname`으로 찾는다). 한글은 `Letters` 대신 `<text fontFamily="...">`를 쓴다.

`"engine": "chrome"` 층은 Remotion의 `continueRender`와 캔버스, WebGL을 쓸 수 있다. 시각은 `useCurrentFrame` 대신 넘겨받은 `t`를 쓴다. 투명 배경이며 출력 크기마다 따로 만든다.
