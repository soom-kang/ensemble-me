# 그래픽 재료

바로 쓰거나, 복사해서 고치거나, 무시하고 새로 그린다. 여기에 없는 그래픽을 만드는 것이 기본이다.

```tsx
// film/S001/gfx/solo.tsx
import {Letters} from '@workshop/type';
import {accent, back, onHits, type Cue} from '@workshop/time';
export default function Solo(c: Cue) {
  const at = onHits(c, 4, {who: 'drums', to: 2});            // 글자를 드럼 타격에 하나씩 맞춘다
  return <Letters text={c.props.text ?? 'SOLO'} font="Impact" size={420} x={960} y={620}
    paint={{fill: '#ffd23f', depth: 28, side: '#ee4035', line: 12}}
    each={g => ({hide: c.t < at[g.i], sy: back((c.t - at[g.i]) / .16) * (1 + .3 * accent(c, {lag: g.i * .02}))})}/>;
}
```

좌표는 1920×1080, 시간 `c.t`는 그래픽이 시작된 뒤의 초다. 반환값은 `<g>`나 `<svg>`다. `Math.random` 대신 `rand(seed)`를 쓴다.

| 파일 | 내용 |
|---|---|
| [time.ts](time.ts) | `accent`(타격 세기, `who`로 악기 선택), `hit`(가까운 타격), `onHits`(조각을 타격에 배분), `beat`, `back`·`elastic`·`smooth`, `rand`·`wobble` |
| [type.tsx](type.tsx) | `Letters`(글자마다 이동·회전·늘림·`warp`), `envelope`(두 곡선 사이에 채우기), `Shatter`(조각), `Sliced`(가로 띠), `Ink`(외곽선·입체), `warp`·`linePath`·`setType`(글자 외곽선 직접 다루기) |
| [comic.tsx](comic.tsx) | `Boom`, `Balloon`, `Caption`, `Cover`, `SpeedLines`, `Rush`, `DotSweep`, `Snap`, `FlyThrough`, `Break`, `Window`, `BrushFrame`, 도구 `brush`·`torn`·`burst`·`Dots` |
| [retro.tsx](retro.tsx) | rev.3에서 쓴 `Marquee`, `Wave`, `Shout`, `Face`, `Records`, `Title`, `Fan`과 `Drop` |
| [tube.tsx](tube.tsx) | 텔레비전 글자 `TubeText`, `Credit`, `Pointer`, `Say`, `Mast` |
| [rig.py](rig.py), [rig.tsx](rig.tsx) | 실사 칸과 그림을 같은 움직임에 묶는다. 날아가는 그림에 뚫린 창, 악기 소리에 눌리는 스프링. 계획을 만드는 스크립트에서 `rig.py`로 움직임을 정하고, 그림은 `Ride`(움직임)와 `Punch`(창 뚫기)로 감싼다 |
| [looks.h](looks.h) | 화면 전체 효과. 곡의 `look.h`에서 불러 쓴다 |
| [turns.h](turns.h) | 회전 날개(`fan`)와 물결(`ripple`) 전환. 곡의 `look.h`에서 불러 쓴다 |

계획에서 바로 쓸 때는 `{"src": "@workshop/comic", "name": "Boom", "props": {...}}`로 적는다. 바꿀 수 있는 `props`는 각 함수의 첫 줄에 있다.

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
