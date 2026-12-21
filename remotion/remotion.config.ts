import {Config} from '@remotion/cli/config';
import {execFileSync} from 'node:child_process';
import {existsSync, lstatSync, readdirSync, realpathSync} from 'node:fs';
import {resolve} from 'node:path';
import {homedir} from 'node:os';

const chrome = ['/Applications', resolve(homedir(), 'Applications')]
  .map(dir => resolve(dir, 'Google Chrome.app/Contents/MacOS/Google Chrome'))
  .find(path => existsSync(path));
if (!chrome) {
  throw new Error('Google Chrome이 필요합니다. https://www.google.com/chrome/ 에서 설치한 뒤 응용 프로그램 폴더에 넣고 다시 실행하세요.');
}
Config.setBrowserExecutable(chrome);

let input = resolve('../input');
const {RUN_ID, CUT, ATTEMPT} = process.env;
if (RUN_ID !== undefined || CUT !== undefined || ATTEMPT !== undefined) {
  if (!RUN_ID || !/^[\w-]+$/.test(RUN_ID) || !CUT || !/^v0[1-3]$/.test(CUT)) {
    throw new Error('Set RUN_ID and CUT together (v01, v02 or v03)');
  }
  const run = resolve('../work/ensemble-flow', RUN_ID);
  const cut = resolve(run, 'cut', CUT);
  if (!existsSync(resolve(run, 'run.json')) || !existsSync(cut)) {
    throw new Error('Missing Run or cut directory: ' + cut);
  }
  if (readdirSync(cut).includes('selected-attempt.txt')) {
    throw new Error('Locked cut. Use the next revision for changes.');
  }
  let base = cut;
  if (ATTEMPT !== undefined) {
    if (!/^a(?!0+$)[0-9]{2,}$/.test(ATTEMPT)) throw new Error('Invalid ATTEMPT');
    base = resolve(cut, 'attempts', ATTEMPT);
    input = resolve(base, 'media');
    const renders = resolve(base, 'renders');
    for (const path of [base, input, renders, resolve(base, 'remotion/index.ts'), resolve(run, 'run.json')]) {
      if (realpathSync(path) !== path) throw new Error('Linked attempt path: ' + path);
    }
    for (const item of readdirSync(input, {withFileTypes: true})) {
      if (!item.isFile()) throw new Error('Only staged regular files allowed: ' + item.name);
    }
    if (readdirSync(renders).includes('picture.mp4')) {
      const picture = resolve(renders, 'picture.mp4');
      if (lstatSync(picture).isSymbolicLink()) throw new Error('Linked picture output');
    }
  }
  const entry = resolve(base, 'remotion/index.ts');
  if (!existsSync(entry)) throw new Error('Missing cut entry: ' + entry);
  Config.setEntryPoint(entry);
  Config.overrideWebpackConfig((config) => ({
    ...config,
    resolve: {...config.resolve, modules: [resolve('node_modules'), 'node_modules']},
  }));
  Config.setOutputLocation(resolve(base, 'renders', 'picture.mp4'));
}

const files = readdirSync(input).filter((name) => /^\d+\.mp4$/i.test(name))
  .sort((a, b) => a.localeCompare(b, 'en', {numeric: true}));
const file = process.env.SOURCE ?? files[0];
if (!file || !files.includes(file)) throw new Error('Select a numbered MP4 in the selected media directory with SOURCE');

const [video] = JSON.parse(execFileSync('ffprobe', [
  '-v', 'error', '-select_streams', 'v:0', '-show_entries',
  'stream=width,height,avg_frame_rate,nb_frames,duration', '-of', 'json', resolve(input, file),
], {encoding: 'utf8'})).streams;
const [num, den] = video.avg_frame_rate.split('/').map(Number);
const fps = num / den;
const frames = Number(video.nb_frames) || Math.round(video.duration * fps);
if (!Number.isFinite(fps) || fps <= 0 || !Number.isSafeInteger(frames) || frames <= 0) {
  throw new Error('Cannot determine source timing for ' + file);
}
process.env.REMOTION_SOURCE = JSON.stringify({
  file, fps, width: video.width, height: video.height, durationInFrames: frames,
});
Config.setPublicDir(input);
Config.setOverwriteOutput(false);
// At 59.94p a 90 kHz clock needs half ticks. Use 3003 ticks per frame.
if (fps === 60000 / 1001) {
  Config.overrideFfmpegCommand(({args}) =>
    args.map((value, i) => args[i - 1] === '-video_track_timescale' ? '180000' : value),
  );
}
