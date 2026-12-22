// rev.3의 1950년대 레코드·간판 그래픽. 모두 Cue를 받고 props로 문구, 위치, 색을 바꾼다. 그대로 쓰거나 복사해서 고친다.
import React from 'react';
import {Ink, type Paint} from './type';
import {Line, Plain, fitLine, plain, typeset} from './comic';
import {PI, accent, back, clamp, onHits, out, since, span, type Cue} from './time';

export const color = {ink: '#081835', corn: '#ffcd53', paper: '#fff0cb', red: '#fe6841', sky: '#72ddf2'};
const {ink, corn, paper, red, sky} = color;
const pen = (stroke: string, strokeWidth: number) => ({stroke, strokeWidth, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const});
const life = (c: Cue, a = .3, b = .3) => out(c.t / a) * out((c.dur - c.t) / b);
export const Spark = ({x = 0, y = 0, size = 40, fill = red}: {x?: number; y?: number; size?: number; fill?: string}) =>
  <path transform={`translate(${x} ${y}) scale(${size / 50})`} d="M0 -57Q5 -5 39 0Q4 4 0 57Q-5 5 -39 0Q-5 -5 0 -57Z" fill={fill} {...pen(ink, 4)}/>;

// 연주자를 둘러싸고 도는 글자. 문구가 없으면 그리지 않는다. square를 키우면 화면 테두리에 가까운 둥근 사각형이 된다
export function Marquee(c: Cue) {
  const q = {text: '', x: 960, y: 540, rx: 520, ry: 340, square: 2, size: 80, turns: .06, font: 'Rockwell', fill: paper, alt: corn, repeat: 0, who: undefined, ...c.props}; if (!q.text) return null;
  const at = (a: number) => { const k = (Math.abs(Math.sin(a)) ** q.square + Math.abs(Math.cos(a)) ** q.square) ** (-1 / q.square); return [q.rx * k * Math.sin(a), -q.ry * k * Math.cos(a)]; };
  const track: number[][] = []; let length = 0;
  for (let i = 0; i <= 720; i++) { const [x, y] = at(i * PI / 360); if (i) length += Math.hypot(x - track[i - 1][0], y - track[i - 1][1]); track.push([x, y, length]); }
  const place = (u: number) => { const d = ((u % 1) + 1) % 1 * length, i = Math.max(1, track.findIndex(p => p[2] >= d)), [x, y, z] = track[i - 1], [X, Y, Z] = track[i], k = (d - z) / (Z - z || 1); return [x + (X - x) * k, y + (Y - y) * k, Math.atan2(Y - y, X - x) * 180 / PI]; };
  const word = q.text + ' • ', own = plain(word, q.font), w = typeset(word, {font: q.font, size: q.size}).width + q.size * .25, n = q.repeat || Math.max(1, Math.round(length / w)), k = length / (n * w);
  const {glyphs} = typeset(word, {font: q.font, size: q.size * Math.min(1.25, k), align: 'start'}), total = n * glyphs.length, spin = q.turns * c.t - .08 * (1 - out(c.t / .7));
  return <g transform={`translate(${q.x} ${q.y})`}>{Array.from({length: n}, (_, r) => glyphs.map((g, j) => {
    const i = r * glyphs.length + j, u = out((c.t - .7 * i / total) / .3) * out((c.dur - c.t - .6 * (1 - i / total)) / .25); if (!u || g.ch === ' ') return null;
    const [x, y, a] = place((r + (g.x + q.size * .1) / (w * Math.min(1.25, k))) / n + spin), hit = accent(c, {who: q.who, lag: .016 * i});
    return <g key={i} transform={`translate(${x} ${y}) rotate(${a}) scale(${u} ${u * (1 + .25 * hit)}) skewX(-8)`}>{g.ch === '•' ? <Spark size={q.size * .42}/> : <g transform={`translate(0 ${q.size * .32})`}>{own ? <Plain text={g.ch} size={q.size * Math.min(1.25, k)} paint={{fill: r % 2 ? q.alt : q.fill, line: q.size * .085}}/> : <Ink d={g.d} fill={r % 2 ? q.alt : q.fill} line={q.size * .085}/>}</g>}</g>;
  }))}</g>;
}
// 음파처럼 출렁이는 낱말. 문구가 없으면 그리지 않는다. sustain이면 길게 끄는 음처럼 마지막 글자가 겹쳐 늘어난다(SVG text는 겹치지 않고 늘어나기만 한다)
export function Wave(c: Cue) {
  const q = {text: '', x: 960, y: 300, width: 900, size: 150, font: 'Rockwell', fill: paper, last: corn, line: 10, sustain: false, rot: -6, who: undefined, ...c.props}; if (!q.text) return null;
  const size = fitLine(q.text, q.width, q.size, {font: q.font}), s = typeset(q.text, {font: q.font, size, track: size * .03}), k = Math.sin(PI * clamp(c.t / c.dur));
  return <g transform={`translate(${q.x} ${q.y}) rotate(${q.rot})`}>
    {Array.from({length: 22}, (_, j) => { const u = j / 21, wave = Math.sin(2 * PI * u + c.t * 3.3); return <path key={j} transform={`translate(${s.width * 1.05 * (u - .5)} ${size * .2 + 14 * wave}) rotate(16) scale(1 ${out((c.t - j * .016) / .24) * out((c.dur - c.t) / .3)})`} d={`M0 0v${(q.sustain ? 38 + 22 * wave : 14) + 24 * accent(c, {who: q.who, lag: j * .01})}`} {...pen(j % 3 ? q.last : red, Math.min(12, s.width / 35))}/>; })}
    {q.sustain && !plain(q.text, q.font) && Array.from({length: 10}, (_, j) => <g key={j} transform={`translate(${s.glyphs.at(-1)!.x + (10 - j) * k * size * .06} ${(10 - j) * k * -size * .05})`}><Ink d={s.glyphs.at(-1)!.d} fill={j % 2 ? q.last : ink} line={5}/></g>)}
    <Line text={q.text} font={q.font} size={size} track={size * .03} paint={{line: q.line}} each={(g, n) => { const v = accent(c, {who: q.who, lag: g.i * .04}), u = back((c.t - g.i * .055) / .24) * out((c.dur - c.t) / .25);
      return {hide: u <= 0, skew: -9, sx: u, sy: u * (1 + (q.sustain ? .35 * k : 0) + .26 * v), y: 16 * Math.sin(PI * 1.4 * g.i / Math.max(1, n - 1) + c.t * 2.9), fill: g.i === n - 1 ? q.last : q.fill}; }}/></g>;
}
// 치고 들어오는 한마디. back: burst, stack, lines
export function Shout(c: Cue) {
  const q = {text: 'HEY!', x: 960, y: 300, width: 620, size: 190, font: 'Rockwell', fill: corn, behind: red, back: 'burst', rot: -7, who: undefined, ...c.props};
  const p = accent(c, {who: q.who}), u = back(c.t / .17), v = out((c.dur - c.t) / .2), size = fitLine(q.text, q.width, q.size, {font: q.font}), s = typeset(q.text, {font: q.font, size}), R = s.width * .62 + size * .3;
  return <g transform={`translate(${q.x} ${q.y}) rotate(${q.rot + 6 * (1 - u) + 2 * p}) scale(${u * v})`}>
    {q.back === 'burst' && <path transform={`scale(${1 + .12 * p} ${.62 + .1 * p})`} d={Array.from({length: 28}, (_, j) => { const r = R * (j % 2 ? .72 : 1) + (j % 7) * 5; return `${j ? 'L' : 'M'}${r * Math.cos(PI * j / 14)} ${r * Math.sin(PI * j / 14)}`; }).join('') + 'Z'} fill={q.behind} {...pen(ink, 10)}/>}
    {q.back === 'stack' && [2, 1].map(i => <g key={i} transform={`translate(${-26 * i} ${size * .34 + i * (18 + 8 * p)}) skewX(-8)`}><Line text={q.text} font={q.font} size={size} paint={{fill: i === 1 ? q.behind : sky}}/></g>)}
    {q.back === 'lines' && [0, 1, 2].map(i => <path key={i} d={`M${-s.width * .55} ${size * .5 + 15 * i}h${s.width * 1.1 * out((c.t - i * .05) / .2)}`} {...pen([sky, corn, red][i], 10)}/>)}
    <g transform={`translate(0 ${size * .34}) scale(1 ${1 + .16 * p}) skewX(-8)`}><Line text={q.text} font={q.font} size={size} paint={{fill: q.fill, line: 13}}/></g></g>;
}
// 표정 그림. kind: eyes, heart, spark, fire, cool
export function Face(c: Cue) {
  const q = {kind: 'eyes', x: 960, y: 300, size: 1, look: undefined as number | undefined, who: undefined, ...c.props}, p = accent(c, {who: q.who}), a = q.look ?? Math.sin(c.t * 5), blink = (c.t % 2.6) > 2.45 ? .1 : 1, k = q.kind;
  return <g transform={`translate(${q.x} ${q.y}) rotate(${Math.sin(c.t * 4.3) * 8}) scale(${q.size * back(c.t / .17) * out((c.dur - c.t) / .2) * (1 + .14 * p)})`}>
    {k === 'eyes' && [-1, 1].map(u => <g key={u} transform={`translate(${u * 41} 0) scale(1 ${blink})`}><ellipse ry={63} rx={41} fill={paper} {...pen(ink, 8)}/><ellipse cx={18 * a} cy={8 + p * 6} ry={30} rx={20} fill={ink}/><circle cx={18 * a + 6} cy={p * 6} r={7} fill="#fff"/></g>)}
    {k === 'heart' && <><path d="M0 66Q-116 -12 -63 -54Q-34 -75 0 -42Q42 -82 69 -47Q104 -6 0 66" {...pen(ink, 9)} fill={red}/><path d="M-54 -28Q-46 -47 -28 -40" fill="none" {...pen(paper, 9)}/><Spark x={71} y={-58} size={26} fill={corn}/></>}
    {k === 'spark' && <><Spark x={-35} y={3} size={65} fill={corn}/><Spark x={42} y={-43} size={34} fill={paper}/><Spark x={27} y={44} size={30 + p * 15} fill={sky}/></>}
    {k === 'fire' && <g transform={`scale(1 ${.95 + .2 * p})`}><path d="M-39 -31Q-45 -3 -25 -6Q-30 -50 8 -86Q6 -49 31 -34Q62 -12 54 -52C112 55 29 79 -12 66C-81 59 -87 0 -39 -31Z" {...pen(ink, 8)} fill={red}/><path d="M-15 60Q-58 45 -4 -20Q0 7 27 8Q50 54 7 62Z" fill={corn}/></g>}
    {k === 'cool' && <><circle r={69} fill={corn} {...pen(ink, 8)}/><path d="M-75 -22H75L65 2Q39 33 11 4L3 -10H-4L-13 6Q-48 32 -67 0Z" fill={ink}/><path d="M-23 31Q8 53 32 22" fill="none" {...pen(ink, 8)}/><path d="M-53 0L-38 -15M31 1L46 -14" {...pen(sky, 6)}/></>}</g>;
}
export const Record = ({x = 0, y = 0, r = 100, turn = 0, label = red, text = ''}: {x?: number; y?: number; r?: number; turn?: number; label?: string; text?: string}) =>
  <g transform={`translate(${x} ${y})`}><circle r={r} fill={ink} {...pen(paper, r * .04)}/><g transform={`rotate(${turn})`}>{[.64, .74, .84, .92].map((a, j) => <circle key={j} r={r * a} fill="none" stroke={j % 2 ? label : paper} strokeWidth={r * .025} strokeDasharray={`${r * a * 1.2} ${r * a * 1.94}`}/>)}{!text && <><circle r={r * .48} fill={label}/><path d={`M${-r * .17} ${-r * .24}h${r * .34}M${-r * .17} ${r * .24}h${r * .34}`} {...pen(ink, r * .07)}/><circle r={r * .09} fill={ink}/></>}</g>
    {text && <g transform={`translate(0 ${r * .33})`}><Line text={text} font="ArialBlack" size={r * .92} paint={{fill: paper, line: 0}}/></g>}</g>;
// 도는 레코드 두 장
export function Records(c: Cue) {
  const q = {x: 960, y: 300, size: 1, colors: [red, sky], ...c.props}, u = life(c);
  return <g transform={`translate(${q.x} ${q.y}) rotate(-14) scale(${u * q.size})`}>{[-1, 1].map((d, i) => { const p = accent(c, {lag: i * .1}); return <Record key={i} x={d * (42 + 38 * u + 16 * p)} r={99 * (.9 + .12 * p)} turn={d * c.t * 100} label={q.colors[i]}/>; })}
    <Spark x={-171} y={-90} size={22 + 30 * accent(c)} fill={corn}/><Spark x={177} y={86} size={23 + 30 * accent(c, {lag: .07})} fill={paper}/></g>;
}
// 레코드와 오선이 붙은 곡명. 곡명이 없으면 그리지 않는다
export function Title(c: Cue) {
  const q = {text: '', sub: '', number: '', x: 960, y: 170, width: 1200, size: 130, font: 'RockwellItalic', fill: paper, line: 10, depth: 0, side: red, rot: -1.7, ...c.props}; if (!q.text) return null;
  const size = fitLine(q.text, q.width, q.size, {font: q.font}), s = typeset(q.text, {font: q.font, size}), a = out(c.t / .35), b = out((c.dur - c.t) / .3), p = accent(c), L = s.width * .98 * out((c.t - .07) / .5);
  return <g transform={`translate(${q.x} ${q.y}) rotate(${q.rot}) scale(${(.55 + .45 * a) * (.8 + .2 * b)} ${b * (1 + .03 * p)})`}>
    <g transform={`translate(${-s.width / 2} ${size * .56})`}>{[0, 1, 2, 3].map(j => <path key={j} d={`M0 ${4 * j}C${L * .32} ${4 * j - 22} ${L * .64} ${4 * j + 26 + p * 20} ${L} ${4 * j - 5}`} fill="none" {...pen(j === 3 ? ink : red, 3.4)}/>)}</g>
    <Record x={-s.width / 2 - size * .62} r={size * .47} turn={c.t * 99} text={q.number}/>
    <g transform={`translate(0 ${size * .33})`}><Line text={q.text} font={q.font} size={size} paint={{fill: q.fill, line: q.line, depth: q.depth, side: q.side}} each={g => { const u = back((c.t - .05 - g.i * .022) / .22); return {hide: u <= 0, sy: u, sx: .6 + .4 * u}; }}/></g>
    {q.sub && <g opacity={out((c.t - .3) / .25)} transform={`translate(${s.width / 2 - size * .1} ${size * .86}) rotate(-6)`}><Line text={q.sub} font="ArialBlack" size={size * .38} align="end" paint={{fill: sky, line: 6}}/></g>}</g>;
}
// 타격마다 뻗는 부채꼴 선
export function Fan(c: Cue) {
  const q = {x: 960, y: 200, size: 1.4, lines: 23, from: -32, to: 22, colors: [red, sky, paper, paper], who: undefined, ...c.props}, u = life(c, .2, .25);
  return <g transform={`translate(${q.x} ${q.y}) scale(${q.size * u})`}>{[-1, 1].map(side => <g key={side} transform={`scale(${side} 1)`}>{Array.from({length: q.lines}, (_, j) => { const k = (j + 1) / q.lines, a = (q.from + (q.to - q.from) * k) * PI / 180, r = 37 + Math.sin(k * PI) * 14, l = r + 12 + accent(c, {who: q.who, lag: j * .012, decay: .18}) * (j % 4 ? 96 : 145), d = `M${r * Math.cos(a)} ${r * Math.sin(a)}L${l * Math.cos(a)} ${l * Math.sin(a)}`; return <g key={j} transform={`scale(${1.3 + k * 1.2} 1)`}><path d={d} {...pen(ink, 6)}/><path d={d} {...pen(q.colors[j % q.colors.length], 3.2)}/></g>; })}</g>)}
    <circle r={16 + 10 * accent(c)} fill={red} {...pen(ink, 4)}/><circle r={5} fill={paper}/></g>;
}
// 글자가 타격에 하나씩 떨어지는 제목. 문구가 없으면 그리지 않는다. 타격이 모자라면 남은 글자는 마지막 타격에 함께 떨어진다. 넘겨받은 paint로 모양을 바꾼다
export function Drop(c: Cue) {
  const q = {text: '', x: 960, y: 560, size: 380, font: 'Impact', track: 6, from: 0, to: undefined as number | undefined, tilt: 4, paint: {fill: corn, depth: 26, side: red, line: 12} as Paint, who: undefined, ...c.props}; if (!q.text) return null;
  const n = Array.from(q.text as string).length, at = onHits(c, n, {from: q.from, to: q.to ?? c.dur * .45, who: q.who}), gone = span(c.t, c.dur - .3, c.dur);
  return <Line text={q.text} font={q.font} size={q.size} track={q.track} x={q.x} y={q.y} paint={q.paint} each={g => { const d = since(c, at, g.i); if (d < 0) return {hide: true}; const u = back(d / .16), p = accent(c, {who: q.who, lag: g.i * .02});
    return {y: -260 * (1 - out(d / .12)) + 900 * gone ** 2 * (1 + (g.i % 3) * .3), sx: .7 + .3 * u + .3 * Math.exp(-d / .06), sy: (1.35 - .35 * u) * (1 - .25 * Math.exp(-d / .06)) * (1 + .16 * p), rot: (g.i % 2 ? 1 : -1) * q.tilt + gone * 40 * (g.i % 2 ? 1 : -1)}; }}/>;
}
