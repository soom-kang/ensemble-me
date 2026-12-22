// 그래픽 층을 프레임별 파일로 만든다. 표준 입력으로 작업 목록을 받고 표준 출력으로 결과를 준다. bake.py가 부른다.
import {createHash} from 'node:crypto';
import {existsSync, mkdirSync, readFileSync, readdirSync, renameSync, rmSync, statSync, writeFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {dirname, join, resolve} from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const modules = resolve(here, '../../remotion/node_modules');
const need = createRequire(join(modules, 'x.js'));
const esbuild = need('esbuild');
const {glyphs, cache, jobs, size, chrome} = JSON.parse(readFileSync(0, 'utf8'));
const sha = (...x) => { const h = createHash('sha256'); x.forEach(v => h.update(typeof v === 'string' ? v : JSON.stringify(v)).update('\0')); return h.digest('hex').slice(0, 24); };
const lib = sha(readFileSync(join(modules, '../package-lock.json'), 'utf8'));
const shared = {bundle: true, nodePaths: [modules], alias: {'@workshop': here, '@glyphs': glyphs}, jsx: 'automatic', loader: {'.png': 'dataurl', '.jpg': 'dataurl', '.svg': 'dataurl', '.woff2': 'dataurl', '.ttf': 'dataurl', '.otf': 'dataurl'}, logLevel: 'silent', write: false, metafile: true};

const built = new Map();
async function build(src, browser) {
  const id = src + browser; if (built.has(id)) return built.get(id);
  const entry = `import React from 'react'; import {renderToStaticMarkup} from 'react-dom/server'; import * as all from ${JSON.stringify(src)}; import {resetIds} from '@workshop/type';
export function draw(name, cue) { const C = name ? all[name] : all.default; if (!C) throw new Error('내보낸 이름이 없다: ' + (name || 'default')); resetIds(); const s = renderToStaticMarkup(React.createElement(C, cue)); if (!s) return ''; return s.startsWith('<svg') ? s : '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1920" height="1080" viewBox="0 0 1920 1080">' + s + '</svg>'; }`;
  const out = await esbuild.build({...shared, ...(browser ? {entryPoints: [src], external: ['react', 'react-dom', 'react/*', 'react-dom/*', 'remotion', '@remotion/*'], format: 'esm'} : {stdin: {contents: entry, resolveDir: here, loader: 'tsx'}, format: 'cjs', platform: 'node', define: {'process.env.NODE_ENV': '"production"'}})})
    .catch(e => { throw new Error(`${src}\n` + e.errors.map(x => `${x.location?.file ?? ''}:${x.location?.line ?? ''} ${x.text}`).join('\n')); });
  // 경로가 달라도 내용이 같으면 같은 결과로 본다
  const text = out.outputFiles[0].text, v = {text, key: sha(text.replaceAll(/^\s*\/\/ .*$/gm, ''), lib)};
  built.set(id, v); return v;
}
const done = [];
for (const job of jobs) {
  const {text, key: code} = await build(job.src, job.engine === 'chrome');
  const key = sha(code, job.cue, job.name ?? '', job.fps, job.engine === 'chrome' ? 'chrome' : 'svg'), dir = join(cache, job.engine === 'chrome' ? `${key}-${size}` : key);
  const file = i => join(dir, String(i).padStart(5, '0') + (job.engine === 'chrome' ? '.png' : '.svg'));
  const missing = job.frames.filter(([i]) => !existsSync(file(i)));
  if (missing.length) {
    mkdirSync(dir, {recursive: true});
    if (job.engine === 'chrome') await inChrome(job, missing, file);
    else {
      const m = {exports: {}}; new Function('module', 'exports', 'require', text)(m, m.exports, need);
      for (const [i, t] of missing) {
        let svg; try { svg = m.exports.draw(job.name, {...job.cue, t}); } catch (e) { throw new Error(`${job.src} ${t.toFixed(2)}초: ${e.stack.split('\n').slice(0, 3).join('\n')}`); }
        // 태그와 속성만 본다. 화면에 쓰는 이름이나 문구에 NaN 같은 글자가 들어 있는 것은 오류가 아니다
        const bad = svg.replace(/>[^<]*</g, '><').match(/[^\s"]*(?:NaN|Infinity|undefined)[^\s"]*/); if (bad) throw new Error(`${job.src} ${t.toFixed(2)}초: 잘못된 숫자 ${bad[0]}`);
        const tmp = `${file(i)}.${process.pid}`; writeFileSync(tmp, svg); renameSync(tmp, file(i));
      }
    }
  }
  done.push({id: job.id, key, code: text.length, strings: [...new Set(text.match(/"[A-Z][\w .-]{2,40}"/g) ?? [])].map(s => s.slice(1, -1)), cels: job.frames.map(([i, , n]) => [n, statSync(file(i)).size ? file(i) : ''])});
}
async function inChrome(job, missing, file) {
  const {bundle} = need('@remotion/bundler'), {renderFrames, selectComposition} = need('@remotion/renderer');
  const site = join(cache, `site-${sha(readFileSync(job.src, 'utf8'), job.src, job.name ?? '', built.get(job.src + true).key)}`);
  if (!existsSync(join(site, 'index.html'))) {
    const work = `${site}.${process.pid}`, entry = join(work, 'entry'); mkdirSync(entry, {recursive: true});
    writeFileSync(join(entry, 'index.jsx'), `import React from 'react'; import {Composition, registerRoot, useCurrentFrame, getInputProps} from 'remotion'; import * as all from ${JSON.stringify(job.src)};
const Show = (p) => { const f = useCurrentFrame(); const C = p.name ? all[p.name] : all.default; return <C {...p.cue} t={p.times[f]}/>; };
registerRoot(() => <Composition id="layer" component={Show} width={1920} height={1080} fps={24} durationInFrames={1} defaultProps={{times: [0], cue: {}, fps: 24}} calculateMetadata={({props}) => ({durationInFrames: props.times.length, fps: props.fps})}/>);`);
    await bundle({entryPoint: join(entry, 'index.jsx'), outDir: join(work, 'site'), enableCaching: false, publicDir: existsSync(join(dirname(job.src), 'public')) ? join(dirname(job.src), 'public') : null,
      webpackOverride: c => ({...c, resolve: {...c.resolve, modules: [modules, 'node_modules'], alias: {...c.resolve?.alias, '@workshop': here, '@glyphs': glyphs}}, resolveLoader: {modules: [modules]}})});
    renameSync(join(work, 'site'), site); rmSync(work, {recursive: true});
  }
  const inputProps = {times: missing.map(m => m[1]), cue: job.cue, name: job.name, fps: job.fps}, options = {browserExecutable: chrome, chromeMode: 'chrome-for-testing', logLevel: 'error', chromiumOptions: {gl: 'angle'}};
  const composition = await selectComposition({serveUrl: site, id: 'layer', inputProps, ...options}), temp = `${file(0)}.${process.pid}.dir`; mkdirSync(temp);
  await renderFrames({composition, serveUrl: site, inputProps, outputDir: temp, imageFormat: 'png', scale: size / 1080, concurrency: Math.min(6, missing.length), onStart: () => {}, onFrameUpdate: () => {}, muted: true, ...options});
  readdirSync(temp).filter(f => f.endsWith('.png')).sort((a, b) => a.match(/\d+/)[0] - b.match(/\d+/)[0]).forEach((f, k) => renameSync(join(temp, f), file(missing[k][0]))); rmSync(temp, {recursive: true});
}
process.stdout.write(JSON.stringify(done));
