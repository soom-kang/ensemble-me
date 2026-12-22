// 미국 만화 인쇄물의 재료: 망점, 거친 잉크, 속도선, 말풍선, 표지, 글자 충격. 그대로 쓰거나 복사해서 고친다.
import React from 'react';
import outlines from '@glyphs';
import {Ink, Letters, Shatter, envelope, setType, type Glyph, type Paint, type Point, type TypeOptions} from './type';
import {PI, accent, back, clamp, elastic, mix, onHits, out, rand, since, smooth, span, wobble, type Cue} from './time';

export const color = {ink: '#0b1026', paper: '#fbeecb', yellow: '#ffd23f', red: '#ee4035', cyan: '#36c5e0', blue: '#1c4fd6', magenta: '#e0348b'};
const {ink, paper, yellow, red, cyan} = color;
const n1 = (v: number) => Math.round(v * 10) / 10;
export const poly = (p: Point[]) => 'M' + p.map(q => n1(q[0]) + ' ' + n1(q[1])).join('L') + 'Z';

// 글꼴에 없는 글자(한글 등)가 하나라도 있으면 그 줄 전체를 SVG text로 쓴다. 표기와 대소문자는 원문 그대로 둔다
export const plain = (text: string, font = 'Impact') => { const f = (outlines as unknown as Record<string, {glyphs: object}>)[font]; return !!f && Array.from(text).some(ch => !(ch in f.glyphs)); };
export function Plain({text, size = 100, align = 'middle', paint = {}}: {text: string; size?: number; align?: TypeOptions['align']; paint?: Paint}) {
  const {fill = '#fff0cb', ink: edge = '#081835', line = 10, depth = 0, angle = 55, side = edge} = paint, a = angle * PI / 180;
  const o = {textAnchor: align, fontFamily: 'Apple SD Gothic Neo', fontWeight: 900, fontSize: size, xmlSpace: 'preserve'}, pen = {...o, stroke: edge, strokeWidth: line * 2, strokeLinejoin: 'round' as const};
  return <g>{depth > 0 && <text {...pen} x={n1(depth * Math.cos(a))} y={n1(depth * Math.sin(a))} fill={side}>{text}</text>}{line > 0 && <text {...pen} fill={edge}>{text}</text>}<text {...o} fill={fill}>{text}</text></g>;
}
// setType과 fit의 짝. SVG text로 쓸 줄은 너비를 잴 수 없어 넉넉히 어림한다
export function typeset(text: string, o: TypeOptions = {}) {
  if (!plain(text, o.font)) return setType(text, o);
  const {size = 100, track = 0, align = 'middle'} = o; let x = 0;
  const glyphs = Array.from(text).map((ch, i): Glyph => { const w = size * (ch.codePointAt(0)! < 0x1100 ? .62 : 1), at = x + w / 2; x += w + track; return {ch, i, x: at, w, d: ''}; });
  const width = x - track, off = align === 'middle' ? -width / 2 : align === 'end' ? -width : 0;
  return {glyphs: glyphs.map(g => ({...g, x: g.x + off})), width};
}
export const fitLine = (text: string, width: number, max: number, o: TypeOptions = {}) => Math.min(max, 100 * width / typeset(text, {...o, size: 100}).width);
// Letters의 짝. SVG text로 쓸 때는 each를 줄 전체에 한 번 적용한다
export function Line(p: React.ComponentProps<typeof Letters>) {
  if (!plain(p.text, p.font)) return <Letters {...p}/>;
  const {text, x = 0, y = 0, size, align, each} = p, g: Glyph = {ch: text, i: 0, x: 0, w: 0, d: ''}, m = each?.(g, Array.from(text).length) ?? {}, paint = typeof p.paint === 'function' ? p.paint(g) : p.paint;
  return m.hide ? null : <g transform={`translate(${x + (m.x ?? 0)} ${y + (m.y ?? 0)}) rotate(${m.rot ?? 0}) skewX(${m.skew ?? 0}) scale(${m.sx ?? 1} ${m.sy ?? 1})`}><Plain text={text} size={size} align={align} paint={m.fill ? {...paint, fill: m.fill} : paint}/></g>;
}

// 굵기가 변하는 붓 선. 점들을 지나는 곡선을 그리고 양 끝을 가늘게 한다. boil을 넣으면 손으로 다시 그린 듯 떨린다
export function brush(points: Point[], width: number, {seed = 1, rough = .18, taper = .25, boil = 0}: {seed?: number; rough?: number; taper?: number; boil?: number} = {}) {
  const N = Math.max(12, points.length * 8), at = (u: number): Point => { const f = u * (points.length - 1), i = Math.min(points.length - 2, Math.floor(f)), k = f - i, g = (j: number) => points[clamp(j, 0, points.length - 1)], [a, b, c, d] = [g(i - 1), g(i), g(i + 1), g(i + 2)];
    const h = (n: 0 | 1) => .5 * (2 * b[n] + (c[n] - a[n]) * k + (2 * a[n] - 5 * b[n] + 4 * c[n] - d[n]) * k * k + (3 * b[n] - a[n] - 3 * c[n] + d[n]) * k ** 3); return [h(0), h(1)]; };
  const L: Point[] = [], R: Point[] = [];
  for (let i = 0; i <= N; i++) { const u = i / N, [x, y] = at(u), [X, Y] = at(Math.min(1, u + .01)), [p, q] = at(Math.max(0, u - .01)), l = Math.hypot(X - p, Y - q) || 1, nx = -(Y - q) / l, ny = (X - p) / l;
    const w = width / 2 * Math.min(1, u / taper, (1 - u) / taper) ** .6; const a = w * (1 + rough * (rand(seed + boil, i) * 2 - 1)), b = w * (1 + rough * (rand(seed + boil, i + 500) * 2 - 1)); L.push([x + nx * a, y + ny * a]); R.unshift([x - nx * b, y - ny * b]); }
  return poly(L.concat(R));
}
// 거칠게 칠한 면의 가장자리. 다각형을 잘게 나눠 흔든다
export function torn(points: Point[], amount = 8, seed = 1, step = 28): Point[] {
  return points.flatMap((p, i) => { const q = points[(i + 1) % points.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.max(1, Math.round(l / step)), nx = -(q[1] - p[1]) / (l || 1), ny = (q[0] - p[0]) / (l || 1);
    return Array.from({length: n}, (_, j): Point => { const k = j / n, a = j ? amount * (rand(seed + i, j) * 2 - 1) : 0; return [mix(p[0], q[0], k) + nx * a, mix(p[1], q[1], k) + ny * a]; }); });
}
// 망점. size(x, y)는 0~1이며 점의 크기를 정한다. 영역을 자르려면 clip에 경로를 준다
export function Dots({box = [0, 0, 1920, 1080], cell = 22, angle = 30, fill = red, size, clip, id = 'dots'}: {box?: number[]; cell?: number; angle?: number; fill?: string; size: (x: number, y: number) => number; clip?: string; id?: string}) {
  const [x0, y0, w, h] = box, cx = x0 + w / 2, cy = y0 + h / 2, R = Math.hypot(w, h) / 2, c = Math.cos(angle * PI / 180), s = Math.sin(angle * PI / 180), m = Math.ceil(R / cell); let d = '';
  for (let j = -m; j <= m; j++) for (let i = -m; i <= m; i++) { const u = (i + (j & 1) / 2) * cell, v = j * cell * .866, x = cx + u * c - v * s, y = cy + u * s + v * c; if (x < x0 - cell || x > x0 + w + cell || y < y0 - cell || y > y0 + h + cell) continue; const r = cell * .62 * clamp(size(x, y)); if (r < .8) continue; d += `M${n1(x - r)} ${n1(y)}a${n1(r)} ${n1(r)} 0 1 0 ${n1(2 * r)} 0a${n1(r)} ${n1(r)} 0 1 0 ${n1(-2 * r)} 0`; }
  return <g>{clip && <clipPath id={id}><path d={clip}/></clipPath>}<g clipPath={clip ? `url(#${id})` : undefined}><path d={d} fill={fill}/></g></g>;
}
// 화면을 훑는 망점. 연주자 쪽을 비우려면 x, y, hole을 쓴다
export function DotSweep(c: Cue) {
  const q = {fill: red, cell: 26, angle: 30, x: 960, y: 540, hole: 380, soft: 700, box: [0, 0, 1920, 1080], who: undefined, ...c.props}, a = out(c.t / .4), b = out((c.dur - c.t) / .4), p = accent(c, {who: q.who});
  return <Dots {...q} size={(x, y) => clamp((Math.hypot(x - q.x, (y - q.y) * 1.15) - q.hole * (1 - .25 * p)) / q.soft) * Math.min(a, b) * (1 + .3 * p)}/>;
}
// 한 점으로 모이는 집중선. 매 몇 프레임마다 다시 그린다
export function SpeedLines(c: Cue) {
  const q = {x: 960, y: 540, hole: 420, lines: 90, width: 26, fill: ink, squash: .7, fps: 10, who: undefined, ...c.props}, p = accent(c, {who: q.who}), seed = Math.floor(c.t * q.fps), a = Math.min(out(c.t / .15), out((c.dur - c.t) / .15));
  return <path fill={q.fill} d={Array.from({length: q.lines}, (_, i) => { const g = (i + rand(seed, i)) * 2 * PI / q.lines, w = (.3 + rand(seed, i + 300)) * q.width / 1000, r = (q.hole * (1 - .3 * p) + rand(seed, i + 600) * 260) / (a || .01), P = (t: number, l: number) => `${n1(q.x + l * Math.cos(t))} ${n1(q.y + l * q.squash * Math.sin(t))}`; return `M${P(g, r)}L${P(g - w, 2600)}L${P(g + w, 2600)}Z`; }).join('')}/>;
}
// 가로로 지나가는 속도 띠. dir이 1이면 오른쪽으로 달린다
export function Rush(c: Cue) {
  const q = {y: 540, height: 700, bars: 26, fill: [ink, red, yellow], dir: 1, speed: 2.4, ...c.props}, k = c.t / c.dur;
  return <g>{Array.from({length: q.bars}, (_, i) => { const y = q.y + (rand(i, 1) - .5) * q.height, w = 300 + 1300 * rand(i, 2), h = 4 + 26 * rand(i, 3) ** 2, x = ((rand(i, 4) + k * q.speed * (.6 + rand(i, 5))) % 1.6 - .3) * 2400 - 300, X = q.dir > 0 ? x : 1920 - x; return <path key={i} fill={([] as string[]).concat(q.fill)[i % ([] as string[]).concat(q.fill).length]} d={poly([[X, y], [X - q.dir * w, y - h / 2], [X - q.dir * w * .92, y], [X - q.dir * w, y + h / 2]])}/>; })}</g>;
}
// 폭발 모양. points 개수와 깊이로 별, 폭발, 톱니를 만든다
export const burst = (rx: number, ry: number, n = 16, depth = .35, seed = 1): Point[] => Array.from({length: n * 2}, (_, i) => { const a = PI * i / n - PI / 2 + (rand(seed, i) - .5) * PI / n * .6, k = (i % 2 ? 1 - depth : 1) * (.88 + .24 * rand(seed, i + 99)); return [rx * k * Math.cos(a), ry * k * Math.sin(a)]; });
// 의성어. 폭발 모양이 먼저 터지고 글자가 부채꼴로 튀어나온다
export function Boom(c: Cue) {
  const q = {text: 'CRASH!', x: 960, y: 420, width: 760, height: 300, font: 'Impact', fill: yellow, side: red, back: [red, paper], points: 17, rot: -8, bend: .28, who: undefined, seed: 1, ...c.props};
  const p = accent(c, {who: q.who}), e = elastic(c.t / .5, 2), v = out((c.dur - c.t) / .16), boil = Math.floor(c.t * 12) % 3, W = q.width, H = q.height;
  const top = (u: number) => -H * (.75 + q.bend * Math.sin(PI * u) + .25 * (1 - u)), low = (u: number) => H * (.22 - q.bend * .5 * Math.sin(PI * u)), own = plain(q.text, q.font), g = own ? [{i: 0, d: ''}] : envelope(q.text, W, top, low, {font: q.font}), paint = {fill: q.fill, side: q.side, depth: 22, line: 12, angle: 70};
  return <g transform={`translate(${q.x} ${q.y}) rotate(${q.rot}) scale(${v})`}>
    {q.back.map((f: string, i: number) => <path key={i} transform={`translate(0 ${-H * .28}) scale(${out((c.t - i * .03) / .12) * (1 + .1 * p)})`} d={poly(burst(W * (.86 - i * .13), H * (1.25 - i * .2), q.points, .34, q.seed + boil))} fill={f} stroke={ink} strokeWidth={i ? 5 : 12} strokeLinejoin="round"/>)}
    {g.map(s => { const u = back((c.t - .05 - s.i * .02) / .16, 2.6); return u <= 0 ? null : <g key={s.i} transform={`scale(${u} ${u * (1 + .14 * accent(c, {who: q.who, lag: s.i * .015}))}) rotate(${(1 - e) * 10 * (s.i % 2 ? 1 : -1)})`}>{own ? <Plain text={q.text} size={fitLine(q.text, W, H, {font: q.font})} paint={paint}/> : <Ink d={s.d} {...paint}/>}</g>; })}</g>;
}
// 말풍선. 문구가 없으면 그리지 않는다. tail은 꼬리 끝의 화면 좌표. kind: say, shout, think
export function Balloon(c: Cue) {
  const q = {text: '', x: 960, y: 250, tail: [960, 480], size: 76, font: 'Comic', fill: '#fffdf4', kind: 'say', pad: 46, ...c.props}, lines: string[] = ([] as string[]).concat(q.text); if (!lines.some(Boolean)) return null;
  const w = Math.max(...lines.map(l => typeset(l, {font: q.font, size: q.size}).width)) / 2 + q.pad * 1.25, h = lines.length * q.size * .56 + q.pad * .8, u = back(c.t / .2), v = out((c.dur - c.t) / .15), seed = Math.floor(c.t * 6) % 2;
  const tx = q.tail[0] - q.x, ty = q.tail[1] - q.y, a = Math.atan2(ty / h, tx / w), P = (t: number, k = 1) => `${n1(w * k * Math.sign(Math.cos(t)) * Math.abs(Math.cos(t)) ** .8)} ${n1(h * k * Math.sign(Math.sin(t)) * Math.abs(Math.sin(t)) ** .8)}`;
  const ring = Array.from({length: 60}, (_, i) => a + .16 + i * (2 * PI - .32) / 59), body = q.kind === 'shout' ? poly(burst(w * 1.35, h * 1.6, 15, .26, 3 + seed)) : `M${P(ring[0])}` + ring.slice(1).map(t => 'L' + P(t, 1 + .006 * wobble(Math.round(t * 9), c.t, 6))).join('') + (q.kind === 'think' ? 'Z' : `L${n1(tx)} ${n1(ty)}Z`);
  return <g transform={`translate(${q.x} ${q.y}) scale(${u * v})`}><path d={body} fill={ink} transform="translate(9 11)"/><path d={body} fill={q.fill} stroke={ink} strokeWidth={8} strokeLinejoin="round"/>
    {q.kind === 'think' && [.72, .9, 1.02].map((k, i) => <circle key={i} cx={tx * k} cy={ty * k} r={26 - 8 * i} fill={q.fill} stroke={ink} strokeWidth={7}/>)}
    {lines.map((l, i) => <g key={i} transform={`translate(0 ${(i - (lines.length - 1) / 2) * q.size * 1.05 + q.size * .36})`}><Line text={l} font={q.font} size={q.size} paint={{fill: ink, line: 0}} each={g => ({hide: c.t < .08 + (g.i + i * 12) * .018})}/></g>)}</g>;
}
// 만화 해설 상자. 문구가 없으면 그리지 않는다
export function Caption(c: Cue) {
  const q = {text: '', x: 90, y: 90, size: 46, font: 'Comic', fill: yellow, ...c.props}, lines: string[] = ([] as string[]).concat(q.text); if (!lines.some(Boolean)) return null;
  const w = Math.max(...lines.map(l => typeset(l, {font: q.font, size: q.size}).width)) + 56, h = lines.length * q.size * 1.2 + 36, u = out(c.t / .16), v = out((c.dur - c.t) / .14);
  const box = poly(torn([[0, 0], [w * u, 0], [w * u, h], [0, h]], 3, 4, 40));
  return <g transform={`translate(${q.x} ${q.y})`} opacity={v}><path d={box} fill={ink} transform="translate(8 9)"/><path d={box} fill={q.fill} stroke={ink} strokeWidth={6}/>{lines.map((l, i) => <g key={i} transform={`translate(28 ${18 + q.size * (.92 + i * 1.2)})`}><Line text={l} font={q.font} size={q.size} align="start" paint={{fill: ink, line: 0}} each={g => ({hide: c.t < .1 + (g.i + i * 16) * .014})}/></g>)}</g>;
}
// 만화 표지 제목. 위로 부채꼴처럼 퍼지는 두꺼운 글자와 발행 정보. 제목이 없으면 그리지 않는다
export function Cover(c: Cue) {
  const q = {text: '', over: '', under: '', issue: '', x: 960, y: 330, width: 1500, height: 260, font: 'Impact', fill: yellow, side: red, bend: .3, who: undefined, ...c.props}; if (!q.text) return null;
  const n = Math.min(Array.from(q.text as string).filter(s => s !== ' ').length, 5), at = onHits(c, n, {to: c.dur * .3, who: q.who}), gone = smooth(span(c.t, c.dur - .35, c.dur)), H = q.height, paint = {fill: q.fill, side: q.side, depth: 30, line: 13, angle: 80};
  const own = plain(q.text, q.font), g = own ? [{i: 0, d: ''}] : envelope(q.text, q.width, u => -H * (1 + q.bend * (2 * u - 1) ** 2), u => H * .1 * Math.sin(PI * u), {font: q.font});
  return <g transform={`translate(${q.x} ${q.y - gone * 700})`}>
    {g.map(s => { const d = since(c, at, Math.floor(s.i * n / g.length)), u = back(d / .2, 2.2), p = accent(c, {who: q.who, lag: s.i * .015}); return d <= 0 ? null : <g key={s.i} transform={`translate(0 ${-500 * (1 - out(d / .14))}) scale(1 ${u * (1 + .08 * p)})`}>{own ? <Plain text={q.text} size={fitLine(q.text, q.width, H * 1.1, {font: q.font})} paint={paint}/> : <Ink d={s.d} {...paint}/>}</g>; })}
    {q.over && <g opacity={out((c.t - .3) / .2)} transform={`translate(0 ${-H * (1 + q.bend) - 34})`}><Line text={q.over} font="Futura" size={62} track={5} paint={{fill: paper, line: 9}}/></g>}
    {q.under && <g opacity={out((c.t - .4) / .2)} transform={`translate(0 ${H * .1 + 118})`}><Line text={q.under} font="Futura" size={70} track={3} paint={{fill: cyan, line: 10}}/></g>}
    {q.issue && <g transform={`translate(${q.width / 2 + 70} ${-H * 1.05}) rotate(12) scale(${back((c.t - .5) / .2)})`}><path d={poly(burst(92, 92, 14, .2, 2))} fill={red} stroke={ink} strokeWidth={8}/><g transform="translate(0 24)"><Line text={q.issue} font="Impact" size={fitLine(q.issue, 120, 70)} paint={{fill: paper, line: 0}}/></g></g>}</g>;
}
// 화면을 가로지르며 늘어나는 글자. stretch 동안 늘어났다가 타격에 원래 폭으로 튕긴다. 확인된 타격이 없으면 처음부터 원래 폭이다
export function Snap(c: Cue) {
  const q = {text: '', x: 960, y: 700, size: 420, font: 'Impact', from: 3.2, at: undefined as number | undefined, paint: {fill: paper, line: 12} as Paint, who: undefined, ...c.props}; if (!q.text) return null;
  const hits = onHits(c, 1, {from: .2, to: c.dur * .6, who: q.who}), h = q.at ?? hits[0] ?? -Infinity, d = c.t - h, p = accent(c, {who: q.who}), v = out((c.dur - c.t) / .15);
  const sx = d < 0 ? mix(.25, q.from, smooth(c.t / h)) : mix(q.from, 1, elastic(d / .7, 2.5)), sy = d < 0 ? mix(1.1, .3, smooth(c.t / h)) : mix(.3, 1, elastic(d / .7, 2.5));
  return <g transform={`translate(${q.x} ${q.y}) scale(${sx} ${sy * v * (1 + (d > .4 ? .12 * p : 0))})`}><Line text={q.text} font={q.font} size={q.size} paint={q.paint}/></g>;
}
// 화면 밖에서 카메라를 뚫고 지나가는 글자. 앞쪽 글자가 더 빨리 커진다
export function FlyThrough(c: Cue) {
  const q = {text: '', x: 960, y: 560, size: 300, font: 'Impact', paint: {fill: yellow, line: 10} as Paint, ...c.props}, k = c.t / c.dur, z = .12 + .88 * smooth(k * 1.6) + 9 * Math.max(0, k - .6) ** 2 * 6;
  return !q.text ? null : <g transform={`translate(${q.x} ${q.y}) scale(${z})`}><g transform={`translate(0 ${q.size * .36})`}><Line text={q.text} font={q.font} size={q.size} paint={q.paint}/></g></g>;
}
// 타격에 깨지는 글자. 확인된 타격이 없으면 깨지지 않는다. SVG text는 조각낼 수 없어 커지며 사라진다
export function Break(c: Cue) {
  const q = {text: 'CRASH', x: 960, y: 640, size: 380, font: 'Impact', at: undefined as number | undefined, pieces: 9, reach: 700, paint: {fill: paper, line: 12} as Paint, who: undefined, seed: 1, ...c.props}, h = q.at ?? onHits(c, 1, {from: c.dur * .35, to: c.dur * .8, who: q.who})[0] ?? Infinity, u = back(c.t / .15), k = c.t < h ? 0 : out((c.t - h) / (c.dur - h || 1), 2);
  return <g transform={`translate(${q.x + (c.t < h ? 6 * wobble(3, c.t, 24) * span(c.t, h - .4, h) : 0)} ${q.y}) scale(${u})`}>{plain(q.text, q.font) ? <g opacity={1 - k} transform={`scale(${1 + k})`}><Plain text={q.text} size={q.size} paint={q.paint}/></g> : <Shatter text={q.text} font={q.font} size={q.size} k={k} n={q.pieces} reach={q.reach} seed={q.seed} paint={q.paint}/>}</g>;
}
// 글자를 창으로 쓰는 면. 화면을 칠하고 글자 모양만 뚫는다. 글자가 커지며 영상이 드러난다. 문구가 없으면 화면도 칠하지 않는다
export function Window(c: Cue) {
  const q = {text: '', x: 960, y: 720, size: 560, font: 'Impact', fill: red, grow: 14, hold: .5, ...c.props}; if (!q.text) return null;
  const k = c.t < q.hold * c.dur ? 1 + .06 * accent(c) : 1 + q.grow * span(c.t, q.hold * c.dur, c.dur) ** 3;
  return <g><mask id="hole"><rect width="1920" height="1080" fill="#fff"/><g transform={`translate(${q.x} ${q.y - q.size * .36}) scale(${k}) translate(0 ${q.size * .36})`}><Line text={q.text} font={q.font} size={q.size} paint={{fill: '#000', line: 0}}/></g></mask><rect width="1920" height="1080" fill={q.fill} mask="url(#hole)"/></g>;
}
// 칸 테두리만 그린다. 엔진의 panels와 같은 점을 쓰고, 붓으로 다시 그린 선을 얹을 때 쓴다
export function BrushFrame(c: Cue) {
  const q = {points: [[60, 60], [1860, 60], [1860, 1020], [60, 1020]] as Point[], width: 26, fill: ink, fps: 8, ...c.props}, boil = Math.floor(c.t * q.fps) % 4, n = q.points.length;
  return <g fill={q.fill}>{(q.points as Point[]).map((p, i) => { const z = q.points[(i + 1) % n], u = out((c.t - i * .06) / .16); if (!u) return null; const dx = z[0] - p[0], dy = z[1] - p[1], l = Math.hypot(dx, dy) || 1, o = 26 / l, at = (k: number, w = 0): Point => [p[0] + dx * k - dy / l * w, p[1] + dy * k + dx / l * w]; return <path key={i} d={brush([at(-o), at(.33 * u, 3 * wobble(i, c.t, q.fps)), at(.66 * u, -3 * wobble(i + 9, c.t, q.fps)), at(u + o)], q.width, {seed: i + 1, boil, taper: .06})}/>; })}</g>;
}
