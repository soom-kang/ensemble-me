import {defineGraphics, opacityAt, progress} from './index';

function rejects(fn: () => unknown, message: string) {
  try {
    fn();
  } catch (error) {
    if (error instanceof Error && error.message.includes(message)) return;
    throw error;
  }
  throw Error('Expected rejection: ' + message);
}

for (const [time, expected] of [[99, null], [100, 0], [200, 0.5], [300, null]] as const) {
  if (progress(time, 100, 300) !== expected) throw Error('Cue boundary regression');
}
for (const end of [100, 99, NaN]) {
  rejects(() => progress(100, 100, end), 'startMs');
}

for (const [duration, elapsed, expected] of [
  [7000, 0, 0], [7000, 60, 0.5], [7000, 120, 1], [7000, 6850, 1],
  [7000, 6925, 0.5], [7000, 7000, 0], [420, 30, 0.5], [420, 385, 0.5],
]) {
  if (opacityAt(elapsed, duration) !== expected) throw Error('Fade regression at ' + elapsed);
}

const late = {x: 0.5, y: 0.5, size: 40, startMs: 3300000, endMs: 3301000};
const first = {...late, kind: 'pixel', text: 'go!', startMs: 0, endMs: 1000} as const;
defineGraphics([first, {...late, kind: 'circle', text: 'LOW • END'}]);
for (const text of ['•', ',', '&', '(', '#', '*']) {
  rejects(() => defineGraphics([first, {...late, kind: 'pixel', text}]), 'cue 2 at 3300000ms');
}
