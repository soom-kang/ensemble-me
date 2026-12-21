import {Composition} from 'remotion';
import {CircularType, defineGraphics, PixelCallout} from './index';

const cues = defineGraphics([
  {kind: 'circle', text: 'LOW END • LOW END • ', x: 0.23, y: 0.37, size: 34,
    startMs: 250, endMs: 2750, rotation: 95},
  {kind: 'pixel', text: 'YOUR TURN!', x: 0.45, y: 0.45, size: 40, color: '#ffe46e',
    startMs: 3250, endMs: 5500, direction: 'right'},
]);

const Example = () => <>{cues.map((cue, i) => cue.kind === 'pixel'
  ? <PixelCallout key={i} {...cue} />
  : <CircularType key={i} {...cue} />)}</>;

export const Root = () => <Composition id="StyleExample" component={Example}
  width={960} height={540} fps={24} durationInFrames={144} />;
