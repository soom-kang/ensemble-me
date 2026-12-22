// 시간과 타격. 모든 그래픽은 Cue 하나를 받는다. 시간은 모두 그래픽이 시작된 뒤의 초다.
export type Hit = {t: number; end?: number; who?: string; strength: number};   // end는 지속·악구가 끝나는 시각
export type Follow = {who?: string; instrument?: string; mode?: 'hit' | 'sustain' | 'phrase' | 'manual'};   // who가 없으면 합주 전체
export type Cue = {
  format?: 2;             // 2이면 hits는 계획의 layers[].follow로 이미 고른 사건이다. 없으면 옛 형식
  follow?: Follow;
  t: number;              // 지금
  dur: number;            // 전체 길이
  at: number;             // 곡에서 시작한 시각
  hits: Hit[];            // 이 구간의 타격(시작 0.6초 전부터). 형식 2에서는 여운을 잇도록 7초 전부터이며 이미 시작된 지속음도 들어 있다
  beats: number[];        // 이 구간의 박자. 형식 2에서는 귀가 확인한 박만 있으며 비어 있을 수 있다
  downbeats: number[];
  beatRuns?: number[][];  // 형식 2에서 끊기지 않고 이어진 박의 묶음. 구간 바로 앞뒤의 박도 하나씩 있어 beat()만 쓴다
  props: Record<string, any>;  // 계획의 props. 감독이 자유롭게 정한다
};
export const PI = Math.PI;
const EPS = 1e-6;   // 형식 2에서 시각을 비교할 때의 여유(초). engine/scene.h의 pulse()와 같은 값이어야 같은 프레임에서 바뀐다
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const mix = (a: number, b: number, k: number) => a + (b - a) * k;
export const span = (t: number, a: number, b: number) => clamp((t - a) / (b - a || 1e-6));   // a~b초를 0~1로
export const out = (x: number, p = 3) => 1 - (1 - clamp(x)) ** p;
export const smooth = (x: number) => { x = clamp(x); return x * x * (3 - 2 * x); };
export const back = (x: number, s = 1.7) => { x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2; };
export const elastic = (x: number, n = 3) => { x = clamp(x); return x === 0 || x === 1 ? x : 1 - 2 ** (-9 * x) * Math.cos(x * PI * 2 * n); };
// 등장과 퇴장. 0에서 1로 올라갔다가 끝에서 0으로 내려온다
export const inOut = (c: Cue, a = .2, b = .2) => Math.min(out(c.t / a), out((c.dur - c.t) / b));

// 형식 2의 타격은 follow로 이미 골라져 있어 props.who를 보지 않는다. 코드에 직접 쓴 who가 follow와 다르면 다른 소리로 채우지 않고 비운다
const chosen = (c: Cue, who?: string | string[]) => !who || who === c.props?.who || ([] as string[]).concat(who).includes(c.follow?.who ?? 'all');
function heard(c: Cue, who?: string | string[]) {
  if (c.format === 2) return c.follow?.mode !== 'manual' && chosen(c, who) ? c.hits : [];
  return who ? c.hits.filter(h => ([] as string[]).concat(who).includes(h.who ?? '')) : c.hits;
}
// 등장 시점으로 고를 타격. 형식 2에서 여운 때문에 받은 더 앞의 타격은 빼고 옛 형식처럼 시작 0.6초 전부터만 쓴다
const timed = (c: Cue, who?: string | string[]) => heard(c, who).filter(h => c.format !== 2 || h.t >= -.6);
// 타격이 모자랄 때 대신 쓸 박자. 형식 2에서는 합주 전체의 타격을 따르는 그래픽만 확인된 박을 쓴다
const spare = (c: Cue, who?: string | string[]) => c.format !== 2 || (!c.follow?.who && (c.follow?.mode ?? 'hit') === 'hit' && chosen(c, who)) ? c.beats : [];
// 지금까지의 타격이 남긴 세기 0~1. lag만큼 늦게 반응시키면 글자마다 차례로 흔들린다
// 형식 2는 엔진의 s.pulse()와 같은 곡선이다. sustain과 phrase는 [t, end) 동안 세기를 유지한다
export function accent(c: Cue, {who, decay = c.format === 2 ? .12 : .15, lag = 0}: {who?: string | string[]; decay?: number; lag?: number} = {}) {
  const v2 = c.format === 2, held = v2 && (c.follow?.mode === 'sustain' || c.follow?.mode === 'phrase'); let v = 0;
  for (const h of heard(c, who)) {
    const now = c.t - lag, d = now - h.t; if (v2 ? h.t > now + EPS : d < 0) continue;
    if (held && h.end != null && h.end > h.t) { if (now + EPS < h.end) v = Math.max(v, h.strength); }
    else if (d < decay * 7) v = Math.max(v, (v2 ? h.strength : .12 + .88 * h.strength) * Math.exp(-Math.max(0, d) / decay));
  }
  return v;
}
export const pulse = accent;
// t에 가장 가까운 센 타격. 없으면 가장 가까운 박자, 그것도 없으면 t 그대로. 글자의 등장을 음악에 맞출 때 쓴다
export function hit(c: Cue, t: number, range = .35, who?: string | string[]) {
  const near = timed(c, who).filter(h => Math.abs(h.t - t) <= range);
  if (near.length) return near.reduce((a, b) => Math.abs(a.t - t) - a.strength * range * .6 <= Math.abs(b.t - t) - b.strength * range * .6 ? a : b).t;
  const beats = spare(c, who).filter(b => Math.abs(b - t) <= range);
  return beats.length ? beats.reduce((a, b) => Math.abs(a - t) <= Math.abs(b - t) ? a : b) : t;
}
// n개의 글자나 조각을 센 타격 순서에 하나씩 맞춘다. 타격이 모자라면 박자로 채운다
// 옛 형식은 그래도 모자라면 고른 간격으로 채운다. 형식 2는 확인된 시점만 돌려주므로 n개보다 적거나 비어 있을 수 있다. since와 함께 쓴다
export function onHits(c: Cue, n: number, {from = 0, to = c.dur * .6, gap = .09, who}: {from?: number; to?: number; gap?: number; who?: string | string[]} = {}) {
  const picked: number[] = [];
  for (const h of timed(c, who).filter(h => h.t >= from && h.t <= to).sort((a, b) => b.strength - a.strength)) if (picked.length < n && picked.every(p => Math.abs(p - h.t) >= gap)) picked.push(h.t);
  for (const b of spare(c, who)) if (picked.length < n && b >= from && b <= to && picked.every(p => Math.abs(p - b) >= gap)) picked.push(b);
  picked.sort((a, b) => a - b);
  while (c.format !== 2 && picked.length < n) picked.push(Math.min(c.dur, (picked.at(-1) ?? from) + gap));
  return picked;
}
// i번째 조각이 나타난 뒤 지난 시간. 시점이 모자라면 마지막 시점에 함께 나타나고, 하나도 없으면 처음부터 다 나타나 있다(Infinity)
// 형식 2는 부동소수점 오차만큼 이른 프레임을 0으로 보아 한 프레임 늦게 나타나지 않게 한다
export function since(c: Cue, at: number[], i: number) {
  if (!at.length) return Infinity;
  const d = c.t - at[Math.min(i, at.length - 1)];
  return c.format === 2 && d < 0 && d >= -EPS ? 0 : d;
}
// 박자 위치. 정수는 지난 박자 수, 소수는 다음 박자까지의 진행. 형식 2는 이어진 두 박 사이에서만 진행하고 나머지는 멈춰 있다. beatRuns의 첫 박이 0이다
export function beat(c: Cue) {
  if (c.format === 2) {
    let n = 0;
    for (const run of c.beatRuns ?? []) {
      const i = run.findLastIndex(b => b <= c.t + EPS); if (i < 0) break;
      if (i + 1 < run.length) return n + i + clamp((c.t - run[i]) / (run[i + 1] - run[i]));
      n += run.length;
    }
    return Math.max(0, n - 1);
  }
  const i = c.beats.findLastIndex(b => b <= c.t);
  if (i < 0) return c.beats.length ? -1 + clamp(1 - (c.beats[0] - c.t) / .5) : c.t * 2;
  const next = c.beats[i + 1] ?? c.beats[i] + (i ? c.beats[i] - c.beats[i - 1] : .5);
  return i + clamp((c.t - c.beats[i]) / (next - c.beats[i]));
}
// 같은 seed는 항상 같은 값을 낸다. Math.random은 해상도마다 그림이 달라지므로 쓰지 않는다
export function rand(seed: number, k = 0) { const x = Math.sin(seed * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); }
export const wobble = (seed: number, t: number, fps = 8) => rand(seed, Math.floor(t * fps)) * 2 - 1;  // 손으로 그린 듯 몇 프레임마다 바뀌는 흔들림
