// 시간과 타격. 모든 그래픽은 Cue 하나를 받는다. 시간은 모두 그래픽이 시작된 뒤의 초다.
export type Hit = {t: number; who?: string; strength: number};
export type Cue = {
  t: number;              // 지금
  dur: number;            // 전체 길이
  at: number;             // 곡에서 시작한 시각
  hits: Hit[];            // 이 구간의 타격(시작 0.6초 전부터)
  beats: number[];        // 이 구간의 박자
  downbeats: number[];
  props: Record<string, any>;  // 계획의 props. 감독이 자유롭게 정한다
};
export const PI = Math.PI;
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const mix = (a: number, b: number, k: number) => a + (b - a) * k;
export const span = (t: number, a: number, b: number) => clamp((t - a) / (b - a || 1e-6));   // a~b초를 0~1로
export const out = (x: number, p = 3) => 1 - (1 - clamp(x)) ** p;
export const smooth = (x: number) => { x = clamp(x); return x * x * (3 - 2 * x); };
export const back = (x: number, s = 1.7) => { x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2; };
export const elastic = (x: number, n = 3) => { x = clamp(x); return x === 0 || x === 1 ? x : 1 - 2 ** (-9 * x) * Math.cos(x * PI * 2 * n); };
// 등장과 퇴장. 0에서 1로 올라갔다가 끝에서 0으로 내려온다
export const inOut = (c: Cue, a = .2, b = .2) => Math.min(out(c.t / a), out((c.dur - c.t) / b));

const heard = (c: Cue, who?: string | string[]) => who ? c.hits.filter(h => ([] as string[]).concat(who).includes(h.who ?? '')) : c.hits;
// 지금까지의 타격이 남긴 세기 0~1. lag만큼 늦게 반응시키면 글자마다 차례로 흔들린다
export function accent(c: Cue, {who, decay = .15, lag = 0}: {who?: string | string[]; decay?: number; lag?: number} = {}) {
  let v = 0;
  for (const h of heard(c, who)) { const d = c.t - lag - h.t; if (d >= 0 && d < decay * 7) v = Math.max(v, (.12 + .88 * h.strength) * Math.exp(-d / decay)); }
  return v;
}
export const pulse = accent;
// t에 가장 가까운 센 타격. 없으면 가장 가까운 박자. 글자의 등장을 음악에 맞출 때 쓴다
export function hit(c: Cue, t: number, range = .35, who?: string | string[]) {
  const near = heard(c, who).filter(h => Math.abs(h.t - t) <= range);
  if (near.length) return near.reduce((a, b) => Math.abs(a.t - t) - a.strength * range * .6 <= Math.abs(b.t - t) - b.strength * range * .6 ? a : b).t;
  const beats = c.beats.filter(b => Math.abs(b - t) <= range);
  return beats.length ? beats.reduce((a, b) => Math.abs(a - t) <= Math.abs(b - t) ? a : b) : t;
}
// n개의 글자나 조각을 센 타격 순서에 하나씩 맞춘다. 타격이 모자라면 박자와 고른 간격으로 채운다
export function onHits(c: Cue, n: number, {from = 0, to = c.dur * .6, gap = .09, who}: {from?: number; to?: number; gap?: number; who?: string | string[]} = {}) {
  const picked: number[] = [];
  for (const h of heard(c, who).filter(h => h.t >= from && h.t <= to).sort((a, b) => b.strength - a.strength)) if (picked.length < n && picked.every(p => Math.abs(p - h.t) >= gap)) picked.push(h.t);
  for (const b of c.beats) if (picked.length < n && b >= from && b <= to && picked.every(p => Math.abs(p - b) >= gap)) picked.push(b);
  picked.sort((a, b) => a - b);
  while (picked.length < n) picked.push(Math.min(c.dur, (picked.at(-1) ?? from) + gap));
  return picked;
}
// 박자 위치. 정수는 지난 박자 수, 소수는 다음 박자까지의 진행
export function beat(c: Cue) {
  const i = c.beats.findLastIndex(b => b <= c.t);
  if (i < 0) return c.beats.length ? -1 + clamp(1 - (c.beats[0] - c.t) / .5) : c.t * 2;
  const next = c.beats[i + 1] ?? c.beats[i] + (i ? c.beats[i] - c.beats[i - 1] : .5);
  return i + clamp((c.t - c.beats[i]) / (next - c.beats[i]));
}
// 같은 seed는 항상 같은 값을 낸다. Math.random은 해상도마다 그림이 달라지므로 쓰지 않는다
export function rand(seed: number, k = 0) { const x = Math.sin(seed * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); }
export const wobble = (seed: number, t: number, fps = 8) => rand(seed, Math.floor(t * fps)) * 2 - 1;  // 손으로 그린 듯 몇 프레임마다 바뀌는 흔들림
