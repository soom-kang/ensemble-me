// 글자를 경로로 다룬다. 글자마다 움직이고, 휘고, 늘리고, 조각낼 수 있다.
import React from 'react';
import outlines from '@glyphs';
import {rand} from './time';

type Font = {cap: number; x: number; glyphs: Record<string, {w: number; d: string}>; kern: Record<string, number>};
export type Glyph = {ch: string; i: number; x: number; w: number; d: string};   // x는 글자 가운데, d는 그 글자의 (0,0)이 가운데 기준선
export type Point = [number, number];
const fonts = outlines as unknown as Record<string, Font>;
export const hasFont = (f: string) => f in fonts;

const num = /[MLQCZ]|-?\d*\.?\d+(?:e-?\d+)?/g;
type Seg = {c: string; p: number[]};
const parsed = new Map<string, Seg[]>();
export function segments(d: string): Seg[] {
  const old = parsed.get(d); if (old) return old;
  const out: Seg[] = [];
  for (const k of d.match(num) ?? []) if (/[A-Z]/.test(k)) out.push({c: k, p: []}); else out[out.length - 1].p.push(+k);
  parsed.set(d, out); return out;
}
const r = (v: number) => Math.round(v * 100) / 100;
export const write = (s: Seg[]) => s.map(q => q.c + q.p.map(r).join(' ')).join('');
// 경로의 모든 점을 f로 옮긴다. 휘는 변형이면 detail을 늘려 직선과 곡선을 잘게 나눈다
export function warp(d: string, f: (x: number, y: number) => Point, detail = 1): string {
  const out: Seg[] = []; let x = 0, y = 0, sx = 0, sy = 0;
  const push = (c: string, p: number[]) => out.push({c, p: p.reduce<number[]>((a, _, i) => i % 2 ? a : a.concat(f(p[i], p[i + 1])), [])});
  const line = (X: number, Y: number) => { for (let i = 1; i <= detail; i++) push('L', [x + (X - x) * i / detail, y + (Y - y) * i / detail]); };
  for (const {c, p} of segments(d)) {
    if (c === 'M') { push('M', p); [sx, sy] = p; }
    else if (c === 'L') line(p[0], p[1]);
    else if (c === 'Z') { if (detail > 1 && (x !== sx || y !== sy)) line(sx, sy); out.push({c: 'Z', p: []}); x = sx; y = sy; continue; }
    else {
      const q = c === 'Q' ? [x + (p[0] - x) * 2 / 3, y + (p[1] - y) * 2 / 3, p[2] + (p[0] - p[2]) * 2 / 3, p[3] + (p[1] - p[3]) * 2 / 3, p[2], p[3]] : p;
      const at = (t: number, k: number) => (1 - t) ** 3 * (k ? y : x) + 3 * (1 - t) ** 2 * t * q[k] + 3 * (1 - t) * t * t * q[2 + k] + t ** 3 * q[4 + k];
      const slope = (t: number, k: number) => 3 * ((1 - t) ** 2 * (q[k] - (k ? y : x)) + 2 * (1 - t) * t * (q[2 + k] - q[k]) + t * t * (q[4 + k] - q[2 + k]));
      for (let i = 0; i < detail; i++) {
        const a = i / detail, b = (i + 1) / detail, h = (b - a) / 3;
        push('C', [at(a, 0) + slope(a, 0) * h, at(a, 1) + slope(a, 1) * h, at(b, 0) - slope(b, 0) * h, at(b, 1) - slope(b, 1) * h, at(b, 0), at(b, 1)]);
      }
    }
    [x, y] = p.slice(-2);
  }
  return write(out);
}
export type TypeOptions = {font?: string; size?: number; track?: number; align?: 'start' | 'middle' | 'end'};
// 글자들을 한 줄로 놓는다. 결과의 x는 align 기준점에서의 거리
export function setType(text: string, {font = 'Impact', size = 100, track = 0, align = 'middle'}: TypeOptions = {}) {
  const f = fonts[font]; if (!f) throw new Error(`글꼴 이름을 fonts.json에 추가한다: ${font} (있는 이름: ${Object.keys(fonts).join(', ')})`);
  const k = size / 1000, glyphs: Glyph[] = []; let x = 0;
  Array.from(text).forEach((ch, i, all) => {
    const g = f.glyphs[ch]; if (!g) throw new Error(`${font}에 없는 글자: ${ch}`);
    x += (i ? f.kern[all[i - 1] + ch] ?? 0 : 0) * k; const w = g.w * k;
    glyphs.push({ch, i, x: x + w / 2, w, d: warp(g.d, (a, b) => [a * k - w / 2, b * k])}); x += w + track;
  });
  const width = x - track, off = align === 'middle' ? -width / 2 : align === 'end' ? -width : 0;
  return {glyphs: glyphs.map(g => ({...g, x: g.x + off})), width, cap: f.cap * k, xHeight: f.x * k};
}
// 너비에 맞는 글자 크기
export const fit = (text: string, width: number, max: number, o: TypeOptions = {}) => Math.min(max, 100 * width / setType(text, {...o, size: 100, track: (o.track ?? 0)}).width);
// 한 줄 전체를 경로 하나로 합친다
export const linePath = (text: string, o: TypeOptions = {}) => setType(text, o).glyphs.map(g => warp(g.d, (x, y) => [x + g.x, y])).join('');

export type Paint = {fill?: string; ink?: string; line?: number; depth?: number; angle?: number; side?: string; shine?: string};
// 만화 간판 글자의 층: 입체 옆면, 잉크 외곽선, 면, 빛
export function Ink({d, fill = '#fff0cb', ink = '#081835', line = 10, depth = 0, angle = 55, side, shine}: Paint & {d: string}) {
  const dx = Math.cos(angle * Math.PI / 180) * depth, dy = Math.sin(angle * Math.PI / 180) * depth, n = Math.max(1, Math.ceil(depth / 3));
  const pen = {strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const};
  return <g>
    {depth > 0 && <g fill={ink} stroke={ink} strokeWidth={line * 2} {...pen}><path d={d} transform={`translate(${r(dx)} ${r(dy)})`}/></g>}
    {line > 0 && <path d={d} fill={ink} stroke={ink} strokeWidth={line * 2} {...pen}/>}
    {depth > 0 && <g fill={side ?? ink}>{Array.from({length: n}, (_, i) => <path key={i} d={d} transform={`translate(${r(dx * (n - i) / n)} ${r(dy * (n - i) / n)})`}/>)}</g>}
    {depth > 0 && line > 0 && <path d={d} fill={ink} stroke={ink} strokeWidth={line * .9} {...pen}/>}
    <path d={d} fill={fill}/>
    {shine && <path d={d} fill="none" stroke={shine} strokeWidth={Math.max(1.5, line * .22)} transform={`translate(${-line * .12} ${-line * .12})`} {...pen}/>}
  </g>;
}
type Move = {x?: number; y?: number; rot?: number; sx?: number; sy?: number; skew?: number; hide?: boolean; fill?: string; warp?: (x: number, y: number) => Point; detail?: number};
// 글자마다 다른 움직임. each가 돌려준 값만큼 옮기고, 돌리고, 늘린다
export function Letters({text, x = 0, y = 0, each, paint = {}, order = 'front', ...o}: TypeOptions & {text: string; x?: number; y?: number; each?: (g: Glyph, n: number) => Move | null; paint?: Paint | ((g: Glyph) => Paint); order?: 'front' | 'back'}) {
  const {glyphs} = setType(text, o); const list = glyphs.map(g => ({g, m: each?.(g, glyphs.length) ?? {}})).filter(({g, m}) => g.d && !m.hide);
  if (order === 'back') list.reverse();
  return <g transform={`translate(${r(x)} ${r(y)})`}>{list.map(({g, m}) => {
    const p = typeof paint === 'function' ? paint(g) : paint;
    return <g key={g.i} transform={`translate(${r(g.x + (m.x ?? 0))} ${r(m.y ?? 0)}) rotate(${r(m.rot ?? 0)}) skewX(${r(m.skew ?? 0)}) scale(${r(m.sx ?? 1)} ${r(m.sy ?? 1)})`}>
      <Ink d={m.warp ? warp(g.d, m.warp, m.detail ?? 3) : g.d} {...p} {...(m.fill ? {fill: m.fill} : {})}/></g>;
  })}</g>;
}
// 한 줄을 위아래 곡선 사이에 채운다. top과 bottom은 0~1 위치에서의 높이(y)
export function envelope(text: string, width: number, top: (u: number) => number, bottom: (u: number) => number, o: TypeOptions = {}) {
  const s = setType(text, {...o, size: 100, align: 'start'}), k = width / s.width;
  return s.glyphs.map(g => ({ch: g.ch, i: g.i, u: g.x / s.width, d: warp(g.d, (x, y) => { const X = (x + g.x) * k, u = X / width, v = -y / s.cap; return [X - width / 2, bottom(u) + (top(u) - bottom(u)) * v]; }, 4)}));
}
// 직선 여러 개로 글자를 조각낸다. 조각마다 clip과 흩어질 방향을 준다
export function shards(w: number, h: number, n: number, seed = 1) {
  const cx = (rand(seed, 90) - .5) * w * .4, cy = -h * .5 + (rand(seed, 91) - .5) * h * .3, R = Math.hypot(w, h) * 1.2;
  const cuts = Array.from({length: n}, (_, i) => (i + (rand(seed, i) - .5) * .7) * 2 * Math.PI / n);
  return cuts.map((a, i) => { const b = i + 1 < n ? cuts[i + 1] : cuts[0] + 2 * Math.PI, m = (a + b) / 2; const p = (q: number) => `${r(cx + R * Math.cos(q))} ${r(cy + R * Math.sin(q))}`;
    return {clip: `M${r(cx)} ${r(cy)}L${p(a)}L${p(m)}L${p(b)}Z`, dx: Math.cos(m), dy: Math.sin(m), spin: rand(seed, i + 50) - .5}; });
}
let ids = 0;
// 조각난 글자. k가 0이면 붙어 있고 커질수록 흩어진다
export function Shatter({text, k, n = 7, seed = 1, reach = 260, paint = {}, ...o}: TypeOptions & {text: string; k: number; n?: number; seed?: number; reach?: number; paint?: Paint}) {
  const s = setType(text, o), d = linePath(text, o), id = `s${ids++}`;
  if (k <= 0) return <Ink d={d} {...paint}/>;
  return <g>{shards(s.width, s.cap, n, seed).map((q, i) => <g key={i} transform={`translate(${r(q.dx * reach * k)} ${r(q.dy * reach * k + 90 * k * k)}) rotate(${r(q.spin * 70 * k)})`}>
    <clipPath id={`${id}-${i}`}><path d={q.clip}/></clipPath><g clipPath={`url(#${id}-${i})`}><Ink d={d} {...paint}/></g></g>)}</g>;
}
// 가로 띠로 잘라 어긋나게 민 글자. shift(i)는 띠마다의 이동 거리
export function Sliced({text, bands = 6, shift, paint = {}, ...o}: TypeOptions & {text: string; bands?: number; shift: (i: number) => number; paint?: Paint}) {
  const s = setType(text, o), d = linePath(text, o), id = `b${ids++}`, pad = (paint.line ?? 10) + (paint.depth ?? 0) + 4, h = (s.cap * 1.3 + pad * 2) / bands;
  return <g>{Array.from({length: bands}, (_, i) => { const y = -s.cap - pad + i * h; return <g key={i} transform={`translate(${r(shift(i))} 0)`}><clipPath id={`${id}-${i}`}><rect x={-6000} width={12000} y={y} height={h + .4}/></clipPath><g clipPath={`url(#${id}-${i})`}><Ink d={d} {...paint}/></g></g>; })}</g>;
}
export const resetIds = () => { ids = 0; };
