import {useCurrentFrame, useVideoConfig} from 'remotion';
import {glyph, validatePixelText} from './glyphs';

type Cue = {
  text: string;
  x: number;
  y: number;
  size: number;
  color?: string;
  startMs: number;
  endMs: number;
};

export function progress(ms: number, start: number, end: number) {
  if (![ms, start, end].every(Number.isFinite) || start < 0 || end <= start) {
    throw Error('Expected finite 0 <= startMs < endMs');
  }
  return ms < start || ms >= end ? null : (ms - start) / (end - start);
}

type Pixel = Cue & {direction?: 'left' | 'right'};
type Circle = Cue & {rotation?: number};
type Graphic = (Pixel & {kind: 'pixel'}) | (Circle & {kind: 'circle'});

function validate(cue: Cue, kind: Graphic['kind']) {
  const {x, y, size, text, startMs, endMs} = cue;
  progress(0, startMs, endMs);
  if (![x, y].every(v => v >= 0 && v <= 1) || !Number.isFinite(size) || size <= 0 ||
      !text.trim() || /[^ -~•♪♫]/u.test(text)) throw Error('Invalid graphic position, size or text');
  if (kind === 'pixel') validatePixelText(text);
  if ('rotation' in cue && cue.rotation !== undefined && !Number.isFinite(cue.rotation)) {
    throw Error('Invalid rotation');
  }
}

// Call at module load, before registerRoot, even for cues in later Sequences.
export function defineGraphics(cues: readonly Graphic[]) {
  return cues.map((cue, index) => {
    try {
      validate(cue, cue.kind);
    } catch (error) {
      throw Error(`Graphic cue ${index + 1} at ${cue.startMs}ms: ${error}`);
    }
    return Object.freeze({...cue});
  });
}

export function opacityAt(elapsed: number, duration: number) {
  const enter = Math.min(120, duration / 7);
  const exit = Math.min(150, duration / 6);
  return Math.max(0, Math.min(1, elapsed / enter, (duration - elapsed) / exit));
}

function useCue(props: Cue, kind: Graphic['kind']) {
  const {x, y, startMs, endMs} = props;
  const {width, height, fps} = useVideoConfig();
  const ms = useCurrentFrame() * 1000 / fps;
  validate(props, kind);
  const t = progress(ms, startMs, endMs);
  if (t === null) return null;
  const fade = opacityAt(ms - startMs, endMs - startMs);
  const scale = 1 - 0.32 * (1 - fade) ** 3;
  return {t, fade, width, height, transform: `translate(${x * width} ${y * height}) scale(${scale})`};
}

const ink = '#101637';

export function PixelCallout(props: Pixel) {
  const cue = useCue(props, 'pixel');
  if (!cue) return null;
  const {text, size, direction = 'left', color = '#8cf5df'} = props;
  const right = direction === 'right';
  const width = text.length * 6 - 1;
  const arrowX = (right ? 1 : -1) * (width / 2 + 1 + Math.sin(cue.t * 4 * Math.PI));
  return <svg width={cue.width} height={cue.height} style={{position: 'absolute', inset: 0}}>
    <g transform={cue.transform} opacity={cue.fade}>
      <g transform={`scale(${size / 7})`} fill={color} stroke={ink} strokeWidth={0.65} paintOrder="stroke">
        <path transform={`translate(${arrowX} 0) scale(${right ? 1 : -1} 1)`}
          d="M0 -0.7H8V-3L12 0L8 3V0.7H0Z" />
        {Array.from(text.toUpperCase(), (ch, i) =>
          <path key={i} d={glyph(ch)} transform={`translate(${i * 6 - width / 2} -3.5)`} />)}
      </g>
    </g>
  </svg>;
}

export function CircularType(props: Circle) {
  const cue = useCue(props, 'circle');
  if (!cue) return null;
  const {text, size, color = '#ffda75', rotation = 60} = props;
  const radius = Math.max(size * 2, text.length * size / (2 * Math.PI));
  return <svg width={cue.width} height={cue.height} style={{position: 'absolute', inset: 0}}>
    <g transform={`${cue.transform} rotate(${rotation * cue.t})`} opacity={cue.fade}
      fontFamily="Rockwell, Georgia, serif" fontWeight="bold" fontSize={size} textAnchor="middle"
      fill={color} stroke={ink} strokeWidth={size * 0.17} paintOrder="stroke" strokeLinejoin="round">
      {Array.from(text, (ch, i) =>
        <text key={i} transform={`rotate(${360 * i / text.length})`} y={-radius}>{ch}</text>)}
    </g>
  </svg>;
}
