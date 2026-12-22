// 오래된 텔레비전 화면 글자. 5×7칸을 이어 그린다. 문구, 위치, 색은 props로 바꾼다.
import React from 'react';
import {accent, back, clamp, out, type Cue} from './time';

const cells:Record<string, string>={
 A:'0e11111f111111',B:'1e11111e11111e',C:'0f10101010100f',D:'1e11111111111e',E:'1f10101e10101f',F:'1f10101e101010',G:'0f10101711110f',H:'1111111f111111',
 I:'0e04040404040e',J:'0702020212120c',K:'11121418141211',L:'1010101010101f',M:'111b1515111111',N:'11191513111111',O:'0e11111111110e',P:'1e11111e101010',
 Q:'0e11111115120d',R:'1e11111e141211',S:'0f10100e01011e',T:'1f040404040404',U:'1111111111110e',V:'11111111110a04',W:'1111111515150a',X:'11110a040a1111',Y:'11110a04040404',Z:'1f01020408101f',
 '0':'0e11131519110e','1':'040c040404040e','2':'0e11010204081f','3':'1e01010601011e','4':'02060a121f0202','5':'1f101e0101011e','6':'0e10101e11110e','7':'1f010204080808','8':'0e11110e11110e','9':'0e11110f01010e',
 ' ':'00000000000000','-':'0000001f000000','!':'04040404040004','?':'0e110102040004',"'":'04040800000000',':':'00040000040000','+':'0004041f040400','.':'00000000000c0c',
 '<':'01020408040201','>':'10080402040810','/':'01010204081010','♪':'07050704041c1c','♫':'0f0909091b1b00'};
const strokes: Record<string, string> = {};
for (const [ch, hex] of Object.entries(cells)) {
  let d = '';
  for (let y = 0; y < 7; y++) { const bits = parseInt(hex.slice(2 * y, 2 * y + 2), 16); for (let x = 0; x < 5; x++) { if (!(bits & (16 >> x))) continue; let w = 1; while (x + w < 5 && (bits & (16 >> (x + w)))) w++; d += `M${x} ${y}h${w}v1h-${w}Z`; x += w - 1; } }
  strokes[ch] = d;
}
export const color = {ink: '#160f30', ice: '#77f6ea', lilac: '#c69bff', gold: '#ffea68', red: '#ff604b', bone: '#fff1d7'};
const {ink, ice, lilac, gold, red, bone} = color;
// 화소로 그릴 수 없는 글자(소문자, 한글 등)가 하나라도 있으면 그 줄 전체를 SVG text로 쓴다. 표기와 대소문자는 원문 그대로 둔다
const plain = (text: string) => Array.from(text).some(ch => !(ch in strokes));
// 줄의 너비를 화소 칸으로 센다. SVG text는 잴 수 없어 넉넉히 어림한다
const columns = (text: string) => plain(text) ? Array.from(text).reduce((w, ch) => w + (ch.codePointAt(0)! < 0x1100 ? 6 : 9), 0) : 6 * text.length - 1;
export const tubeWidth = (text: string, size: number) => columns(text) * size;
// 화소 글자 한 줄. shown보다 앞의 글자까지만 보인다
export function TubeText({text, x = 0, y = 0, size = 10, fill = bone, shown = 1e9, bold = 0, align = 0}: {text: string; x?: number; y?: number; size?: number; fill?: string; shown?: number; bold?: number; align?: -1 | 0 | 1}) {
  const s = Array.from(text), own = plain(text), w = own ? 0 : 6 * s.length - 1, n = Math.max(0, Math.ceil(shown));
  const d = own ? <text y={6.8} textAnchor={align === 0 ? 'middle' : align > 0 ? 'end' : 'start'} fontFamily="Apple SD Gothic Neo" fontWeight={800} fontSize={9} xmlSpace="preserve">{s.slice(0, n).join('')}<tspan fill="none" stroke="none">{s.slice(n).join('')}</tspan></text>
    : s.map((ch, j) => j < shown ? <path key={j} transform={`translate(${6 * j} 0)`} d={strokes[ch]}/> : null);
  return <g transform={`translate(${x} ${y}) scale(${size} ${size * 1.13}) translate(${align === 0 ? -w / 2 : align > 0 ? -w : 0} -3.5)`}>
    <g transform="translate(.28 .39)" fill={ink} stroke={ink} strokeWidth={.6 + bold}>{d}</g><g transform="translate(-.12 -.08)" fill={ink} stroke={ink} strokeWidth={.4 + bold}>{d}</g><g fill={fill} stroke={fill} strokeWidth={.07 + bold}>{d}</g></g>;
}
const show = (c: Cue) => Math.min(out(c.t / .1), out((c.dur - c.t) / .14));
// 형식 2에서 계획의 layers[].credit을 bake.py가 명단과 대조해 넘긴 표기. who는 화면에 쓰지 않는다
export type CreditCue = Cue & {credit?: {who: string; name: string; role?: string}};
// 연주자 소개. 이름이 없으면 그리지 않고, 악기가 없으면 그 줄만 비운다. dir은 화살표 방향(-1 왼쪽, 1 오른쪽)
// 형식 2는 credit의 표기만 쓴다. props의 name과 role은 옛 형식에서만 쓴다
export function Credit(c: CreditCue) {
  const q = {name: '', role: '', lead: 'WITH:', x: 960, y: 700, width: 660, dir: -1, fill: lilac, ...c.props}, v2 = c.format === 2;
  if (v2 && !c.credit && (q.name || q.role)) throw new Error('Credit은 props의 name과 role로 연주자를 표기하지 않는다. 계획의 이 층에 "credit": {"who": "P01", "instrument": "Guitar"}를 적는다');
  if (v2) { q.name = c.credit?.name ?? ''; q.role = c.credit?.role ?? ''; }
  if (!q.name) return null;
  const fit = (text: string, most: number) => Math.min(most, q.width / (columns(text) + 1));   // 긴 표기는 width 안에 들어가도록 줄인다
  const size = fit(q.name, 11.8), small = v2 ? fit(q.role, 7.4) : 7.4, w = tubeWidth(q.name, size), osc = Math.round(14 * accent(c));
  return <g opacity={show(c)}><TubeText text={q.lead} x={q.x - w / 2} y={q.y - 105} size={5.9} align={-1} shown={c.t * 46}/><TubeText text={q.name} x={q.x} y={q.y} size={size} fill={q.fill} bold={.08} shown={(c.t - .12) * 38}/>{q.role && <TubeText text={q.role} x={q.x} y={q.y + 103} size={small} fill={ice} shown={(c.t - .33) * 43}/>}
    <TubeText text={q.dir > 0 ? '--->' : '<---'} x={q.x + q.dir * (w / 2 + 130 + osc)} y={q.y} size={8.4} fill={gold} shown={(c.t - .4) * 46}/></g>;
}
// 화살표로 가리키는 짧은 말
export function Pointer(c: Cue) {
  const q = {text: 'LISTEN', x: 480, y: 480, width: 600, dir: 1, fill: gold, arrow: red, ...c.props}, size = Math.min(9.9, q.width / (columns(q.text) + 1)), step = Math.ceil(c.t * 60 / 7) % 3, p = accent(c);
  return <g opacity={show(c)}><TubeText text={q.text} x={q.x} y={q.y - 6 * step} size={size} fill={q.fill} bold={.045} shown={c.t * 38}/><TubeText text={q.dir > 0 ? '--->' : '<---'} x={q.x + q.dir * (90 + 4 * step + 12 * p)} y={q.y + 94} size={9.8 + .7 * p} fill={q.arrow} bold={.06} shown={(c.t - .2) * 38}/></g>;
}
// 타격에 눌리는 짧은 말. stack이면 색이 어긋난 그림자가 붙는다
export function Say(c: Cue) {
  const q = {text: 'YEAH!', x: 960, y: 900, size: 11, fill: gold, stack: true, bold: .18, ...c.props}, a = show(c), p = accent(c);
  return <g transform={`translate(${q.x} ${q.y + 34 * (1 - out(c.t / .17))}) scale(${.89 + .11 * a} ${(.92 + .17 * p) * a})`}>{q.stack && [2, 1].map(i => <g key={i} opacity={.76}><TubeText text={q.text} x={-10 * i} y={13 * i} size={q.size} fill={i === 1 ? red : lilac} bold={q.bold} shown={(c.t - i * .03) * 40}/></g>)}<TubeText text={q.text} size={q.size} fill={q.fill} bold={q.bold} shown={c.t * 50}/></g>;
}
// 큰 간판. 문구가 없으면 그리지 않는다
export function Mast(c: Cue) {
  const q = {text: '', x: 960, y: 150, size: 18.7, fill: ice, shade: '#eb5542', ...c.props}; if (!q.text) return null;
  const u = back(c.t / .25), v = out((c.dur - c.t) / .25);
  return <g transform={`translate(${q.x} ${q.y}) scale(${clamp(u, 0, 1.1)} ${(.92 + .13 * accent(c)) * v})`}><TubeText text={q.text} x={-7} y={9} size={q.size} fill={q.shade} bold={.16} shown={c.t * 24}/><TubeText text={q.text} size={q.size} fill={q.fill} bold={.18} shown={c.t * 24}/></g>;
}
