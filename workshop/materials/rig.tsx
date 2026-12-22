// 실사 칸과 똑같이 움직이는 그림. 움직임과 창은 rig.py가 만들어 props로 넘긴다.
import React from 'react';
import type {Cue} from './time';
export type Hole = {x?: number; y?: number; r?: number; points?: [number, number][]};
export type Rig = {track: number[][]; holes: Hole[]};
export type Pose = {x: number; y: number; scale: number; rot: number};
type P = {c: Cue; children?: React.ReactNode};

// [시각, 값, ...]의 목록에서 지금 값을 읽는다. 엔진이 칸의 모양을 읽는 방법과 같다
export function follow(rows: number[][], t: number) {
  let i = rows.findIndex(r => r[0] > t);
  if (i === 0) return rows[0].slice(1);
  if (i < 0) return rows[rows.length - 1].slice(1);
  const a = rows[i - 1], b = rows[i], k = (t - a[0]) / (b[0] - a[0] || 1);
  return a.slice(1).map((v, n) => v + (b[n + 1] - v) * k);
}
export const pose = (c: Cue, rig: Rig): Pose => { const [x, y, scale = 1, rot = 0] = follow(rig.track, c.at + c.t); return {x, y, scale, rot}; };
// 그림의 한 점이 화면 어디에 있는지. 두 그림을 줄로 이을 때 쓴다
export const spot = (p: Pose, x = 0, y = 0): [number, number] => { const a = p.rot * Math.PI / 180, c = p.scale * Math.cos(a), s = p.scale * Math.sin(a); return [p.x + x * c - y * s, p.y + x * s + y * c]; };

// 그림을 움직임에 태운다. 안쪽 좌표는 그림의 중심에서 잰다
export function Ride({c, rig, children}: P & {rig: Rig}) {
  const p = pose(c, rig);
  return <g transform={`translate(${p.x} ${p.y}) rotate(${p.rot}) scale(${p.scale})`}>{children}</g>;
}
// 화면 좌표로 그린 것에 창을 뚫는다. 배경과 Ride를 함께 감싼다. 창 테두리는 바깥에 따로 그려 구멍 가장자리를 덮는다
export function Punch({c, rigs, children}: P & {rigs: Rig[]}) {
  const holes = rigs.flatMap(rig => { const p = pose(c, rig); return rig.holes.map(h => {
    if (h.r === undefined) return 'M' + h.points!.map(q => spot(p, q[0], q[1]).map(v => v.toFixed(2)).join(' ')).join('L') + 'Z';
    const [x, y] = spot(p, h.x, h.y), r = h.r * p.scale; return `M${(x - r).toFixed(2)} ${y.toFixed(2)}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0Z`; }); }).join(''), id = 'punch' + [...holes].reduce((h, q) => (h * 31 + q.charCodeAt(0)) >>> 0, 7);
  return <><defs><clipPath id={id}><path d={'M-400 -400H2320V1480H-400Z' + holes} clipRule="evenodd"/></clipPath></defs><g clipPath={`url(#${id})`}>{children}</g></>;
}
