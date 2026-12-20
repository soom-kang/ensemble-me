import {Video} from '@remotion/media';
import {Composition, staticFile} from 'remotion';

const {file, width, height, fps, durationInFrames} = JSON.parse(process.env.REMOTION_SOURCE!);
const Source = () => <Video src={staticFile(file)} />;

export const Root = () => (
  <Composition
    id="Source"
    component={Source}
    width={width}
    height={height}
    fps={fps}
    durationInFrames={durationInFrames}
  />
);
